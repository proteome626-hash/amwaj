# -*- coding: utf-8 -*-
"""Build the Dermaceutic catalogue from the cached raw pages.

For every requested product this creates:

    products/<slug>/
        product.json     structured data
        info.md          human readable profile with the images embedded
        images/          official gallery images (1600 px) + thumbs/ (480 px)

and the master files in data/ (catalog.json, catalog.md, catalog.csv).

Run tools/fetch_raw.py first (or run this script with --fetch).
"""

import csv
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlsplit

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from products_def import GROUPS, NAME_NOTES, PRODUCTS, SITE  # noqa: E402

RAW = os.path.join(HERE, "_raw")
PRODUCTS_DIR = os.path.join(ROOT, "products")
DATA_DIR = os.path.join(ROOT, "data")
ASSETS_DIR = os.path.join(ROOT, "assets")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

GROUP_LABEL = dict(GROUPS)


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def strip_front(text):
    marker = "Markdown Content:"
    idx = text.find(marker)
    text = text[idx + len(marker):].lstrip() if idx != -1 else text
    # unescape markdown escapes such as "DUAL \+" or "\*note"
    return re.sub(r"\\([\\`*_{}\[\]()#+\-.!~|>])", r"\1", text)


def clean_inline(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("**", "").replace("__", "")
    text = re.sub(r"(?m)^#{1,6}\s*", "", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def clean_block(text):
    lines = []
    for line in text.splitlines():
        s = line.rstrip()
        if s.strip().startswith("*   "):
            s = "- " + s.strip()[4:]
        lines.append(s)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def as_paragraph(block):
    """Collapse the soft line breaks Jina inserts inside a paragraph."""
    block = clean_block(block)
    if block.startswith("- "):
        return block
    return clean_inline(block)


def normalize_price(raw):
    s = raw.strip().replace(" ", "").replace("\u00a0", "")
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return round(float(s), 2)
    except ValueError:
        return None


ACCORDION_LABELS = {"Benefits", "Clinically tested", "Protocol with this product",
                    "Product formulation", "Complete the set", "Before / After"}


def clean_section(text):
    text = re.sub(r"(?m)^\[Video \d+\]\([^)]*\)\s*$", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"(?m)^#{1,6}\s*", "", text)
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped in ACCORDION_LABELS:
            continue
        if stripped.startswith("*   "):
            line = "- " + stripped[4:]
        lines.append(line)
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    return text.strip()


def get_section(text, heading_regex):
    m = re.search(heading_regex, text, re.M)
    if not m:
        return ""
    rest = text[m.end():]
    nxt = re.search(r"(?m)^#{2,4}\s", rest)
    return clean_section(rest[:nxt.start()] if nxt else rest)


def first_paras(text, limit=3):
    out = []
    for block in re.split(r"\n\s*\n", text):
        block = clean_block(block)
        if block and not block.startswith("- "):
            out.append(block)
        if len(out) >= limit:
            break
    return out


# --------------------------------------------------------------------------- #
# parsing
# --------------------------------------------------------------------------- #
def load_json(handle):
    path = os.path.join(RAW, handle + ".json.txt")
    if not os.path.exists(path):
        return None
    raw = read(path)
    idx = raw.find('{"product"')
    if idx == -1:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(raw[idx:])
        return obj.get("product")
    except ValueError:
        return None


def parse_page(text):
    t = strip_front(text)

    title_m = re.search(r"(?m)^#\s+(.+?)\s*$", t)
    name = title_m.group(1).strip() if title_m else ""

    doc_title = ""
    m = re.search(r"(?m)^Title:\s*(.+)$", text)
    if m:
        doc_title = m.group(1).strip()

    # breadcrumb collections (the block right before the H1)
    pos = title_m.start() if title_m else 0
    crumb = t[max(0, pos - 900):pos]
    collections = []
    for label, url in re.findall(r"\[([^\]]+)\]\((https://www\.dermaceutic\.com/en/collections/[^)]+)\)", crumb):
        if label not in collections:
            collections.append(label)

    price = None
    pm = re.search(r"Regular price\s*€\s*([\d\s.,]+)", t)
    if pm:
        price = normalize_price(pm.group(1))

    size = ""
    sm = re.search(r"\((\d+(?:[.,]\d+)?)\s*(ml|g)\)", t, re.I)
    if sm:
        size = "%s %s" % (sm.group(1).replace(",", "."), sm.group(2).lower())

    # description block: from the Description tab up to the INCI list
    tm = re.search(r"(?m)^Description\s*(?:Ingredients|Ingrédients)\s*$", t)
    if not tm:
        tm = re.search(r"(?m)^Description\s*$", t)
    start = tm.end() if tm else 0
    inci_m = re.search(r"(?im)^#{0,6}\s*INCI LIST\s*:?\s*$", t[start:])
    head = t[start:start + inci_m.start()] if inci_m else t[start:start + 6000]

    def is_active(block):
        lines = [x for x in block.splitlines() if x.strip()]
        if len(lines) >= 2:
            return True
        b = block.strip()
        if len(b) >= 120:
            return False
        if "%" in b:
            return True
        if re.fullmatch(r"\*\*.+\*\*", b):
            return True
        if not b.endswith(".") and b.upper() == b and re.search(r"[A-Z]", b):
            return True
        return False

    tagline = ""
    benefits = []
    notes = []
    candidates = []
    for block in re.split(r"\n\s*\n", head):
        b = block.strip()
        if not b:
            continue
        single = re.match(r"^#{0,6}\s*\*\*(.+?)\*\*\s*$", b.strip())
        if single and not tagline:
            tagline = clean_inline(single.group(1))
            continue
        if b.startswith("*   "):
            for line in b.splitlines():
                s = line.strip()
                if s.startswith("*   "):
                    benefits.append(clean_inline(s[4:]))
            continue
        if b.startswith("_") and b.endswith("_"):
            notes.append(clean_inline(b.strip("_")))
            continue
        candidates.append(b)

    actives = []
    description_parts = []
    for block in candidates:
        if is_active(block):
            for line in block.splitlines():
                val = clean_inline(line)
                if val:
                    actives.append(val)
        else:
            description_parts.append(as_paragraph(block))

    description = "\n\n".join(description_parts)
    description = re.sub(r"\n{3,}", "\n\n", description).strip()

    inci = ""
    if inci_m:
        after = t[start + inci_m.end():]
        stop = re.search(r"(?im)^The ingredient lists|^#{2,4}\s", after)
        inci = clean_inline(after[:stop.start()] if stop else after[:4000])
        inci = inci.strip().strip("_").strip()

    suitable = ""
    sm2 = re.search(r"(?m)^Suitable for ([^\n.]+)", t)
    if sm2:
        suitable = "Suitable for " + sm2.group(1).strip()

    formulation = get_section(t, r"(?m)^##\s+Product formulation\s*$")
    clinical = get_section(t, r"(?m)^##\s+Clinically tested\s*$")
    benefit_details = get_section(t, r"(?m)^##\s+Benefits\s*$")
    protocol = get_section(t, r"(?m)^##\s+Protocol with this product\s*$")
    how_to = get_section(t, r"(?m)^##\s+HOW TO USE\s*$")

    if not benefits and benefit_details:
        benefits = [clean_inline(x[2:]) for x in benefit_details.splitlines()
                    if x.startswith("- ")]

    # FAQ
    faq = []
    faq_block = get_section(t, r"(?m)^###\s+Frequently asked questions\s*$")
    chunks = [clean_block(c) for c in re.split(r"\n\s*\n", faq_block) if clean_block(c)]
    idx = 0
    while idx < len(chunks) - 1:
        q = chunks[idx]
        if q.endswith("?") and len(q) < 220:
            faq.append({"q": q, "a": chunks[idx + 1]})
            idx += 2
        else:
            idx += 1

    # reviews
    reviews = {"count": 0, "testimonials": [], "entries": [], "raw": ""}
    rm = re.search(r"Based on\s+(\d+)\s+reviews?", t, re.I)
    if rm:
        reviews["count"] = int(rm.group(1))
    else:
        rm2 = re.search(r"(\d+)\s+avis", t)
        if rm2:
            reviews["count"] = int(rm2.group(1))

    rstart = rm.start() if rm else (t.find("## Customer Reviews"))
    if rstart != -1:
        rend = re.search(r"(?m)^###\s+Made in France|^##\s+Recently viewed", t[rstart:])
        rblock = t[rstart:rstart + rend.start()] if rend else t[rstart:rstart + 6000]
        reviews["raw"] = clean_block(rblock)[:4000]
        quotes = re.findall(r">\s*[“\"](.+?)[”\"]\s*\n+\s*([^\n]+)", rblock)
        for q, who in quotes[:4]:
            reviews["testimonials"].append({"quote": clean_inline(q), "author": who.strip()})
        for mt in re.finditer(r"\*\*(.+?)\*\*\s*\n+\s*([^\n*][^\n]*)", rblock):
            title, body = clean_inline(mt.group(1)), clean_inline(mt.group(2))
            if title.lower() in ("customer reviews",) or len(body) < 3:
                continue
            reviews["entries"].append({"title": title, "text": body})
            if len(reviews["entries"]) >= 6:
                break

    claims = []
    for claim in ["Skintelligent science", "Clinically tested", "Expert in aesthetic dermatology",
                  "Made in France", "Unique formulas", "30,000 skin professionals"]:
        if claim in t:
            claims.append(claim)

    return {
        "name": name,
        "doc_title": doc_title,
        "collections": collections,
        "price_eur": price,
        "size": size,
        "tagline": tagline,
        "description": description,
        "benefits": benefits,
        "key_actives": actives,
        "inci": inci,
        "suitable_for": suitable,
        "formulation": formulation,
        "clinical": clinical,
        "benefit_details": benefit_details,
        "protocol": protocol,
        "how_to_use": how_to,
        "faq": faq,
        "reviews": reviews,
        "claims": claims,
        "notes": notes,
    }


# --------------------------------------------------------------------------- #
# images
# --------------------------------------------------------------------------- #
def sized(url, width):
    u = re.sub(r"([?&])(width|height)=\d+", r"\1", url)
    u = u.replace("?&", "?").rstrip("?&")
    return u + ("&" if "?" in u else "?") + "width=%d" % width


def images_from_json(product):
    out = []
    for img in product.get("images") or []:
        src = img.get("src") or ""
        if not src:
            continue
        out.append((src, (img.get("alt") or "").strip()))
    return out


def images_from_markdown(text):
    found = re.findall(r"\[Open media \d+ in modal\]\(((?:https?:)?//[^)\s]+)\)", text)
    if not found:
        found = re.findall(r"!\[Image \d+: [^\]]*\]\(((?:https?:)?//[^)\s]+width=64)\)", text)
    seen, out = set(), []
    for url in found:
        url = "https:" + url if url.startswith("//") else url
        key = urlsplit(url).path
        if key in seen:
            continue
        seen.add(key)
        out.append((url, ""))
    return out


def ext_for(url):
    path = urlsplit(url).path.lower()
    for e in (".jpg", ".jpeg", ".png", ".webp"):
        if path.endswith(e):
            return ".jpg" if e == ".jpeg" else e
    return ".jpg"


def download(url, path, tries=3):
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return True
    for attempt in range(tries):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=90)
            if r.status_code == 200 and len(r.content) > 1000:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as fh:
                    fh.write(r.content)
                return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2 * (attempt + 1))
    return False


# --------------------------------------------------------------------------- #
# profile rendering
# --------------------------------------------------------------------------- #
def money(value):
    return "€%.2f" % value if value else "—"


def render_info(p):
    out = []
    a = out.append
    a("# %s" % p["name"])
    meta = [p.get("type") or p.get("tagline") or "", p.get("size") or "",
            money(p.get("price_eur")) if p.get("price_eur") else "price on request"]
    a("**%s**" % " · ".join([m for m in meta if m]))
    a("")
    if p.get("requested_name"):
        base = re.split(r"\s+[-\u2014\u2013]\s+", p["requested_name"], maxsplit=1)[0].strip()
        if base.upper() != (p["name"] or "").upper():
            a("> Requested as: **%s** (official name: **%s**)" % (p["requested_name"], p["name"]))
            a("")
    a("Source: <%s>" % p["url"])
    a("")
    if p.get("images"):
        a("![%s](images/%s)" % (p["name"], p["images"][0]["file"]))
        a("")
    if p.get("tagline"):
        a("> %s" % p["tagline"])
        a("")

    def block(title, value):
        if not value:
            return
        a("## %s" % title)
        a("")
        a(value.strip())
        a("")

    block("Description", p.get("description"))
    if p.get("key_actives"):
        a("## Key actives")
        a("")
        for act in p["key_actives"]:
            a("- %s" % act)
        a("")
    if p.get("benefits"):
        a("## Benefits")
        a("")
        for b in p["benefits"]:
            a("- %s" % b)
        a("")
    block("Suitable for", p.get("suitable_for"))
    block("How to use", p.get("how_to_use"))
    block("Protocol", p.get("protocol"))
    block("Full ingredients (INCI)", p.get("inci"))
    block("Formulation", p.get("formulation"))
    block("Clinical results", p.get("clinical"))
    block("Benefits in detail", p.get("benefit_details"))

    if p.get("faq"):
        a("## FAQ")
        a("")
        for item in p["faq"]:
            a("**%s**" % item["q"])
            a("")
            a(item["a"])
            a("")

    rev = p.get("reviews") or {}
    if rev.get("count"):
        a("## Customer reviews (%d)" % rev["count"])
        a("")
        for t in rev.get("testimonials", []):
            a("> %s  " % t["quote"])
            a("> — %s" % t["author"])
            a("")
        for e in rev.get("entries", []):
            a("- **%s** — %s" % (e["title"], e["text"]))
        a("")

    if p.get("claims"):
        a("## Labels & claims")
        a("")
        for c in p["claims"]:
            a("- %s" % c)
        a("")

    if len(p.get("images") or []) > 1:
        a("## Gallery")
        a("")
        for img in p["images"][1:]:
            a("![%s](images/%s)" % (img.get("alt") or p["name"], img["file"]))
            a("")

    if p.get("warnings"):
        a("## Warnings & good to know")
        a("")
        for n in p["warnings"]:
            a("- %s" % n)
        a("")

    if p.get("match_notes"):
        a("## Notes")
        a("")
        for n in p["match_notes"]:
            a("- %s" % n)
        a("")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main():
    if "--fetch" in sys.argv:
        os.system('"%s" "%s"' % (sys.executable, os.path.join(HERE, "fetch_raw.py")))

    os.makedirs(PRODUCTS_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)

    built = []
    failures = []
    downloads = []

    for group_key, requested, handle, req_size in PRODUCTS:
        md_path = os.path.join(RAW, handle + ".md")
        if not os.path.exists(md_path):
            failures.append((handle, "no cached page"))
            continue
        print("building %s" % handle, flush=True)

        text = read(md_path)
        parsed = parse_page(text)
        product_json = load_json(handle)

        sku = None
        product_type = ""
        variants = []
        if product_json:
            product_type = (product_json.get("product_type") or "").strip()
            for v in product_json.get("variants") or []:
                price = v.get("price")
                if price in ("0.00", "0", 0, None):
                    price = None
                variants.append({"title": v.get("title"), "price": price,
                                 "sku": v.get("sku")})
            skus = [v.get("sku") for v in variants if v.get("sku")]
            sku = skus[0] if skus else None

        raw_images = images_from_json(product_json) if product_json else []
        if not raw_images:
            raw_images = images_from_markdown(text)

        slug = handle
        folder = os.path.join(PRODUCTS_DIR, slug)
        img_dir = os.path.join(folder, "images")
        thumb_dir = os.path.join(img_dir, "thumbs")
        os.makedirs(thumb_dir, exist_ok=True)

        images = []
        for i, (url, alt) in enumerate(raw_images, 1):
            ext = ext_for(url)
            kind = "packshot" if i == 1 else "visual"
            fname = "%02d-%s%s" % (i, kind, ext)
            tname = fname
            main_url = sized(url, 1600)
            thumb_url = sized(url, 480)
            downloads.append((main_url, os.path.join(img_dir, fname)))
            downloads.append((thumb_url, os.path.join(thumb_dir, tname)))
            images.append({"file": fname, "thumb": "thumbs/" + tname,
                           "alt": alt or parsed["name"], "kind": kind,
                           "original_url": url})

        type_label = product_type.title() if product_type else ""
        if not type_label and parsed["doc_title"]:
            parts = re.split(r"\s+[-\u2013\u2014]\s+", parsed["doc_title"], maxsplit=1)
            if len(parts) == 2:
                type_label = parts[1].strip()

        match_notes = []
        if handle in NAME_NOTES:
            match_notes.append(NAME_NOTES[handle])
        if req_size and parsed["size"] and req_size.replace(" ", "").lower() != parsed["size"].replace(" ", "").lower():
            match_notes.append("Requested size %s — official size is %s." % (req_size, parsed["size"]))
        if req_size and not parsed["size"]:
            match_notes.append("The official page does not state a size; the client list specifies %s." % req_size)
        if not parsed["price_eur"]:
            match_notes.append("No public price on the official page (sold through skincare professionals or out of stock).")

        data = {
            "slug": slug,
            "handle": handle,
            "requested_name": requested,
            "group": group_key,
            "group_label": GROUP_LABEL[group_key],
            "name": parsed["name"],
            "type": type_label,
            "tagline": parsed["tagline"],
            "size": parsed["size"],
            "requested_size": req_size,
            "price_eur": parsed["price_eur"],
            "price_display": money(parsed["price_eur"]) if parsed["price_eur"] else "",
            "sku": sku,
            "variants": variants,
            "url": SITE + handle,
            "collections": parsed["collections"],
            "description": parsed["description"],
            "benefits": parsed["benefits"],
            "key_actives": parsed["key_actives"],
            "inci": parsed["inci"],
            "suitable_for": parsed["suitable_for"],
            "formulation": parsed["formulation"],
            "clinical": parsed["clinical"],
            "benefit_details": parsed["benefit_details"],
            "protocol": parsed["protocol"],
            "how_to_use": parsed["how_to_use"],
            "faq": parsed["faq"],
            "reviews": parsed["reviews"],
            "claims": parsed["claims"],
            "images": images,
            "video_urls": re.findall(r"\[Video \d+\]\((https://[^)\s]+)\)", text),
            "warnings": parsed["notes"],
            "match_notes": match_notes,
            "source": SITE + handle,
            "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }

        write(os.path.join(folder, "product.json"),
              json.dumps(data, ensure_ascii=False, indent=2))
        write(os.path.join(folder, "info.md"), render_info(data))
        built.append(data)

    # download images in parallel
    print("downloading %d image files" % len(downloads), flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda pair: download(*pair), downloads))
    print("downloads ok: %d / %d" % (sum(1 for r in results if r), len(results)), flush=True)

    # master files
    order = {g: i for i, (g, _l) in enumerate(GROUPS)}
    menu = {p[2]: i for i, p in enumerate(PRODUCTS)}
    built.sort(key=lambda p: (order[p["group"]], menu.get(p["handle"], 999)))

    total_images = sum(len(p["images"]) for p in built)
    catalog = {
        "brand": "Dermaceutic",
        "source": "https://www.dermaceutic.com/en",
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "groups": [{"key": g, "label": label} for g, label in GROUPS],
        "stats": {
            "products": len(built),
            "groups": len(GROUPS),
            "images": total_images,
            "with_price": sum(1 for p in built if p["price_eur"]),
            "with_inci": sum(1 for p in built if p["inci"]),
        },
        "products": built,
    }
    write(os.path.join(DATA_DIR, "catalog.json"),
          json.dumps(catalog, ensure_ascii=False, indent=2))

    # human readable index
    lines = ["# Dermaceutic — Product Catalogue", "",
             "Source: <https://www.dermaceutic.com/en> · %d products · %d groups · %d images" %
             (len(built), len(GROUPS), total_images), ""]
    for g, label in GROUPS:
        items = [p for p in built if p["group"] == g]
        lines.append("## %s (%d)" % (label, len(items)))
        lines.append("")
        lines.append("| Product | Type | Size | Price | Folder |")
        lines.append("|---|---|---|---|---|")
        for p in items:
            lines.append("| [%s](products/%s/info.md) | %s | %s | %s | `products/%s/` |" % (
                p["name"], p["slug"], p["type"], p["size"],
                money(p["price_eur"]) if p["price_eur"] else "—", p["slug"]))
        lines.append("")
    write(os.path.join(DATA_DIR, "catalog.md"), "\n".join(lines).rstrip() + "\n")

    # csv
    csv_path = os.path.join(DATA_DIR, "catalog.csv")
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "requested_name", "name", "type", "size", "price_eur",
                    "sku", "url", "folder", "cover_image"])
        for p in built:
            w.writerow([p["group_label"], p["requested_name"], p["name"], p["type"],
                        p["size"], p["price_eur"] or "", p["sku"] or "", p["url"],
                        "products/" + p["slug"],
                        "products/%s/images/%s" % (p["slug"], p["images"][0]["file"]) if p["images"] else ""])

    print("built %d products, %d images" % (len(built), total_images), flush=True)
    if failures:
        print("FAILURES:", failures, flush=True)


if __name__ == "__main__":
    main()

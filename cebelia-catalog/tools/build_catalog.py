# -*- coding: utf-8 -*-
"""Build the Cebelia catalogue.

For every requested product this creates:

    products/<slug>/
        product.json     structured data
        info.md          human-readable profile with embedded images
        images/          official gallery images (max 1600 px)
        images/thumbs/   thumbnails (480 px)

and the master files in data/ (catalog.json, catalog.md, catalog.csv).

Run tools/fetch_raw.py first (or this script with --fetch).
"""

import csv
import html as html_mod
import io
import json
import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from products_def import GROUPS, NAME_NOTES, PRODUCTS, SITE  # noqa: E402
from pro_data import PRO_DATA  # noqa: E402

RAW = os.path.join(HERE, "_raw")
PRODUCTS_DIR = os.path.join(ROOT, "products")
DATA_DIR = os.path.join(ROOT, "data")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
GROUP_LABEL = dict(GROUPS)

TAB_LABELS = {
    "DESCRIPTION", "RESULTS", "RESULTATS", "FORMULA", "THE FORMULA",
    "AESTHETIC PROCEDURES", "AESTHETIC MEDICINE", "BENEFITS", "HOW TO USE",
    "PROTOCOL", "COMPOSITION", "CONSEILS", "MODE D'EMPLOI",
}
USAGE_HEADS = re.compile(
    r"^(Directions for use|How to use|Usage tips|Tips for use|Home use|"
    r"In the clinic|Protocol|Application|Use)\b", re.I)
USAGE_LABEL = re.compile(
    r"^(Directions for use|How to use|Usage tips|Tips for use|Home use|"
    r"In the clinic|At home|Post-transplant|Post hair transplant|"
    r"Combination|Routine tips|Cebelia tip|Cebelissime Tip|"
    r"Mode of use|Protocol|Application)\s*(?:N[°o]\s*\d+)?\s*:?\s*$", re.I)



# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def clean_line(line):
    line = html_mod.unescape(line).replace("\xa0", " ")
    line = re.sub(r"[ \t]+", " ", line).strip()
    return line


def table_lines(block):
    """Return the block text as cleaned non-empty lines without tab labels."""
    lines = [clean_line(x) for x in block.get_text("\n", strip=True).split("\n")]
    lines = [x for x in lines if x and x != "Back to top"]
    while lines and lines[0].upper() in TAB_LABELS:
        lines.pop(0)
    # a few pages repeat the label set inside the block
    lines = [x for x in lines if x.upper() not in TAB_LABELS]
    return lines


def smart_join(lines):
    """Group text-node lines into paragraphs without fragmenting sentences."""
    out, buf = [], []
    for line in lines:
        label = bool(USAGE_LABEL.match(line))
        if line.startswith(("- ", "• ", "* ")) or line.endswith(":") or label:
            if buf:
                out.append(" ".join(buf))
                buf = []
            out.append(re.sub(r"^[•*]\s*", "- ", line))
        else:
            buf.append(line)
    if buf:
        out.append(" ".join(buf))
    return [re.sub(r"\s+", " ", x).strip() for x in out if x.strip()]


def split_usage(lines):
    """Split a description block into (description_lines, usage_lines)."""
    for i, line in enumerate(lines):
        if USAGE_HEADS.match(line):
            return lines[:i], lines[i:]
    return lines, []


def find_inci(lines):
    """Return (index, inci) for the INCI line in a formula block."""
    for i, line in enumerate(lines):
        if len(line) < 90 or line.count(",") < 4:
            continue
        if re.search(r"\b(?:AQUA|WATER)\b", line, re.I):
            value = line
            value = re.sub(r"^.*?(?:INGREDIENTS?|INCI|INGR[EÉ]DIENTS?|LIST)"
                           r"\s*:?\s*", "", value, flags=re.I)
            value = re.sub(r"^[^A-Za-z0-9]+", "", value)
            for broken, fixed in (("GL YCERIN", "GLYCERIN"),
                                  ("GL YCOL", "GLYCOL"),
                                  ("CROSSPOL YMER", "CROSSPOLYMER"),
                                  ("FRA GRANCE", "FRAGRANCE")):
                value = value.replace(broken, fixed)
            return i, value.strip(" .;")
    return -1, ""


LABEL_ONLY = re.compile(r"^(?P<name>[A-Z][^:]{1,70}):$")
INLINE_LABEL = re.compile(r"^(?P<name>[A-Z][^:]{1,70}):\s+(?P<desc>\S.*)$")


def _is_inci(line):
    return bool(re.match(r"^(INGREDIENTS?|INCI|FULL INGREDIENT|INGR[EÉ]DIENTS?)"
                         r"\b", line, re.I))


def is_results_block(text):
    text = " ".join(text)
    return bool(re.search(
        r"\b(Clinical test|Usage test|Use test|Effectiveness|"
        r"Satisfaction results|Scientific results|Objective of the study|"
        r"Post-facelift results|ITA measurement)\b", text, re.I)
        or re.search(r"\bResults\s*:", text, re.I))


def _is_title(line):
    """Heuristic: a short isolated line introducing an ingredient."""
    if len(line) > 70 or (line.isupper() and "®" not in line and "™" not in line):
        return False
    if line.endswith((".", ",", ";", ")")):
        return False
    if len(line.split()) > 7:
        return False
    return True


def parse_actives(lines):
    """Turn 'Name: description' or 'Name / description' lines into actives."""
    out, current = [], None
    heuristic = []
    for line in lines:
        if _is_inci(line):
            break
        if line.upper() in ("ACTIVE INGREDIENTS", "KEY INGREDIENTS",
                            "KEY ACTIVE INGREDIENTS"):
            continue
        heuristic.append(line)

        label = LABEL_ONLY.match(line)
        inline = INLINE_LABEL.match(line)
        if label and len(label.group("name").split()) <= 6:
            current = {"name": label.group("name").strip(),
                       "description": []}
            out.append(current)
        elif inline and len(inline.group("name").split()) <= 6:
            current = {"name": inline.group("name").strip(),
                       "description": [inline.group("desc").strip()]}
            out.append(current)
        elif current:
            current["description"].append(line)

    for item in out:
        item["description"] = re.sub(r"\s+", " ",
                                     " ".join(item["description"])).strip()
    out = [x for x in out if x["description"]]

    if len(out) >= 2:
        return out

    # Fallback for blocks that just alternate ingredient / explanation lines.
    alt, current = [], None
    for line in heuristic:
        if _is_title(line):
            current = {"name": line, "description": []}
            alt.append(current)
        elif current:
            current["description"].append(line)
    for item in alt:
        item["description"] = re.sub(r"\s+", " ",
                                     " ".join(item["description"])).strip()
    alt = [x for x in alt if x["description"]]
    return alt if len(alt) > len(out) else out


def parse_official(html_text):
    soup = BeautifulSoup(html_text, "html.parser")

    h1 = soup.find("h1")
    name = clean_line(h1.get_text(" ", strip=True)) if h1 else ""

    fields = {}
    for box in soup.select(".mod_fa_champspersonnalisables_v14_liste"):
        title = box.select_one(".mod_fa_champspersonnalisables_v14_titre")
        values = [clean_line(v.get_text(" ", strip=True))
                  for v in box.select(".mod_fa_champspersonnalisables_v14_valeur")]
        if title and values:
            fields.setdefault(clean_line(title.get_text(" ", strip=True)),
                              values[0])

    # JSON-LD product data (price, SKU)
    price, sku, mpn = None, "", ""
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except ValueError:
            continue
        for item in (data if isinstance(data, list) else [data]):
            if not isinstance(item, dict) or item.get("@type") != "Product":
                continue
            sku = str(item.get("sku") or "")
            mpn = str(item.get("mpn") or "")
            offer = item.get("offers") or {}
            if isinstance(offer, list) and offer:
                offer = offer[0]
            if isinstance(offer, dict) and offer.get("price"):
                try:
                    price = round(float(str(offer["price"]).replace(",", ".")), 2)
                except ValueError:
                    pass

    blocks = []
    for i in range(1, 6):
        node = soup.find(id="mod_fa_onglets_bloc%d" % i)
        if node:
            blocks.append(table_lines(node))

    h2 = soup.find("h2")
    tagline = clean_line(h2.get_text(" ", strip=True)) if h2 else ""

    description_lines = blocks[0] if blocks else []
    description_lines, usage_lines = split_usage(description_lines)

    results_idx = -1
    formula_idx = -1
    for i in range(1, len(blocks)):
        idx, _inci = find_inci(blocks[i])
        if idx >= 0:
            formula_idx = i
        elif results_idx < 0 and is_results_block(blocks[i]):
            results_idx = i

    formula_lines = blocks[formula_idx] if formula_idx >= 0 else []
    inci_idx, inci = find_inci(formula_lines)
    actives = parse_actives(formula_lines[:inci_idx]) if inci_idx >= 0 else []

    results_lines = blocks[results_idx] if results_idx >= 0 else []

    procedure_lines = []
    for i in range(1, len(blocks)):
        if i in (results_idx, formula_idx):
            continue
        text = " ".join(blocks[i])
        if re.search(r"\b(Doctors|recommend|procedure|medico-aesthetic|"
                     r"aesthetic medicine|in-clinic)\b", text, re.I):
            procedure_lines = blocks[i]
            break

    return {
        "name": name,
        "tagline": tagline,
        "subtitle": fields.get("Subtitle article", ""),
        "size": fields.get("Capacity", ""),
        "price_eur": price,
        "sku": sku,
        "mpn": mpn,
        "description": smart_join(description_lines),
        "how_to_use": smart_join(usage_lines),
        "results": smart_join(results_lines),
        "actives": actives,
        "procedures": smart_join(procedure_lines),
        "inci": inci,
    }


def gallery_urls(html_text):
    urls, seen = [], set()
    for raw in re.findall(r"data-zoom='([^']+)'", html_text):
        try:
            href = json.loads(raw).get("href", "")
        except ValueError:
            continue
        if not href:
            continue
        if "configurateur" in href.lower():
            continue
        full = urljoin("https://www.cebelia.paris/", href)
        if full not in seen:
            seen.add(full)
            urls.append(full)
    return urls


# --------------------------------------------------------------------------- #
# images
# --------------------------------------------------------------------------- #
def download_image(url, dest, thumb_dest, max_px=1600, thumb_px=480):
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=90)
    resp.raise_for_status()
    im = Image.open(io.BytesIO(resp.content))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")

    def resized(max_side):
        copy = im.copy()
        copy.thumbnail((max_side, max_side), Image.LANCZOS)
        return copy

    main = resized(max_px)
    thumb = resized(thumb_px)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    os.makedirs(os.path.dirname(thumb_dest), exist_ok=True)
    main.save(dest, "JPEG", quality=92, optimize=True)
    thumb.save(thumb_dest, "JPEG", quality=86, optimize=True)
    return main.size


def fetch_images(slug, urls):
    folder = os.path.join(PRODUCTS_DIR, slug)
    images, used = [], set()
    for i, url in enumerate(urls, 1):
        filename = re.sub(r"[^a-z0-9]+", "-", url.rsplit("/", 1)[-1].lower())
        filename = filename.strip("-")[:40] or "image"
        if filename in used:
            continue
        used.add(filename)
        label = "01-packshot" if i == 1 else "%02d-visual" % i
        while label in used:
            label += "-x"
        used.add(label)
        file_name = label + ".jpg"
        dest = os.path.join(folder, "images", file_name)
        thumb = os.path.join(folder, "images", "thumbs", file_name)
        if os.path.exists(dest) and os.path.exists(thumb):
            with Image.open(dest) as im:
                width, height = im.size
            print("  cached %-16s %dx%d" % (file_name, width, height))
        else:
            try:
                width, height = download_image(url, dest, thumb)
            except Exception as exc:  # noqa: BLE001
                print("  image failed %s: %s" % (url, exc))
                continue
            print("  image %-16s %dx%d" % (file_name, width, height))
        images.append({
            "file": file_name,
            "thumb": "thumbs/" + file_name,
            "source": url,
            "width": width,
            "height": height,
        })
    return images


# --------------------------------------------------------------------------- #
# rendering
# --------------------------------------------------------------------------- #
def bullet_actives(actives):
    out = []
    for item in actives:
        out.append("- **%s** — %s" % (item["name"], item["description"]))
    return out


def same_label(a, b):
    def norm(x):
        return re.sub(r"[^a-z0-9]+", "", x.lower())
    return norm(a) == norm(b)


def render_usage(items):
    """Render usage instructions; label lines become bold sub-headings."""
    out = []
    skip = {"directions for use", "how to use", "usage tips", "tips for use",
            "home use", "in the clinic", "mode of use", "protocol",
            "application"}
    for item in items:
        text = item.strip()
        if not text:
            continue
        label = USAGE_LABEL.match(text)
        if label:
            name = text.rstrip(":").strip()
            if name.lower() in skip:
                continue
            if out:
                out.append("")
            out += ["**%s**" % name, ""]
            continue
        if text.startswith("- "):
            out.append(text)
        else:
            out.append("- " + text)
    return out


def render_items(items, numbered=False):
    """Render a short list as a Markdown list, otherwise as paragraphs."""
    items = [x for x in items if x.strip()]
    if not items:
        return []
    if len(items) > 1 and all(len(x) < 220 for x in items):
        out = []
        for i, item in enumerate(items, 1):
            if item.startswith("- "):
                out.append(item)
            elif numbered:
                out.append("%d. %s" % (i, item))
            else:
                out.append("- " + item)
        return out
    out = []
    for item in items:
        if item.startswith("- "):
            out.append(item)
        elif len(item) < 220 and len(items) > 1:
            out.append("- " + item)
        else:
            out += [item, ""]
    return out


def render_info(data):
    lines = ["# %s" % data["name"]]
    meta = [data["subtitle"] or data["tagline"]]
    if data["size"]:
        meta.append(data["size"])
    if data["price_display"]:
        meta.append(data["price_display"])
    lines.append("**%s**" % " · ".join([m for m in meta if m]))
    lines.append("")
    if data["requested_name"] and not same_label(data["requested_name"],
                                                 data["name"]):
        lines.append("Requested as: **%s**" % data["requested_name"])
        lines.append("")
    if data["source_type"] == "official":
        lines.append("Source: <%s>" % data["url"])
    else:
        lines.append("Source: <%s>" % data["url"])
        lines.append("")
        lines.append("_CEBELIA PRO professional range — content and packshot "
                     "via %s._" % data["source_label"])
    lines.append("")
    if data["images"]:
        lines.append("![%s](images/%s)" % (data["name"], data["images"][0]["file"]))
        lines.append("")
    if data["tagline"]:
        lines.append("> %s" % data["tagline"])
        lines.append("")

    if data["description"]:
        lines += ["## Description", ""]
        for paragraph in data["description"]:
            lines += [paragraph, ""]

    if data["actives"]:
        lines += ["## Key actives", ""] + bullet_actives(data["actives"]) + [""]

    if data["benefits"]:
        lines += ["## Benefits", ""] + ["- " + b for b in data["benefits"]] + [""]

    if data["results"]:
        lines += ["## Clinical results", ""]
        for paragraph in data["results"]:
            lines += [paragraph, ""]

    if data["how_to_use"]:
        lines += ["## How to use", ""]
        lines += render_usage(data["how_to_use"]) + [""]

    if data["procedures"]:
        lines += ["## Procedures / aesthetic medicine", ""]
        lines += render_items(data["procedures"]) + [""]

    if data["inci"]:
        lines += ["## Full ingredients (INCI)", "", data["inci"], ""]
    elif data.get("inci_note"):
        lines += ["## Full ingredients (INCI)", "", "_%s_" % data["inci_note"], ""]

    notes = list(data.get("match_notes") or [])
    if notes:
        lines += ["## Notes", ""] + ["- " + n for n in notes] + [""]

    if len(data["images"]) > 1:
        lines += ["## Gallery", ""]
        for img in data["images"][1:]:
            lines += ["![%s](images/%s)" % (data["name"], img["file"]), ""]

    lines += ["---", "",
              "_All product names, descriptions and images © CEBELIA / "
              "Laboratoires Cebelia. Compiled for internal reference._", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# build
# --------------------------------------------------------------------------- #
def build_official(slug, requested, url):
    raw_path = os.path.join(RAW, slug + ".html")
    html_text = read_text(raw_path)
    parsed = parse_official(html_text)
    imgs = fetch_images(slug, gallery_urls(html_text))
    price = parsed["price_eur"]
    data = {
        "slug": slug,
        "requested_name": requested,
        "name": parsed["name"],
        "group": "",
        "size": parsed["size"],
        "price_eur": price,
        "price_display": ("€%.2f" % price).replace(".", ",") if price else "",
        "sku": parsed["sku"],
        "mpn": parsed["mpn"],
        "url": url,
        "source_type": "official",
        "source_label": "cebelia.paris (official site)",
        "subtitle": parsed["subtitle"],
        "tagline": parsed["tagline"],
        "description": parsed["description"],
        "actives": parsed["actives"],
        "benefits": [],
        "results": parsed["results"],
        "how_to_use": parsed["how_to_use"],
        "procedures": parsed["procedures"],
        "inci": parsed["inci"],
        "images": imgs,
        "match_notes": [],
    }
    return data


def build_pro(slug, requested, url, group):
    src = PRO_DATA[slug]
    imgs = fetch_images(slug, src["images"])
    data = {
        "slug": slug,
        "requested_name": requested,
        "name": src["name"],
        "group": group,
        "size": src["size"],
        "price_eur": None,
        "price_display": src.get("price_display", ""),
        "sku": "",
        "mpn": "",
        "url": url,
        "source_type": "pro",
        "source_label": src["source_label"],
        "subtitle": src["tagline"],
        "tagline": src["tagline"],
        "description": src["description"],
        "actives": [{"name": n, "description": d} for n, d in src["actives"]],
        "benefits": src.get("benefits", []),
        "results": src.get("results", []),
        "how_to_use": src.get("how_to_use", []),
        "procedures": src.get("procedures", []),
        "inci": src.get("inci", ""),
        "inci_note": src.get("inci_note", ""),
        "images": imgs,
        "match_notes": list(src.get("notes", [])),
    }
    return data


def write_master(products):
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    groups = []
    for key, label in GROUPS:
        members = [p for p in products if p["group"] == key]
        groups.append({"key": key, "label": label, "count": len(members)})

    catalog = {
        "brand": "Cebelia",
        "site": "https://www.cebelia.paris/en/",
        "generated_at": generated,
        "groups": groups,
        "products": products,
    }
    write_text(os.path.join(DATA_DIR, "catalog.json"),
               json.dumps(catalog, ensure_ascii=False, indent=2) + "\n")

    md = ["# Cebelia — catalogue index", "",
          "Generated: %s" % generated, "",
          "%d products in %d groups." % (len(products), len(groups)), ""]
    for g in groups:
        md += ["## %s (%d)" % (g["label"], g["count"]), "",
               "| Product | Size | Price | Folder | Images |",
               "|---|---|---|---|---|"]
        for p in [x for x in products if x["group"] == g["key"]]:
            md.append("| %s | %s | %s | [%s](products/%s/info.md) | %d |"
                      % (p["name"], p["size"] or "—",
                         p["price_display"] or "—", p["slug"], p["slug"],
                         len(p["images"])))
        md.append("")
    write_text(os.path.join(DATA_DIR, "catalog.md"), "\n".join(md))

    with open(os.path.join(DATA_DIR, "catalog.csv"), "w", encoding="utf-8",
              newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["slug", "group", "requested_name", "name", "size",
                         "price_eur", "price_display", "source_type", "url",
                         "image_count", "cover"])
        for p in products:
            writer.writerow([
                p["slug"], p["group"], p["requested_name"], p["name"],
                p["size"], p["price_eur"] or "", p["price_display"],
                p["source_type"], p["url"], len(p["images"]),
                ("products/%s/images/%s" % (p["slug"], p["images"][0]["file"]))
                if p["images"] else "",
            ])


def main():
    if "--fetch" in sys.argv:
        import fetch_raw
        fetch_raw.main()

    products = []
    for group, requested, slug, req_size, source, url in PRODUCTS:
        print("\n[%s] %s" % (slug, requested))
        if source == "official":
            data = build_official(slug, requested, url)
        else:
            data = build_pro(slug, requested, url, group)
        data["group"] = group
        data["requested_size"] = req_size
        notes = []
        if slug in NAME_NOTES:
            notes.append(NAME_NOTES[slug])
        data["match_notes"] = notes + list(data.get("match_notes") or [])

        folder = os.path.join(PRODUCTS_DIR, slug)
        write_text(os.path.join(folder, "product.json"),
                   json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        write_text(os.path.join(folder, "info.md"), render_info(data))
        products.append(data)

    write_master(products)
    total_images = sum(len(p["images"]) for p in products)
    print("\nbuilt %d products, %d images" % (len(products), total_images))


if __name__ == "__main__":
    main()

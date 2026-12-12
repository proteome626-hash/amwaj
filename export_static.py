import os
import re
import shutil
import urllib.parse
import requests

BASE_URL = "http://amwaj.local"
SITE_BASE = "https://proteome626-hash.github.io/amwaj"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

session = requests.Session()

# Auto-discover all published WordPress pages (including all child product pages!)
PAGES = [("/", "index.html")]
page_num = 1
while True:
    resp = session.get(f"{BASE_URL}/wp-json/wp/v2/pages?per_page=100&page={page_num}&_fields=link", timeout=20)
    if resp.status_code != 200:
        break
    items = resp.json()
    if not items:
        break
    for it in items:
        link = it.get("link", "")
        path = urllib.parse.urlparse(link).path
        if not path or path == "/":
            continue
        if not path.endswith("/"):
            path += "/"
        out_rel = path.lstrip("/") + "index.html"
        if (path, out_rel) not in PAGES:
            PAGES.append((path, out_rel))
    if len(items) < 100:
        break
    page_num += 1

print(f"Discovered {len(PAGES)} pages to export.")

EXPORT_ITEMS = {"about-us", "cebelia", "contact-us", "dermaceutic", "gamarde", "wp-content", "wp-includes", "index.html"}
if os.path.exists(OUT_DIR):
    for item in os.listdir(OUT_DIR):
        if item not in EXPORT_ITEMS:
            continue
        p = os.path.join(OUT_DIR, item)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
os.makedirs(OUT_DIR, exist_ok=True)

downloaded_assets = {}

def download_asset(url):
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    if not path or path == "/":
        return url
    if path in downloaded_assets:
        return downloaded_assets[path]

    full_url = BASE_URL + path
    full_url_q = full_url + "?" + parsed.query if parsed.query else full_url

    rel_local = path.lstrip("/")
    local_path = os.path.join(OUT_DIR, rel_local.replace("/", os.sep))
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    try:
        r = session.get(full_url_q, timeout=15)
        if r.status_code == 200:
            content = r.content
            if path.lower().endswith(".css"):
                txt = content.decode("utf-8", errors="ignore")
                txt = txt.replace("http://amwaj.local/", "/")
                txt = txt.replace("https://amwaj.local/", "/")
                content = txt.encode("utf-8")
            with open(local_path, "wb") as f:
                f.write(content)
            downloaded_assets[path] = path
            return path
    except Exception as e:
        print("WARN asset:", full_url, e)
    return url

asset_pattern = re.compile(r'(?:https?:)?//amwaj\.local(/wp-(?:content|includes)/[^\s"\'<>)]+)')
rel_asset_pattern = re.compile(r'(["\'])(/wp-(?:content|includes)/[^\s"\'<>)]+)\1')
href_root_pattern = re.compile(r'href="(?:http://amwaj\.local)?/([^"]*?)"')

for route, out_rel in PAGES:
    url = BASE_URL + route
    r = session.get(url, timeout=20)
    r.raise_for_status()
    html_txt = r.text

    for m in asset_pattern.finditer(html_txt):
        download_asset("http://amwaj.local" + m.group(1))
    for m in rel_asset_pattern.finditer(html_txt):
        download_asset("http://amwaj.local" + m.group(2))

    depth = out_rel.count("/")
    prefix = "./" if depth == 0 else "../" * depth

    html_txt = html_txt.replace("http://amwaj.local/wp-content/", f"{prefix}wp-content/")
    html_txt = html_txt.replace("http://amwaj.local/wp-includes/", f"{prefix}wp-includes/")
    html_txt = html_txt.replace('"/wp-content/', f'"{prefix}wp-content/')
    html_txt = html_txt.replace('"/wp-includes/', f'"{prefix}wp-includes/')
    html_txt = html_txt.replace("'/wp-content/", f"'{prefix}wp-content/")
    html_txt = html_txt.replace("'/wp-includes/", f"'{prefix}wp-includes/")

    # Rewrite internal page href="/..." or href="http://amwaj.local/..." to relative depth prefix
    def rewrite_href(m):
        sub = m.group(1)
        if sub == "":
            return f'href="{prefix}index.html"'
        if sub.startswith("wp-"):
            return f'href="{prefix}{sub}"'
        return f'href="{prefix}{sub}"'

    html_txt = href_root_pattern.sub(rewrite_href, html_txt)
    html_txt = html_txt.replace("http://amwaj.local", "")

    # Canonical must stay absolute on GitHub Pages, not "./index.html".
    canonical_url = SITE_BASE + (route if route != "/" else "/")
    html_txt = re.sub(
        r'<link rel="canonical" href="[^"]*"\s*/?>',
        f'<link rel="canonical" href="{canonical_url}" />',
        html_txt,
    )

    out_path = os.path.join(OUT_DIR, out_rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_txt)

with open(os.path.join(OUT_DIR, ".nojekyll"), "w", encoding="utf-8") as f:
    f.write("")

with open(os.path.join(OUT_DIR, "robots.txt"), "w", encoding="utf-8") as f:
    f.write("User-agent: *\nAllow: /\n")

print(f"Done! Exported {len(PAGES)} pages and {len(downloaded_assets)} assets to {OUT_DIR}")

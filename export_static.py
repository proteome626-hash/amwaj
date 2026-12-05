import os
import re
import shutil
import urllib.parse
import requests

BASE_URL = "http://amwaj.local"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

PAGES = [
    ("/", "index.html"),
    ("/about-us/", "about-us/index.html"),
    ("/gamarde/", "gamarde/index.html"),
    ("/dermaceutic/", "dermaceutic/index.html"),
    ("/cebelia/", "cebelia/index.html"),
    ("/contact-us/", "contact-us/index.html"),
]

if os.path.exists(OUT_DIR):
    for item in os.listdir(OUT_DIR):
        if item in (".git", ".gitattributes", ".gitignore", "README.md", "CNAME", "publish.bat", "export_static.py"):
            continue
        p = os.path.join(OUT_DIR, item)
        if os.path.isdir(p):
            shutil.rmtree(p)
        else:
            os.remove(p)
os.makedirs(OUT_DIR, exist_ok=True)

session = requests.Session()
downloaded_assets = {}

def download_asset(url):
    # Normalize URL
    parsed = urllib.parse.urlparse(url)
    path = parsed.path
    if not path or path == "/":
        return url
    if path in downloaded_assets:
        return downloaded_assets[path]

    full_url = BASE_URL + path
    if parsed.query:
        full_url_q = full_url + "?" + parsed.query
    else:
        full_url_q = full_url

    rel_local = path.lstrip("/")
    local_path = os.path.join(OUT_DIR, rel_local.replace("/", os.sep))
    os.makedirs(os.path.dirname(local_path), exist_ok=True)

    try:
        r = session.get(full_url_q, timeout=15)
        if r.status_code == 200:
            content = r.content
            # If CSS, rewrite any url(/wp-...) or url(http://amwaj.local/...)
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

for route, out_rel in PAGES:
    url = BASE_URL + route
    print("Exporting", url)
    r = session.get(url, timeout=20)
    r.raise_for_status()
    html_txt = r.text

    # Download all wp-content / wp-includes assets
    for m in asset_pattern.finditer(html_txt):
        download_asset("http://amwaj.local" + m.group(1))
    for m in rel_asset_pattern.finditer(html_txt):
        download_asset("http://amwaj.local" + m.group(2))

    # Compute relative prefix from this page to root (e.g. "" for index.html, "../" for subpages)
    depth = out_rel.count("/")
    prefix = "../" * depth

    # Rewrite internal page links and asset URLs to relative paths so it works on both github.io/repo/ and custom domain!
    html_txt = html_txt.replace("http://amwaj.local/wp-content/", f"{prefix}wp-content/")
    html_txt = html_txt.replace("http://amwaj.local/wp-includes/", f"{prefix}wp-includes/")
    html_txt = html_txt.replace('"/wp-content/', f'"{prefix}wp-content/')
    html_txt = html_txt.replace('"/wp-includes/', f'"{prefix}wp-includes/')
    html_txt = html_txt.replace("'/wp-content/", f"'{prefix}wp-content/")
    html_txt = html_txt.replace("'/wp-includes/", f"'{prefix}wp-includes/")

    # Rewrite internal page links
    for page_slug in ["about-us", "gamarde", "dermaceutic", "cebelia", "contact-us"]:
        html_txt = html_txt.replace(f"http://amwaj.local/{page_slug}/", f"{prefix}{page_slug}/")
        html_txt = html_txt.replace(f'href="/{page_slug}/"', f'href="{prefix}{page_slug}/"')

    html_txt = html_txt.replace('href="http://amwaj.local/"', f'href="{prefix}index.html"')
    html_txt = html_txt.replace('href="/"', f'href="{prefix}index.html"')
    html_txt = html_txt.replace("http://amwaj.local", "")

    out_path = os.path.join(OUT_DIR, out_rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_txt)

# Write .nojekyll so GitHub Pages doesn't strip underscores or wp- folders
with open(os.path.join(OUT_DIR, ".nojekyll"), "w", encoding="utf-8") as f:
    f.write("")

print(f"Done! Exported {len(PAGES)} pages and {len(downloaded_assets)} assets to {OUT_DIR}")

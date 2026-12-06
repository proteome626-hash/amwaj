# -*- coding: utf-8 -*-
"""Fetch raw product pages for Dermaceutic.

The storefront blocks plain requests (HTTP 429 / 403), so pages are fetched
through the public r.jina.ai reader which returns clean Markdown and also
proxies the Shopify product JSON.  Raw responses are cached in tools/_raw/
so the build step can be re-run without touching the network.

Usage:
    python tools/fetch_raw.py              # all products
    python tools/fetch_raw.py c25-cream    # a single handle
    python tools/fetch_raw.py --json-only  # only refresh the .json files
"""

import os
import sys
import time
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from products_def import PRODUCTS, SITE  # noqa: E402

RAW = os.path.join(HERE, "_raw")
PROXY = "https://r.jina.ai/"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def fetch(url, min_len, tries=4):
    last = ""
    for attempt in range(tries):
        try:
            r = requests.get(PROXY + url, headers={"User-Agent": UA}, timeout=120)
            body = r.text or ""
            if r.status_code == 200 and len(body) >= min_len:
                return body
            last = "HTTP %s / %d chars" % (r.status_code, len(body))
        except Exception as exc:  # noqa: BLE001
            last = "error: %s" % exc
        print("    retry %d (%s)" % (attempt + 1, last), flush=True)
        time.sleep(8 * (attempt + 1))
    print("    FAILED: %s" % last, flush=True)
    return None


def save(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    json_only = "--json-only" in sys.argv
    only = set(args)
    os.makedirs(RAW, exist_ok=True)

    targets = [p for p in PRODUCTS if not only or p[2] in only or p[1].lower() in only]
    print("targets: %d" % len(targets), flush=True)

    for i, (_group, _name, handle, _size) in enumerate(targets, 1):
        md_path = os.path.join(RAW, handle + ".md")
        js_path = os.path.join(RAW, handle + ".json.txt")
        print("[%d/%d] %s" % (i, len(targets), handle), flush=True)

        if not json_only and not (os.path.exists(md_path) and os.path.getsize(md_path) > 3000):
            body = fetch(SITE + handle, 3000)
            if body:
                save(md_path, body)
                print("    page %d chars" % len(body), flush=True)
            time.sleep(3)

        if not (os.path.exists(js_path) and os.path.getsize(js_path) > 800):
            body = fetch(SITE + handle + ".json", 800)
            if body:
                save(js_path, body)
                print("    json %d chars" % len(body), flush=True)
            time.sleep(3)

    print("done", flush=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Download and cache the raw Cebelia pages used by the catalogue.

Usage:
    python tools/fetch_raw.py            # only missing pages
    python tools/fetch_raw.py --force    # refresh everything
"""

import os
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from products_def import PRODUCTS  # noqa: E402

RAW = os.path.join(HERE, "_raw")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def fetch(url, dest, force=False):
    if os.path.exists(dest) and not force:
        print("cached  %s" % os.path.basename(dest))
        return True
    headers = {"User-Agent": UA, "Accept-Language": "en"}
    for attempt in range(1, 6):
        try:
            resp = requests.get(url, headers=headers, timeout=60)
            if resp.status_code == 200 and len(resp.content) > 20_000:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as fh:
                    fh.write(resp.content)
                print("ok      %s (%d KB)" % (os.path.basename(dest),
                                              len(resp.content) // 1024))
                return True
            print("retry   %s -> HTTP %s (%d bytes)"
                  % (os.path.basename(dest), resp.status_code, len(resp.content)))
        except requests.RequestException as exc:
            print("retry   %s -> %s" % (os.path.basename(dest), exc))
        time.sleep(2 * attempt)
    print("FAILED  %s" % url)
    return False


def main():
    force = "--force" in sys.argv
    ok = True
    for _group, _requested, slug, _size, _source, url in PRODUCTS:
        dest = os.path.join(RAW, slug + ".html")
        ok &= fetch(url, dest, force=force)
    print("\ndone" if ok else "\nsome pages failed")


if __name__ == "__main__":
    main()

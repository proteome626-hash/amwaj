# -*- coding: utf-8 -*-
"""Sanity checks for the Cebelia catalogue."""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(ROOT, "products")
DATA = os.path.join(ROOT, "data")


def main():
    problems = []
    slugs = sorted(d for d in os.listdir(PRODUCTS)
                   if os.path.isdir(os.path.join(PRODUCTS, d)))
    total_images = total_links = with_inci = with_price = 0

    for slug in slugs:
        folder = os.path.join(PRODUCTS, slug)
        info = os.path.join(folder, "info.md")
        pj = os.path.join(folder, "product.json")
        if not os.path.exists(info):
            problems.append("%s: missing info.md" % slug)
            continue
        if not os.path.exists(pj):
            problems.append("%s: missing product.json" % slug)
            continue

        data = json.load(open(pj, encoding="utf-8"))
        if not data.get("images"):
            problems.append("%s: no images in product.json" % slug)
        if not data.get("name"):
            problems.append("%s: empty name" % slug)
        if data.get("inci"):
            with_inci += 1
        elif not data.get("inci_note"):
            problems.append("%s: empty INCI without a note" % slug)
        if data.get("price_eur"):
            with_price += 1

        for img in data.get("images", []):
            main = os.path.join(folder, "images", img["file"])
            thumb = os.path.join(folder, "images", img["thumb"])
            for path in (main, thumb):
                if not os.path.exists(path):
                    problems.append("%s: missing %s"
                                    % (slug, os.path.relpath(path, folder)))
                elif os.path.getsize(path) < 2000:
                    problems.append("%s: suspiciously small %s"
                                    % (slug, os.path.basename(path)))
            total_images += 1

        text = open(info, encoding="utf-8").read()
        for rel in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
            total_links += 1
            if not os.path.exists(os.path.join(folder, rel.replace("/", os.sep))):
                problems.append("%s: broken info.md image link %s" % (slug, rel))

    catalog_path = os.path.join(DATA, "catalog.json")
    catalog = json.load(open(catalog_path, encoding="utf-8")) \
        if os.path.exists(catalog_path) else {}
    if len(catalog.get("products", [])) != len(slugs):
        problems.append("catalog.json has %d products, found %d folders"
                        % (len(catalog.get("products", [])), len(slugs)))

    print("products      : %d" % len(slugs))
    print("gallery images: %d (+ thumbs)" % total_images)
    print("info.md links : %d" % total_links)
    print("with INCI     : %d" % with_inci)
    print("with price    : %d" % with_price)
    print("catalog.json  : %d products" % len(catalog.get("products", [])))
    size = sum(os.path.getsize(os.path.join(dp, f))
               for dp, _dn, fn in os.walk(ROOT) for f in fn)
    print("folder size   : %.1f MB" % (size / 1024 / 1024))
    if problems:
        print("\nPROBLEMS (%d):" % len(problems))
        for p in problems[:60]:
            print(" -", p)
        sys.exit(1)
    print("\nall checks passed")


if __name__ == "__main__":
    main()

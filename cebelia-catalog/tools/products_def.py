# -*- coding: utf-8 -*-
"""Product mapping for the Cebelia catalogue.

Each entry maps one line from the client's requested list to the best official
source we could find:

* ``official``  – product page on the Cebelia consumer site (cebelia.paris).
* ``pro``       – CEBELIA PRO item that is not sold on the consumer site; the
                  packshot and the technical content come from the official
                  professional range via an authorised distributor.

Run ``tools/fetch_raw.py`` first (or ``build_catalog.py --fetch``).
"""

SITE = "https://www.cebelia.paris/en/"

GROUPS = [
    ("boosters", "BOOSTERS & CONCENTRATES"),
    ("face-eyes", "FACE & EYES"),
    ("intimate", "INTIMATE CARE"),
    ("hair-scalp", "HAIR & SCALP"),
    ("repair", "SOOTHING & REPAIR"),
]

# (group, requested_name, slug, requested_size, source, url)
PRODUCTS = [
    # --- CEBELIA PRO boosters + concentrates ------------------------------- #
    ("boosters", "PRO L-HA BOOSTER — 10 Vial", "pro-lha-booster", "10 vials",
     "pro", "https://ohrajin.com/product/cebelia-pro-l-ha-booster"),
    ("boosters", "MY L-HA BOOSTER", "my-lha-booster", "",
     "official", SITE + "my-lha-booster-xml-246-1149.html"),
    ("boosters", "HYDRATING CONCENTRATE N°1", "hydrating-concentrate-n1", "",
     "pro", "https://ohrajin.com/product/hydrating-concentrate"),
    ("boosters", "ANTI-AGING CONCENTRATE N°2", "anti-aging-concentrate-n2", "",
     "pro", "https://ohrajin.com/product/anti-aging-concentrate"),
    ("boosters", "BRIGHTENING CONCENTRATE N°3", "brightening-concentrate-n3", "",
     "pro", "https://ohrajin.com/product/brightening-concentrate"),
    ("boosters", "DEPIGMENTING CONCENTRATE N°4", "depigmenting-concentrate-n4", "",
     "pro", "https://ohrajin.com/product/depigmenting-concentrate"),
    ("boosters", "HAIR CONCENTRATE N°5", "hair-concentrate-n5", "",
     "pro", "https://ohrajin.com/product/copy-of-depigmenting-concentrate"),

    # --- face & eyes -------------------------------------------------------- #
    ("face-eyes", "EYE BRIGHTENING", "eye-brightening", "",
     "official", SITE + "eye-brightening-xml-246-1130.html"),
    ("face-eyes", "EXTREME CARE", "extreme-care", "",
     "official", SITE + "extreme-care-xml-246-1124.html"),
    ("face-eyes", "REINFORCED DEPIGMENTING", "reinforced-depigmenting", "",
     "official", SITE + "reinforced-depigmenting-xml-246-1120.html"),
    ("face-eyes", "UV PROTECT L-50 REPAIR — 40 ML", "uv-protect-l50-repair", "40 ml",
     "official", SITE + "uv-repair-l50-xml-246-1183.html"),

    # --- intimate care ------------------------------------------------------ #
    ("intimate", "INTIMATE DEPIGMENTING CREAM", "intimate-depigmenting-cream", "",
     "official", SITE + "intimate-depigmenting-cream-xml-246-1119.html"),
    ("intimate", "GENTLE INTIMATE CLEANSER", "gentle-intimate-cleanser", "",
     "official", SITE + "gentle-intimate-cleanser-xml-246-1138.html"),
    ("intimate", "PEELING DEPIGMENTANT INTIME", "peeling-depigmentant-intime", "",
     "pro", "https://4tmedical.com/product/skincare/cebelia/cebelia-intimate-depigmenting-peel"),

    # --- hair & scalp ------------------------------------------------------- #
    ("hair-scalp", "ANTI-HAIR LOSS LOTION", "anti-hair-loss-lotion", "",
     "official", SITE + "antihair-loss-lotion-xml-246-1136.html"),

    # --- soothing & repair -------------------------------------------------- #
    ("repair", "SOOTHING LOTION", "soothing-lotion", "",
     "official", SITE + "soothing-lotion-xml-246-1135.html"),
    ("repair", "L.C.E. BALM", "lce-balm", "",
     "official", SITE + "lce-balm-xml-246-1126.html"),
]

# Notes shown in the profile and in the README when the requested item does
# not map 1:1 to a consumer-site listing.
NAME_NOTES = {
    "pro-lha-booster":
        "CEBELIA PRO professional range — not listed on the consumer site "
        "(cebelia.paris). Sold as a box of 10 x 3 ml vials.",
    "hydrating-concentrate-n1":
        "CEBELIA PRO concentrate sold as a box of 10 x 1 ml ampoules. The "
        "consumer site only lists a 2-ampoule home kit version.",
    "anti-aging-concentrate-n2":
        "CEBELIA PRO concentrate sold as a box of 10 x 1 ml ampoules. The "
        "consumer site only lists a 2-ampoule home kit version.",
    "brightening-concentrate-n3":
        "CEBELIA PRO concentrate sold as a box of 10 x 1 ml ampoules. The "
        "consumer site only lists a 2-ampoule home kit version.",
    "depigmenting-concentrate-n4":
        "CEBELIA PRO concentrate sold as a box of 10 x 1 ml ampoules. The "
        "consumer site only lists a 2-ampoule home kit version.",
    "hair-concentrate-n5":
        "CEBELIA PRO concentrate specific to scalp microneedling; sold as a "
        "box of 10 x 5 ml ampoules.",
    "peeling-depigmentant-intime":
        "CEBELIA PRO in-clinic peel, box of 10 x 3 ml vials. Not listed on the "
        "consumer site.",
    "uv-protect-l50-repair":
        "Official name: UV Repair L-50 (client list says \"UV PROTECT L-50 "
        "REPAIR\").",
    "lce-balm":
        "Official name: L.C.E Balm (client list says L.C.E. BALM).",
    "my-lha-booster":
        "The official capacity field says 20 ml; the page text describes a "
        "30 ml serum base plus the chosen ampoules.",
}

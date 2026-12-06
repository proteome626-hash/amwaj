# -*- coding: utf-8 -*-
"""Product mapping for the Dermaceutic catalogue.

Each entry maps a line from the client's requested list to the official
product page on dermaceutic.com (English storefront).
"""

GROUPS = [
    ("prevent-stimulate", "PREVENT & STIMULATE"),
    ("restore-protect", "RESTORE & PROTECT"),
    ("target", "TARGET"),
    ("purify", "PURIFY"),
]

# (group_key, requested_name, handle, requested_size)
PRODUCTS = [
    ("prevent-stimulate", "C25 CREAM — Antioxidant concentrate", "c25-cream", ""),
    ("prevent-stimulate", "TRI VITA C30 — 30% Vitamin C serum", "tri-vita-c30", "30 ml"),
    ("prevent-stimulate", "ACTIV RETINOL 0.5 — Age defense serum", "activ-retinol-0-5", "30 ml"),
    ("prevent-stimulate", "ACTIV RETINOL 1.0 — Age defense serum", "activ-retinol-1-0", "30 ml"),
    ("prevent-stimulate", "LIGHT CEUTIC — Unifying night cream", "light-ceutic", "40 ml"),
    ("prevent-stimulate", "ACTIVABIOME — Acne-prone skin night cream", "actibiome", "40 ml"),
    ("prevent-stimulate", "TURN OVER 15 — Smoothing night cream", "turn-over-15", "40 ml"),

    ("restore-protect", "HYAL CEUTIC | REDENS+ — Rich redensifying cream", "hyal-ceutic-redens", "50 ml"),
    ("restore-protect", "REGEN CEUTIC — Nourishing hydrating cream", "regen-ceutic", "40 ml"),
    ("restore-protect", "K CEUTIC — Post-treatment cream SPF 50+", "k-ceutic", "30 ml"),
    ("restore-protect", "PANTHENOL CEUTIC — Nourishing restoring ointment", "panthenol-ceutic", "30 g"),
    ("restore-protect", "K CEUTIC+ — Advanced repairing care SPF 50+", "k-ceutic-advanced-repairing-care", "30 ml"),
    ("restore-protect", "SUN CEUTIC 50+ — Age defense sun protection SPF 50+", "sun-ceutic-50", "50 ml"),

    ("target", "DUAL+ — Anti-blemish serum", "dual", "30 ml"),
    ("target", "MELA CREAM — Pigmentation cream", "mela-cream", "30 ml"),
    ("target", "YELLOW CREAM — Dark spot corrector", "yellow-cream", "15 ml"),
    ("target", "RADIANCE — Brightening cream", "radiance", "30 ml"),
    ("target", "REVEAL 4X — Advanced eye serum", "reveal-4x", "15 ml"),
    ("target", "DERMA LIFT 5.0 — Lifting serum", "derma-lift-5-0", "30 ml"),

    ("purify", "OXYBIOME — Cleansing micellar water", "oxybiome", "400 ml"),
    ("purify", "FOAMER 5 — Exfoliating foam", "foamer-5", "100 ml"),
    ("purify", "FOAMER 15 — Exfoliating foam", "foamer-15", "100 ml"),
    ("purify", "ADVANCED CLEANSER — All-in-one cleansing foam", "advanced-cleanser", "150 ml"),
    ("purify", "MASK 15 — Purifying mask", "mask-15", "30 ml"),
]

SITE = "https://www.dermaceutic.com/en/products/"

# Names used by the site when they differ from the client's naming.
NAME_NOTES = {
    "dual": "Official name: DUAL + (client list says DUAL+).",
    "k-ceutic-advanced-repairing-care": "Official name: K Ceutic + (client list says K CEUTIC+).",
    "derma-lift-5-0": "Official product type is an eye lifting serum (client list says 'Lifting serum').",
    "c25-cream": "Client list gives no size; the official page sells a 30 ml tube.",
}

# كتالوج Dermaceutic — ملفات منظّمة لكل منتج

تحميل كامل من موقع Dermaceutic الرسمي (<https://www.dermaceutic.com/en>) لقائمة
المنتجات المطلوبة، مع تنظيم كل منتج في مجلد مستقل يحتوي على:

- الوصف الكامل والاسم الرسمي والنوع
- المواد الفعّالة الأساسية
- الفوائد والادّعاءات
- قائمة المكونات الكاملة (INCI)
- طريقة الاستخدام والبروتوكول
- التركيبة والنتائج السريرية
- الأسئلة الشائعة وتقييمات العملاء
- صور المنتج الرسمية + نسخ مصغّرة

> جميع المحتويات والصور © Dermaceutic.

---

## البنية

```
dermaceutic-catalog/
├─ README.md                    ← هذا الملف
├─ data/
│  ├─ catalog.json              ← الملف الرئيسي: كل المنتجات + الصور
│  ├─ catalog.csv               ← فهرس جاهز للأكسل / Google Sheets
│  └─ catalog.md                ← فهرس مقروء
├─ products/
│  └─ <slug>/                   ← مجلد مستقل لكل منتج (24 مجلدًا)
│     ├─ info.md                ← كل المعلومات مع عرض الصور داخل الملف
│     ├─ product.json           ← كل البيانات المنظّمة
│     └─ images/
│        ├─ 01-packshot.jpg     ← الصورة الرسمية الأولى
│        ├─ 02-visual.jpg …
│        └─ thumbs/             ← نسخ مصغّرة 480px
└─ tools/
   ├─ products_def.py           ← قائمة المنتجات والمطابقة
   ├─ fetch_raw.py              ← تحميل الصفحات الخام
   ├─ build_catalog.py          ← تحليل الصفحات + تنزيل الصور + كتابة الملفات
   ├─ verify.py                 ← فحص سلامة الكتالوج
   └─ _raw/                     ← الصفحات الأصلية المحفوظة
```

### الملفات الرئيسية

- **`data/catalog.json`** — كل شيء: بيانات المنتجات، الصور مع روابطها الأصلية،
  والمجموعات.
- **`data/catalog.csv`** — صف لكل منتج: المجموعة، الاسم المطلوب، الاسم الرسمي،
  النوع، الحجم، السعر، SKU، الرابط، المجلد، صورة الغلاف.
- **`data/catalog.md`** — نفس الفهرس بصيغة Markdown مع روابط لكل منتج.

---

## الأرقام

- **24 منتجًا** تطابق **24 بندًا** من القائمة المطلوبة، كل بند وُجد له منتج رسمي
  مستقل على الموقع.
- **4 مجموعات**: PREVENT & STIMULATE · RESTORE & PROTECT · TARGET · PURIFY.
- **166 صورة رسمية** + نسخ مصغّرة.
- **24 منتجًا** بقائمة INCI كاملة.
- **20 منتجًا** بسعر ظاهر؛ 4 بدون سعر معلن (تُباع عبر المختصين أو غير متوفرة).

---

## محتوى كل بروفايل (`product.json` / `info.md`)

| الحقل | الوصف |
|---|---|
| `name` | الاسم الرسمي كما في الموقع |
| `requested_name` | الاسم كما في القائمة المطلوبة |
| `type` | نوع المنتج الرسمي |
| `tagline` | العنوان التسويقي المختصر |
| `size` / `requested_size` | الحجم الرسمي / الحجم المطلوب |
| `price_eur` / `price_display` | السعر الرسمي |
| `sku` / `variants` | رمز المنتج والمتغيرات |
| `url` | رابط الصفحة الرسمية |
| `collections` | مجموعات الموقع (breadcrumb) |
| `description` | الوصف الكامل |
| `key_actives[]` | المواد الفعّالة الأساسية |
| `benefits[]` | الفوائد |
| `inci` | قائمة المكونات الكاملة |
| `suitable_for` | نوع البشرة المناسب |
| `formulation` | شرح التركيبة |
| `clinical` | النتائج السريرية والدراسات |
| `benefit_details` | تفاصيل الفوائد |
| `protocol` / `how_to_use` | البروتوكول وطريقة الاستخدام |
| `faq[]` | الأسئلة الشائعة |
| `reviews` | عدد التقييمات + شهادات + مقتطفات |
| `claims[]` | الشعارات (Made in France، Clinically tested…) |
| `images[]` | الصور مع الملف المحلي والرابط الأصلي |
| `video_urls[]` | روابط فيديو الموقع |
| `warnings[]` | تحذيرات المنتج |
| `match_notes[]` | ملاحظات المطابقة/الحجم/السعر |

---

## قائمة المنتجات

### 1. PREVENT & STIMULATE (7)

| المطلوب | المنتج الرسمي | الحجم | السعر |
|---|---|---|---|
| C25 CREAM — Antioxidant concentrate | C25 CREAM | 30 ml | €57.90 |
| TRI VITA C30 — 30% Vitamin C serum | TRI VITA C30 | ⚠ غير مذكور | ⚠ غير معلن |
| ACTIV RETINOL 0.5 | ACTIV RETINOL 0.5 | 30 ml | €60.90 |
| ACTIV RETINOL 1.0 | ACTIV RETINOL 1.0 | 30 ml | €68.90 |
| LIGHT CEUTIC — Unifying night cream | LIGHT CEUTIC | 40 ml | €42.90 |
| ACTIVABIOME | ACTIVABIOME | 40 ml | €43.90 |
| TURN OVER 15 | TURN OVER 15 | ⚠ غير مذكور | €43.90 |

### 2. RESTORE & PROTECT (6)

| المطلوب | المنتج الرسمي | الحجم | السعر |
|---|---|---|---|
| HYAL CEUTIC \| REDENS+ | HYAL CEUTIC REDENS+ | ⚠ غير مذكور | €55.90 |
| REGEN CEUTIC | REGEN CEUTIC | 40 ml | €49.90 |
| K CEUTIC | K CEUTIC | 30 ml | €38.90 |
| PANTHENOL CEUTIC | PANTHENOL CEUTIC | 30 g | €23.90 |
| K CEUTIC+ | K Ceutic + | ⚠ غير مذكور | ⚠ غير معلن |
| SUN CEUTIC 50+ | SUN CEUTIC 50+ | 50 ml | €37.90 |

### 3. TARGET (6)

| المطلوب | المنتج الرسمي | الحجم | السعر |
|---|---|---|---|
| DUAL+ | DUAL + | ⚠ غير مذكور | ⚠ غير معلن |
| MELA CREAM | MELA CREAM | ⚠ غير مذكور | ⚠ غير معلن |
| YELLOW CREAM | YELLOW CREAM | 15 ml | €43.90 |
| RADIANCE | RADIANCE | 30 ml | €54.90 |
| REVEAL 4X | REVEAL 4X | 15 ml | €49.90 |
| DERMA LIFT 5.0 | DERMA LIFT 5.0 | 30 ml | €60.90 |

### 4. PURIFY (5)

| المطلوب | المنتج الرسمي | الحجم | السعر |
|---|---|---|---|
| OXYBIOME | OXYBIOME | 400 ml | €29.90 |
| FOAMER 5 | FOAMER 5 | 100 ml | €36.90 |
| FOAMER 15 | FOAMER 15 | 100 ml | €37.90 |
| ADVANCED CLEANSER | ADVANCED CLEANSER | 150 ml | €25.90 |
| MASK 15 | MASK 15 | 30 ml | €45.90 |

---

## ملاحظات

- **الأحجام غير المذكورة**: الصفحة الرسمية لـ TRI VITA C30 و TURN OVER 15 و
  HYAL CEUTIC REDENS+ و K Ceutic + و DUAL + و MELA CREAM لا تعرض الحجم؛
  الحجم من القائمة المطلوبة محفوظ في `requested_size`.
- **بدون سعر معلن**: TRI VITA C30 و K Ceutic + و DUAL + و MELA CREAM (منتجات
  تُباع عبر المختصين أو غير متوفرة وقت التحميل).
- **ACTIVABIOME**: الاسم الرسمي على الصفحة هو ACTIVABIOME.
- **DUAL + / K Ceutic +**: الموقع يكتبهما بمسافة قبل العلامة.
- **DERMA LIFT 5.0**: نوعه الرسمي "Eye lifting serum" (سيروم رفع لمحيط العين).
- **الموقع يحجب التحميل المباشر** (HTTP 429/403)، لذا تُحمَّل الصفحات عبر قارئ
  `r.jina.ai`، والصفحات الخام محفوظة في `tools/_raw/`.

---

## إعادة التحميل / التحديث

```bash
python tools/fetch_raw.py                  # تحميل الصفحات (يتخطى الموجود)
python tools/fetch_raw.py dual foamer-5    # منتجات محددة
python tools/build_catalog.py              # بناء المجلدات والصور والملفات الرئيسية
python tools/verify.py                    # فحص السلامة
```

- الصور تُتخطى إن كانت موجودة، لذلك إعادة التشغيل سريعة.
- على Windows: اضبط `PYTHONIOENCODING=utf-8`.

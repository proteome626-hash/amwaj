# كتالوج Cebelia — ملفات منظّمة لكل منتج

تحميل كامل لقائمة المنتجات المطلوبة (17 منتجًا) من موقع Cebelia الرسمي
(<https://www.cebelia.paris/en>) ومن النطاق الاحترافي **CEBELIA PRO**، مع تنظيم
كل منتج في مجلد مستقل يحتوي على:

- الوصف الكامل والاسم الرسمي والحجم
- المادة الفعّالة الأساسية وشرحها
- الفوائد والادّعاءات
- النتائج السريرية عند توفرها
- طريقة الاستخدام والبروتوكول
- الإجراءات التجميلية / الطبية المرتبطة بالمنتج
- قائمة المكونات الكاملة (INCI)
- صور المنتج الرسمية + نسخ مصغّرة

> جميع المحتويات والصور © CEBELIA / Laboratoires Cebelia.

---

## البنية

```
cebelia-catalog/
├─ README.md                    ← هذا الملف
├─ data/
│  ├─ catalog.json              ← الملف الرئيسي: كل المنتجات + الصور
│  ├─ catalog.csv               ← فهرس جاهز للأكسل / Google Sheets
│  └─ catalog.md                ← فهرس مقروء
├─ products/
│  └─ <slug>/                   ← مجلد مستقل لكل منتج (17 مجلدًا)
│     ├─ info.md                ← كل المعلومات مع عرض الصور داخل الملف
│     ├─ product.json           ← كل البيانات المنظّمة
│     └─ images/
│        ├─ 01-packshot.jpg     ← الصورة الرسمية الأولى (حتى 1600 بكسل)
│        ├─ 02-visual.jpg …     ← بقية صور المعرض
│        └─ thumbs/             ← نسخ مصغّرة 480 بكسل
└─ tools/
   ├─ products_def.py           ← خريطة المنتجات المطلوبة → المصادر
   ├─ pro_data.py               ← محتوى منتجات CEBELIA PRO
   ├─ fetch_raw.py              ← تنزيل الصفحات الخام إلى _raw/
   ├─ build_catalog.py          ← بناء المجلدات والصور والفهارس
   └─ verify.py                 ← فحص سلامة الكتالوج
```

كل منتج مستقل تمامًا: يمكن نسخ مجلد `products/<slug>/` وحده ومشاركته.

---

## المنتجات

### البوسترات والمركّزات (7)

| المنتج كما طُلب | الاسم الرسمي | الحجم | المجلد |
|---|---|---|---|
| PRO L-HA BOOSTER — 10 Vial | Cebelia Pro L-HA Booster | 10 × 3 ml | [pro-lha-booster](products/pro-lha-booster/info.md) |
| MY L-HA BOOSTER | My L-HA Booster | 20 ml | [my-lha-booster](products/my-lha-booster/info.md) |
| HYDRATING CONCENTRATE N°1 | Hydrating Concentrate No.1 | 10 × 1 ml | [hydrating-concentrate-n1](products/hydrating-concentrate-n1/info.md) |
| ANTI-AGING CONCENTRATE N°2 | Anti-aging Concentrate No.2 | 10 × 1 ml | [anti-aging-concentrate-n2](products/anti-aging-concentrate-n2/info.md) |
| BRIGHTENING CONCENTRATE N°3 | Brightening Concentrate No.3 | 10 × 1 ml | [brightening-concentrate-n3](products/brightening-concentrate-n3/info.md) |
| DEPIGMENTING CONCENTRATE N°4 | Depigmenting Concentrate No.4 | 10 × 1 ml | [depigmenting-concentrate-n4](products/depigmenting-concentrate-n4/info.md) |
| HAIR CONCENTRATE N°5 | Hair Concentrate No.5 | 10 × 5 ml | [hair-concentrate-n5](products/hair-concentrate-n5/info.md) |

### الوجه والعيون (4)

| المنتج كما طُلب | الاسم الرسمي | الحجم | المجلد |
|---|---|---|---|
| EYE BRIGHTENING | Eye Brightening | 10 ml | [eye-brightening](products/eye-brightening/info.md) |
| EXTREME CARE | Extreme Care | 75 ml | [extreme-care](products/extreme-care/info.md) |
| REINFORCED DEPIGMENTING | Reinforced Depigmenting | 30 ml | [reinforced-depigmenting](products/reinforced-depigmenting/info.md) |
| UV PROTECT L-50 REPAIR — 40 ML | UV Repair L-50 | 40 ml | [uv-protect-l50-repair](products/uv-protect-l50-repair/info.md) |

### العناية الحميمة (3)

| المنتج كما طُلب | الاسم الرسمي | الحجم | المجلد |
|---|---|---|---|
| INTIMATE DEPIGMENTING CREAM | Intimate Depigmenting Cream | 30 ml | [intimate-depigmenting-cream](products/intimate-depigmenting-cream/info.md) |
| GENTLE INTIMATE CLEANSER | Gentle Intimate Cleanser | 150 ml | [gentle-intimate-cleanser](products/gentle-intimate-cleanser/info.md) |
| PEELING DEPIGMENTANT INTIME | Cebelia Intimate Depigmenting Peel | 10 × 3 ml | [peeling-depigmentant-intime](products/peeling-depigmentant-intime/info.md) |

### الشعر وفروة الرأس (1)

| المنتج كما طُلب | الاسم الرسمي | الحجم | المجلد |
|---|---|---|---|
| ANTI-HAIR LOSS LOTION | Anti-Hair Loss Lotion | 60 ml | [anti-hair-loss-lotion](products/anti-hair-loss-lotion/info.md) |

### التهدئة والإصلاح (2)

| المنتج كما طُلب | الاسم الرسمي | الحجم | المجلد |
|---|---|---|---|
| SOOTHING LOTION | Soothing Lotion | 60 ml | [soothing-lotion](products/soothing-lotion/info.md) |
| L.C.E. BALM | L.C.E Balm | 15 ml | [lce-balm](products/lce-balm/info.md) |

---

## ملاحظات المصادر والبيانات

**1. منتجات CEBELIA PRO غير المتوفرة في موقع المستهلك.**
سبعة منتجات من القائمة هي من النطاق الاحترافي ولا تظهر في متجر
cebelia.paris: البرو بوستر، المركّزات الخمسة، والتقشير الحميمي. اعتمدت بياناتها
وصورها على النطاق الاحترافي الرسمي كما تنشره موزّعات معتمدة:

- **OHRAJIN** (كندا) — البرو بوستر والمركّزات: صور العبوات، الأوصاف،
  المكوّنات الفعّالة وقوائم INCI عند توفرها.
- **4T Medical** (المملكة المتحدة) — التقشير الحميمي: البروتوكول، نسب
  المكوّنات الفعّالة وقائمة INCI.

مصدر كل منتج مكتوب صريحًا في أعلى ملف `info.md` وفي `product.json`
(`source_type: "pro"`).

**2. الأسعار.**
الأسعار باليورو (€) منقولة من صفحة المنتج الرسمية كما هي معروضة، وتشمل
الأسعار الظاهرة للمستهلك في فرنسا. منتجات CEBELIA PRO لا تعرض سعرًا رسميًا
على موقع العلامة، لذلك تُركت خانة السعر فارغة بدل نقل أسعار الموزّعين
بالدولار الكندي.

**3. أسماء تجارية مختلفة قليلًا.**
- «UV PROTECT L-50 REPAIR — 40 ML» = **UV Repair L-50** رسميًا.
- «L.C.E. BALM» = **L.C.E Balm** رسميًا.
- المركّزات N°1–N°5 تُباع للمحترفين بعبوات 10 أمبولات؛ موقع المستهلك يعرض
  نسخة منزلية بأمبولتين فقط، لذلك اعتُمدت عبوة 10 أمبولات.
- «PRO L-HA BOOSTER — 10 Vial» = علبة 10 قوارير × 3 ml (30 ml إجمالًا).

**4. دقة الصور.**
صور الموقع الرسمي محفوظة حتى 1600 بكسل (الأصل 2048). بعض صور الموزّعين لا
تتوفر إلا بدقة أقل:

- OHRAJIN: 500 × 500 بكسل (الحد الأقصى المتاح).
- 4T Medical: 800 × 800 بكسل.
- عدد الصور الإجمالي: 59 صورة أساسية + 59 نسخة مصغّرة.

**5. INCI.**
15 منتجًا من 17 تتضمن قائمة مكوّنات كاملة. المنتجان الاحترافيان
(Pro L-HA Booster وHair Concentrate N°5) لا تنشر صفحتهما قائمة INCI،
وذلك موضّح داخل الملف بدل تركه فارغًا.

---

## إعادة التوليد

```powershell
cd cebelia-catalog

# 1) تنزيل الصفحات الخام (مرة واحدة، أو --force للتحديث)
python tools/fetch_raw.py

# 2) بناء المنتجات والصور والفهارس
python tools/build_catalog.py

# 3) فحص السلامة
python tools/verify.py
```

`build_catalog.py` يعيد استخدام الصور الموجودة مسبقًا، فلا يعيد تنزيلها عند
كل تشغيل. الصفحات الخام محفوظة في `tools/_raw/` لأغراض التحقق.

---

_جميع أسماء المنتجات والأوصاف والصور © CEBELIA / Laboratoires Cebelia.
جُمعت لأغراض مرجعية داخلية._

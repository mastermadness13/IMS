# منظومة نقطة البيع

التطبيق قيد الإكمال والتحقق المرحلي. توجد إدارة للأصناف والزبائن والمخزون والمشتريات والمرتجعات، مع شاشة بيع واحدة تعمل باللمس والماوس والكيبورد معاً. راجع [STATUS.md](./STATUS.md) لمعرفة ما تم اختباره وما بقي قبل النشر.

## الهيكل

- app/ : التطبيق (app factory، إعدادات، extensions، نماذج، مسارات، خدمات، أمان، بحث)
- app/templates/ : قوالب Jinja مقسومة إلى auth و pos و admin (المصدر الوحيد للقوالب)
- app/static/ : CSS و JS وخطوط محلية وصور (المصدر الوحيد للأصول الثابتة)
- docs/ : وثائق المتطلبات والمعمارية ونظام التصميم والتنفيذ
- references/ : مراجع التصميم البصرية القديمة للرجوع إليها فقط
- migrations/ : ترحيلات Alembic
- tests/ : اختبارات

## التشغيل — النسخة المكتبية (المستخدم النهائي)

1. شغّل `PointOfSaleSetup.exe` ثم افتح أيقونة «نقطة البيع» من سطح المكتب. لا حاجة إلى Python ولا إلى طرفية ولا إلى متصفح.
2. أول تشغيل يعرض شاشة إعداد المتجر والمدير لاختيار رمز PIN. إذا وُجدت قاعدة بيانات سابقة بلا رمز مدير صالح، يعيد النظام شاشة الإعداد بدلاً من عرض شاشة دخول لا يمكن تجاوزها.
3. جهاز HOST: يشغّل التطبيق الخادمَ تلقائياً في عملية مستقلة `pos-server.exe` على المنفذ 8080 ويستقبل أجهزة الشبكة المحلية، ويبقى الخادم يعمل بعد إغلاق نافذة البيع. لإيقافه عمداً استخدم اختصار «إيقاف الخادم» من قائمة ابدأ. جهاز CLIENT: ضع ملف `launcher.json` في `%LOCALAPPDATA%\AlMubarak\POS` بالشكل `{"mode": "client", "server_url": "http://عنوان-HOST:8080"}`.
4. بيانات المتجر والسجلات في `%LOCALAPPDATA%\AlMubarak\POS` وتبقى محفوظة عند إعادة التثبيت. راجع `logs\desktop-launcher.log` و `logs\startup.log` عند أي مشكلة.
5. لبناء النسخة المكتبية: `tools\build_desktop.ps1` (يبني `pos-server.exe` و`Pos.Desktop.exe` والمثبّت). تفاصيل الخادم والأجهزة: `docs/DEPLOYMENT.md`. حالة المشروع: `docs/ROADMAP.md`.

## التشغيل من المصدر (للمطوّرين)

1. انسخ `.env.example` إلى `.env` واضبط SECRET_KEY عشوائياً وقوياً محلياً، وعيّن SEED_MANAGER_PIN قبل التهيئة. لا تشارك `.env` ولا تحفظه في Git. الافتراضي قاعدة SQLite محلية في instance/pos.db، لا حاجة لخدمة قاعدة بيانات منفصلة.
2. ثبّت الحزم: pip install -r requirements.txt
3. طبّق الترحيلات: python -m flask --app 'app:create_app()' db upgrade
4. أنشئ البيانات الأساسية: python -m flask --app 'app:create_app()' seed
5. شغّل الخادم: python run.py

ترحيلات الإنتاج تُطبّق عبر Alembic: 2f93618232af، bbd9537e84ef، df85fa6d1a36، 5c7a9e1b3d42، 6a1b2c3d4e5f، 7b2c3d4e5f60، 8c3d4e5f6071، ثم a1b2c3d4e5f6. خذ نسخة احتياطية قبل ترحيل قاعدة بيانات قائمة.

SQLite هي القاعدة الافتراضية لمحل بمحطتين: تفعّل WAL ومهلة انتظار 10 ثوان، وتُسلسل عمليات البيع والمخزون داخل عملية خادم واحدة. شغّل عملية Waitress واحدة فقط، ولا تضع ملف القاعدة على مجلد شبكي. للمحطات الأكثر أو لعمليات خادم متعددة استخدم DATABASE_URL الخاص بـ PostgreSQL.

## شاشة البيع

- شاشة واحدة: لا يوجد مبدّل «وضع اللمس». الروابط القديمة ?mode=computer|touch مقبولة بلا تأثير.
- كل زر لا يقل عن 48px، ولوحة الأرقام ظاهرة دائماً، وزر الدفع أكبر من ذلك.
- مفاتيح ظاهرة على الأزرار: F3 حجز، F4 فاتورة جديدة، F6 خصم، F7 فاتورة مبدئية، F8 جملة/قطاعي، F9 دفع.
- مؤشر الباركود يعود إلى حقل البحث بعد كل إضافة أو حجز أو إغلاق حوار، وEnter يضيف الصنف.
- طرق الدفع تُقرأ من جدول payment_methods: نقداً وبطاقة وعلى الحساب. لا تُضاف بوابات غير مؤكدة للعميل.
- خدمة البيع تتحقق من طريقة الدفع في قاعدة البيانات، وتلتزم بعلم is_credit لتحديد ضرورة الزبون والدين؛ إضافة طريقة جديدة لا تحتاج تعديل كود.
- الفاتورة المبدئية (F7) تعرض السعر وتُطبع دون رقم فاتورة ودون حركة مخزون.

## البيانات الأساسية seed

`flask seed` ينشئ فقط بيانات التشغيل الحقيقية: المتجر (بالاسم من .env)، الأدوار والصلاحيات، مديراً، الزبون الافتراضي «زبون نقدي»، طرق الدفع نقداً/بطاقة/على الحساب، وتسلسل الفواتير. **لا ينشئ أصنافاً ولا زبائن تجريبية.**

للتدريب والعروض فقط: `python -m flask --app 'app:create_app()' seed-demo` يضيف أصنافاً وزبوناً تجريبياً. لا تشغّله على محل حقيقي.

اضبط SEED_MANAGER_PIN محلياً في `.env` قبل إنشاء المدير. لا يولّد النظام PIN تلقائياً ولا يطبعه أو يسجله. سياسة الدخول الافتراضية: 6 خانات، قفل مؤقت بعد 5 محاولات فاشلة خلال 15 دقيقة، ويمكن ضبطها عبر PIN_LENGTH وLOGIN_MAX_ATTEMPTS وLOGIN_WINDOW_MINUTES. لا تضع `.env` في Git أو في حزمة التثبيت.

## النشر والنسخ الاحتياطي

- دليل التشغيل والنشر: `docs/DEPLOYMENT.md`.
- ????? ???????: `python -m flask backup` ? `python -m flask restore FILE --yes` ? `python -m flask cleanup-sessions` ? `python -m flask integrity-audit --copy BACKUP.db [--format json|text|both] [--output PATH] [--overwrite-output] [--strict]` (??? ????? ??? ???????? ????? `--copy` ?????/??????? SQLite? `--yes-live` ?????? ??????? ?????? ????? SQLite ??????? ??? ??? ???????? ????? SQLite ???? ??????????? ????? ??? ??? ???? ??? ????? ???????? ?? ????? ??????? ?? ???????? ?? ????? ?????? ?????? ???????).
- فحص الجاهزية: `GET /healthz` يعيد 200 عند سلامة قاعدة البيانات و 503 عند الفشل. لا يعرض بيانات المحل.

## واجهات API

- GET /api/products : أصناف نشطة، تتطلب صلاحية pos.sale
- GET /api/customers : زبائن نشطون، تتطلب صلاحية customer.read
- GET /api/payment-methods : طرق الدفع الفعالة، تتطلب صلاحية pos.sale
- POST /api/quotation : تسعير سلة دون أي كتابة، تتطلب صلاحية pos.sale
- POST /api/sales : إنشاء بيع ذرّي، تتطلب صلاحية pos.sale
- GET /api/sales/<id> : تفاصيل فاتورة، تتطلب صلاحية pos.receipt
- GET /api/sales/find?invoice_no=... : resolve an invoice number for reprinting, requires pos.receipt
- GET /api/lookup?q=... : مطابقة باركود أو SKU كامل فقط؛ لا يبحث بالاسم، تتطلب صلاحية pos.sale
- GET /api/search?q=... : بحث أسماء وأكواد يعيد حتى 20 صنفاً نشطاً للاختيار اليدوي، تتطلب صلاحية pos.sale
- GET|POST /api/held-carts و DELETE /api/held-carts/<id> : فواتير محجوزة على الخادم
- GET /api/admin/summary : ملخص الإدارة، تتطلب صلاحية admin.all
- GET /api/products/<id>/serials : الأرقام المتاحة للاختيار في نقطة البيع
- /api/admin/products و /categories و /brands و /barcodes : الكتالوج (product.read / product.write)
- /api/admin/customers و /customers/<id>/payments : الزبائن والديون (customer.read / customer.write)
- /api/admin/stock-movements و /stock-adjust : المخزون (product.read / stock.adjust)
- /api/admin/suppliers و /purchases : الموردون والمشتريات (admin.all)
- /api/admin/purchase-orders و /purchase-orders/<id>/receive : أوامر الشراء والاستلام الجزئي والتالف
- /api/admin/suppliers/<id>/statement و /payments : كشف حساب المورد والسداد
- /api/admin/serials/legacy و /products/<id>/serials/legacy : مطابقة أرقام الوحدات القديمة
- /api/admin/stocktakes : الجرد والمسح والإغلاق والاعتماد
- /api/admin/expenses و /audit-log : المصروفات والتدقيق (admin.all)

جسم إنشاء البيع:

```
{
  "shop_id": 1,
  "idempotency_key": "optional-unique-key",
  "items": [
    {"product_id": 1, "quantity": 2, "serials": ["A1", "A2"]}
  ],
  "payment_type": "cash",
  "received_millims": 3301000,
  "discount_millims": 0,
  "customer_id": null
}
```

price_mode إما retail أو wholesale، ويخضع لسعر الجملة وأقل كمية وأقل سعر بيع في الخادم.
كل مبالغ API بالملليم (1 د.ل = 1000). لا ترسل أرقاماً عشرية. البيع على الحساب ودفعة الزبون يرفضان أي مبلغ مستلم يتجاوز إجمالي الفاتورة أو الدين القائم.
طلبات POST/PUT/DELETE تحتاج رأس X-CSRFToken بالقيمة المأخوذة من قالب Jinja.

## قواعد حاكمة

- المخزون يُخصم داخل معاملة واحدة مع حركة stock_movement وسجل تدقيق.
- رقم الفاتورة من invoice_sequences في قاعدة البيانات، ولا تستهلكه الفاتورة المبدئية.
- idempotency_key يمنع تكرار الخصم عند النقر المزدوج.
- الأصناف المضمونة تأخذ رقماً تسلسلياً لكل وحدة.
- المبالغ أعداد صحيحة بالملليم في قاعدة البيانات وواجهات API، والتحويل من الحقول العشرية في JS فقط.
- الجلسات مخزّنة في جدول employee_sessions ويمكن إلغاؤها من الخادم.
- الصلاحيات تُفحص في كل مسار، ولا يوجد أي اعتماد على localStorage.

## الخطوط

خط Cairo مضمّن محلياً في `static/fonts/` مع ترخيص OFL، ولا توجد طلبات خطوط أو CDN وقت التشغيل.

## الاختبارات

python -m pytest -q

تغطي الاختبارات الدخول والصلاحيات والبيع النقدي والآجل، منع البيع بأقل من المخزون،
منع تكرار idempotency، الأرقام التسلسلية، إدارة الأصناف والزبائن والمشتريات والمصروفات،
الفاتورة المبدئية، سعر الجملة والحدود الدنيا، طرق الدفع المضافة وإلغاؤها، وإلغاء الجلسة.
اختبارات إدارة البضائع الإضافية: `python -m pytest -q plans/acceptance/tests/test_goods_audit.py`.
اختبار التزامن الحقيقي بين 3 محطات يجب أن يُجرى على PostgreSQL على الخادم الفعلي في المرحلة 7.

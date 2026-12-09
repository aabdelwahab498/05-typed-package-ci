# سجل التغييرات

كل تغيير مهم في المشروع بيتسجل هنا، وبنمشي على [Semantic Versioning](https://semver.org/lang/ar/).

## [0.1.0] - 2026-12-09

### اتضاف
- `Khazna`: مخزن مفتاح/قيمة على ملف JSON.
- صلاحية زمنية اختيارية (`ttl`) على كل قيمة.
- كتابة آمنة: ملف `.tmp` + `fsync` + `os.replace`.
- قفل داخلي يخلي الخزنة آمنة مع الـ threads.
- `stats()` و `purge_expired()` و `keys()` و `delete()`.
- أنواع كاملة (`JsonValue`) و `py.typed` عشان `mypy --strict` يشتغل للمستخدم.
- واجهة سطر أوامر: `set` / `get` / `del` / `list` / `stats`.
- 30 اختبار، تغطية 95%، وCI على بايثون 3.10 و3.11 و3.12.

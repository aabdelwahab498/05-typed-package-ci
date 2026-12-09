# khazna — خزنة

مخزن مفتاح/قيمة صغير على ملف JSON، مع صلاحية زمنية (TTL)، وأنواع كاملة، واختبارات، وCI بيشتغل لوحده.

![CI](https://github.com/aabdelwahab498/05-typed-package-ci/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)
![mypy](https://img.shields.io/badge/typing-mypy%20strict-blue)
![License](https://img.shields.io/badge/license-MIT-green)

المشروع الخامس من مشاريع كورس **Python من الصفر** — المستوى بتاع جودة الكود (Package + Tests + Types + CI).

## المشروع بيعمل إيه؟

مكتبة بايثون حقيقية تقدر تنزّلها بـ `pip`، فيها:

- حفظ واسترجاع أي قيمة JSON بمفتاح: نصوص عربي، أرقام، lists، objects متداخلة.
- صلاحية زمنية: `set("code", "1234", ttl=60)` والقيمة بتختفي لوحدها بعد دقيقة.
- تخزين آمن: الملف بيتكتب في `.tmp` الأول وبعدين بيتستبدل، فمستحيل يبقى عندك ملف نصّه ناقص.
- آمن مع الـ threads: قفل داخلي، والاختبارات بتضرب 8 threads في نفس الوقت.
- أنواع كاملة: `mypy --strict` بيعدّي، ومفيش `Any` في واجهة المكتبة.
- أخطاء واضحة: `InvalidKeyError` و `InvalidTTLError` و `StorageError`.
- واجهة سطر أوامر جاهزة: `khazna set / get / del / list / stats`.

## التثبيت

```bash
pip install -e ".[dev]"
```

أو من المصدر بعد البناء:

```bash
python -m build
pip install dist/khazna-0.1.0-py3-none-any.whl
```

## الاستخدام من الكود

```python
from khazna import Khazna

store = Khazna("app.json")  # الملف بيتعمل لوحده
store.set("user", {"name": "أحمد", "langs": ["python", "c#"]})
store.set("otp", "1234", ttl=60)  # بتختفي بعد دقيقة

print(store.get("user"))  # {'name': 'أحمد', 'langs': ['python', 'c#']}
print(store.get("otp"))  # '1234'
print(store.get("nope", "افتراضي"))  # 'افتراضي'
print(store.stats())  # {'total': 2, 'live': 2, 'expired': 0}
```

## الاستخدام من سطر الأوامر

```bash
khazna set city سوهاج
khazna set age 26
khazna get age
khazna list
khazna stats
khazna del age
```

```
$ khazna -f app.json set city سوهاج
اتحفظ: city
$ khazna -f app.json get city
سوهاج
$ khazna -f app.json stats
{"total": 1, "live": 1, "expired": 0}
```

## الواجهة

| الدالة | بترجّع | بتعمل إيه |
|---|---|---|
| `set(key, value, *, ttl=None)` | `None` | بتحفظ قيمة، مع صلاحية اختيارية بالثواني |
| `get(key, default=None)` | `JsonValue` | بترجّع القيمة أو `default` لو مش موجودة أو خلص وقتها |
| `delete(key)` | `bool` | بتحذف، وبترجّع `True` لو كان موجود |
| `keys()` | `list[str]` | كل المفاتيح الحيّة |
| `purge_expired()` | `int` | بتشيل المنتهي وترجّع عدده |
| `stats()` | `dict[str, int]` | `total` و `live` و `expired` |
| `len(store)` / `key in store` | `int` / `bool` | نفس اللي متوقع من بايثون |

## ليه `JsonValue` مش `Any`؟

لأن `Any` بيسكّت الـ type checker، وأي غلطة تظهر وقت التشغيل. هنا النوع مكتوب بدقة:

```python
JsonValue = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]
```

يعني لو حاولت تخزّن `datetime` أو object من كلاس، `mypy` هيقولك قبل ما تشغّل:

```
error: Argument 2 to "set" of "Khazna" has incompatible type "datetime"; expected "JsonValue"
```

## الاختبارات

```bash
pytest
```

```
30 passed in 0.37s

Name                     Stmts   Miss Branch BrPart  Cover   Missing
--------------------------------------------------------------------
src/khazna/__init__.py       5      0      0      0   100%
src/khazna/__main__.py       4      4      2      0     0%   4-9
src/khazna/cli.py           68      2      8      1    96%   49-50
src/khazna/errors.py         4      0      0      0   100%
src/khazna/store.py        116      1     26      1    99%   92->94, 171
src/khazna/types.py          4      0      0      0   100%
--------------------------------------------------------------------
TOTAL                      201      7     36      2    95%
```

(`__main__.py` سطره الوحيد هو نقطة الدخول، عشان كده من غير تغطية.)

الاختبارات بتغطي: السلوك العادي، القيم المتداخلة، انتهاء الـ TTL بساعة مزيفة (من غير `sleep`)، المفاتيح الغلط، الملف التالف، إعادة التحميل من الديسك، ومقاومة الـ threads.

## الجودة: التلات أدوات

```bash
ruff check .          # الستايل والأخطاء الشائعة
ruff format --check . # التنسيق
mypy                  # الأنواع (strict)
pytest                # الاختبارات + التغطية
```

الأربعة بيشتغلوا أوتوماتيك في GitHub Actions على 3 نسخ بايثون (3.10، 3.11، 3.12) مع كل push أو pull request: [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## النشر على PyPI (اختياري)

```bash
python -m build            # بيطلع dist/khazna-0.1.0.tar.gz و .whl
twine check dist/*         # بيتأكد إن الملفات سليمة
twine upload dist/*        # محتاج حساب PyPI و API token
```

قبل النشر: زوّد `version` في `pyproject.toml`، وسجّل التغيير في [`CHANGELOG.md`](CHANGELOG.md)، والـ CI هيتأكد إن الحزمة بتتبني وبتستورد قبل أي إصدار.

## هيكل المشروع

```
05-typed-package-ci/
├── src/khazna/
│   ├── __init__.py      # اللي بيتصدّر للمستخدم
│   ├── cli.py           # سطر الأوامر
│   ├── errors.py        # أنواع الأخطاء
│   ├── store.py         # الخزنة نفسها
│   ├── types.py         # JsonValue
│   └── py.typed         # علامة إن المكتبة typed
├── tests/
│   ├── conftest.py      # ساعة مزيفة
│   ├── test_store.py
│   └── test_cli.py
├── .github/workflows/ci.yml
├── pyproject.toml
├── .pre-commit-config.yaml
├── CHANGELOG.md
└── guide_typed_package.pdf   # دليل المشروع من الفكرة للإنتاج
```

## جرّب بنفسك

1. ضيف `update(key, value)` ترمي خطأ لو المفتاح مش موجود.
2. ضيف `increment(key, by=1)` للأرقام بس، مع نوع يمنع غير الأرقام.
3. ضيف `--json` لكل أوامر الـ CLI تطلّع JSON منظم.
4. ارفع التغطية لـ 100% وشوف الـ CI هيمنع الـ merge ولا لأ.

الدليل الكامل (الهدف، خطوات البناء، ومسار المشروع للإنتاج): [`guide_typed_package.pdf`](guide_typed_package.pdf)

# المساهمة

## قبل ما تبدأ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pre-commit install
```

## قبل أي commit

الأربعة لازم يعدّوا (نفس اللي الـ CI بيعمله):

```bash
ruff check .
ruff format --check .
mypy
pytest
```

## قواعد الكود

- كل دالة عامة ليها annotation كامل، ومفيش `Any` في الواجهة.
- أي سلوك جديد ليه اختبار. الاختبار اللي بيفشل من غير الكود = اختبار كويس.
- الأخطاء أنواع (`KhaznaError` وأولاده)، مش `Exception` عام.
- أي تغيير في السلوك بيتسجل في `CHANGELOG.md`، وأي كسر في الواجهة = نسخة major.

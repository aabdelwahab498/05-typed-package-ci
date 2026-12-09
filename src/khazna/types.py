# -*- coding: utf-8 -*-
"""أنواع القيم اللي ينفع تتخزن في الخزنة.

لو حاولت تخزّن حاجة مش JSON (زي object من كلاس، أو datetime)،
الـ type checker هيقولك قبل ما تشغّل الكود أصلًا.
"""

from __future__ import annotations

from typing import TypeAlias

JsonScalar: TypeAlias = str | int | float | bool | None
JsonValue: TypeAlias = JsonScalar | list["JsonValue"] | dict[str, "JsonValue"]

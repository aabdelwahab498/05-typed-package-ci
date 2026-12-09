# -*- coding: utf-8 -*-
"""أدوات الاختبار: ساعة مزيفة عشان نختبر الصلاحية الزمنية من غير ما نستنى."""

from __future__ import annotations

import pytest


class FakeClock:
    """ساعة بنحرّكها بإيدينا."""

    def __init__(self, start: float = 1_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture()
def clock() -> FakeClock:
    return FakeClock()

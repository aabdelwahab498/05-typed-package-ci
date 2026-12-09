# -*- coding: utf-8 -*-
"""أخطاء الخزنة: نوع لكل غلطة، عشان اللي بيستخدم المكتبة يعرف يتعامل."""


class KhaznaError(Exception):
    """أصل كل أخطاء الخزنة."""


class InvalidKeyError(KhaznaError, ValueError):
    """مفتاح فاضي أو مش نص."""


class InvalidTTLError(KhaznaError, ValueError):
    """صلاحية زمنية مش منطقية (صفر أو أقل)."""


class StorageError(KhaznaError):
    """مشكلة في ملف التخزين: قراءة أو كتابة."""

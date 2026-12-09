# -*- coding: utf-8 -*-
"""khazna — مخزن مفتاح/قيمة صغير على ملف JSON، بأنواع كاملة واختبارات."""

from .errors import InvalidKeyError, InvalidTTLError, KhaznaError, StorageError
from .store import Khazna
from .types import JsonValue

__version__ = "0.1.0"
__all__ = [
    "InvalidKeyError",
    "InvalidTTLError",
    "JsonValue",
    "Khazna",
    "KhaznaError",
    "StorageError",
    "__version__",
]

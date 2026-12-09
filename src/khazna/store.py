# -*- coding: utf-8 -*-
"""الخزنة: مخزن مفتاح/قيمة على ملف JSON، مع صلاحية زمنية (TTL).

ليه JSON؟ عشان تقدر تفتح الملف بعينك، وتشيله معاك، وتقراه أي لغة تانية.
ليه ملف واحد؟ عشان المشروع يوضّح الفكرة من غير سيرفر ولا داتابيز.
"""

from __future__ import annotations

import json
import os
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import InvalidKeyError, InvalidTTLError, StorageError
from .types import JsonValue


@dataclass(slots=True)
class Entry:
    """قيمة محفوظة ومعاها وقت انتهائها (أو None لو ملهاش صلاحية)."""

    value: JsonValue
    expires_at: float | None = None

    def is_expired(self, now: float) -> bool:
        return self.expires_at is not None and self.expires_at <= now

    def to_json(self) -> dict[str, Any]:
        return {"value": self.value, "expires_at": self.expires_at}

    @classmethod
    def from_json(cls, raw: object) -> Entry:
        if not isinstance(raw, dict):
            raise StorageError("صف في الملف شكله مش متوقع")
        expires_at = raw.get("expires_at")
        if expires_at is not None and not isinstance(expires_at, (int, float)):
            raise StorageError("وقت الانتهاء لازم يكون رقم أو null")
        return cls(value=raw.get("value"), expires_at=float(expires_at) if expires_at else None)


class Khazna:
    """مخزن مفتاح/قيمة آمن للاستخدام من أكتر من thread.

    >>> store = Khazna("test.json")
    >>> store.set("name", "أحمد")
    >>> store.get("name")
    'أحمد'
    """

    def __init__(
        self,
        path: str | Path = "khazna.json",
        *,
        clock: Callable[[], float] = time.time,
        autosave: bool = True,
    ) -> None:
        self._path = Path(path)
        self._clock = clock
        self._autosave = autosave
        self._lock = threading.RLock()
        self._data: dict[str, Entry] = {}
        if self._path.exists():
            self.load()

    # ---------- قراءة وكتابة ----------

    def set(self, key: str, value: JsonValue, *, ttl: float | None = None) -> None:
        """بيحفظ قيمة. لو `ttl` اتحدد بالثواني، القيمة بتختفي بعدها."""
        if not isinstance(key, str) or not key.strip():
            raise InvalidKeyError("المفتاح لازم يكون نص مش فاضي")
        if ttl is not None and ttl <= 0:
            raise InvalidTTLError("الصلاحية لازم تكون أكبر من صفر")
        expires_at = None if ttl is None else self._clock() + ttl
        with self._lock:
            self._data[key] = Entry(value=value, expires_at=expires_at)
            if self._autosave:
                self.save()

    def get(self, key: str, default: JsonValue = None) -> JsonValue:
        """بيرجّع القيمة، أو `default` لو المفتاح مش موجود أو وقته خلص."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                return default
            if entry.is_expired(self._clock()):
                del self._data[key]
                if self._autosave:
                    self.save()
                return default
            return entry.value

    def delete(self, key: str) -> bool:
        """بيحذف مفتاح. بيرجّع True لو كان موجود."""
        with self._lock:
            existed = self._data.pop(key, None) is not None
            if existed and self._autosave:
                self.save()
            return existed

    def keys(self) -> list[str]:
        """كل المفاتيح الحيّة (بعد شيل اللي وقته خلص)."""
        with self._lock:
            self.purge_expired()
            return list(self._data)

    def purge_expired(self) -> int:
        """بيشيل المنتهي ويرجّع عدد اللي اتشال."""
        now = self._clock()
        with self._lock:
            dead = [k for k, e in self._data.items() if e.is_expired(now)]
            for key in dead:
                del self._data[key]
            if dead and self._autosave:
                self.save()
            return len(dead)

    def stats(self) -> dict[str, int]:
        """أرقام سريعة: كام مفتاح، وكام واحد وقته خلص."""
        now = self._clock()
        with self._lock:
            total = len(self._data)
            expired = sum(1 for e in self._data.values() if e.is_expired(now))
            return {"total": total, "live": total - expired, "expired": expired}

    # ---------- التخزين ----------

    def load(self) -> None:
        """بيقرا الملف من الديسك."""
        with self._lock:
            try:
                raw_text = self._path.read_text(encoding="utf-8")
            except OSError as exc:
                raise StorageError(f"مش قادر أقرا الملف {self._path}: {exc}") from exc
            try:
                raw: Any = json.loads(raw_text or "{}")
            except json.JSONDecodeError as exc:
                raise StorageError(f"الملف {self._path} مش JSON سليم: {exc}") from exc
            if not isinstance(raw, dict):
                raise StorageError("الملف لازم يكون JSON object")
            self._data = {str(k): Entry.from_json(v) for k, v in raw.items()}

    def save(self) -> None:
        """بيكتب الملف كله بأمان: ملف مؤقت، fsync، وبعدين استبدال."""
        with self._lock:
            payload = {key: entry.to_json() for key, entry in self._data.items()}
            tmp = self._path.with_name(self._path.name + ".tmp")
            try:
                self._path.parent.mkdir(parents=True, exist_ok=True)
                with tmp.open("w", encoding="utf-8") as fh:
                    json.dump(payload, fh, ensure_ascii=False, indent=2)
                    fh.flush()
                    os.fsync(fh.fileno())
                os.replace(tmp, self._path)
            except OSError as exc:
                raise StorageError(f"مش قادر أكتب الملف {self._path}: {exc}") from exc

    # ---------- سلوك بايثوني ----------

    def __len__(self) -> int:
        return len(self.keys())

    def __contains__(self, key: object) -> bool:
        return isinstance(key, str) and self.get(key, default=None) is not None

    def __iter__(self) -> Iterator[str]:
        return iter(self.keys())

    def __repr__(self) -> str:
        return f"Khazna({str(self._path)!r}, keys={len(self._data)})"

# -*- coding: utf-8 -*-
"""اختبارات الخزنة: السلوك العادي، الحدود، الأخطاء، والتخزين على الديسك."""

from __future__ import annotations

import json
import threading
from pathlib import Path

import pytest

from khazna import InvalidKeyError, InvalidTTLError, JsonValue, Khazna, StorageError

from .conftest import FakeClock


def test_set_then_get(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    store.set("name", "أحمد")
    assert store.get("name") == "أحمد"


def test_get_missing_returns_default(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    assert store.get("nope") is None
    assert store.get("nope", default="مش موجود") == "مش موجود"


def test_nested_json_values(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    value: dict[str, JsonValue] = {
        "user": {"name": "أحمد", "langs": ["python", "c#"]},
        "active": True,
    }
    store.set("profile", value)
    assert store.get("profile") == value


def test_ttl_expires(tmp_path: Path, clock: FakeClock) -> None:
    store = Khazna(tmp_path / "k.json", clock=clock)
    store.set("code", "1234", ttl=60)
    assert store.get("code") == "1234"

    clock.advance(59)
    assert store.get("code") == "1234"

    clock.advance(2)
    assert store.get("code") is None
    assert "code" not in store


def test_invalid_ttl_raises(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    with pytest.raises(InvalidTTLError):
        store.set("x", 1, ttl=0)
    with pytest.raises(InvalidTTLError):
        store.set("x", 1, ttl=-5)


@pytest.mark.parametrize("key", ["", "   "])
def test_invalid_key_raises(tmp_path: Path, key: str) -> None:
    store = Khazna(tmp_path / "k.json")
    with pytest.raises(InvalidKeyError):
        store.set(key, 1)


def test_delete(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    store.set("a", 1)
    assert store.delete("a") is True
    assert store.delete("a") is False
    assert store.get("a") is None


def test_persistence_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    first = Khazna(path)
    first.set("a", 1)
    first.set("b", {"x": [1, 2, 3]})

    second = Khazna(path)
    assert second.get("a") == 1
    assert second.get("b") == {"x": [1, 2, 3]}


def test_autosave_off_does_not_write(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    store = Khazna(path, autosave=False)
    store.set("a", 1)
    assert not path.exists()
    store.save()
    assert path.exists()


def test_file_is_readable_json_with_arabic(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    store = Khazna(path)
    store.set("مدينة", "سوهاج")
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["مدينة"]["value"] == "سوهاج"


def test_no_temp_file_left_behind(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    store = Khazna(path)
    store.set("a", 1)
    assert not (tmp_path / "k.json.tmp").exists()


def test_corrupt_file_raises_storage_error(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    path.write_text("{مش JSON", encoding="utf-8")
    with pytest.raises(StorageError):
        Khazna(path)


def test_json_list_file_raises_storage_error(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(StorageError):
        Khazna(path)


def test_len_contains_and_keys_ignore_expired(tmp_path: Path, clock: FakeClock) -> None:
    store = Khazna(tmp_path / "k.json", clock=clock)
    store.set("live", 1)
    store.set("dead", 2, ttl=10)
    clock.advance(11)

    assert store.keys() == ["live"]
    assert len(store) == 1
    assert "live" in store
    assert "dead" not in store


def test_purge_expired_counts(tmp_path: Path, clock: FakeClock) -> None:
    store = Khazna(tmp_path / "k.json", clock=clock)
    store.set("a", 1, ttl=5)
    store.set("b", 2, ttl=5)
    store.set("c", 3)
    clock.advance(6)
    assert store.purge_expired() == 2
    assert store.purge_expired() == 0
    assert store.stats() == {"total": 1, "live": 1, "expired": 0}


def test_stats_counts_expired_before_purge(tmp_path: Path, clock: FakeClock) -> None:
    store = Khazna(tmp_path / "k.json", autosave=False, clock=clock)
    store.set("a", 1, ttl=5)
    store.set("b", 2)
    clock.advance(10)
    assert store.stats() == {"total": 2, "live": 1, "expired": 1}


def test_threads_do_not_corrupt_the_store(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    store = Khazna(path)
    errors: list[BaseException] = []

    def worker(index: int) -> None:
        try:
            for i in range(25):
                store.set(f"k{index}-{i}", i)
                store.get(f"k{index}-{i}")
        except BaseException as exc:  # noqa: BLE001 - بنجمع أي خطأ من أي thread
            errors.append(exc)

    threads = [threading.Thread(target=worker, args=(n,)) for n in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    assert len(store) == 8 * 25
    assert json.loads(path.read_text(encoding="utf-8"))


def test_entry_with_wrong_shape_raises(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    path.write_text('{"a": 5}', encoding="utf-8")
    with pytest.raises(StorageError):
        Khazna(path)


def test_entry_with_wrong_expires_at_raises(tmp_path: Path) -> None:
    path = tmp_path / "k.json"
    path.write_text('{"a": {"value": 1, "expires_at": "بكرة"}}', encoding="utf-8")
    with pytest.raises(StorageError):
        Khazna(path)


def test_load_error_when_path_is_a_directory(tmp_path: Path) -> None:
    with pytest.raises(StorageError):
        Khazna(tmp_path)


def test_save_error_is_wrapped(tmp_path: Path) -> None:
    blocker = tmp_path / "blocked"
    blocker.write_text("أنا ملف مش فولدر", encoding="utf-8")
    store = Khazna(blocker / "k.json", autosave=False)
    with pytest.raises(StorageError):
        store.save()


def test_repr_shows_path_and_count(tmp_path: Path) -> None:
    store = Khazna(tmp_path / "k.json")
    store.set("a", 1)
    assert "keys=1" in repr(store)

# -*- coding: utf-8 -*-
"""اختبارات سطر الأوامر: بننده على main() مباشرة ونشوف المخرجات."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from khazna.cli import main, parse_value


def test_parse_value_reads_json_and_falls_back_to_text() -> None:
    assert parse_value("42") == 42
    assert parse_value("[1, 2]") == [1, 2]
    assert parse_value("سوهاج") == "سوهاج"


def test_set_get_list(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = str(tmp_path / "k.json")
    assert main(["-f", path, "set", "city", "سوهاج"]) == 0
    assert main(["-f", path, "set", "age", "26"]) == 0
    capsys.readouterr()  # بنفضّي مخرجات الحفظ عشان نشوف اللي بعدها بس

    assert main(["-f", path, "get", "age"]) == 0
    assert capsys.readouterr().out.strip() == "26"

    assert main(["-f", path, "list"]) == 0
    assert sorted(capsys.readouterr().out.split()) == ["age", "city"]


def test_get_missing_returns_1(tmp_path: Path) -> None:
    assert main(["-f", str(tmp_path / "k.json"), "get", "nope"]) == 1


def test_get_json_value_is_printed_as_json(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = str(tmp_path / "k.json")
    main(["-f", path, "set", "user", '{"name": "أحمد"}'])
    capsys.readouterr()
    assert main(["-f", path, "get", "user"]) == 0
    assert json.loads(capsys.readouterr().out)["name"] == "أحمد"


def test_delete(tmp_path: Path) -> None:
    path = str(tmp_path / "k.json")
    main(["-f", path, "set", "a", "1"])
    assert main(["-f", path, "del", "a"]) == 0
    assert main(["-f", path, "del", "a"]) == 1


def test_stats_prints_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = str(tmp_path / "k.json")
    main(["-f", path, "set", "a", "1"])
    capsys.readouterr()
    assert main(["-f", path, "stats"]) == 0
    assert json.loads(capsys.readouterr().out)["live"] == 1


def test_corrupt_file_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "k.json"
    path.write_text("{{{", encoding="utf-8")
    assert main(["-f", str(path), "list"]) == 2
    assert "خطأ" in capsys.readouterr().err

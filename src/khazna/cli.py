# -*- coding: utf-8 -*-
"""واجهة سطر أوامر صغيرة فوق الخزنة: khazna set / get / del / list / stats."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .errors import KhaznaError
from .store import Khazna


def parse_value(raw: str) -> Any:
    """لو القيمة رقم أو list أو object، بنقراها JSON. غير كده نص زي ما هو."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def cmd_set(store: Khazna, args: argparse.Namespace) -> int:
    store.set(args.key, parse_value(args.value), ttl=args.ttl)
    print(f"اتحفظ: {args.key}")
    return 0


def cmd_get(store: Khazna, args: argparse.Namespace) -> int:
    value = store.get(args.key)
    if value is None:
        print(f"مفيش مفتاح اسمه {args.key}", file=sys.stderr)
        return 1
    print(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))
    return 0


def cmd_delete(store: Khazna, args: argparse.Namespace) -> int:
    if store.delete(args.key):
        print(f"اتحذف: {args.key}")
        return 0
    print(f"مفيش مفتاح اسمه {args.key}", file=sys.stderr)
    return 1


def cmd_list(store: Khazna, args: argparse.Namespace) -> int:
    keys = store.keys()
    if not keys:
        print("الخزنة فاضية")
        return 0
    for key in keys:
        print(key)
    return 0


def cmd_stats(store: Khazna, args: argparse.Namespace) -> int:
    print(json.dumps(store.stats(), ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="khazna", description="مخزن مفتاح/قيمة على ملف JSON")
    parser.add_argument("-f", "--file", default="khazna.json", help="مسار ملف التخزين")
    sub = parser.add_subparsers(dest="command", required=True)

    p_set = sub.add_parser("set", help="احفظ قيمة")
    p_set.add_argument("key")
    p_set.add_argument("value")
    p_set.add_argument("--ttl", type=float, default=None, help="الصلاحية بالثواني")
    p_set.set_defaults(func=cmd_set)

    p_get = sub.add_parser("get", help="اطبع قيمة")
    p_get.add_argument("key")
    p_get.set_defaults(func=cmd_get)

    p_del = sub.add_parser("del", help="احذف مفتاح")
    p_del.add_argument("key")
    p_del.set_defaults(func=cmd_delete)

    p_list = sub.add_parser("list", help="اطبع كل المفاتيح")
    p_list.set_defaults(func=cmd_list)

    p_stats = sub.add_parser("stats", help="أرقام الخزنة")
    p_stats.set_defaults(func=cmd_stats)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        store = Khazna(args.file)
        return int(args.func(store, args))
    except KhaznaError as exc:
        print(f"خطأ: {exc}", file=sys.stderr)
        return 2

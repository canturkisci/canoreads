#!/usr/bin/env python3
"""Validate library-availability.json against library-availability.schema.json.

Strict structural gate for the weekly refresh: any failure must block the
page update. Exit 0 = valid, exit 1 = invalid (errors printed to stdout).
No third-party dependencies.
"""
import json, re, sys

BASE = "/home/hatch/workspace/your_files"
JSON_PATH = f"{BASE}/library-availability.json"
SCHEMA_PATH = f"{BASE}/library-availability.schema.json"

errors = []

def err(msg):
    errors.append(msg)

def check(cond, msg):
    if not cond:
        err(msg)

def main():
    try:
        data = json.load(open(JSON_PATH, encoding="utf-8"))
    except Exception as e:
        print(f"INVALID: cannot parse {JSON_PATH}: {e}")
        return 1
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    defs = schema["definitions"]

    check(isinstance(data, dict), "top level must be an object")
    for k in ("generated", "count", "books"):
        check(k in data, f"missing top-level key: {k}")
    check(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(data.get("generated", ""))) is not None,
          "generated must be YYYY-MM-DD")
    books = data.get("books", [])
    check(isinstance(books, list) and len(books) >= 1, "books must be a non-empty array")
    check(data.get("count") == len(books),
          f"count ({data.get('count')}) != len(books) ({len(books)})")

    seen = set()
    for i, b in enumerate(books):
        where = f"books[{i}]"
        check(isinstance(b, dict), f"{where} must be an object")
        if not isinstance(b, dict):
            continue
        for k in defs["book"]["required"]:
            check(k in b, f"{where} missing required field: {k}")
        n = b.get("num")
        check(isinstance(n, int) and n >= 1, f"{where}.num must be a positive int")
        if isinstance(n, int):
            check(n not in seen, f"duplicate num: {n}")
            seen.add(n)
        check(isinstance(b.get("title"), str) and b["title"].strip(), f"{where}.title must be non-empty")
        check(isinstance(b.get("author"), str) and b["author"].strip(), f"{where}.author must be non-empty")
        for svc in ("hoopla_ebook", "hoopla_audio"):
            v = b.get(svc, {})
            check(isinstance(v, dict) and v.get("status") in ("now", "no"),
                  f"{where}.{svc}.status must be 'now' or 'no'")
        for svc in ("libby_ebook", "libby_audio"):
            v = b.get(svc, {})
            check(isinstance(v, dict) and v.get("status") in ("now", "hold", "no"),
                  f"{where}.{svc}.status must be 'now', 'hold', or 'no'")
            w = v.get("wait")
            check(w is None or isinstance(w, str), f"{where}.{svc}.wait must be string or null")
        for c in ("cover", "cover_fallback"):
            v = b.get(c)
            check(v is None or (isinstance(v, str) and v.startswith("https://")),
                  f"{where}.{c} must be null or an https URL")

    if seen:
        check(seen == set(range(1, len(books) + 1)),
              f"num must be sequential 1..{len(books)}; got min={min(seen)} max={max(seen)}")

    if errors:
        print("INVALID:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"VALID: {len(books)} books, generated {data['generated']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())

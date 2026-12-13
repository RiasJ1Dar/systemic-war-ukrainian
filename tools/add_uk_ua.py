#!/usr/bin/env python3
"""Add the Ukrainian locale (uk_ua) to Systemic War localization files.

Usage:
    python tools/add_uk_ua.py <path to Noobz/localization> [--dry-run]

For every file in translation/ the script opens the file with the same relative path in your
localization folder and, for every entry whose "key" is in the translation, adds
{"id": "uk_ua", "translation": ..., "modificationDate": ...} to its "locales" list (or updates
an existing uk_ua locale). The new object copies the layout of the entry's last locale, and the
rest of the file is left byte-for-byte as it was: indentation, BOM, line endings and \\u escapes.

Python 3.8+, no third-party packages.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

LOCALE = "uk_ua"
HERE = Path(__file__).resolve().parent.parent / "translation"
BOM = b"\xef\xbb\xbf"
WS = " \t\r\n"
LIT = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|true|false|null")


class Node:
    """A parsed JSON value with its [start, end) span in the source text."""
    __slots__ = ("value", "start", "end", "items")

    def __init__(self, value, start, end, items=None):
        self.value, self.start, self.end, self.items = value, start, end, items


def skip(t, i):
    while i < len(t) and t[i] in WS:
        i += 1
    return i


def str_end(t, i):
    j = i + 1
    while True:
        if t[j] == "\\":
            j += 2
        elif t[j] == '"':
            return j + 1
        else:
            j += 1


def parse(t, i):
    """Parse a value at t[i]; objects keep {key: Node}, arrays keep [Node]."""
    c = t[i]
    if c == "{":
        items, j = {}, skip(t, i + 1)
        if t[j] != "}":
            while True:
                ke = str_end(t, j)
                key = json.loads(t[j:ke])
                j = skip(t, ke)
                assert t[j] == ":", f"':' expected at {j}"
                node = parse(t, skip(t, j + 1))
                items[key] = node
                j = skip(t, node.end)
                if t[j] == ",":
                    j = skip(t, j + 1)
                    continue
                assert t[j] == "}", f"',' or '}}' expected at {j}"
                break
        return Node(None, i, j + 1, items)
    if c == "[":
        items, j = [], skip(t, i + 1)
        if t[j] != "]":
            while True:
                node = parse(t, j)
                items.append(node)
                j = skip(t, node.end)
                if t[j] == ",":
                    j = skip(t, j + 1)
                    continue
                assert t[j] == "]", f"',' or ']' expected at {j}"
                break
        return Node(None, i, j + 1, items)
    if c == '"':
        j = str_end(t, i)
        return Node(json.loads(t[i:j]), i, j)
    m = LIT.match(t, i)
    assert m, f"unexpected {c!r} at {i}"
    return Node(json.loads(m.group()), i, m.end())


def text(node, key):
    sub = node.items.get(key) if isinstance(node.items, dict) else None
    return sub.value if sub is not None else None


def new_locale(t, last, uk, stamp):
    """Copy the text of the entry's last locale object, swapping id, translation and date."""
    s = t[last.start:last.end]
    reps = [(last.items["id"], json.dumps(LOCALE)),
            (last.items["translation"], json.dumps(uk, ensure_ascii=False))]
    if "modificationDate" in last.items:
        reps.append((last.items["modificationDate"], json.dumps(stamp)))
    for node, val in sorted(reps, key=lambda r: r[0].start, reverse=True):
        s = s[:node.start - last.start] + val + s[node.end - last.start:]
    return s


def patch_text(t, tr, stamp):
    root = parse(t, skip(t, 0))
    edits, added, updated, seen = [], 0, 0, set()
    for e in root.items["entries"].items:
        key = text(e, "key")
        if key not in tr:
            continue
        seen.add(key)
        locs = e.items.get("locales")
        if locs is None or not locs.items:
            continue
        mine = next((l for l in locs.items if text(l, "id") == LOCALE), None)
        if mine is not None:
            node = mine.items["translation"]
            if node.value != tr[key]:
                edits.append((node.start, node.end, json.dumps(tr[key], ensure_ascii=False)))
                updated += 1
            continue
        last = locs.items[-1]
        if len(locs.items) > 1:
            prev = locs.items[-2]
            sep = t[prev.end:last.start]                      # ",\r\n            "
        else:
            sep = "," + t[locs.start + 1:last.start]          # same indent as the first element
        edits.append((last.end, last.end, sep + new_locale(t, last, tr[key], stamp)))
        added += 1
    for s, e, v in sorted(edits, reverse=True):
        t = t[:s] + v + t[e:]
    json.loads(t)  # still valid JSON
    return t, added, updated, sorted(set(tr) - seen)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("localization", type=Path, help="folder with the game's localization JSON (Noobz/localization)")
    ap.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    a = ap.parse_args()
    if not a.localization.is_dir():
        sys.exit(f"Not a folder: {a.localization}")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H:%M:%SZ")
    tot_add = tot_upd = 0
    missing_files, missing_keys = [], {}
    for src in sorted(p for p in HERE.rglob("*") if p.is_file()):  # .json and .loc
        rel = src.relative_to(HERE)
        dst = a.localization / rel
        tr = json.loads(src.read_text(encoding="utf-8"))
        if not dst.exists():
            missing_files.append(str(rel))
            continue
        raw = dst.read_bytes()
        bom = raw.startswith(BOM)
        t = raw[len(BOM) if bom else 0:].decode("utf-8")
        out, added, updated, gone = patch_text(t, tr, stamp)
        if gone:
            missing_keys[str(rel)] = gone
        if out != t and not a.dry_run:
            dst.write_bytes((BOM if bom else b"") + out.encode("utf-8"))
        tot_add += added
        tot_upd += updated
        if added or updated:
            print(f"{rel}: +{added} uk_ua" + (f", {updated} updated" if updated else ""))
    print(f"\nDone{' (dry run)' if a.dry_run else ''}: {tot_add} added, {tot_upd} updated.")
    if missing_files:
        print(f"Files not found in your folder ({len(missing_files)}): {', '.join(missing_files)}")
    if missing_keys:
        n = sum(len(v) for v in missing_keys.values())
        print(f"Keys not found (removed or renamed in your build): {n}")
        for rel, keys in missing_keys.items():
            print(f"  {rel}: {', '.join(keys[:5])}{' …' if len(keys) > 5 else ''}")


if __name__ == "__main__":
    main()

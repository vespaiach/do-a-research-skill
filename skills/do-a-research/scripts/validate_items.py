#!/usr/bin/env python3
"""Check comparison item files against fields.json (see references/comparison.md).

    python3 validate_items.py researches/<slug>                 # every item
    python3 validate_items.py researches/<slug> --item cursor   # one item

The folder holds fields.json and items/<slug>.json. Exit 1 if anything is
wrong, including an item listed in fields.json that has no file, so a
researcher who wrote to the wrong path never "passes".

A field is filled when it has a real value (not null, empty or a placeholder
such as "unknown", "N/A", "TBD", "[uncertain]"). A filled field needs an
http(s) `source` and a `date`. A field that is not filled needs a `gap`
saying what was tried. Required fields count toward coverage; optional fields
(`"required": false`) only warn.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PLACEHOLDERS = {"", "unknown", "n/a", "na", "tbd", "none", "null", "-", "—", "?", "[uncertain]", "uncertain", "not found"}
DATE = re.compile(r"^(?:accessed\s+)?(?:19|20)\d{2}(?:-\d{2}(?:-\d{2})?)?$", re.I)
SLUG = re.compile(r"^[^\sA-Z/\\]+$")
CONFIDENCE = {"high", "medium", "low"}


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except FileNotFoundError:
        return None, "file not found"
    except json.JSONDecodeError as e:
        return None, f"invalid JSON: {e}"


def load_fields(folder: Path):
    """Return (items, fields, problems). fields: list of (name, category, required)."""
    data, err = load_json(folder / "fields.json")
    if err:
        return None, None, [f"fields.json: {err}"]
    problems = []
    items = data.get("items")
    if not isinstance(items, list) or not items:
        problems.append("fields.json: 'items' must be a non-empty list")
        items = []
    seen = set()
    for i, it in enumerate(items):
        if not isinstance(it, dict) or not it.get("name") or not it.get("slug"):
            problems.append(f"fields.json: items[{i}] needs 'name' and 'slug'")
            continue
        if not SLUG.match(str(it["slug"])):
            problems.append(f"fields.json: slug '{it['slug']}' must be lowercase with no spaces or slashes")
        if it["slug"] in seen:
            problems.append(f"fields.json: duplicate slug '{it['slug']}'")
        seen.add(it["slug"])
    fields, names = [], set()
    cats = data.get("categories")
    if not isinstance(cats, list) or not cats:
        problems.append("fields.json: 'categories' must be a non-empty list")
        cats = []
    for c in cats:
        if not isinstance(c, dict) or not c.get("name") or not isinstance(c.get("fields"), list):
            problems.append("fields.json: each category needs 'name' and a 'fields' list")
            continue
        for f in c["fields"]:
            if not isinstance(f, dict) or not f.get("name"):
                problems.append(f"fields.json: a field in '{c['name']}' has no 'name'")
                continue
            if f["name"] in names:
                problems.append(f"fields.json: duplicate field name '{f['name']}'")
            names.add(f["name"])
            fields.append((f["name"], c["name"], f.get("required", True) is not False))
    if not fields:
        problems.append("fields.json: no fields defined")
    return items, fields, problems


def is_filled(value):
    if value is None:
        return False
    if isinstance(value, str):
        return value.strip().lower() not in PLACEHOLDERS
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True  # numbers and booleans


def check_item(folder: Path, item, fields):
    errors, warnings = [], []
    path = folder / "items" / f"{item['slug']}.json"
    data, err = load_json(path)
    if err:
        return [f"{path.name}: {err}"], [], 0
    got = data.get("fields")
    if not isinstance(got, dict):
        return [f"{path.name}: needs a 'fields' object"], [], 0
    filled_required = 0
    for name, _cat, required in fields:
        report = errors if required else warnings
        entry = got.get(name)
        if entry is None:
            report.append(f"{name}: missing")
            continue
        if not isinstance(entry, dict):
            report.append(f"{name}: must be an object with 'value' and 'source' (or 'gap')")
            continue
        if is_filled(entry.get("value")):
            src = str(entry.get("source") or "")
            if not src.startswith(("http://", "https://")):
                report.append(f"{name}: filled but no http(s) 'source'")
            date = str(entry.get("date") or "").strip()
            if not DATE.match(date):
                report.append(f"{name}: filled but 'date' is not YYYY[-MM[-DD]] or 'accessed YYYY-MM-DD'")
            conf = entry.get("confidence")
            if conf is not None and conf not in CONFIDENCE:
                warnings.append(f"{name}: confidence should be high, medium or low")
            if required and src.startswith(("http://", "https://")) and DATE.match(date):
                filled_required += 1
        else:
            if not str(entry.get("gap") or "").strip():
                report.append(f"{name}: not filled and no 'gap' saying what was tried")
    known = {n for n, _, _ in fields}
    extra = sorted(set(got) - known)
    if extra:
        warnings.append("fields not in fields.json: " + ", ".join(extra))
    return errors, warnings, filled_required


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validate comparison item files against fields.json.")
    ap.add_argument("folder", help="research folder holding fields.json and items/")
    ap.add_argument("--item", help="check only this item slug")
    ap.add_argument("--quiet", "-q", action="store_true", help="summary lines only")
    args = ap.parse_args(argv)
    folder = Path(args.folder)

    items, fields, problems = load_fields(folder)
    if problems:
        for p in problems:
            print(f"[ERROR] {p}")
        return 1
    if args.item:
        items = [i for i in items if i["slug"] == args.item]
        if not items:
            print(f"[ERROR] '{args.item}' is not an item slug in fields.json")
            return 1

    required_total = sum(1 for _, _, r in fields if r)
    failed = 0
    coverage = []
    for item in items:
        errors, warnings, filled = check_item(folder, item, fields)
        pct = 100.0 * filled / required_total if required_total else 100.0
        coverage.append(pct)
        status = "FAIL" if errors else "PASS"
        failed += bool(errors)
        print(f"[{status}] {item['slug']}: {filled}/{required_total} required fields filled ({pct:.0f}%)")
        if not args.quiet:
            for e in errors:
                print(f"   error: {e}")
            for w in warnings:
                print(f"   warn:  {w}")
    avg = sum(coverage) / len(coverage) if coverage else 0.0
    print(f"\n{len(items) - failed}/{len(items)} items pass · average coverage {avg:.0f}%")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

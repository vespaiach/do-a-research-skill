#!/usr/bin/env python3
"""Build table.md from fields.json and items/*.json (see references/comparison.md).

    python3 build_table.py researches/<slug> --columns individual_price,first_release,company

Writes researches/<slug>/table.md (or --out): a summary table with the chosen
columns, then every item's fields by category. Every value links to its
source; low confidence and recorded conflicts are marked; gaps show as
"Not found". The output depends only on the input files, so running it twice
gives the same table.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_items import is_filled, load_fields, load_json  # noqa: E402


def fmt(value):
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, list):
        return "; ".join(fmt(v) for v in value)
    if isinstance(value, dict):
        return "; ".join(f"{k}: {fmt(v)}" for k, v in value.items())
    return str(value)


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def marks(entry):
    out = []
    if entry.get("confidence") == "low":
        out.append("low confidence")
    if entry.get("conflict"):
        out.append("disputed")
    return f" *({', '.join(out)})*" if out else ""


def short_value(entry):
    if not isinstance(entry, dict) or not is_filled(entry.get("value")):
        return "—"
    text = cell(fmt(entry["value"]))
    if len(text) > 60:
        text = text[:57].rstrip() + "..."
    src = entry.get("source")
    linked = f"[{text}]({src})" if src else text
    return linked + marks(entry)


def detail_line(label, entry):
    if not isinstance(entry, dict):
        return f"- **{label}**: No data"
    if not is_filled(entry.get("value")):
        gap = entry.get("gap") or "no reason given"
        return f"- **{label}**: Not found. {gap}"
    line = f"- **{label}**: {fmt(entry['value'])}"
    src, date = entry.get("source"), entry.get("date")
    ref = ", ".join(x for x in [f"[source]({src})" if src else "", str(date) if date else ""] if x)
    if ref:
        line += f" ({ref})"
    line += marks(entry)
    if entry.get("note"):
        line += f". {entry['note']}"
    if entry.get("conflict"):
        line += f"\n  - Conflict: {entry['conflict']}"
    return line


def build(folder: Path, columns):
    data, _ = load_json(folder / "fields.json")
    items, fields, problems = load_fields(folder)
    if problems:
        raise SystemExit("\n".join(f"[ERROR] {p}" for p in problems))
    names = [n for n, _, _ in fields]
    labels = {}
    for c in data["categories"]:
        for f in c["fields"]:
            labels[f["name"]] = f.get("label") or f["name"].replace("_", " ").capitalize()
    if not columns:
        columns = [n for n, _, r in fields if r][:4]
    unknown = [c for c in columns if c not in names]
    if unknown:
        raise SystemExit(f"[ERROR] unknown column(s): {', '.join(unknown)}. Fields: {', '.join(names)}")

    loaded = []
    for it in items:
        d, err = load_json(folder / "items" / f"{it['slug']}.json")
        loaded.append((it, (d or {}).get("fields", {}) if not err else None, (d or {}).get("researched")))

    lines = [f"# {data.get('topic', 'Comparison')}", ""]
    meta = [f"{len(items)} items", f"{len(fields)} fields"]
    if data.get("as_of"):
        meta.insert(0, f"Data as of {data['as_of']}")
    lines += [" · ".join(meta), "", "## At a glance", ""]
    lines.append("| # | Item | " + " | ".join(labels[c] for c in columns) + " |")
    lines.append("|---|---|" + "---|" * len(columns))
    for i, (it, got, _) in enumerate(loaded, 1):
        row = [str(i), cell(it["name"])]
        row += ["No data"] * len(columns) if got is None else [short_value(got.get(c)) for c in columns]
        lines.append("| " + " | ".join(row) + " |")
    lines += ["", "Each value links to its source. — means not found; see the item's details.", "", "## Details by item", ""]

    for i, (it, got, researched) in enumerate(loaded, 1):
        lines.append(f"### {i}. {it['name']}")
        lines.append("")
        if it.get("about"):
            lines += [it["about"], ""]
        if got is None:
            lines += ["No data file yet.", ""]
            continue
        if researched:
            lines += [f"Researched {researched}.", ""]
        for c in data["categories"]:
            lines.append(f"**{c['name']}**")
            lines.append("")
            for f in c["fields"]:
                lines.append(detail_line(labels[f["name"]], got.get(f["name"])))
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build table.md from a comparison folder.")
    ap.add_argument("folder")
    ap.add_argument("--columns", default="", help="comma-separated field names for the summary table")
    ap.add_argument("--out", help="output path (default: <folder>/table.md)")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    columns = [c.strip() for c in args.columns.split(",") if c.strip()]
    text = build(folder, columns)
    out = Path(args.out) if args.out else folder / "table.md"
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

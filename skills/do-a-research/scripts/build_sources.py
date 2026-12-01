#!/usr/bin/env python3
"""List every source in a research folder, and where each one is cited.

    python3 build_sources.py researches/<slug>             # writes researches/<slug>/sources.md
    python3 build_sources.py researches/<slug> --out x.md

Reads notes/*.md and items/*.json. Each source appears once (URLs are compared
without #fragments, trailing slashes or case), with its title, the dates
recorded for it, whether it was used as [primary] or [secondary], and the
files that cite it. Primary sources come first, then the most cited. The
output depends only on the input files.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_notes import LINK, PAREN, TAG, YEAR, bullets, sections  # noqa: E402


def norm(url):
    return url.split("#", 1)[0].rstrip("/").lower()


def domain(url):
    host = urlsplit(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


class Sources:
    def __init__(self):
        self.by_url = {}

    def add(self, url, title, date, kind, cited_in):
        key = norm(url)
        s = self.by_url.setdefault(key, {"url": url, "title": "", "dates": set(), "kinds": set(), "files": set(), "count": 0})
        if title and not s["title"]:
            s["title"] = title
        if date:
            s["dates"].add(date)
        if kind:
            s["kinds"].add(kind)
        s["files"].add(cited_in)
        s["count"] += 1

    def rows(self):
        def order(s):
            return (0 if "primary" in s["kinds"] else 1, -s["count"], s["url"].lower())
        return sorted(self.by_url.values(), key=order)


def dates_in(line):
    plain = LINK.sub("", line)
    found = []
    for group in PAREN.findall(plain):
        m = re.search(r"(accessed\s+)?" + YEAR.pattern, group, re.I)
        if m:
            found.append(m.group(0))
    return found


def read_notes(folder: Path, sources: Sources):
    for path in sorted((folder / "notes").glob("*.md")):
        secs = sections(path.read_text(encoding="utf-8"))
        for body in secs.values():
            for line in bullets(body):
                links = list(LINK.finditer(line))
                if not links:
                    continue
                for i, m in enumerate(links):
                    # The date and tag that belong to a link are the ones
                    # written after it and before the next link.
                    end = links[i + 1].start() if i + 1 < len(links) else len(line)
                    tail = line[m.end():end]
                    dates = dates_in(tail)
                    tags = [t.lower() for t in TAG.findall(tail)]
                    title = re.match(r"\[([^\]]+)\]", m.group(0)).group(1)
                    sources.add(m.group(1), title, dates[0] if dates else "",
                                tags[0] if tags else "", f"notes/{path.name}")


def read_items(folder: Path, sources: Sources):
    for path in sorted((folder / "items").glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for name, entry in (data.get("fields") or {}).items():
            if isinstance(entry, dict) and str(entry.get("source", "")).startswith(("http://", "https://")):
                sources.add(entry["source"], "", str(entry.get("date") or ""), "", f"items/{path.name}")


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render(folder: Path, sources: Sources):
    rows = sources.rows()
    primary = sum(1 for s in rows if "primary" in s["kinds"])
    domains = len({domain(s["url"]) for s in rows})
    lines = [
        f"# Sources: {folder.name}",
        "",
        f"{len(rows)} sources · {primary} used as primary · {domains} sites",
        "",
        "| # | Source | Site | Date | Used as | Cited in |",
        "|---|---|---|---|---|---|",
    ]
    for i, s in enumerate(rows, 1):
        title = s["title"] or domain(s["url"])
        used = ", ".join(sorted(s["kinds"])) or "—"
        dates = ", ".join(sorted(s["dates"])) or "—"
        files = ", ".join(sorted(s["files"]))
        lines.append(f"| {i} | [{cell(title)}]({s['url']}) | {domain(s['url'])} | {cell(dates)} | {used} | {cell(files)} |")
    return "\n".join(lines) + "\n"


def build(folder: Path):
    sources = Sources()
    read_notes(folder, sources)
    read_items(folder, sources)
    return render(folder, sources), len(sources.by_url)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build sources.md for a research folder.")
    ap.add_argument("folder")
    ap.add_argument("--out", help="output path (default: <folder>/sources.md)")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    if not (folder / "notes").is_dir() and not (folder / "items").is_dir():
        print(f"[ERROR] no notes/ or items/ in {folder}")
        return 1
    text, n = build(folder)
    if n == 0:
        print("[ERROR] no sources found")
        return 1
    out = Path(args.out) if args.out else folder / "sources.md"
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out} ({n} sources)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check an article's links against the research pack it was written from.

The skill itself writes no article. Run this after one is written from the
pack, by a person or a writing skill:

    python3 check_citations.py content/posts/my-post/index.md researches/my-post

Errors (exit 1):
  - the article links an http(s) URL that appears in no note, item file,
    table, pack or brief in the research folder (a source nobody recorded)
  - the article has no http(s) links at all
Reported, not errors:
  - [VERIFY: ...] and [NEEDS: ...] markers left in the article
  - paragraphs that contain a number but no link (possible unsourced figures)

Links to the site's own pages (relative links) are ignored. plan.md is not
counted as a source.
"""
import re
import sys
from pathlib import Path

URL = re.compile(r"https?://[^\s)\]>\"'`]+")
MARKER = re.compile(r"\[(VERIFY|NEEDS):\s*([^\]]*)\]")
SKIP_SOURCES = {"plan.md"}


def norm(url):
    url = url.rstrip(".,;:!?*_")
    url = url.split("#", 1)[0]
    return url.rstrip("/").lower()


def known_urls(folder: Path, draft: Path):
    urls = set()
    for p in folder.rglob("*"):
        if not p.is_file() or p.suffix not in {".md", ".json"}:
            continue
        if p.name in SKIP_SOURCES or p.resolve() == draft.resolve():
            continue
        urls.update(norm(u) for u in URL.findall(p.read_text(encoding="utf-8")))
    return urls


def body_paragraphs(text):
    """Paragraphs outside front matter, code blocks and headings."""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for para in re.split(r"\n\s*\n", text):
        lines = [l for l in para.strip().splitlines() if l.strip() and not l.lstrip().startswith("#")]
        if lines:
            yield " ".join(l.strip() for l in lines)


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    draft, folder = Path(argv[1]), Path(argv[2])
    if not draft.is_file():
        print(f"[ERROR] article not found: {draft}")
        return 1
    if not folder.is_dir():
        print(f"[ERROR] research folder not found: {folder}")
        return 1

    text = draft.read_text(encoding="utf-8")
    known = known_urls(folder, draft)
    cited = []
    for u in URL.findall(text):
        if norm(u) not in [norm(c) for c in cited]:
            cited.append(u)
    unknown = [u for u in cited if norm(u) not in known]

    no_link = []
    for para in body_paragraphs(text):
        if para.startswith("|") or URL.search(para) or MARKER.search(para):
            continue
        if re.search(r"\b(?:19|20)\d{2}\b|\d+(?:\.\d+)?\s*(?:%|ms|x\b|gb|mb|usd|\$)|\$\s*\d", para, re.I):
            no_link.append(para[:90] + ("..." if len(para) > 90 else ""))

    markers = MARKER.findall(text)
    ok = cited and not unknown
    print(f"[{'PASS' if ok else 'FAIL'}] {draft}")
    print(f"   {len(cited)} distinct sources cited · {len(known)} sources in research")
    if not cited:
        print("   error: the article cites no sources")
    for u in unknown:
        print(f"   error: not in the research: {u}")
    for kind, what in markers:
        print(f"   marker: [{kind}: {what.strip()}]")
    for p in no_link:
        print(f"   check: number with no link: {p}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

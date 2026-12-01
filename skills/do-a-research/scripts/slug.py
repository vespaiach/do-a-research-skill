#!/usr/bin/env python3
"""Turn a title or item name into a file-safe slug.

    python3 slug.py "C++ vs Rust: memory safety"   ->  c-plus-plus-vs-rust-memory-safety

Lowercase, words joined by hyphens. Letters from any script are kept
(Vietnamese, Chinese, ...). "+" and "#" become words so "C", "C++" and "C#"
get different slugs. A name with no letters or digits gets a short hash.
"""
import hashlib
import re
import sys
import unicodedata

MAX_LEN = 60


def slugify(text: str) -> str:
    t = unicodedata.normalize("NFKC", text).strip().lower()
    t = t.replace("++", " plus plus ").replace("+", " plus ").replace("#", " sharp ").replace("&", " and ")
    t = re.sub(r"[\W_]+", "-", t)
    t = re.sub(r"-{2,}", "-", t).strip("-")
    if not t:
        return "item-" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]
    return t[:MAX_LEN].rstrip("-")


def main(argv):
    if len(argv) < 2:
        print("usage: slug.py <text> [<text> ...]", file=sys.stderr)
        return 2
    for text in argv[1:]:
        print(slugify(text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

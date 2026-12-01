#!/usr/bin/env python3
"""Check research notes against the format in references/researcher.md.

    python3 check_notes.py researches/<slug>/notes            # a folder of .md notes
    python3 check_notes.py researches/<slug>/notes/pricing.md  # one or more files

Errors (exit 1):
  - no "# " title, or no "Researched: YYYY-MM-DD" line
  - a missing "## Takeaway", "## Findings" or "## Gaps" section, or an empty Takeaway
  - no findings at all
  - a line in Findings, Explain it, Examples, Misconceptions or Quotes with no
    http(s) link, or with no date in parentheses (YYYY, YYYY-MM, YYYY-MM-DD or
    "accessed YYYY-MM-DD"; a date inside a URL doesn't count)
  - a line in Further reading with no link
  - template placeholders left in the file, such as "{Source title}"
Warnings (exit 0): a finding, example or misconception with no
[primary]/[secondary] tag; no [primary] finding in the file; fewer than 5
findings; a quote longer than 30 words; [unverified] findings.
"""
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]+\]\((https?://[^)\s]+)\)")
PAREN = re.compile(r"\(([^()]*)\)")
YEAR = re.compile(r"\b(?:19|20)\d{2}(?:-\d{2}(?:-\d{2})?)?\b")
RESEARCHED = re.compile(r"^Researched:\s*\d{4}-\d{2}-\d{2}\s*$", re.M | re.I)
PLACEHOLDER = re.compile(r"\{(?:Source|Fact|Claim|Sub-question|URL|YYYY|One |Two or three|What |First step|Next step|A real case|belief|one short)[^}]*\}")
TAG = re.compile(r"\[(primary|secondary)\]", re.I)
QUOTE = re.compile(r"[\"“]([^\"”]+)[\"”]")

REQUIRED = ("takeaway", "findings", "gaps")
NEEDS_LINK_AND_DATE = ("findings", "explain it", "examples", "misconceptions", "quotes")
NEEDS_TAG = ("findings", "examples", "misconceptions")
MIN_FINDINGS = 5


def has_date(line):
    """True if a (...) group outside the links holds a year or date."""
    plain = LINK.sub("", line)
    return any(YEAR.search(g) for g in PAREN.findall(plain))


def sections(text):
    """Map lower-cased '## ' headings to their body text, ignoring fenced code."""
    out, current, buf, fenced = {}, None, [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if current is not None:
                out[current] = "\n".join(buf).strip()
            current, buf = m.group(1).strip().lower(), []
        elif current is not None:
            buf.append(line)
    if current is not None:
        out[current] = "\n".join(buf).strip()
    return out


def bullets(body):
    """Bulleted or numbered items, with indented continuation lines joined on.
    Lines inside fenced code blocks are skipped."""
    items, fenced = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        if re.match(r"^\s?(?:[-*]|\d+[.)])\s+", line):
            items.append(re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", line).strip())
        elif items and line.startswith(("  ", "\t")) and line.strip():
            items[-1] += " " + line.strip()
    return items


def short(text, n=70):
    return text if len(text) <= n else text[:n] + "..."


def check_file(path: Path):
    errors, warnings = [], []
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+\S", text, re.M):
        errors.append("no '# ' title")
    if not RESEARCHED.search(text):
        errors.append("no 'Researched: YYYY-MM-DD' line")
    m = PLACEHOLDER.search(text)
    if m:
        errors.append("template placeholder left in file: " + m.group(0))

    secs = sections(text)
    for name in REQUIRED:
        if name not in secs:
            errors.append(f"missing '## {name.capitalize()}' section")
    if "takeaway" in secs and not secs["takeaway"]:
        errors.append("Takeaway is empty")

    counts = {}
    primary = unverified = 0
    for name in NEEDS_LINK_AND_DATE:
        items = bullets(secs.get(name, ""))
        counts[name] = len(items)
        label = name.capitalize()
        for i, item in enumerate(items, 1):
            if not LINK.search(item):
                errors.append(f"{label} {i} has no http(s) link: {short(item)}")
            if not has_date(item):
                errors.append(f"{label} {i} has no date in parentheses: {short(item)}")
            tags = [t.lower() for t in TAG.findall(item)]
            if name in NEEDS_TAG and not tags:
                warnings.append(f"{label} {i} has no [primary]/[secondary] tag")
            if name == "findings" and "primary" in tags:
                primary += 1
            if "[unverified]" in item.lower():
                unverified += 1
            if name == "quotes":
                for q in QUOTE.findall(item):
                    if len(q.split()) > 30:
                        warnings.append(f"Quote {i} is {len(q.split())} words; keep quotes to one short sentence")

    for i, item in enumerate(bullets(secs.get("further reading", "")), 1):
        if not LINK.search(item):
            errors.append(f"Further reading {i} has no http(s) link: {short(item)}")

    findings = counts.get("findings", 0)
    if "findings" in secs and findings == 0:
        errors.append("no findings")
    if findings and primary == 0:
        warnings.append("no [primary] finding")
    if 0 < findings < MIN_FINDINGS:
        warnings.append(f"only {findings} finding(s); collect more")
    if unverified:
        warnings.append(f"{unverified} item(s) marked [unverified]")

    gaps = [g for g in bullets(secs.get("gaps", "")) if g.lower().rstrip(".") != "none"]
    collected = sum(counts.values())
    return errors, warnings, collected, len(gaps)


def collect(args):
    files = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            files.extend(sorted(p.glob("*.md")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"[ERROR] not found: {a}")
            return None
    return files


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    files = collect(argv[1:])
    if files is None:
        return 1
    if not files:
        print("[ERROR] no .md notes found")
        return 1
    failed = total_items = total_gaps = 0
    for f in files:
        errors, warnings, n, g = check_file(f)
        total_items += n
        total_gaps += g
        failed += bool(errors)
        print(f"[{'FAIL' if errors else 'PASS'}] {f.name}: {n} sourced items, {g} gaps")
        for e in errors:
            print(f"   error: {e}")
        for w in warnings:
            print(f"   warn:  {w}")
    print(f"\n{len(files) - failed}/{len(files)} files pass · {total_items} sourced items · {total_gaps} gaps")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

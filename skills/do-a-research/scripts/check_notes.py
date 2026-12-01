#!/usr/bin/env python3
"""Check research notes against the format in references/researcher.md.

    python3 check_notes.py research/<slug>/notes            # a folder of .md notes
    python3 check_notes.py research/<slug>/notes/pricing.md  # one or more files

Errors (exit 1):
  - no "# " title, or no "Researched: YYYY-MM-DD" line
  - a missing "## Takeaway", "## Findings" or "## Gaps" section, or an empty Takeaway
  - no findings at all
  - a finding with no http(s) link, or with no date in parentheses
    (YYYY, YYYY-MM, YYYY-MM-DD, or "accessed YYYY-MM-DD")
  - template placeholders left in the file, such as "{Source title}"
Warnings (exit 0): no [primary]/[secondary] tag on a finding, no [primary]
finding in the file, fewer than 3 findings, no "## Inferences" section.
"""
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]+\]\((https?://[^)\s]+)\)")
PAREN = re.compile(r"\(([^()]*)\)")
YEAR = re.compile(r"\b(?:19|20)\d{2}(?:-\d{2}(?:-\d{2})?)?\b")
RESEARCHED = re.compile(r"^Researched:\s*\d{4}-\d{2}-\d{2}\s*$", re.M | re.I)
PLACEHOLDER = re.compile(r"\{(?:Source|Fact|Claim|Sub-question|URL|YYYY|One or two|What)[^}]*\}")
TAG = re.compile(r"\[(primary|secondary)\]", re.I)
REQUIRED = ("takeaway", "findings", "gaps")


def has_date(finding):
    """True if a (...) group outside the links holds a year or date."""
    plain = LINK.sub("", finding)
    return any(YEAR.search(g) for g in PAREN.findall(plain))


def sections(text):
    """Map lower-cased '## ' headings to their body text."""
    out, current, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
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
    """Bullet items, with indented continuation lines joined on."""
    items = []
    for line in body.splitlines():
        if re.match(r"^\s{0,1}[-*]\s+", line):
            items.append(re.sub(r"^\s*[-*]\s+", "", line).strip())
        elif items and line.startswith(("  ", "\t")) and line.strip():
            items[-1] += " " + line.strip()
    return items


def check_file(path: Path):
    errors, warnings = [], []
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+\S", text, re.M):
        errors.append("no '# ' title")
    if not RESEARCHED.search(text):
        errors.append("no 'Researched: YYYY-MM-DD' line")
    if PLACEHOLDER.search(text):
        errors.append("template placeholder left in file: " + PLACEHOLDER.search(text).group(0))

    secs = sections(text)
    for name in REQUIRED:
        if name not in secs:
            errors.append(f"missing '## {name.capitalize()}' section")
    if "inferences" not in secs:
        warnings.append("no '## Inferences' section")
    if "takeaway" in secs and not secs["takeaway"]:
        errors.append("Takeaway is empty")

    findings = bullets(secs.get("findings", ""))
    if "findings" in secs and not findings:
        errors.append("no findings")
    primary = 0
    for i, f in enumerate(findings, 1):
        short = (f[:70] + "...") if len(f) > 70 else f
        if not LINK.search(f):
            errors.append(f"finding {i} has no http(s) link: {short}")
        if not has_date(f):
            errors.append(f"finding {i} has no date in parentheses: {short}")
        tags = TAG.findall(f)
        if not tags:
            warnings.append(f"finding {i} has no [primary]/[secondary] tag")
        if any(t.lower() == "primary" for t in tags):
            primary += 1
    if findings and primary == 0:
        warnings.append("no [primary] finding")
    if 0 < len(findings) < 3:
        warnings.append(f"only {len(findings)} finding(s)")

    gaps = [g for g in bullets(secs.get("gaps", "")) if g.lower().rstrip(".") != "none"]
    return errors, warnings, len(findings), len(gaps)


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
    failed = 0
    total_findings = total_gaps = 0
    for f in files:
        errors, warnings, n, g = check_file(f)
        total_findings += n
        total_gaps += g
        status = "FAIL" if errors else "PASS"
        failed += bool(errors)
        print(f"[{status}] {f.name}: {n} findings, {g} gaps")
        for e in errors:
            print(f"   error: {e}")
        for w in warnings:
            print(f"   warn:  {w}")
    print(f"\n{len(files) - failed}/{len(files)} files pass · {total_findings} findings · {total_gaps} gaps")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

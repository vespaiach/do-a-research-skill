#!/usr/bin/env python3
"""Tests for skills/do-a-research/scripts. Run: python3 -m unittest discover tests"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "do-a-research" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import build_sources  # noqa: E402
import build_table  # noqa: E402
import check_citations  # noqa: E402
import check_notes  # noqa: E402
import slug  # noqa: E402
import validate_items  # noqa: E402

GOOD_NOTE = """# How does X cache work?

Researched: 2026-11-30

## Takeaway

X caches responses for 60 seconds by default.

## Findings

- Default TTL is 60 s — [X docs: caching](https://x.dev/docs/cache) (accessed 2026-11-30; v3.2) [primary]
- TTL became configurable in v3.0 — [X changelog](https://x.dev/changelog#v3) (2025-04-02) [primary]
- Teams report stale reads under load — [Acme blog](https://acme.example/blog/x-cache) (2026-01-10) [secondary];
  contradicted by [X issue 12](https://github.com/x/x/issues/12) (2026-02-01) [primary]. The issue is newer.

## Explain it

1. A request misses the cache and goes to the origin — [X docs: caching](https://x.dev/docs/cache/) (accessed 2026-11-30)
2. The response is stored for the TTL — [X docs: caching](https://x.dev/docs/cache) (accessed 2026-11-30)

## Ran it

1. `x cache stats` on X 3.2, Ubuntu 24.04:
   ```
   - hits: 10
   ## not a heading
   ```

## Quotes

- "Caching is a trade between speed and truth." — Jane Doe, X maintainer, [X blog](https://x.dev/blog/why) (2025-05-01)

## Inferences

- Short-lived data should set its own TTL.

## Gaps

- No published benchmark of cache hit rates.

## Further reading

- [X caching guide](https://x.dev/guide/cache): the full model with diagrams
"""


def run(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = fn(*args)
    return code, buf.getvalue()


class TestSlug(unittest.TestCase):
    def test_distinct_and_unicode(self):
        self.assertEqual(slug.slugify("C++ vs Rust"), "c-plus-plus-vs-rust")
        self.assertNotEqual(slug.slugify("C"), slug.slugify("C#"))
        self.assertEqual(slug.slugify("Lục bát"), "lục-bát")
        self.assertEqual(slug.slugify("人工智能"), "人工智能")

    def test_never_empty(self):
        self.assertTrue(slug.slugify("!!!").startswith("item-"))


class TestCheckNotes(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())

    def write(self, name, text):
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_good_note_passes(self):
        self.write("cache.md", GOOD_NOTE)
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 0, out)
        self.assertIn("6 sourced items", out)  # 3 findings, 2 steps, 1 quote; code block ignored
        self.assertIn("only 3 finding(s)", out)

    def test_finding_without_link_fails(self):
        self.write("bad.md", GOOD_NOTE.replace("[X docs: caching](https://x.dev/docs/cache)", "the docs"))
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("no http(s) link", out)

    def test_date_inside_url_does_not_count(self):
        note = GOOD_NOTE.replace("(accessed 2026-11-30; v3.2)", "").replace(
            "https://x.dev/docs/cache", "https://x.dev/2024-05/cache")
        self.write("bad.md", note)
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("no date", out)

    def test_missing_section_and_placeholder_fail(self):
        self.write("bad.md", GOOD_NOTE.replace("## Gaps", "## Other") + "\n- {Source title}\n")
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("missing '## Gaps'", out)
        self.assertIn("placeholder", out)

    def test_explain_step_without_source_fails(self):
        self.write("bad.md", GOOD_NOTE.replace(
            "2. The response is stored for the TTL — [X docs: caching](https://x.dev/docs/cache) (accessed 2026-11-30)",
            "2. The response is stored for the TTL"))
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("Explain it 2 has no http(s) link", out)

    def test_further_reading_needs_link_and_long_quote_warns(self):
        long_quote = " ".join(["word"] * 35)
        note = GOOD_NOTE.replace("[X caching guide](https://x.dev/guide/cache): the full model", "X caching guide: the full model")
        note = note.replace("Caching is a trade between speed and truth.", long_quote)
        self.write("bad.md", note)
        code, out = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("Further reading 1 has no http(s) link", out)
        self.assertIn("Quote 1 is 35 words", out)

    def test_empty_folder_fails(self):
        code, _ = run(check_notes.main, ["x", str(self.dir)])
        self.assertEqual(code, 1)


def make_comparison(folder: Path):
    (folder / "items").mkdir(parents=True)
    (folder / "fields.json").write_text(json.dumps({
        "topic": "Test tools",
        "as_of": "2026-11-30",
        "items": [{"name": "Alpha", "slug": "alpha"}, {"name": "Beta | Two", "slug": "beta"}],
        "categories": [
            {"name": "Basics", "fields": [
                {"name": "company", "description": "Maker"},
                {"name": "price", "description": "USD/month"}]},
            {"name": "Extra", "fields": [{"name": "notes", "required": False}]},
        ],
    }), encoding="utf-8")


def write_item(folder, slug_, fields):
    (folder / "items" / f"{slug_}.json").write_text(
        json.dumps({"name": slug_, "researched": "2026-11-30", "fields": fields}), encoding="utf-8")


FULL = {
    "company": {"value": "Acme", "source": "https://acme.example/about", "date": "accessed 2026-11-30"},
    "price": {"value": 10, "source": "https://acme.example/pricing", "date": "2026-11", "confidence": "low",
              "conflict": "Old page says 12"},
    "notes": {"value": None, "gap": "Nothing found"},
}


class TestValidateItems(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        make_comparison(self.dir)

    def test_all_good(self):
        write_item(self.dir, "alpha", FULL)
        write_item(self.dir, "beta", FULL)
        code, out = run(validate_items.main, [str(self.dir)])
        self.assertEqual(code, 0, out)
        self.assertIn("2/2 items pass", out)

    def test_missing_item_file_fails(self):
        write_item(self.dir, "alpha", FULL)
        code, out = run(validate_items.main, [str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("file not found", out)

    def test_placeholder_and_empty_values_are_not_filled(self):
        bad = dict(FULL)
        bad["company"] = {"value": "[uncertain]", "source": "https://a.example", "date": "2026"}
        bad["price"] = {"value": ""}
        write_item(self.dir, "alpha", bad)
        code, out = run(validate_items.main, [str(self.dir), "--item", "alpha"])
        self.assertEqual(code, 1)
        self.assertIn("company: not filled and no 'gap'", out)
        self.assertIn("0/2 required fields filled", out)

    def test_filled_value_needs_source_and_date(self):
        bad = dict(FULL)
        bad["company"] = {"value": "Acme"}
        write_item(self.dir, "alpha", bad)
        code, out = run(validate_items.main, [str(self.dir), "--item", "alpha"])
        self.assertEqual(code, 1)
        self.assertIn("no http(s) 'source'", out)
        self.assertIn("'date'", out)

    def test_new_field_makes_old_items_fail(self):
        write_item(self.dir, "alpha", FULL)
        data = json.loads((self.dir / "fields.json").read_text())
        data["categories"][0]["fields"].append({"name": "license"})
        (self.dir / "fields.json").write_text(json.dumps(data))
        code, out = run(validate_items.main, [str(self.dir), "--item", "alpha"])
        self.assertEqual(code, 1)
        self.assertIn("license: missing", out)

    def test_bad_fields_json_fails(self):
        (self.dir / "fields.json").write_text(json.dumps({"items": [], "categories": []}))
        code, out = run(validate_items.main, [str(self.dir)])
        self.assertEqual(code, 1)


class TestBuildTable(unittest.TestCase):
    def test_table_is_deterministic_and_linked(self):
        d = Path(tempfile.mkdtemp())
        make_comparison(d)
        write_item(d, "alpha", FULL)  # beta has no file
        a = build_table.build(d, ["price", "company"])
        b = build_table.build(d, ["price", "company"])
        self.assertEqual(a, b)
        self.assertIn("[10](https://acme.example/pricing) *(low confidence, disputed)*", a)
        self.assertIn("Beta \\| Two", a)  # pipes escaped in the table
        self.assertIn("No data file yet.", a)
        self.assertIn("**Notes**: Not found. Nothing found", a)
        self.assertIn("Conflict: Old page says 12", a)

    def test_unknown_column(self):
        d = Path(tempfile.mkdtemp())
        make_comparison(d)
        with self.assertRaises(SystemExit):
            build_table.build(d, ["nope"])


class TestBuildSources(unittest.TestCase):
    def test_dedupes_orders_and_counts(self):
        d = Path(tempfile.mkdtemp())
        (d / "notes").mkdir()
        (d / "notes" / "cache.md").write_text(GOOD_NOTE, encoding="utf-8")
        make_comparison(d)
        write_item(d, "alpha", FULL)
        text, n = build_sources.build(d)
        self.assertEqual(text, build_sources.build(d)[0])  # same output every run
        # docs/cache and docs/cache/ are one source, cited 3 times, primary
        self.assertEqual(text.count("https://x.dev/docs/cache"), 1)
        self.assertIn("acme.example/pricing", text)
        self.assertIn("items/alpha.json", text)
        rows = [l for l in text.splitlines() if l.startswith("| ") and not l.startswith("| #")]
        self.assertIn("x.dev/docs/cache", rows[0])  # primary and most cited first
        self.assertIn("secondary", text)
        self.assertEqual(n, len(rows))
        # a second link on the same line keeps its own date and tag
        issue = next(r for r in rows if "issues/12" in r)
        self.assertIn("2026-02-01", issue)
        self.assertIn("primary", issue)

    def test_empty_folder_fails(self):
        d = Path(tempfile.mkdtemp())
        (d / "notes").mkdir()
        code, out = run(build_sources.main, [str(d)])
        self.assertEqual(code, 1)


class TestCheckCitations(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        (self.dir / "notes").mkdir()
        (self.dir / "notes" / "cache.md").write_text(GOOD_NOTE, encoding="utf-8")
        (self.dir / "plan.md").write_text("Planned: https://planned.example/only", encoding="utf-8")

    def draft(self, text):
        p = self.dir / "draft.md"
        p.write_text(text, encoding="utf-8")
        return p

    def test_known_sources_pass(self):
        p = self.draft("---\ntitle: t\n---\n# T\n\nThe TTL is 60 s ([docs](https://x.dev/docs/cache/)).\n\n"
                       "See [our guide](/articles/cache/). [VERIFY: TTL in v4]\n")
        code, out = run(check_citations.main, ["x", str(p), str(self.dir)])
        self.assertEqual(code, 0, out)
        self.assertIn("[VERIFY: TTL in v4]", out)

    def test_invented_source_fails(self):
        p = self.draft("# T\n\nIt is fast ([bench](https://made-up.example/bench)).\n")
        code, out = run(check_citations.main, ["x", str(p), str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("not in the research: https://made-up.example/bench", out)

    def test_plan_urls_do_not_count(self):
        p = self.draft("# T\n\nSee ([p](https://planned.example/only)).\n")
        code, _ = run(check_citations.main, ["x", str(p), str(self.dir)])
        self.assertEqual(code, 1)

    def test_no_links_fails_and_numbers_flagged(self):
        p = self.draft("# T\n\nIt got 40% faster in 2026.\n")
        code, out = run(check_citations.main, ["x", str(p), str(self.dir)])
        self.assertEqual(code, 1)
        self.assertIn("number with no link", out)


class TestInstallScript(unittest.TestCase):
    def run_install(self, target):
        import subprocess
        return subprocess.run(["bash", str(ROOT / "install.sh"), str(target)], capture_output=True, text=True)

    def test_links_and_replaces_broken_link(self):
        d = Path(tempfile.mkdtemp()) / "skills"
        self.assertEqual(self.run_install(d).returncode, 0)
        link = d / "do-a-research"
        self.assertTrue(link.is_symlink())
        self.assertTrue((link / "SKILL.md").is_file())
        link.unlink()
        link.symlink_to("/nonexistent/do-a-research")
        self.assertEqual(self.run_install(d).returncode, 0)
        self.assertTrue((link / "SKILL.md").is_file())

    def test_refuses_to_replace_a_real_folder(self):
        d = Path(tempfile.mkdtemp()) / "skills"
        (d / "do-a-research").mkdir(parents=True)
        r = self.run_install(d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("is not a link", r.stderr)


class TestSkillFiles(unittest.TestCase):
    def test_frontmatter(self):
        for skill_md in ROOT.glob("skills/*/SKILL.md"):
            text = skill_md.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), skill_md)
            front = text.split("---\n")[1]
            meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
            self.assertEqual(meta["name"], skill_md.parent.name)
            self.assertLessEqual(len(meta["name"]), 64)
            self.assertLessEqual(len(meta["description"]), 1024)
            self.assertNotRegex(meta["description"], r"[<>]")

    def test_referenced_files_exist(self):
        import re
        skill = ROOT / "skills" / "do-a-research"
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        for ref in set(re.findall(r"(references/[\w-]+\.md|scripts/[\w-]+\.py)", text)):
            self.assertTrue((skill / ref).is_file(), ref)

    def test_plugin_manifests(self):
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])


if __name__ == "__main__":
    unittest.main()

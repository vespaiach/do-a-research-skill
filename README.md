# do-a-research

An agent skill that researches a topic from primary sources, then writes one sourced, fact-checked piece:

- **report**: answers a question. The answer comes first, then the evidence.
- **comparison**: many items judged on the same fields. Every cell in the table links its source.
- **article**: a post for your site, written after you approve an outline, in your site's own style.

It works with Claude Code, the Claude apps, and any agent that reads `SKILL.md` skill folders.

## How it works

```
brief ─► plan ─(you approve)─► researchers in parallel ─► notes checked by script
                                                              │
     deliver ◄─ fact-check by a fresh agent ◄─ writer ◄─(article: you approve outline)
```

1. **Brief**: the one question, the output, the reader and the scope. Anything the agent assumed is marked `(assumed)`.
2. **Plan**: sub-questions (or items and fields), and a budget of about 15 tool calls per researcher. You approve it before research starts on an article, a comparison, or anything larger than 5 researchers.
3. **Research**: researchers run in parallel. Each one reads primary sources in full and writes notes in a fixed format: every finding has a link, a date and a `[primary]`/`[secondary]` tag, plus sections for conflicts, inferences and gaps.
4. **Check the notes** with `check_notes.py` (and `validate_items.py` for a comparison). Each failure gets one retry, then at most one extra round to close gaps.
5. **Outline** (article only): sources per section, surprises, what was left out. The agent waits for your approval.
6. **Write**: one writer agent. It may use only facts from the notes, and it follows your writing kit if you have one.
7. **Check the draft**: `check_citations.py` rejects any source that isn't in the notes, then a fresh checker agent compares every claim with the notes.
8. **Deliver**: the draft, the notes, the check results, the open questions, and any `[VERIFY: …]` markers left.

Everything is saved in `research/<slug>/`. If a session stops halfway, ask again and it resumes: parts that already pass the checks are skipped.

## Install

### Claude Code (plugin)

```
/plugin marketplace add vespaiach/do-a-research-skill
/plugin install do-a-research@do-a-research-skill
```

### Claude Code (plain skill)

```bash
git clone https://github.com/vespaiach/do-a-research-skill
cp -r do-a-research-skill/skills/do-a-research ~/.claude/skills/
```

To use it in one project only, copy it to `.claude/skills/` in that project instead.

### Claude apps

Zip the `skills/do-a-research` folder and upload it as a custom skill in Claude's settings.

### Other agents

Copy `skills/do-a-research` into your agent's skills folder. The skill uses parallel sub-agents when the agent has them. Without them, it does each part itself, one after another, with the same rules.

The scripts need Python 3.10 or later and nothing else.

## Use

```
do a research: is SQLite a good fit for a multi-tenant SaaS in 2026?
compare Cursor, GitHub Copilot, Claude Code and Windsurf on pricing, models, context and privacy
research and write an article about how HTTP/3 connection migration works
```

## Settings for your project (optional)

Put a `DO-A-RESEARCH.md` file at your project root, or a "Research" section in `CLAUDE.md` or `AGENTS.md`. It tells the skill where notes and drafts go, which writing kit to follow, what front matter to use, how to link your own pages, and which command checks a draft. [`examples/DO-A-RESEARCH.md`](examples/DO-A-RESEARCH.md) shows one for a Markdown blog.

If your project has a `write-it` skill or a style guide, articles follow it automatically.

## Scripts

All of them are in `skills/do-a-research/scripts/`:

| Script | What it checks or makes |
|---|---|
| `check_notes.py <notes>` | Each note has the required sections, and every finding has a link and a date. The date can't be hidden inside a URL. |
| `validate_items.py <folder>` | Every comparison item has a file, and every field has a value with a source and date, or a gap. `unknown`, `N/A` and `[uncertain]` don't count as values. |
| `build_table.py <folder> --columns a,b` | Builds the comparison table. The output is the same every time, and every value links its source. |
| `check_citations.py <draft> <folder>` | Every link in the draft appears in the research. It also lists `[VERIFY]` markers and numbers that have no link. |
| `slug.py <text>` | Makes a file-safe slug. It keeps non-Latin letters, and `C`, `C++` and `C#` get different slugs. |

Run the tests with `python3 -m unittest discover -s tests`.

## Credits

This skill combines ideas from three skills:

- **do-a-research** (the author's own article skill): primary sources first, running code to check claims, outline approval, writing-kit integration.
- **Anthropic's deep-research example skill**: a coordinator with parallel researchers, a fixed note format with gaps, a budget per researcher, and a separate report writer.
- **[Weizhena/deep-research-skills](https://github.com/Weizhena/deep-research-skills)** (MIT): items × fields comparisons with a validator, and resuming after a stop.

## License

[MIT](LICENSE)

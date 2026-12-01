# do-a-research

An agent skill that collects everything worth knowing about a topic, from primary sources, checks it, and hands you a **research pack** to write an article from.

It doesn't write the article. Voice, tone, structure and style are yours, so you write it yourself or with your own writing skill. The pack gives that writer sourced material to pick from:

- facts and numbers, with their conditions;
- how it works, step by step;
- a timeline of versions and changes;
- alternatives and trade-offs;
- real cases and worked examples;
- code with its real output;
- misconceptions, debates and short quotes;
- the gaps.

Every item links its source.

It works with Claude Code, the Claude apps, and any agent that reads `SKILL.md` skill folders.

## How it works

```
brief ─► plan ─(you approve)─► researchers in parallel ─► notes checked by script
                                                              │
        deliver ◄─ pack.md + sources.md ◄─ compiler ◄─ verifier re-opens sources
```

1. **Brief**: the topic, the main question, the kind of article (explainer, tutorial, comparison…), the reader and the scope. Anything the agent assumed is marked `(assumed)`.
2. **Plan**: sub-questions that cover the basics, how it works, what changed, numbers, alternatives, real cases, misconceptions, and a hands-on example. The budget is about 30 tool calls per researcher. Nothing starts until you approve.
3. **Research**: researchers run in parallel and collect generously. They read primary sources in full, run code (for a tutorial, every step from start to finish), and write notes where every line has a link, a date and a `[primary]`/`[secondary]` tag.
4. **Check the notes** with `check_notes.py`. Each failure gets one retry, then at most one extra round fills what an article would miss.
5. **Verify**: a separate agent re-opens the sources for numbers, dates, versions, quotes and disputed claims. Mismatches get fixed in the notes.
6. **Build the pack**: `sources.md` lists every source and where it's cited. A compiler then organises everything into `pack.md`: facts, steps, timeline, numbers, trade-offs, cases, misconceptions, quotes, possible angles, gaps and further reading. It contains no article prose.
7. **Deliver**: the paths and the counts, then it stops. When you ask for the article, it's written your way from the pack. `check_citations.py` then confirms every link in the article came from the research.

Everything is saved in `researches/<slug>/`. If a session stops halfway, ask again and it resumes: parts that already pass the checks are skipped.

```
researches/<slug>/
  brief.md  plan.md
  notes/*.md          # one per sub-question
  verify.md           # what was re-checked
  sources.md          # every source, where it's cited
  pack.md             # start here when you write
  fields.json  items/*.json  table.md   # only when comparing items
```

## Install

### Claude Code (plugin)

```
/plugin marketplace add vespaiach/do-a-research-skill
/plugin install do-a-research@do-a-research-skill
```

### Claude Code (plain skill)

Clone the repo once, then link the skill folder into your skills folder. Use `git pull` in the clone to update; the link always points at the latest version.

```bash
git clone https://github.com/vespaiach/do-a-research-skill ~/do-a-research-skill
mkdir -p ~/.claude/skills
ln -s ~/do-a-research-skill/skills/do-a-research ~/.claude/skills/do-a-research
```

To use it in one project only, link it into that project instead:

```bash
mkdir -p .claude/skills
ln -s ~/do-a-research-skill/skills/do-a-research .claude/skills/do-a-research
```

Keep the clone where it is: moving or deleting it breaks the link.

### Claude apps

Zip the `skills/do-a-research` folder and upload it as a custom skill in Claude's settings.

### Other agents

Link `skills/do-a-research` from your clone into your agent's skills folder, the same way: `ln -s ~/do-a-research-skill/skills/do-a-research <skills folder>/do-a-research`. The skill uses parallel sub-agents when the agent has them. Without them, it does each part itself, one after another, with the same rules.

The scripts need Python 3.10 or later and nothing else.

## Use

```
do a research on how HTTP/3 connection migration works, for an explainer
research Cursor, GitHub Copilot, Claude Code and Windsurf for a comparison article
collect sources for a tutorial on setting up Postgres logical replication
```

## Settings for your project (optional)

Put a `DO-A-RESEARCH.md` file at your project root, or a "Research" section in `CLAUDE.md` or `AGENTS.md`. It tells the skill:

- where research folders go;
- where your site's posts live, so related posts appear in the pack as internal links or as overlap warnings;
- who your reader is.

[`examples/DO-A-RESEARCH.md`](examples/DO-A-RESEARCH.md) shows one.

## Scripts

All of them are in `skills/do-a-research/scripts/`:

| Script | What it checks or makes |
|---|---|
| `check_notes.py <notes>` | Each note has the required sections. Every finding, explanation step, example, misconception and quote has a link and a date; a date inside a URL doesn't count. |
| `build_sources.py <folder>` | Writes `sources.md`: every source once, with its date, whether it was used as primary, and the files that cite it. |
| `validate_items.py <folder>` | Every compared item has a file, and every field has a value with a source and date, or a gap. `unknown`, `N/A` and `[uncertain]` don't count as values. |
| `build_table.py <folder> --columns a,b` | Builds the comparison table. The output is the same every time, and every value links its source. |
| `check_citations.py <article> <folder>` | After an article is written from the pack: every link in it appears in the research. It also lists `[VERIFY]` markers and numbers that have no link. |
| `slug.py <text>` | Makes a file-safe slug. It keeps non-Latin letters, and `C`, `C++` and `C#` get different slugs. |

Run the tests with `python3 -m unittest discover -s tests`.

## Credits

This skill combines ideas from three skills:

- **do-a-research** (the author's own article skill): primary sources first, running code to check claims, recording conflicts.
- **Anthropic's deep-research example skill**: a coordinator with parallel researchers, a fixed note format with gaps, and a budget per researcher.
- **[Weizhena/deep-research-skills](https://github.com/Weizhena/deep-research-skills)** (MIT): items × fields comparisons with a validator, and resuming after a stop.

## License

[MIT](LICENSE)

# do-a-research

An agent skill that collects everything worth knowing about a topic, from primary sources, checks it, and hands you a **research pack** wide and deep enough to write an article, build a course with many modules, or be taught the topic in chat.

It doesn't write the article or the course. Voice, tone, structure and style are yours, so you write it yourself or with your own writing skill. The pack gives that writer sourced material to pick from:

- the concepts in teaching order, each with what it needs first;
- how it works, step by step;
- costs and limits, with their conditions;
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

1. **Brief**: the topic, the main question, the use (an article, a course, or teaching in chat), the reader and the scope. Anything the agent assumed is marked `(assumed)`.
2. **Plan**: sub-questions that always cover how it works, costs and limits, alternatives and when the choice flips, what changed (with dates), and misconceptions; plus basics, real cases, debates and a hands-on example when they apply. It also proposes the model and effort for the sub-agents. The budget is set per sub-question: about 30 tool calls, or about 50 for a hands-on part that runs many steps. Nothing starts until you approve.
3. **Research**: researchers run in parallel and collect generously. They start from primary sources, search with several wordings, read in full everything they cite, run code (for a tutorial, every step from start to finish), record conflicts between sources, and write notes where every line has a link, a date, the exact version and a `[primary]`/`[secondary]` tag. A claim with no opened source is dropped or marked `[VERIFY: …]`.
4. **Check the notes** with `check_notes.py`. Each failure gets one retry. Research is done when every sub-question has a primary source or a written open question; at most one extra round fills what is missing.
5. **Verify**: a separate agent re-opens the sources for numbers, dates, versions, quotes and disputed claims. Mismatches get fixed in the notes; claims the page doesn't support become `[VERIFY: …]` gaps.
6. **Build the pack**: `sources.md` lists every source and where it's cited. A compiler then organises everything into `pack.md`: facts, concepts in order, steps, timeline, costs and limits, trade-offs, cases, misconceptions, quotes, possible angles and modules, gaps and further reading. It contains no article or course prose.
7. **Deliver**: the paths and the counts, then it stops. When you ask for the article, the course or a lesson, it's built your way from the pack. `check_citations.py` then confirms every link in the article came from the research.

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

Clone the repo anywhere, then run the install script from the clone. It links the skill folder into `~/.claude/skills/`, so `git pull` in the clone updates the skill.

```bash
git clone https://github.com/vespaiach/do-a-research-skill
cd do-a-research-skill
./install.sh
```

To use it in one project only, give that project's skills folder:

```bash
./install.sh /path/to/your-project/.claude/skills
```

Then start a new Claude Code session, or run `/reload-skills` in an open one.

- The script replaces an old or broken link. If an earlier copy (a real folder) is in the way, it stops; move or delete that folder and run it again.
- If you move the clone, run `./install.sh` again from its new place.
- To check the link: `ls ~/.claude/skills/do-a-research/SKILL.md` should print the path.
- `~/.claude/skills` is for Claude Code only. For the Claude desktop and web apps, see below.

### Claude apps

Zip the `skills/do-a-research` folder and upload it as a custom skill in Claude's settings.

### Other agents

Run `./install.sh <your agent's skills folder>` from the clone. The skill uses parallel sub-agents when the agent has them. Without them, it does each part itself, one after another, with the same rules.

The scripts need Python 3.10 or later and nothing else.

## Use

```
do a research on how HTTP/3 connection migration works, for an explainer
research Cursor, GitHub Copilot, Claude Code and Windsurf for a comparison article
collect sources for a tutorial on setting up Postgres logical replication
```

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

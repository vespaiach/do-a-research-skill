---
name: do-a-research
description: Research a topic from primary sources with parallel researchers, then write a sourced report, a comparison table of many items, or a publishable article. Use when the user says "do a research", "research and write", "write an article about", "compare X, Y and Z", or asks a question that needs many sources.
---

# Do a research

The user gives a question, a title, some ideas, or a list of things to compare. You plan the research, run researchers in parallel, check their notes, write one sourced piece, and have a second agent fact-check it before you hand it over.

You coordinate. Researchers search and read; one writer writes; one checker checks. Keep raw web pages out of your own context: read the notes, not the sources.

## The three outputs

Pick one from the user's words. Ask only if two fit equally well.

| Output | Use when | You deliver |
|---|---|---|
| **report** (default) | The user wants a question answered | A narrative report that answers first, then explains |
| **comparison** | Several named items, judged on the same fields | A filled table with a source on every cell, plus a short verdict |
| **article** | The user wants a post to publish | An article for their site, written after they approve an outline |

## Files

Everything for one piece of research lives in `research/<slug>/` under the current project, unless the project's settings (step 1) say otherwise:

```
research/<slug>/
  brief.md          # step 1
  plan.md           # step 2
  notes/<part>.md   # step 3, one file per sub-question
  fields.json       # comparison only: what to collect
  items/<item>.json # comparison only: one file per item
  table.md          # comparison only: built by scripts/build_table.py
  draft.md          # step 6 (or where the project settings say)
  check.md          # step 7
```

Scripts are in this skill's `scripts/` folder and need only Python 3.10+. Run them with `python3 <this skill's folder>/scripts/<name>.py`.

## Step 1: Brief

Write `brief.md`:

- **Question**: the one question the piece answers. If the user gave several, find the one they serve. If they need separate pieces, say so and do the first.
- **Output**: report, comparison or article.
- **Reader and goal**: who reads it and what they should be able to do after.
- **Scope**: time range, region, versions, what is out.
- **Slug**: lowercase words joined by hyphens; keep non-Latin letters. Run `scripts/slug.py "<title>"` if unsure.

Mark every line you filled in yourself with `(assumed)`. Ask a question only when the answer would change what gets researched (an ambiguous name, a missing region or time range).

Then look around, without asking:

- **Earlier research**: if `research/<slug>/` exists, you are resuming or extending it. Keep what passes the checks; research only what is missing.
- **Project settings**: if the project has `DO-A-RESEARCH.md` at its root, or a "Research" section in `CLAUDE.md` or `AGENTS.md`, follow it. It can set folders, a writing kit, front matter, internal links and a check command.
- **Writing kit** (article only): a `write-it` skill, or files such as a style guide, site brief or content templates. If one exists, the article follows it, and it wins over this skill's default article format.
- **Overlap** (article only): look for an existing post on the same topic. If one exists, ask whether to update it instead.

## Step 2: Plan, and get it approved

Write `plan.md`, then show it in chat.

**Report and article**: split the question into sub-questions that do not overlap and together cover it. For a technical topic, cover at least what applies of: how it works, costs and limits, the main alternatives and when the choice flips, what changed recently (with dates), and common misconceptions. One researcher per sub-question; 3 is a good default and 8 the most.

**Comparison**: list the items and write `fields.json` (format in `references/comparison.md`). Group items 1 to 3 per researcher, by how much there is to find.

The plan also states:

- **Budget**: number of researchers, about 15 tool calls each, and at most one extra round to close gaps.
- **Models**: if your agent tool lets you choose, suggest a fast model for researchers and your strongest for the writer and checker. Otherwise everyone uses the current model.

**Wait for approval** before researching when the output is an article or a comparison, or when the plan has more than 5 researchers. For a smaller report, show the plan and start. If the user changes the plan, update `plan.md` first.

## Step 3: Research

Start all researchers of a round at once, in parallel, with your agent tool (named `Agent` or `Task`; use a general-purpose agent that has web search and fetch). If you have no agent tool, do each part yourself, one after another, with the same rules.

Give each researcher this prompt, filled in:

```
Research: {sub-question, or the items to fill in}
Objective: {what the notes must let the writer say}
Key questions:
- {question}
Prefer these sources: {e.g. official docs, specs, changelogs, filings, papers}
Constraints: {time range, region, versions, from the brief}
Today's date: {YYYY-MM-DD}
Save to: {absolute path of notes/<part>.md, or of each items/<item-slug>.json}
{comparison only: Fields to fill: {absolute path of fields.json}; fill only the fields that are missing or fail validation}

First read {absolute path of this skill}/references/researcher.md and follow it.
```

**Resume**: skip a part whose file already passes step 4.

## Step 4: Check the notes

Run the checks:

- Notes: `scripts/check_notes.py research/<slug>/notes`
- Comparison: `scripts/validate_items.py research/<slug>` as well

A part that fails gets one rerun of its researcher, with the script's output added to the prompt. Then look at the gaps: if a gap would make the answer wrong or one-sided, run **one** extra round for it. After that round, move on whatever comes back, and carry the remaining gaps into the piece as open questions.

For a comparison, build the table: `scripts/build_table.py research/<slug> --columns <3 to 5 key fields>`.

## Step 5: Outline (article only)

Show the user, in chat:

- the brief;
- the outline: sections in order, the points each makes, and the sources behind them;
- the project's own pages it will link to, if any;
- three title options;
- what the research found that the user may not expect;
- what was left out, and why;
- the planned length;
- "Need from you": optional details that would make it better.

Then **stop** until the user approves. If they ask for changes, update the outline (research more if needed) and ask again.

## Step 6: Write

Start one writer agent:

```
Write the {output} that answers: {question}
Brief: {path to brief.md}
Notes: {path to notes/}  {comparison: table: {path to table.md}}
{article: approved outline: {the outline}; writing kit: {paths, or "none"}}
Save to: {path to draft.md, or the path the project settings give}

First read {absolute path of this skill}/references/writer.md and follow it.
```

## Step 7: Check the draft

1. Run `scripts/check_citations.py <draft> research/<slug>`. It fails if the draft links a source that is in no note, and it lists `[VERIFY: …]` and `[NEEDS: …]` markers.
2. Start one checker agent that has not seen the drafting: give it the brief, the draft, the research folder (notes, and for a comparison `items/` and `table.md`), the absolute path of `check.md` for its output, and tell it to first read `{absolute path of this skill}/references/checker.md`.
3. Fix every problem in `check.md` yourself, or send them back to the writer once. Run the script again.

If the project settings name a check command (for example a front-matter check), run it too.

## Step 8: Deliver

Send or point to the draft. In chat, give in a few lines: the answer in one or two sentences, the path of the draft and of the notes, the checks that ran and their result, the open questions, and every `[VERIFY: …]` or `[NEEDS: …]` left in the draft. For an article, leave it as a draft, never published.

## Rules that hold throughout

- Primary sources first: official docs, specifications, papers, release notes, changelogs, source code, filings. Secondary sources find leads; a primary source confirms them.
- A claim without a source someone opened does not reach the draft. It becomes a gap, or `[VERIFY: …]`.
- Uncertainty stays visible. Say where sources disagree or nothing was found; never drop it silently.
- Write in the user's language unless they ask otherwise.

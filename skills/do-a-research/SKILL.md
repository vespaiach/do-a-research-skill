---
name: do-a-research
description: Research a topic greedily from primary sources with parallel researchers and build a verified source pack (facts, explanations, examples, numbers, quotes, real code output) to write an article from. Collects only; never writes the article. Use when the user says "do a research", "research X for an article", "collect sources about", or wants many sources gathered on a topic or on several items to compare.
---

# Do a research

The user gives a topic, a title, some ideas, or a list of things to compare. You collect everything good that an article on it could use, check it, and hand over a **research pack**. You do not write the article: how it reads (voice, tone, structure) is the user's choice, made later, with their own writing skill or by hand.

You coordinate. Researchers search and read; a verifier re-checks the hard facts; a compiler builds the pack. Keep raw web pages out of your own context: read the notes, not the sources.

**Be greedy.** Collect more than one article needs: definitions, how it works step by step, numbers, dates and versions, history, examples and real cases, code with real output, quotes, misconceptions, debates, alternatives, limits, and further reading. The writer picks later. Greedy never means unsourced: every item carries its source.

## Files

Everything lives in `researches/<slug>/` under the current project, unless the project settings (step 1) say otherwise:

```
researches/<slug>/
  brief.md          # step 1
  plan.md           # step 2
  notes/<part>.md   # step 3, one file per sub-question
  fields.json       # comparing items only: what to collect
  items/<item>.json # comparing items only: one file per item
  verify.md         # step 5
  sources.md        # step 6, built by scripts/build_sources.py
  table.md          # step 6, comparing items only, built by scripts/build_table.py
  pack.md           # step 6: the hand-off file a writer starts from
```

Scripts are in this skill's `scripts/` folder and need only Python 3.10+. Run them with `python3 <this skill's folder>/scripts/<name>.py`.

## Step 1: Brief

Write `brief.md`:

- **Topic and question**: what the article will be about, and the main question it answers. If the user gave several questions, list them all; they shape the plan.
- **Kind of article**, because it decides what to collect: explainer, tutorial, comparison, news or update, or opinion.
- **Reader**: who reads it and what they already know. This sets how deep the basics go.
- **Scope**: time range, region, versions, what is out.
- **Slug**: lowercase words joined by hyphens; keep non-Latin letters. Run `scripts/slug.py "<title>"` if unsure.

Mark every line you filled in yourself with `(assumed)`. Ask a question only when the answer changes what gets collected (an ambiguous name, a missing region, time range or version).

Then look around, without asking:

- **Earlier research**: if `researches/<slug>/` exists, you are resuming or extending it. Keep what passes the checks; collect only what is missing.
- **Project settings**: if the project has `DO-A-RESEARCH.md` at its root, or a "Research" section in `CLAUDE.md` or `AGENTS.md`, follow it. It can set folders, where the site's own posts live, and who the reader is.
- **The site's own pages**: if the settings name a posts folder, find posts on the same or related topics. They go in the pack as possible internal links, and as a warning if one already covers the topic.

## Step 2: Plan, and get it approved

Write `plan.md` and show it in chat.

Split the topic into sub-questions that don't overlap and together cover everything below that applies. One researcher per sub-question, 3 to 10 in total.

- **Basics**: definitions, and what a reader must know first.
- **How it works**: the mechanism, step by step, from the primary source.
- **What changed**: a timeline of versions and dates, and what is current now.
- **Numbers**: performance, cost, limits, sizes, adoption, each with its conditions.
- **Alternatives**: the main ones, and when the choice flips.
- **In practice**: real cases, failures, pitfalls, and what experienced people say.
- **Misconceptions and debates**: what people get wrong, and where experts disagree.
- **Hands-on**: a worked example that runs. For a tutorial, every step, run from start to finish.

If the article compares items on the same points (tools, products, services), also write `fields.json` (format in `references/comparison.md`), with 1 to 3 items per researcher.

The plan also states:

- **Budget**: number of researchers, about 30 tool calls each, and at most one extra round to close gaps.
- **Models**: if your agent tool lets you choose, suggest a fast model for researchers and your strongest for the verifier and compiler. Otherwise everyone uses the current model.

**Wait for approval.** Greedy research is expensive, so start only after the user agrees, unless they already said to go ahead. If they change the plan, update `plan.md` first.

## Step 3: Research

Start all researchers of a round at once, in parallel, with your agent tool (named `Agent` or `Task`; use a general-purpose agent that has web search and fetch). If you have no agent tool, do each part yourself, one after another, with the same rules.

Give each researcher this prompt, filled in:

```
Research: {sub-question, or the items to fill in}
Article this is for: {kind of article, reader, main question}
Collect: {which of basics / how it works / what changed / numbers / alternatives / in practice / misconceptions / hands-on apply}
Key questions:
- {question}
Prefer these sources: {e.g. official docs, specs, changelogs, filings, papers}
Constraints: {time range, region, versions, from the brief}
Today's date: {YYYY-MM-DD}
Save to: {absolute path of notes/<part>.md, or of each items/<item-slug>.json}
{comparing items only: Fields to fill: {absolute path of fields.json}; fill only the fields that are missing or fail validation}

First read {absolute path of this skill}/references/researcher.md and follow it.
```

**Resume**: skip a part whose file already passes step 4.

## Step 4: Check the notes

Run the checks:

- Notes: `scripts/check_notes.py researches/<slug>/notes`
- Items: `scripts/validate_items.py researches/<slug>`, when there are items

A part that fails gets one rerun of its researcher, with the script's output added to the prompt. Then look at the gaps and at what the plan promised: if something an article would need is missing (no worked example, no current version, one side of a debate), run **one** extra round for it. After that round, move on with what you have.

## Step 5: Verify

Start one verifier agent that did not do the research. Give it the research folder, the absolute path of `verify.md` for its output, and tell it to first read `{absolute path of this skill}/references/verifier.md`. It re-opens sources and checks the hard facts: numbers, dates, versions, quotes, and anything secondary or disputed.

Then fix the notes from `verify.md` yourself:

- **mismatch**: correct the finding to what the source says, or move it to Gaps.
- **not on page** or **unreachable**: add `[unverified]` to the finding.

Run `check_notes.py` again.

## Step 6: Build the pack

1. `scripts/build_sources.py researches/<slug>` writes `sources.md`, every source with where it is cited.
2. When there are items: `scripts/build_table.py researches/<slug> --columns <3 to 5 key fields>` writes `table.md`.
3. Start one compiler agent. Give it the brief, the research folder, the site's related pages from step 1, the absolute path of `pack.md`, and tell it to first read `{absolute path of this skill}/references/compiler.md`. It organises what was found. It writes no article prose.

## Step 7: Deliver

In chat, give in a few lines:

- the path of `pack.md`, and that the notes and sources sit next to it;
- what was collected: findings, sources and how many are primary, items verified and fixed;
- the possible angles from the pack;
- the biggest gaps, and any related post on the site that already covers the topic.

Stop there. If the user then asks for the article, write it as they want it, with their writing skill if they have one (such as `write-it`), using `pack.md` and the notes as the only sources. Afterwards, `scripts/check_citations.py <article> researches/<slug>` confirms that every link in the article comes from the research.

## Rules that hold throughout

- Primary sources first: official docs, specifications, papers, release notes, changelogs, source code, filings. Secondary sources find leads, cases and opinions; a primary source confirms facts.
- Every collected item carries its source and date. What has no source goes under Gaps.
- Keep conditions with facts: "on Linux", "with the cache warm", "in v3.2".
- Keep quotes short, at most a sentence, with who said it and where.
- Collect; don't write the article.
- Write notes and the pack in the user's language unless they ask for another. Keep quotes in their original language.

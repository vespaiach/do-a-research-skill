---
name: do-a-research
description: Research a topic wide and deep from primary sources with parallel researchers and build a verified source pack (mechanism, costs and limits, alternatives, version history, misconceptions, examples, quotes, real code output) that is enough to write an article, build a multi-module course, or teach the topic in chat. Collects only; never writes the article or course. Use when the user says "do a research", "research X for an article", "research X so I can teach it", "collect sources about", or wants many sources gathered on a topic or on several items to compare.
---

# Do a research

The user gives a topic, a title, some ideas, or a list of things to compare. You collect everything worth knowing about it, check it, and hand over a **research pack**. The pack must be wide and deep enough for any later use: an article, a course with many modules, or teaching the user in chat. You do not write any of those: how it reads (voice, tone, structure) is the user's choice, made later, with their own writing skill or by hand.

You coordinate. Researchers search and read; a verifier re-checks the hard facts; a compiler builds the pack. Keep raw web pages out of your own context: read the notes, not the sources.

**Be greedy.** Collect more than one article needs: definitions and prerequisites, how it works step by step, costs and limits, dates and versions, history, examples and real cases, code with real output, quotes, misconceptions, debates, alternatives, and further reading. The writer or teacher picks later. Greedy never means unsourced: every item carries a source someone opened.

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

- **Topic and question**: what the research is about, and the main question it answers. If the user gave several questions, list them all; they shape the plan.
- **Use**, because it decides what to collect: an article (explainer, tutorial, comparison, news or update, opinion), a course, or teaching in chat. If the user didn't say, assume all three: a course needs the most, so collect for a course.
- **Reader**: who reads it and what they already know. This sets how deep the basics go. A course or a beginner reader needs the prerequisites too.
- **Scope**: time range, region, versions, what is out.
- **Slug**: lowercase words joined by hyphens; keep non-Latin letters. Run `scripts/slug.py "<title>"` if unsure.

Mark every line you filled in yourself with `(assumed)`. Ask a question only when the answer changes what gets collected (an ambiguous name, a missing region, time range or version).

Then look around, without asking:

- **Earlier research**: if `researches/<slug>/` exists, you are resuming or extending it. Keep what passes the checks; collect only what is missing.
- **Project settings**: if the project has `DO-A-RESEARCH.md` at its root, or a "Research" section in `CLAUDE.md` or `AGENTS.md`, follow it. It can set folders, where the site's own posts live, and who the reader is.
- **The site's own pages**: if the settings name a posts folder, find posts on the same or related topics. They go in the pack as possible internal links, and as a warning if one already covers the topic.

## Step 2: Plan, and get it approved

Write `plan.md` and show it in chat.

Split the topic into sub-questions that don't overlap. Each sub-question gets key questions of its own. 3 to 10 sub-questions in total; a course needs more than a short article.

Always cover these five:

- **How it works**: the mechanism, step by step, from the primary source.
- **Costs and limits**: performance, price, resource use, hard limits, failure modes, each with its conditions.
- **Alternatives**: the main ones, and when the choice flips to each.
- **What changed**: a timeline of versions with dates, and what is current now.
- **Misconceptions**: what people get wrong, and what the sources show instead.

Add these when they apply:

- **Basics**: definitions, and what a reader must know first. Always for a course or a beginner.
- **In practice**: real cases, failures, pitfalls, adoption, and what experienced people say.
- **Debates**: where experts disagree, with both sides.
- **Hands-on**: a worked example that runs. For a tutorial or a course, every step, run from start to finish.

If the article compares items on the same points (tools, products, services), also write `fields.json` (format in `references/comparison.md`), with 1 to 3 items per researcher.

The plan also states:

- **Who researches**: when the sub-questions are independent and there are more than three, one researcher sub-agent per sub-question, in parallel. Otherwise you research them yourself, one after another, with the researcher rules.
- **Budget**: tool calls for each sub-question: about 30 by default, about 50 for a hands-on or tutorial part that runs many steps. A researcher may go at most 10 past its budget. At most one extra round to close gaps.
- **Model and effort**: if your agent tool lets you choose, propose a model and an effort level for the researchers, the verifier and the compiler (for example a fast model for researchers, your strongest for the verifier and compiler). Otherwise say everyone uses the current model.

**Wait for approval.** Greedy research is expensive, so start only after the user agrees, unless they already said to go ahead. If they change the plan, update `plan.md` first. The model and effort they confirm are the ones every sub-agent uses.

## Step 3: Research

Start all researchers of a round at once, in parallel, with your agent tool (named `Agent` or `Task`). Use the `general-purpose` agent type, which has web search and fetch, and pass the confirmed model and effort on every call. If you have no agent tool, or the plan says you research yourself, read `references/researcher.md` and do each part one after another with the same rules.

Give each researcher this prompt, filled in:

```
Research: {sub-question, or the items to fill in}
Used for: {article kind / course / teaching in chat; reader; main question}
Collect: {which of how it works / costs and limits / alternatives / what changed / misconceptions / basics / in practice / debates / hands-on apply}
Key questions:
- {question}
Primary sources to start from: {e.g. the official docs, the spec or RFC, the changelog, the repo, the paper}
Constraints: {time range, region, versions, from the brief}
Today's date: {YYYY-MM-DD}
Budget: about {30 or 50} tool calls
Save to: {absolute path of notes/<part>.md, or of each items/<item-slug>.json}
{comparing items only: Fields to fill: {absolute path of fields.json}; fill only the fields that are missing or fail validation}

First read {absolute path of this skill}/references/researcher.md and follow it.
```

**Resume**: skip a part whose file already passes step 4.

## Step 4: Check the notes

Run the checks:

- Notes: `scripts/check_notes.py researches/<slug>/notes`
- Items: `scripts/validate_items.py researches/<slug>`, when there are items

A part that fails gets one rerun of its researcher, with the script's output added to the prompt.

Then check coverage. The research is done when every sub-question has at least one `[primary]` finding from a source the researcher opened, or names what is missing as an open question in its Gaps. `check_notes.py` warns about a note with no `[primary]` finding. Also look at what the plan promised: if something the use needs is missing (no worked example, no current version, one side of a debate, a prerequisite a course would need), run **one** extra round for it. After that round, move on with what you have.

## Step 5: Verify

Start one verifier agent that did not do the research. Give it the research folder, the absolute path of `verify.md` for its output, and tell it to first read `{absolute path of this skill}/references/verifier.md`. It re-opens sources and checks the hard facts: numbers, dates, versions, quotes, and anything secondary or disputed.

Then fix the notes from `verify.md` yourself:

- **mismatch**: correct the finding to what the source says, or move it to Gaps.
- **not on page**: the claim has no source anyone opened. Remove it from Findings and write it under Gaps as `[VERIFY: {claim}]`.
- **unreachable**: add `[unverified]` to the finding.

Run `check_notes.py` again.

## Step 6: Build the pack

1. `scripts/build_sources.py researches/<slug>` writes `sources.md`, every source with where it is cited.
2. When there are items: `scripts/build_table.py researches/<slug> --columns <3 to 5 key fields>` writes `table.md`.
3. Start one compiler agent. Give it the brief, the research folder, the site's related pages from step 1, the absolute path of `pack.md`, and tell it to first read `{absolute path of this skill}/references/compiler.md`. It organises what was found. It writes no article or course prose.

## Step 7: Deliver

In chat, give in a few lines:

- the path of `pack.md`, and that the notes and sources sit next to it;
- what was collected: findings, sources and how many are primary, items verified and fixed;
- the possible angles and course modules from the pack;
- the biggest gaps, and any related post on the site that already covers the topic.

Stop there. If the user then asks for the article, the course or a lesson in chat, build it as they want it, with their writing skill if they have one (such as `write-it`), using `pack.md` and the notes as the only sources. Afterwards, `scripts/check_citations.py <file> researches/<slug>` confirms that every link in a written article or module comes from the research.

## Rules that hold throughout

- Primary sources first: official docs, specifications and RFCs, papers, release notes, changelogs, source code, filings. Secondary sources (engineering blogs, conference talks) find leads and real cases; a primary source confirms their claims.
- Search wide, then read in full. Cite only pages someone opened and read; a search snippet is never a source.
- Run what can be run. A claim about code behaviour or command output is checked on this machine when the tools exist, with the real output and the version kept.
- Every collected item carries its source, its date and, for software, the exact version. What has no opened source is dropped or goes under Gaps as `[VERIFY: …]`.
- When sources disagree, record both and say which one was kept and why (newer, official, measured).
- Keep conditions with facts: "on Linux", "with the cache warm", "in v3.2.1".
- Keep quotes short, at most a sentence, with who said it and where.
- Collect; don't write the article or the course.
- Write notes and the pack in the user's language unless they ask for another. Keep quotes in their original language.

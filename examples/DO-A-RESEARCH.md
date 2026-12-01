# Research settings

The do-a-research skill reads this file from the project root. Every line is optional; leave out what you don't need.

## Folders

- Research packs: `content/researches/<slug>/` (keep them in the repo as the article's evidence)

## The site's own posts

- Posts live in `content/posts/<slug>/index.md`. Look there for posts on the same or related topics.
- Link related posts as `/articles/<slug>/`, and courses as `/courses/<slug>/`.

## Reader

Read the "Reader" section of `content/docs/site-brief.md`. In short: a developer who can code but may be new to the topic. Collect the basics they need first, not only the advanced material.

## When an article is written from the pack

Use the project's `write-it` skill. Then, from `content/`, run `python3 tools/scripts/publish.py --dry-run posts/<slug>`.

# Research settings

The do-a-research skill reads this file from the project root. Every line is optional; leave out what you don't need.

## Folders

- Research notes: `content/research/<slug>/` (keep them in the repo as the article's evidence)
- Articles: `content/posts/<slug>/index.md`

## Writing kit

Read these before writing an article, and follow them over the skill's defaults:

- `content/docs/site-brief.md`: who the reader is, length targets
- `content/docs/style-guide.md`: voice and the draft checklist
- `content/docs/content-templates.md`: formats and their templates

Stop and tell the user if one is missing.

## Front matter

```yaml
---
title: "<chosen title>"
type: article
tags: [<one existing tag>]
created_at: <today>
updated_at: <today>
status: draft
excerpt: "<meta description, under 155 characters>"
---
```

Pick the tag from the existing ones (`grep -h '^tags:' content/posts/*/index.md`). Ask before creating a new tag.

## Internal links

Link related posts as `/articles/<slug>/`, and courses as `/courses/<slug>/`.

## Check command

From `content/`: `python3 tools/scripts/publish.py --dry-run posts/<slug>`. If it fails on a missing module, say so and skip it.

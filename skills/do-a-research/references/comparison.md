# Comparison files

A comparison collects the same fields for every item. Three kinds of files hold it, all in `research/<slug>/`.

## fields.json: what to collect

The coordinator writes it in step 2 and the user approves it.

```json
{
  "topic": "AI coding assistants",
  "as_of": "2026-11-30",
  "items": [
    {"name": "GitHub Copilot", "slug": "github-copilot", "about": "Microsoft/GitHub assistant in many IDEs"},
    {"name": "Cursor", "slug": "cursor", "about": "AI-first editor based on VS Code"}
  ],
  "categories": [
    {
      "name": "Basics",
      "fields": [
        {"name": "company", "description": "Company that makes it"},
        {"name": "first_release", "description": "Date of first public release (YYYY-MM-DD)"}
      ]
    },
    {
      "name": "Pricing",
      "fields": [
        {"name": "individual_price", "description": "Cheapest paid individual plan, USD per month"},
        {"name": "enterprise_price", "description": "Listed enterprise price, USD per seat per month", "required": false}
      ]
    }
  ]
}
```

- Field names are `snake_case` and unique across categories.
- Fields are required unless `"required": false`.
- Say the unit and format in the description (USD per month, YYYY-MM-DD). The same unit for every item is what makes a column comparable.
- Item slugs are lowercase words joined by hyphens. Keep non-Latin letters (`scripts/slug.py` makes one).
- To add items or fields later, edit this file. `validate_items.py` then fails for every item that lacks the new fields, and researchers fill only those.

## items/<slug>.json: one per item

A researcher writes it.

```json
{
  "name": "GitHub Copilot",
  "researched": "2026-11-30",
  "fields": {
    "company": {
      "value": "GitHub (Microsoft)",
      "source": "https://github.com/features/copilot",
      "date": "accessed 2026-11-30"
    },
    "individual_price": {
      "value": 10,
      "source": "https://github.com/features/copilot/plans",
      "date": "accessed 2026-11-30",
      "note": "Pro plan; a free tier also exists"
    },
    "first_release": {
      "value": "2021-06-29",
      "source": "https://github.blog/...",
      "date": "2021-06-29",
      "confidence": "low",
      "conflict": "Some sources give the GA date 2022-06-21; this is the technical preview."
    },
    "enterprise_price": {
      "value": null,
      "gap": "Plans page says 'contact sales'; no public figure found."
    }
  }
}
```

Each field is one of:

- **Filled**: `value` (text, number, true/false or a short list), `source` (an `http(s)` URL), and `date` (`YYYY-MM-DD`, `YYYY-MM`, `YYYY`, or `accessed YYYY-MM-DD`). Optional: `note`, `confidence` (`high`, `medium` or `low`), `conflict`.
- **Not found**: `"value": null` and a `gap` that says what was tried.

Empty strings, empty lists and placeholder text such as `unknown`, `N/A`, `TBD` or `[uncertain]` count as not filled.

## What the scripts do

- `validate_items.py <folder>` checks every item in `fields.json`: the file exists, every field is present, filled fields have a source and a date, and missing ones have a gap. It fails (exit 1) on any problem, including an item with no file. `--item <slug>` checks one item.
- `build_table.py <folder> --columns a,b,c` writes `table.md`: a summary table with the chosen columns, then each item's fields grouped by category, every value linked to its source, low confidence and conflicts marked, and gaps listed as "Not found". It is the same every time it runs, so the writer can trust it.

The writer then writes the verdict and the trade-offs on top of `table.md`. The table is evidence; the comparison is the writing around it.

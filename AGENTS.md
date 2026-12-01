# Working on this repo

This repo holds one agent skill, `skills/do-a-research/`. It also works as a Claude Code plugin and marketplace: see `.claude-plugin/`.

- `SKILL.md` is the coordinator's workflow. Keep it under 250 lines. Details belong in `references/`, which only the sub-agents read.
- The scripts use the Python 3.10+ standard library only. No dependencies.
- If you change a note or item format, change `references/researcher.md`, `references/comparison.md`, the script that checks it, and its tests together.
- Write instructions in plain, short sentences. Say what to do, not what to avoid.
- Before you commit, run `python3 -m unittest discover -s tests` and `claude plugin validate .`.
- When the skill's behaviour changes, bump `version` in `.claude-plugin/plugin.json`.

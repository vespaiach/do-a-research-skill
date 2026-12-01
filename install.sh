#!/usr/bin/env bash
# Link the do-a-research skill into a skills folder.
#
#   ./install.sh                                # ~/.claude/skills (Claude Code, all projects)
#   ./install.sh /path/to/project/.claude/skills  # one project only
#   ./install.sh ~/.codex/skills                # another agent's skills folder
#
# Works from wherever this repo is cloned. Run it again after moving the clone.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
src="$repo/skills/do-a-research"
dest_dir="${1:-$HOME/.claude/skills}"
dest="$dest_dir/do-a-research"

if [ ! -f "$src/SKILL.md" ]; then
  echo "Can't find $src/SKILL.md. Run this script from inside the cloned repo." >&2
  exit 1
fi

mkdir -p "$dest_dir"

if [ -L "$dest" ]; then
  rm "$dest"                      # an old or broken link: replace it
elif [ -e "$dest" ]; then
  echo "$dest already exists and is not a link (an earlier copy?)." >&2
  echo "Move or delete it, then run this script again." >&2
  exit 1
fi

ln -s "$src" "$dest"

if [ -f "$dest/SKILL.md" ]; then
  echo "Linked $dest -> $src"
  echo "Start a new Claude Code session, or run /reload-skills in an open one."
else
  echo "The link was made but $dest/SKILL.md can't be read." >&2
  exit 1
fi

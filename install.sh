#!/bin/sh
# Installs the skills in this repository for Claude Code.
#   sh install.sh             everything
#   sh install.sh gsap        one category (partial name is fine)
#   FORCE=1 sh install.sh     replace existing copies (old ones are backed up)
set -eu
here=$(cd -- "$(dirname -- "$0")" && pwd)
category=${1:-}
dest=${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}
backup="$(dirname -- "$dest")/skills-backup-$(date +%Y%m%d-%H%M%S)"
installed=0; skipped=0
mkdir -p "$dest"
for skill in "$here"/skills/*"$category"*/*/; do
  [ -d "$skill" ] || { echo "No category matches '$category'." >&2; exit 1; }
  skill=${skill%/}; name=${skill##*/}
  if [ -e "$dest/$name" ]; then
    if [ "${FORCE:-}" != 1 ]; then echo "skip     $name (already installed)"; skipped=$((skipped+1)); continue; fi
    mkdir -p "$backup"; mv "$dest/$name" "$backup/"
  fi
  cp -R "$skill" "$dest/$name"
  echo "install  $name"; installed=$((installed+1))
done
echo "Done: $installed installed, $skipped skipped, in $dest"
[ ! -d "$backup" ] || echo "Previous copies: $backup"

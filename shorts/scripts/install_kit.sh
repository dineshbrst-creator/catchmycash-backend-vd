#!/bin/bash
# Install the CatchMyCash kit into another project (any Claude Code account): the skill + a working copy of the code.
#   bash scripts/install_kit.sh <target-project-dir>            skill -> <target>/.claude/skills/, code -> <target>/shorts/
#   bash scripts/install_kit.sh <target-project-dir> --personal  also copy the skill to ~/.claude/skills/ (every project of this account)
# Works from shorts/scripts/ (this repo) or from the skill's code/scripts/.
set -e
T=${1:?usage: install_kit.sh <target-project-dir> [--personal]}; HERE="$(cd "$(dirname "$0")/.." && pwd)"
if [ -f "$HERE/../SKILL.md" ]; then SKILL="$(cd "$HERE/.." && pwd)"; else SKILL="$(cd "$HERE/../.claude/skills/catchmycash-shorts-kit" && pwd)"; fi
NAME=$(basename "$SKILL"); mkdir -p "$T/.claude/skills" "$T/shorts"
# refresh the skill's code snapshot first when installing from the working repo
[ -f "$HERE/../SKILL.md" ] || (cd "$HERE" && tar cf - --exclude=node_modules --exclude=out --exclude='*.jpg' --exclude='*.mp4' . | (cd "$SKILL/code" && tar xf -))
rm -rf "$T/.claude/skills/$NAME"; cp -r "$SKILL" "$T/.claude/skills/$NAME"
(cd "$SKILL/code" && tar cf - .) | (cd "$T/shorts" && tar xf -)
[ "$2" = "--personal" ] && { mkdir -p ~/.claude/skills; rm -rf ~/.claude/skills/$NAME; cp -r "$SKILL" ~/.claude/skills/$NAME; echo "skill also installed to ~/.claude/skills/$NAME"; }
echo "installed: $T/.claude/skills/$NAME  +  $T/shorts"
echo "next: cd $T/shorts && npm install && npm run catalog && VIDEO=00_cast_sheet npm run gates"

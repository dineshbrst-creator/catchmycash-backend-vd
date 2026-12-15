#!/bin/bash
# Install the CatchMyCash kit into another project (any Claude Code account): the skill + a working copy of the code.
#   bash scripts/install_kit.sh <target-project-dir>            skill -> <target>/.claude/skills/, code -> <target>/shorts/
#   bash scripts/install_kit.sh <target-project-dir> --personal  also copy the skill to ~/.claude/skills/ (every project of this account)
#   add --with-v1 to also copy the frozen version 1 skill (catchmycash-shorts-kit-v1) next to it
# Works from shorts/scripts/ (this repo) or from the skill's code/scripts/.
set -e
T=${1:?usage: install_kit.sh <target-project-dir> [--personal]}; HERE="$(cd "$(dirname "$0")/.." && pwd)"
if [ -f "$HERE/../SKILL.md" ]; then SKILL="$(cd "$HERE/.." && pwd)"; else SKILL="$(cd "$HERE/../.claude/skills/catchmycash-shorts-kit" && pwd)"; fi
NAME=$(basename "$SKILL"); mkdir -p "$T/.claude/skills" "$T/shorts"
# refresh the skill's code snapshot first when installing from the working repo
[ -f "$HERE/../SKILL.md" ] || (cd "$HERE" && tar cf - --exclude=node_modules --exclude=out --exclude='*.jpg' --exclude='*.mp4' . | (cd "$SKILL/code" && tar xf -))
rm -rf "$T/.claude/skills/$NAME"; cp -r "$SKILL" "$T/.claude/skills/$NAME"
(cd "$SKILL/code" && tar cf - .) | (cd "$T/shorts" && tar xf -)
V1="$(dirname "$SKILL")/catchmycash-shorts-kit-v1"
case " $* " in *" --with-v1 "*) [ -d "$V1" ] && { rm -rf "$T/.claude/skills/catchmycash-shorts-kit-v1"; cp -r "$V1" "$T/.claude/skills/"; echo "also installed version 1 (frozen)"; };; esac
case " $* " in *" --personal "*) true;; *) false;; esac && { mkdir -p ~/.claude/skills; rm -rf ~/.claude/skills/$NAME; cp -r "$SKILL" ~/.claude/skills/$NAME; echo "skill also installed to ~/.claude/skills/$NAME"; }
echo "installed: $T/.claude/skills/$NAME  +  $T/shorts"
echo "next: cd $T/shorts && npm install && npm run catalog && VIDEO=00_cast_sheet npm run gates  (channels: see .claude/skills/$NAME/channels/INDEX.md)"

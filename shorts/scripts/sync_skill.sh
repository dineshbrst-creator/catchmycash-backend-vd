#!/bin/bash
# Copy this working project (shorts/) into the skill's code/ snapshot so the skill folder is complete on its own,
# public/ges/ (Earth Studio footage, gigabytes, gitignored) is never copied.
# then re-check the catalogue. Run from shorts/:  bash scripts/sync_skill.sh
set -e; cd "$(dirname "$0")/.."
SKILL=../.claude/skills/catchmycash-shorts-kit; [ -f ../SKILL.md ] && { echo "already inside the skill (code/) - nothing to sync"; exit 0; }
mkdir -p $SKILL/code
tar cf - --exclude=node_modules --exclude=out --exclude=./public/ges --exclude='*.jpg' --exclude='*.mp4' --exclude='*.mp3' --exclude='*.wav' --exclude='*.flac' --exclude=__pycache__ . | (cd $SKILL/code && tar xf -)
npx tsx scripts/catalog.ts | tail -1

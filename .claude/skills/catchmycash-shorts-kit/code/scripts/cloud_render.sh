#!/bin/bash
# Cloud-sandbox render (no GPU). Several frame ranges render in PARALLEL PROCESSES, each with --concurrency=1, then are joined.
# Why: with --concurrency > 1 inside one headless Chromium, SwiftShader WebGL returns ~1 in 5 frames garbled (tiled, no captions);
# separate browser processes do not (measured on frames 0-59: concurrency 3 -> 6 bad, 3 processes x concurrency 1 -> 0 bad).
# usage: scripts/cloud_render.sh <video id> <out.mp4> [Preview|Video] [lite|full] [processes]
set -e
cd "$(dirname "$0")/.."
VID=${1:?video id}; OUT=${2:?out.mp4}; COMP=${3:-Preview}; LOOK=${4:-lite}; N=${5:-$(nproc)}
CH=/opt/pw-browsers/chromium; W=$(mktemp -d); B=$W/bundle
export VIDEO=$VID REMOTION_LOOK=$LOOK
# PUBLIC_DIR=public/ges/<name>: that footage is linked into the bundle (hard links: no second copy on the disk); copied only where links are not possible
if [ -n "$PUBLIC_DIR" ]; then mkdir -p $W/empty; PUBLIC_DIR=$W/empty npx remotion bundle src/index.ts --out-dir $B >/dev/null; rm -rf $B/public; cp -al "$(realpath "$PUBLIC_DIR")" $B/public 2>/dev/null || { rm -rf $B/public; cp -r "$(realpath "$PUBLIC_DIR")" $B/public; }
else npx remotion bundle src/index.ts --out-dir $B >/dev/null; fi
TOTAL=$(npx remotion compositions $B --browser-executable=$CH --gl=swangle 2>/dev/null | awk -v c=$COMP '$1==c {print $4}')
echo "frames: $TOTAL in $N processes ($COMP, $LOOK)"
STEP=$(( (TOTAL + N - 1) / N )); : > $W/list.txt; PIDS=()
for ((i=0; i<N; i++)); do a=$((i*STEP)); b=$((a+STEP-1)); ((b>=TOTAL)) && b=$((TOTAL-1)); ((a>b)) && break
  npx remotion render $B $COMP $W/part$i.mp4 --frames=$a-$b --codec h264 --concurrency=1 --browser-executable=$CH --gl=swangle --timeout=600000 > $W/log$i.txt 2>&1 & PIDS+=($!)
  echo "file '$W/part$i.mp4'" >> $W/list.txt; done
for p in "${PIDS[@]}"; do wait $p || { echo "a render part failed, logs in $W"; exit 1; }; done
mkdir -p "$(dirname "$OUT")"; ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c copy "$OUT"
# glitch check: a single frame that differs strongly from BOTH neighbours while they match each other
python3 - "$OUT" <<'PY'
import subprocess, sys, numpy as np
p = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', 'scale=54:96', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
a = np.frombuffer(p, np.uint8).reshape(-1, 96, 54, 3).astype(float)
d = lambda i, j: np.abs(a[i] - a[j]).mean()
bad = [i for i in range(1, len(a) - 1) if d(i, i - 1) > 12 and d(i, i + 1) > 12 and d(i - 1, i + 1) < 6]
print(f'{len(a)} frames, {len(bad)} glitch frames', bad[:20])
PY
rm -rf $W
echo "saved $OUT"

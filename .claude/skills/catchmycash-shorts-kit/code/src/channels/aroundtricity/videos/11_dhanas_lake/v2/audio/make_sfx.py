#!/usr/bin/env python3
"""New sound effects of the short version "Raaz", made with ElevenLabs' sound service (original, no samples of others).   python3 v2/audio/make_sfx.py [name ...]
The key is not here: the session's proxy puts it in."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
S = {
 'neon_on': (1.6, 'A big vintage sign: many light bulbs switch on one after another very fast, crisp relay clicks, warm electric buzz, close, dry, no music'),
 'powercut': (1.6, 'Power cut: a large electric sign dies, lights clunk off one by one, buzz stutters and winds down to silence, close, dry, no music'),
 'rise': (2.2, 'A huge concrete wall rises fast out of a lake, deep rumble and heavy water pouring off, cinematic, no music'),
 'steam': (2.0, 'A power station bursts out of water: low turbine hum, steam hiss, heavy water splash, cinematic, no music'),
 'cross': (1.0, 'A heavy metal cross is stamped down once, short hard metallic slam with an electric zap, very dry, no echo tail, no music'),
 'sink': (1.6, 'A large heavy structure sinks fast under water, big gulp, swirl and bubbles, no music'),
 'fly': (1.4, 'Very fast cinematic fly-over whoosh, rising then passing, wind, no music'),
 'ask': (1.8, 'Warm light bulbs switch on in a fast rising sequence of soft pings, ending in one mysterious glowing chime, magical, no music'),
 'flip': (1.0, 'Six wooden letter tiles flip over quickly one after another, crisp light clacks, dry, no music')}
def make(n):
    d, t = S[n]; f = f'{H}/sfx_{n}.mp3'; r = subprocess.run(['curl', '-sS', '--fail-with-body', '-m', '90', '-X', 'POST', 'https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', json.dumps({'text': t, 'duration_seconds': d, 'prompt_influence': .55}), '-o', f]); print(n, 'ok' if r.returncode == 0 and os.path.getsize(f) > 5000 else open(f, 'rb').read(200))
with ThreadPoolExecutor(3) as e: list(e.map(make, sys.argv[1:] or S))

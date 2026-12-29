#!/usr/bin/env python3
"""Nature sounds for this reel from ElevenLabs' sound-effect service (the owner's account): python3 audio/make_sfx.py [name ...] -> sfx_<name>.mp3. A file that exists is kept. At most 3 at the same time.
The key is added by the environment's secure proxy; it is never written here."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
S = {'falls': (8, .5, 'Small waterfall pouring over a low stone dam into a calm pool, close and clear, bright splashing water, steady, natural field recording, no music, no voices'),
     'lap': (10, .5, 'Calm lake water gently lapping against a stone shore, quiet morning, soft small waves, close, natural field recording, no birds, no music, no voices'),
     'rain_leaves': (7, .5, 'Heavy monsoon rain falling on broad forest leaves and wet soil, natural field recording, no thunder, no music, no voices'),
     'mudflow': (4, .5, 'Thick muddy water surging down a small forest gully, heavy wet gravel and mud rushing past, natural field recording, no music, no voices'),
     'underwater': (9, .5, 'Calm underwater ambience inside a lake, very soft low rumble with a few slow bubbles, peaceful, no music, no voices'),
     'grit': (6, .5, 'Fine sand and grit slowly settling and trickling under water, soft granular hiss that calms down, very close, no music, no voices'),
     'deer_drink': (7, .5, 'Quiet forest pool, a deer drinks water with soft small lapping sounds, a few distant forest birds, natural field recording, no music, no voices'),
     'mudwave': (7, .5, 'Huge wall of thick muddy flood water roaring closer through a forest, deep constant rumble, wet mud and gravel, branches cracking, close, natural recording, no music, no voices'),
     'slam': (3, .6, 'One massive stone block falls from the sky and lands in shallow water, a single deep heavy impact, then rock debris and a big splash, no music, no voices'),
     'geese': (4, .5, 'A few geese on a lake in the distance, soft calls, gentle water, natural field recording, no music, no voices')}
def one(n):
    f = f'{H}/sfx_{n}.mp3'; d, p, t = S[n]
    if os.path.exists(f): return f'{n}: kept'
    r = subprocess.run(['curl', '-sS', '-m', '170', '-w', '%{http_code}', '-o', f + '.part', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', '@-', 'https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128'], input=json.dumps({'text': t, 'duration_seconds': d, 'prompt_influence': p}).encode(), capture_output=True)
    if r.stdout.decode().strip() != '200': b = open(f + '.part', 'rb').read(300) if os.path.exists(f + '.part') else b''; os.path.exists(f + '.part') and os.remove(f + '.part'); return f'{n}: failed {r.stdout.decode()} {b[:200]}'
    os.rename(f + '.part', f); return f'{n}: ok'
with ThreadPoolExecutor(3) as ex: [print(x) for x in ex.map(one, sys.argv[1:] or list(S))]

#!/usr/bin/env python3
"""Nature sounds for this reel from ElevenLabs' sound-effect service (the owner's account): python3 audio/make_sfx.py [name ...] -> sfx_<name>.mp3. A file that exists is kept. At most 3 at the same time.
The key is added by the environment's secure proxy; it is never written here."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
S = {'garden': (10, .5, 'Quiet rose garden just after rain, a few water drops falling from leaves into wet soil, two or three soft distant birds, morning, close, natural field recording, no music, no voices'),
     'crowd': (6, .5, 'Large cricket stadium crowd far away at night, a warm cheer that swells up softly and fades, heard from outside the stadium, no commentary, no whistles, no music, no single voices'),
     'stream': (10, .5, 'Small shallow stream running over pebbles, soft low trickle, close, steady, natural field recording, no birds, no music, no voices'),
     'splash': (3, .6, 'One single large water drop falls into a calm shallow stream, very close, clear round plop with a small crown splash, slow motion feeling, no music, no voices'),
     'river': (8, .5, 'Wide slow river, gentle deep water flow with small eddies near the bank, open air, light wind, natural field recording, no birds, no music, no voices')}
def one(n):
    f = f'{H}/sfx_{n}.mp3'; d, p, t = S[n]
    if os.path.exists(f): return f'{n}: kept'
    r = subprocess.run(['curl', '-sS', '-m', '170', '-w', '%{http_code}', '-o', f + '.part', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', '@-', 'https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128'], input=json.dumps({'text': t, 'duration_seconds': d, 'prompt_influence': p}).encode(), capture_output=True)
    if r.stdout.decode().strip() != '200': b = open(f + '.part', 'rb').read(300) if os.path.exists(f + '.part') else b''; os.path.exists(f + '.part') and os.remove(f + '.part'); return f'{n}: failed {r.stdout.decode()} {b[:200]}'
    os.rename(f + '.part', f); return f'{n}: ok'
with ThreadPoolExecutor(3) as ex: [print(x) for x in ex.map(one, sys.argv[1:] or list(S))]

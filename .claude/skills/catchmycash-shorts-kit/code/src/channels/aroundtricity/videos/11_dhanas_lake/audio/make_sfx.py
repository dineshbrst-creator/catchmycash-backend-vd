#!/usr/bin/env python3
"""Nature sounds for this reel from ElevenLabs' sound-effect service (the owner's account): python3 audio/make_sfx.py [name ...] -> sfx_<name>.mp3. A file that exists is kept. At most 3 at the same time.
The key is added by the environment's secure proxy; it is never written here."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
S = {'dawn': (10, .5, 'Calm lake at dawn, very soft water lapping against floating plastic pontoons, a few distant birds waking up, misty and quiet, close natural field recording, no music, no voices'),
     'geese': (4, .5, 'Three or four wild geese call far away while they fly over a misty lake at sunrise, soft, distant, natural field recording, no music, no voices'),
     'plunge': (3, .6, 'Camera plunges into a lake: one deep full splash, then at once muffled under water with many bubbles rising around, close, cinematic, no music, no voices'),
     'under': (8, .5, 'Underwater ambience in a quiet green lake, muffled and deep, slow soft bubbles pass now and then, gentle, natural, no music, no voices, no whales'),
     'tail': (2, .6, 'One large fish swims close past the microphone under water, two soft muffled swishes of its tail, no music, no voices'),
     'surface': (2, .6, 'Something breaks out of the water surface, bright splash and falling drops, open air, short, close, no music, no voices'),
     'zap': (2, .6, 'One short clean electric spark hits metal, a bright crackling arc that dies away quickly, close, dry, no music'),
     'snip': (1, .6, 'Large metal scissors cut through one thick rubber cable, a single clean snip, very close, dry, no music'),
     'tape': (2, .6, 'A steel measuring tape is pulled out fast and stops with one click, very close, dry, no music'),
     'paper': (2, .6, 'One sheet of thick paper is picked up and flies past quickly, light flutter, close, dry, no music')}
def one(n):
    f = f'{H}/sfx_{n}.mp3'; d, p, t = S[n]
    if os.path.exists(f): return f'{n}: kept'
    r = subprocess.run(['curl', '-sS', '-m', '170', '-w', '%{http_code}', '-o', f + '.part', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', '@-', 'https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128'], input=json.dumps({'text': t, 'duration_seconds': d, 'prompt_influence': p}).encode(), capture_output=True)
    if r.stdout.decode().strip() != '200': b = open(f + '.part', 'rb').read(300) if os.path.exists(f + '.part') else b''; os.path.exists(f + '.part') and os.remove(f + '.part'); return f'{n}: failed {r.stdout.decode()} {b[:200]}'
    os.rename(f + '.part', f); return f'{n}: ok'
with ThreadPoolExecutor(3) as ex: [print(x) for x in ex.map(one, sys.argv[1:] or list(S))]

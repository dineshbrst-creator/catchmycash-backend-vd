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
     'paper': (2, .6, 'One sheet of thick paper is picked up and flies past quickly, light flutter, close, dry, no music'),
     'fountain': (6, .6, 'Three strong water fountains in a lake start up: water rushes up in a tall jet, then heavy drops rain down on the lake steadily, open air, natural recording, no music, no voices'),
     'rain_in': (6, .6, 'Heard from under water: heavy drops of a fountain hit the surface above and swarms of small air bubbles fizz and rise, lively, bright, no music, no voices'),
     'gasp': (4, .6, 'Many fish gasp at the surface of a quiet pond: small wet smacking mouths and tiny bubbles, very close, soft, no music, no voices'),
     'heli': (4, .6, 'A small helicopter comes near, hovers for one second and flies away again, open air, no music, no voices'),
     'ufo': (4, .5, 'A flying saucer in an old science fiction film lifts off: a warm wobbling electronic hum that rises, no music, no voices'),
     'bigsplash': (3, .6, 'Something very large and flat falls from the air onto a lake: one huge deep splash, then water rains down, open air, no music, no voices'),
     'chains': (2, .6, 'A heavy iron chain is pulled out very fast, its links rattle, and it stops tight with a hard metal clank, close, dry, no music, no voices'),
     'padlock': (1.5, .7, 'A big old iron padlock snaps shut: one heavy solid metallic clack, very close, dry, no music, no voices'),
     'slap': (1, .6, 'A large wet fish tail slaps hard against a wooden board, one single loud wet smack, close, dry, no music, no voices'),
     'leap': (3, .6, 'One large fish leaps out of a calm lake, drops fall, and it dives back in with a full splash, open air, close, no music, no voices'),
     'bell': (3, .7, 'A small brass boat bell is struck three times quickly, bright, clear and happy, close, it rings out, no music, no voices'),
     'pour': (3, .6, 'A large flat thing rises slowly out of a lake, water runs off it and drips, open air, close, no music, no voices')}
def one(n):
    f = f'{H}/sfx_{n}.mp3'; d, p, t = S[n]
    if os.path.exists(f): return f'{n}: kept'
    r = subprocess.run(['curl', '-sS', '-m', '170', '-w', '%{http_code}', '-o', f + '.part', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', '@-', 'https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128'], input=json.dumps({'text': t, 'duration_seconds': d, 'prompt_influence': p}).encode(), capture_output=True)
    if r.stdout.decode().strip() != '200': b = open(f + '.part', 'rb').read(300) if os.path.exists(f + '.part') else b''; os.path.exists(f + '.part') and os.remove(f + '.part'); return f'{n}: failed {r.stdout.decode()} {b[:200]}'
    os.rename(f + '.part', f); return f'{n}: ok'
with ThreadPoolExecutor(3) as ex: [print(x) for x in ex.map(one, sys.argv[1:] or list(S))]

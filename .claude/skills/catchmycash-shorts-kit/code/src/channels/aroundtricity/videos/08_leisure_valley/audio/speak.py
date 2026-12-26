#!/usr/bin/env python3
"""One voice take from ElevenLabs with the time of every letter: python3 speak.py <take name> [speed 1.1] [text file, default tts_text.txt] [key=value ...]
-> voice_<take>.mp3 and alignment_voice_<take>.json. Voice: Rudra (as in all Hinglish reels), eleven_multilingual_v2. The key is added by the environment's secure proxy; it is never written here."""
import base64, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); take = sys.argv[1]; speed = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1; src = sys.argv[3] if len(sys.argv) > 3 else 'tts_text.txt'
S = {'stability': 0.4, 'similarity_boost': 0.8, 'style': 0.35, 'use_speaker_boost': True, 'speed': speed}; B = {'model_id': 'eleven_multilingual_v2'}
for a in sys.argv[4:]:
    k, v = a.split('=', 1)
    if k in S: S[k] = float(v)
    else: B[k] = int(v) if k == 'seed' else v
out = f'{H}/voice_{take}.mp3'
if os.path.exists(out): sys.exit(f'{out} exists already: use a new take name')
B |= {'text': open(f'{H}/{src}', encoding='utf-8').read().strip(), 'voice_settings': S}
r = subprocess.run(['curl', '-sS', '-m', '170', '-H', 'xi-api-key: proxy-injected', '-H', 'Content-Type: application/json', '-d', '@-', 'https://api.elevenlabs.io/v1/text-to-speech/vIdhHAZdn1bGjKe1dFw8/with-timestamps?output_format=mp3_44100_128'], input=json.dumps(B).encode(), capture_output=True)
d = json.loads(r.stdout or b'{}')
if 'audio_base64' not in d: sys.exit(f'no voice: {str(d)[:300]} {r.stderr.decode()[:200]}')
open(out, 'wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'], open(f'{H}/alignment_voice_{take}.json', 'w'), ensure_ascii=False)
print(f"{take}: {len(B['text'])} characters, speech ends at {d['alignment']['character_end_times_seconds'][-1]:.2f} s")

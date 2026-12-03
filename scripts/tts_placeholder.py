# Placeholder voice + word timings from ElevenLabs (built-in voices work on the free plan; mp3 only).
# usage: XI_KEY=... python3 tts_placeholder.py lines.txt ph.mp3 words.json [voice_id]
# words.json = [[ [word, start, end], ... ] per script line], absolute seconds.
import sys, os, json, base64, urllib.request
lines = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
out_mp3, out_json = sys.argv[2], sys.argv[3]
voice = sys.argv[4] if len(sys.argv) > 4 else 'TX3LPaxmHKxFdv7VOQHJ'   # Liam; Adam = pNInz6obpgDQGcFmaJgB
text = ' '.join(lines)
req = urllib.request.Request(
    f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128',
    data=json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2'}).encode(),
    headers={'xi-api-key': os.environ['XI_KEY'], 'Content-Type': 'application/json'})
r = json.load(urllib.request.urlopen(req))
open(out_mp3, 'wb').write(base64.b64decode(r['audio_base64']))
al = r['alignment']; ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
words, cur = [], None
for c, s, e in zip(ch, st, en):
    if c.isspace():
        if cur: words.append(cur); cur = None
        continue
    if cur is None: cur = [c, s, e]
    else: cur[0] += c; cur[2] = e
if cur: words.append(cur)
out, k = [], 0
for l in lines:
    n = len(l.split()); out.append([[w, round(s, 3), round(e, 3)] for w, s, e in words[k:k + n]]); k += n
json.dump(out, open(out_json, 'w'), ensure_ascii=False, indent=1)
print('words', k, 'of', len(words), '| dur', round(words[-1][2], 2))

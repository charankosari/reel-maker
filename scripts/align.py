# Word timings for a REAL voice recording (the user's own audio) by forced alignment — any language, incl. Telugu.
# setup (once):  pip install --break-system-packages torch torchaudio --index-url https://download.pytorch.org/whl/cpu
#                pip install --break-system-packages uroman librosa
# usage: python3 align.py <voice.mp3> lines.txt words.json
# The recording must say the lines in order (small ad-libs are fine; whole extra sentences are not).
import sys, json, re, torch, torchaudio, librosa, uroman
audio, lines_p, out_p = sys.argv[1:4]
lines = [l.strip() for l in open(lines_p, encoding='utf-8') if l.strip()]
bundle = torchaudio.pipelines.MMS_FA
model, tok, aligner = bundle.get_model(with_star=False), bundle.get_tokenizer(), bundle.get_aligner()
vocab = {k for k in bundle.get_dict() if k not in ('*', '-')}
y, _ = librosa.load(audio, sr=bundle.sample_rate, mono=True)
wav = torch.tensor(y).unsqueeze(0)
ur = uroman.Uroman()
items = []                                   # (line_idx, original word, romanized)
for li, l in enumerate(lines):
    for w in l.split():
        r = ''.join(c for c in ur.romanize_string(w).lower() if c in vocab)
        items.append((li, w, r))
keep = [it for it in items if it[2]]
with torch.inference_mode():
    em, _ = model(wav)
spans = aligner(em[0], tok([it[2] for it in keep]))
ratio = wav.size(1) / em.size(1) / bundle.sample_rate
times = {}
for it, sp in zip(keep, spans):
    times[id(it)] = (round(sp[0].start * ratio, 3), round(sp[-1].end * ratio, 3))
out = [[] for _ in lines]; last = 0.0
for it in items:                             # punctuation-only words borrow the previous word's end
    s, e = times.get(id(it), (last, last)); last = e
    out[it[0]].append([it[1], s, e])
json.dump(out, open(out_p, 'w'), ensure_ascii=False, indent=1)
for i, l in enumerate(out): print(i + 1, l[0][1], '->', l[-1][2])

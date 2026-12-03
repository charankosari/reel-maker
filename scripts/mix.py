# python3 mix.py <voice audio> <music> <out.wav> — synthesizes SFX from timeline cues, ducks music under the voice, mixes
import json, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000
VOICE, MUSIC, OUT = sys.argv[1:4]
TL = json.load(open('timeline.json')); C = TL['cues']; DUR = TL['dur']
N = int(DUR * SR)
rng = np.random.default_rng(3)

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def norm(x, pk): return x / (np.abs(x).max() + 1e-9) * pk
def place(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i); buf[i:i + n] += x[:n] * g

def whirr(sec):                      # note-counter flutter: banded noise chopped at ~28 notes/s + motor hum
    n = int(sec * SR); t = np.arange(n) / SR
    noise = bp(rng.standard_normal(n), 1800, 7000)
    chop = 0.35 + 0.65 * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t))) * (0.6 + 0.4 * rng.random(n) ** 0.2)
    chop = lp(chop, 400)
    hum = 0.25 * np.sin(2 * np.pi * 110 * t) + 0.12 * np.sin(2 * np.pi * 220 * t)
    x = noise * chop + hum * 0.4
    fade = np.minimum(1, np.minimum(t / 0.05, (sec - t) / 0.05))
    return norm(x * fade, 1.0)
def tapestop():                      # whirr slowing down to nothing
    base = whirr(1.2); n = int(0.55 * SR); k = np.arange(n) / n
    rate = (1 - k) ** 1.6; pos = np.cumsum(rate); pos = pos / pos[-1] * (len(base) * 0.35)
    y = np.interp(pos, np.arange(len(base)), base) * (1 - k) ** 0.7
    return lp(y, 3000)
def _whoosh():
    n = int(0.42 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(0, n, 480):
        f = 500 + 3500 * (k / n); seg = slice(k, k + 480); out[seg] = x[seg]
    y = bp(out, 400, 5000) * np.sin(np.pi * t / t[-1]) ** 2
    return norm(y, 1.0)
def pop():
    n = int(0.09 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 30) + 300
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.025), 1.0)
def stamp():
    n = int(0.4 * SR); t = np.arange(n) / SR
    th = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 25)) * t) * env(n, 0.003, 0.12)
    sn = lp(rng.standard_normal(n), 2500) * env(n, 0.001, 0.04)
    return norm(th + 0.5 * sn, 1.0)
def slash():
    n = int(0.25 * SR); t = np.arange(n) / SR
    return norm(hp(rng.standard_normal(n), 2500) * env(n, 0.01, 0.06), 1.0)
def tap():
    n = int(0.05 * SR); return norm(bp(rng.standard_normal(n), 1500, 6000) * env(n, 0.0005, 0.006), 1.0)
def ring():
    n = int(1.3 * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 1320 * t) + 0.8 * np.sin(2 * np.pi * 1660 * t)
    trem = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 20 * t))
    gate = ((t % 0.65) < 0.4).astype(float)
    return norm(lp(tone * trem * gate, 4000) * np.exp(-t * 0.4), 1.0)
def cash():
    n = int(1.1 * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, d, o in [(2093, .5, 0), (2637, .45, 0), (3136, .6, .09), (4186, .4, .09)]:
        i = int(o * SR); m = n - i; tt = t[:m]
        y[i:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt / d * 3)
    k = int(0.12 * SR); y[:k] += bp(rng.standard_normal(k), 3000, 9000) * env(k, 0.001, 0.03) * 2
    return norm(y, 1.0)

voice = load(VOICE); music = load(MUSIC)
V = np.zeros(N); place(V, voice, 0.0)
# music: start at a lively spot, gap during the freeze, duck under voice
M = np.zeros(N); place(M, music[int(8 * SR):], 0.0)
venv = lp(np.abs(V), 6); venv = venv / (venv.max() + 1e-9)
duck = 1 - 0.55 * np.clip(venv * 6, 0, 1)
duck = lp(duck, 3)
g0, g1 = C['music_gap']; t = np.arange(N) / SR
gap = np.ones(N); gap[(t >= g0) & (t < g1)] = 0
gap = np.minimum(gap, np.clip((t - g1) / 0.5, 0, 1) + (t < g0))   # fade back in after the gap
M = M * duck * gap * 0.16
# ending: fade music over the last second
M *= np.clip((DUR - t) / 1.2, 0, 1)

S = np.zeros(N)
for a, b in C['whirr']:
    w = whirr(b - a); place(S, w, a, 0.10 if a == 0 else 0.08)
place(S, tapestop(), C['tapestop'], 0.12)
for x in C['whoosh']: place(S, _whoosh(), x - 0.12, 0.07)
for x in C['pop']: place(S, pop(), x, 0.10)
for x in C['stamp']: place(S, stamp(), x, 0.20)
place(S, slash(), C['slash'], 0.10)
place(S, tap(), C['tap'], 0.18)
place(S, ring(), C['ring'], 0.07)
place(S, cash(), C['cash'], 0.12)

mix = V * 1.0 + M + S
mix = mix / max(1.0, np.abs(mix).max() / 0.95)
import wave
with wave.open(OUT, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok', DUR, 'sfx peak', round(float(np.abs(S).max()), 3), 'music peak', round(float(np.abs(M).max()), 3))

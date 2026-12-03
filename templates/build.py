# Builds timeline.json (shots, overlays, captions, sfx cues) from words.json + audio, and extracts background frames.
# usage: python3 build.py <voice audio> [--frames]
import json, sys, os, subprocess, shutil, re

FPS = 30
AUDIO = sys.argv[1]
DO_FRAMES = '--frames' in sys.argv
LINES = json.load(open('words.json'))            # [[ [word, start, end], ... ] per line]
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', AUDIO],
                           capture_output=True, text=True).stdout) + 1.4
N = len(LINES)

def st(i): return LINES[i - 1][0][1]
def en(i): return LINES[i - 1][-1][2]
def B(i):                                           # boundary where line i's beat begins
    if i == 1: return 0.0
    if i > N: return DUR
    return round((en(i - 1) + st(i)) / 2, 3)
def w(i, frag, off=0.0, nth=0):
    hits = [x for x in LINES[i - 1] if frag in x[0]]
    return round(hits[nth][1] + off, 3)

freeze_t = w(2, 'ఆగిపోతోంది', -0.08)

# ---- shots: id, source clip, source start, t0, t1, extra options ----
SHOTS = [
    dict(id='S1', src='rupee', ss=1.5, t0=0.0, t1=freeze_t, punch=1),
    dict(id='S2', src='freeze', t0=freeze_t, t1=B(3), freeze=1),
    dict(id='S3', src='scroll', ss=0.4, t0=B(3), t1=B(4)),
    dict(id='S4', src='mirror', ss=3.0, t0=B(4), t1=w(4, 'ఇది', -0.1)),
    dict(id='S5', src='clothquality', ss=2.0, t0=w(4, 'ఇది', -0.1), t1=B(5), xf=0.45),
    dict(id='S6', src='tablet', ss=2.0, t0=B(5), t1=B(6), blur=1, xf=0.5),
    dict(id='S7', src='sareeshop', ss=0.0, t0=B(6), t1=w(6, 'కన్విన్స్', -0.1)),
    dict(id='S8', src='sareefabric', ss=1.0, t0=w(6, 'కన్విన్స్', -0.1), t1=B(7)),
    dict(id='S9', src='ui', t0=B(7), t1=w(8, 'నేరుగా', -0.05), ui='page'),
    dict(id='S10', src='ui', t0=w(8, 'నేరుగా', -0.05), t1=B(9), ui='call'),
    dict(id='S11', src='livesell', ss=1.0, t0=B(9), t1=B(10)),
    dict(id='S12', src='sareefabric', ss=4.2, t0=B(10), t1=B(11)),
    dict(id='S13', src='rupee', ss=1.2, t0=B(11), t1=DUR, speed=1.2, punch=1),
]

# ---- overlays: element id, window, animation ----
OV = [
    dict(el='hook', t0=-0.4, t1=B(2), anim='pop'),
    dict(el='online', t0=B(2), t1=freeze_t + 0.05, anim='slide'),
    dict(el='stopped', t0=freeze_t + 0.05, t1=B(3), anim='stamp'),
    dict(el='grid', t0=B(3), t1=B(4), anim='pop', fade_at=w(3, 'తొంభై', -0.05)),
    dict(el='g98', t0=w(3, 'తొంభై', 0.1), t1=B(4), anim='pop'),
    dict(el='doubt', t0=w(4, 'ఒక్క', -0.05), t1=w(4, 'ఇది', -0.05), anim='pop'),
    dict(el='bub1', t0=w(4, 'ఇది', -0.05), t1=B(5), anim='bubble'),
    dict(el='bub2', t0=w(4, 'ఇది', 0.75), t1=B(5), anim='bubble'),
    dict(el='tag', t0=B(5), t1=B(6), anim='pop', slash_at=w(5, 'సరిపోదు', -0.05)),
    dict(el='notenough', t0=w(5, 'సరిపోదు', 0.05), t1=B(6), anim='stamp'),
    dict(el='shophead', t0=B(6) + 0.05, t1=w(6, 'చూపించి', -0.05), anim='slide'),
    dict(el='chip1', t0=w(6, 'చూపించి', -0.05), t1=B(7), anim='pop'),
    dict(el='chip2', t0=w(6, 'ఎక్స్ప్లెయిన్', -0.05), t1=B(7), anim='pop'),
    dict(el='chip3', t0=w(6, 'కన్విన్స్', -0.05), t1=B(7), anim='pop'),
    dict(el='webq', t0=B(7) + 0.1, t1=w(8, 'టాక్', -0.1), anim='slide'),
    dict(el='who', t0=w(7, 'ఎవరు', -0.05), t1=w(8, 'టాక్', -0.1), anim='stamp'),
    dict(el='logoflash', t0=w(8, 'టాక్', -0.05), t1=w(8, 'బటన్', -0.15), anim='pop'),
    dict(el='btnlabel', t0=w(8, 'బటన్', -0.1), t1=w(8, 'నేరుగా', -0.05), anim='pop'),
    dict(el='live', t0=B(9), t1=B(10), anim='pop'),
    dict(el='shopphone', t0=B(9) + 0.1, t1=B(10), anim='slide'),
    dict(el='order', t0=w(10, 'సేల్', -0.05), t1=B(11), anim='pop'),
    dict(el='doubtclear', t0=B(10) + 0.05, t1=B(11), anim='slide'),
    dict(el='endlogo', t0=B(11), t1=DUR, anim='pop'),
    dict(el='free', t0=w(11, 'ఫస్ట్', -0.05), t1=DUR, anim='pop'),
    dict(el='cta', t0=B(12), t1=DUR, anim='pop'),
]
UI = dict(btn_show=w(8, 'టాక్', -0.05), tap=w(8, 'బటన్', 0.0))

# ---- captions (lines 3..12; lines 1-2 are the on-screen hook text itself) ----
def norm(x):
    return x.replace('…', '').replace('"', '').strip(',.?!')
CAPS = []
for i in range(3, N + 1):
    words = LINES[i - 1]
    # merge the brand into one caption word
    out = []; k = 0
    while k < len(words):
        if words[k][0] == 'టాక్' and k + 2 < len(words) and words[k + 1][0] == 'టు' and words[k + 2][0].startswith('సెల్లర్'):
            out.append(['TalkToSeller' + words[k + 2][0][len('సెల్లర్'):], words[k][1], words[k + 2][2]]); k += 3
        else:
            out.append(words[k]); k += 1
    cur = []
    for x in out:
        brk = bool(cur) and (len(cur) >= 3 or len(' '.join(norm(c[0]) for c in cur + [x])) > 22 or re.search(r'[,.?!…]$', cur[-1][0]))
        if brk:
            CAPS.append(cur); cur = []
        cur.append(x)
    if cur: CAPS.append(cur)
CAPS = [dict(s=p[0][1], e=p[-1][2], w=[[norm(x[0]), x[1], x[2]] for x in p]) for p in CAPS]
CAP_HIDE = [[B(7), B(8)]] + [[S['t0'], S['t1']] for S in SHOTS if S['id'] == 'S10']   # these beats carry their own text

# ---- sound cues ----
CUES = dict(
    whirr=[[0.0, freeze_t], [B(11), DUR]],
    tapestop=freeze_t, music_gap=[freeze_t, B(3)],
    whoosh=[S['t0'] for S in SHOTS if S['id'] in ('S3', 'S4', 'S6', 'S7', 'S9', 'S11', 'S12', 'S13')],
    pop=[o['t0'] for o in OV if o['el'] in ('chip1', 'chip2', 'chip3', 'bub1', 'bub2', 'doubt', 'g98', 'free', 'cta', 'logoflash', 'live')],
    stamp=[o['t0'] for o in OV if o['el'] in ('stopped', 'notenough', 'who')],
    slash=w(5, 'సరిపోదు', -0.05), tap=UI['tap'], ring=w(8, 'నేరుగా', 0.05),
    cash=w(10, 'సేల్', 0.0),
)

TL = dict(fps=FPS, dur=round(DUR, 3), shots=SHOTS, ov=OV, ui=UI, caps=CAPS, cap_hide=CAP_HIDE, cues=CUES)

# ---- frames ----
if DO_FRAMES:
    shutil.rmtree('frames', ignore_errors=True); os.makedirs('frames')
    for S in SHOTS:
        d = f"frames/{S['id']}"; os.makedirs(d)
        if S['src'] in ('ui',): S['n'] = 0; continue
        if S['src'] == 'freeze':
            prev = sorted(os.listdir('frames/S1'))[-1]; shutil.copy(f'frames/S1/{prev}', f'{d}/00001.jpg'); S['n'] = 1; continue
        dur = S['t1'] - S['t0'] + 0.1; sp = S.get('speed', 1.0); xf = S.get('xf', 0.5)
        vf = f"setpts=PTS/{sp},fps={FPS},scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*{xf}:0"
        if S['src'] in ('mirror', 'livesell', 'scroll', 'sareeshop', 'sareefabric'):
            vf = f"setpts=PTS/{sp},fps={FPS},scale=1080:-2:flags=lanczos,crop=1080:1920:0:(ih-1920)/2"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(S['ss']), '-i', f"stock/{S['src']}.mp4", '-t', str(dur * sp),
                        '-vf', vf, '-q:v', '3', f'{d}/%05d.jpg'], check=True)
        S['n'] = len(os.listdir(d))
    TL['shots'] = SHOTS

for S in SHOTS:
    d = f"frames/{S['id']}"
    if os.path.isdir(d): S['n'] = len(os.listdir(d))
TL['shots'] = SHOTS
json.dump(TL, open('timeline.json', 'w'), ensure_ascii=False, indent=1)
for S in SHOTS: print(S['id'], S['src'], round(S['t0'], 2), round(S['t1'], 2), S.get('n', ''))
print('dur', TL['dur'], 'caps', len(CAPS))

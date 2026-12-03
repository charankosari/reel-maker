---
name: reel-maker
description: Make a vertical 9:16 promo reel (Instagram Reels / YouTube Shorts, 30–50s) for a product from a script and a voiceover - hook-first, footage per line, animated text, word-synced captions, SFX and music. Use for any "make a reel / short / promo video" request.
---

# Reel maker

A reel is built as **one HTML stage drawn frame by frame**: stock footage frames as the background,
HTML/CSS overlays on top, everything timed to the **word timings of the voiceover**. Playwright
screenshots each frame, ffmpeg encodes, numpy synthesises the sound effects, and the music ducks
under the voice.

```
script (lines.txt) ──► voice ──► words.json (per-word times)
                                   │
            beat plan (build.py) ◄─┘──► timeline.json ──► stage.html ×1200 frames ──► video
                                   └──► sound cues ──► mix.py ──► mix.wav ──► -14 LUFS ──► final.mp4
```

Output: 1080×1920, 30 fps, H.264 CRF 18, AAC 192k, −14 LUFS.

## 0. Setup (once per machine)

```bash
pip install --break-system-packages numpy scipy pillow
npm i -g playwright            # or use a pre-installed Playwright + Chromium
mkdir fonts && cd fonts && npm i @fontsource/anek-telugu @fontsource-variable/bricolage-grotesque && cd ..
# only for aligning a real recording:
pip install --break-system-packages torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install --break-system-packages uroman librosa
```

Project folder layout (run every script from here):
```
lines.txt   words.json   timeline.json   build.py   stage.html
stock/  music/  assets/ (logo, product image)  fonts/  frames/  seg/  check/
```
Start a new reel by copying `templates/build.py` and `templates/stage.html` into the project folder.

## 1. Hook and script first, visuals second

The first 1–3 seconds decide the reel. Before writing anything, settle the hook:
- **Visual hook**: the first frame must already be moving and say something. Pick one strong,
  real-world image tied to the product's payoff (e.g. a cash counting machine for "sales").
  Make 3–10 short hook previews and let the user pick. Don't decide alone.
- **Text hook on frame 0**: big text visible from the very first frame (start its overlay at t0 = −0.4
  so it isn't mid-animation at t=0).
- **Story loop**: care → curious → surprise → curious. Open a question in the hook, pay it off late.
- **Templates that work**: theory ("ఈ ఒక్క app వాడితే…"), "it's NOT X", POV, negative ("98 out of 100 leave").
- **Loop the ending** back to the first shot so replays feel seamless (the end card sits on the hook footage).
- 30–50s. One idea per line. 10–14 lines. The CTA line names exactly one action ("Comment LINK").
- The user aligns the final script wording. Never change his script; ask.
- Measure afterwards: avg watch time < 3s means the hook is dead, 6s+ is a winner. Suggest Instagram
  **Trial Reels** to A/B two hooks with the same body.

## 2. Voice → words.json

`words.json` is `[[ [word, start, end], ... ] per script line]` in absolute seconds. Everything is timed from it.

- **User's own recording (preferred, final):** `python3 scripts/align.py voice.mp3 lines.txt words.json`
  (MMS forced alignment, works for Telugu). If the recording differs from lines.txt, fix lines.txt to
  match what was actually said, then align.
- **Placeholder while waiting:** `XI_KEY=... python3 scripts/tts_placeholder.py lines.txt ph.mp3 words.json`
  (ElevenLabs built-in voice, mp3 only on free plan). Tell the user it's a placeholder.
- **Never cut, trim or speed the user's audio.** Play the file whole, from t=0. Shots change at the
  midpoint of the pause between lines; the audio is never edited to fit the video.

## 3. Footage

- One distinct clip per beat. Match the clip to the **noun on screen at that moment**.
- Sources: Pexels (`scripts/pexels_probe.sh <id>` for older ids; for newer ids read the file URL from the
  video page with a web fetch tool). Music: incompetech.com (Kevin MacLeod, CC BY 4.0 → caption credit
  required). Mixkit/Pixabay often block scripted downloads.
- **No visible brand logos or other companies' names** in clips or mock UIs. Invent shop names
  (e.g. "Sri Lakshmi Silks") and customer names.
- Look at every clip before using it: `ffmpeg -ss <t> -i clip.mp4 -frames:v 1 x.jpg` at 15/50/85%.
- Product UI moments (product page, incoming call, order placed) are drawn in HTML, not stock.

## 4. Beat plan → build.py

Write a table first, one row per script line: footage, on-screen text, overlay graphic, sound.
Then encode it in `build.py` (see `templates/build.py`, the "machine that stops" reel):

- `B(i)` = boundary where line i's beat starts (midpoint of the pause). `w(i, 'word', off)` = start of a word.
- `SHOTS`: background per time range. Options: `ss` (clip start), `punch` (slow zoom), `freeze`
  (hold the previous shot's last frame, grey + zoom), `blur` (behind a graphic), `speed`, `xf`
  (horizontal crop position for landscape clips), `ui='page'|'call'` (HTML screens).
- `OV`: overlays keyed to words (`t0=w(4,'ఇది')`), animations `pop | slide | stamp | bubble`.
- `CAPS`: auto-built word-by-word captions, ≤3 words / ≤22 chars per group, brand words merged.
- `CAP_HIDE` + the `busy` list in stage.html: **hide captions whenever the same words are already big on
  screen.** Duplicate text looks sloppy.
- `CUES`: SFX times derived from the same shots/overlays, so sound always lands on the cut.

Run `python3 build.py voice.mp3 --frames` (extracts background frames) or without `--frames` after
changes that don't touch footage.

## 5. Design rules

- Fonts: Anek Telugu 800 for Telugu/Indian text, Bricolage Grotesque for Latin/UI. Text white,
  16px dark stroke (`-webkit-text-stroke` + `paint-order: stroke fill`), **yellow #FFD23F for the one
  word that matters**, red for loss/negative.
- Brand colours (TalkToSeller): green #245c43, light green #cfe3d2, ink #16181d. Swap per product.
- Safe zones: keep text between y≈250 and y≈1560. Instagram's UI covers the top ~220px and bottom ~360px.
- Captions at top 1380px, 84px, current word yellow and scaled 1.08, upcoming words dimmed.
- Every cut gets a small punch-in (scale 1.07 → 1 over 0.3s). Hard cuts, no crossfades.
- Turn numbers into pictures: "98 of 100 leave" → a 10×10 people grid where 98 fade out.
- Use SVG icons (checks, phone, camera), never emoji.
- Product beats show the actual flow: tap the button (finger + ripple) → incoming call → live call → order placed.
- End card: logo lockup + offer pill + one CTA card, over the hook footage.

## 6. Check before the full render

```bash
NODE_PATH=$(npm root -g) node scripts/still.js 0 3 7.6 12 16.5 19.5 24.6 28 32 36.5   # → check/still_*.jpg
```
Make a contact sheet and **look at it**. Check: text on frame 0, nothing overlapping (labels vs
captions vs cards), no text in IG zones, no brand logos, captions not duplicating on-screen text,
the counter/footage actually moving (if every still shows the same bg frame, `timeline.json` lost the
`n` frame counts → rerun build.py).

## 7. Sound

```bash
python3 scripts/mix.py voice.mp3 music/track.mp3 mix.wav
bash scripts/finish_audio.sh mix.wav mix.m4a        # → -14 LUFS, limiter
```
- Voice at full level, whole file, from t=0.
- Music ~0.16 gain, ducked ~55% under speech, starts 8s into the track, fades out over the last 1.2s.
  A silent gap in the music on the "freeze / problem" moment makes it hit.
- SFX are synthesised (no downloads): whirr (machine), tape-stop (freeze), whoosh (cuts), pop
  (overlays), stamp (big words), slash, tap, ring, cha-ching. Keep SFX peak around 0.2 so they sit
  under the voice. The user complained when SFX were too loud.
- Edit cue functions in mix.py to add new sounds; edit `CUES` in build.py to time them.

## 8. Render and deliver

```bash
bash scripts/runall.sh mix.m4a final.mp4      # 4 parallel Chromium workers, ~2.5 min for 40s
python3 scripts/contact_sheet.py final.mp4 check/final.jpg 1 4.3 9.8 14 18.5 26 29 33 38
```
- Look at the contact sheet of the **encoded** file before sending.
- More than 4 parallel workers can run out of memory on an 8 GB machine.
- To fix one part, re-render just that segment (`node scripts/render.js 0 10 seg/a.mp4`) and rerun the
  concat + mux lines at the end of runall.sh. Audio-only changes: remux with `-c:v copy`.
- When the user sends his own voice: `align.py` → `build.py` (no `--frames` unless shots changed length a lot,
  then with) → stills → mix → render.

Deliver with: what the reel does beat by beat (short), that the voice is a placeholder if it is, and
the music credit line for the caption.

## Gotchas

- Seeking video elements in the browser returns stale frames. That's why backgrounds are pre-extracted
  JPGs, one per output frame.
- `scale=-2:1920,crop=1080:1920` for landscape clips; `scale=1080:-2,crop=1080:1920` for portrait.
- A clip that's too short for its shot: lower `ss` or `speed`, never loop it backwards.
- Don't commit or push in the user's repos; write files and let him commit.
- Never print API keys. Read them into a chmod-600 scratch file, delete after use.

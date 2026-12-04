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

**Scripts and templates** live in https://github.com/charankosari/reel-maker (`scripts/`, `templates/`,
`examples/`). If they aren't next to this file, clone that repo first:
`git clone https://github.com/charankosari/reel-maker.git`. Paths below are relative to it.

Works for any product (TalkToSeller, HeyRik, …): swap the script, footage, brand colours, logo and the
product-UI screens in stage.html; the method stays the same.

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
  Voice IDs that work on the free plan via API: **Liam `TX3LPaxmHKxFdv7VOQHJ`** (default, used for the
  first TalkToSeller reel), Adam `pNInz6obpgDQGcFmaJgB`. Model `eleven_multilingual_v2`. Library voices
  are blocked on the free plan's API; the user can generate those on the website and send the mp3.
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
- Boxes hug their text; stacked items keep ≥40px gaps; footage behind text-heavy graphics is blurred (see section 6).
- Product beats show the actual flow: tap the button (finger + ripple) → incoming call → live call → order placed.
- End card: logo lockup + offer pill + one CTA card, over the hook footage.

## 6. Common mistakes — never ship these

Each of these reached the user once. Check every still for all of them.

1. **Caption on top of a graphic.** The word captions (y≈1380) ran over the people grid. Any graphic
   that reaches below y≈1340 must either end above the caption line or hide the captions while it's on
   (add it to the `busy` list). Graphics and captions never share pixels.
2. **Caption repeating what's already on screen.** Captions under speech bubbles, check-mark chips,
   the logo lockup or a big stamp say the same words twice and float as loose fragments. Hide captions
   for the whole time a graphic shows the spoken words (`busy` list: grid, bub1, chip1, logoflash, doubt,
   shophead, who, notenough, btnlabel, doubtclear, g98, cta).
3. **Lopsided boxes: text on one side, empty space on the other.** A bubble/card with a fixed or max width
   wraps the text and leaves a blank half. Size boxes to their text: `display:inline-block;
   white-space:nowrap` (or shorter copy). Never a wrapped line inside a wide box. Chat bubbles: the first
   from the left, the reply from the right, each hugging its text.
4. **Overlapping stacked items.** The check-mark chips collapsed into each other because the render loop
   set `display:block` on a flex element, so the icon dropped above the text. Overlays that are flex
   carry `data-d="flex"` and the loop shows them with `el.dataset.d || 'block'`. Stacked items need
   a gap ≥ 40px between their boxes. Measure, don't guess.
5. **Busy background fighting the message.** Shop shelves, a product page or a counting machine behind
   a logo, chips, bubbles or the people grid makes everything feel crazy. While a text-heavy graphic is
   on, blur the footage (≈10px) and darken it ~30% (`FOCUS` list: grid, bub1, chip1, order, endlogo), and
   blur the HTML page behind the logo and the "website" question. The footage comes back sharp when the
   graphic leaves.
6. **Uneven grids/icons.** Rows of icons must be centred in their card with equal margins and must fit
   inside it. Check the card's box with `getBoundingClientRect()` if a still looks off-centre.
7. **Two big texts at once.** The "online" line and the "stopped" stamp overlapped. When a new big text
   appears, end the previous one at that moment.
8. **First frame without text.** The hook text overlay starts at t0 = −0.4 so frame 0 shows it fully.
9. **Wrong people for the audience.** A Western actress with American voices in a reel for Indian businesses
   scored 0.5/10. Match faces, places, names, accents and the business to the audience (Indian shop, Indian
   names, Indian-accented voices — ElevenLabs v3 takes an `[Indian English accent]` tag).
10. **Fake lip-sync.** Never put generated speech over a stock actor whose mouth is moving. Show hands at work,
   POV shots, backs of heads, listeners — anything where no mouth has to match the voice.
11. **Too slow.** A 30-second phone call on one actress was boring. Cut every 1–3 s, punch in on each cut,
   keep the whole reel ≤ 35 s, put the twist in the last quarter.
12. **Cheap-looking text boxes.** White label boxes on everything read as amateur. Use big kinetic type
   (Geist/Bricolage 800–850, 100–150 px, tight tracking, soft shadow), one gradient/yellow accent word, words
   popping in as spoken, and no boxes except one CTA pill.
13. **Captions lingering into the next speaker.** End each caption group at the next line's start, not just
   word end + 0.35 s, or the customer's words show over the shop's shot.
14. **Hidden-but-spaced words.** Don't render upcoming words at opacity 0 (they still take space and push the
   visible words off-centre). Only render words that have been spoken.

**Voices for dialogue:** ElevenLabs `POST /v1/text-to-dialogue/with-timestamps`, `model_id: eleven_v3`,
`inputs: [{text, voice_id}]` with audio tags ([laughs], [warm], [Indian English accent]) gives natural
back-and-forth with laughs and "mm-hmm"s; `voice_segments` give each turn's times. The free plan has no
commercial licence: upgrade before posting ads, or use the product's own voices.
**Footage:** Pexels blocks automated search now. Coverr (`https://coverr.co/stock-video-footage/<topic>`,
files at `https://cdn.coverr.co/videos/<baseFilename>/1080p.mp4`, free, no credit) works; check the last
seconds of Coverr clips for a watermark.

## 7. Check before the full render

```bash
NODE_PATH=$(npm root -g) node scripts/still.js 0 3 7.6 12 16.5 19.5 24.6 28 32 36.5   # → check/still_*.jpg
```
Make a contact sheet and **look at it**, one still per graphic (when each graphic is fully in), and go
through section 6 item by item. Also check: no text in IG zones, no brand logos,
the counter/footage actually moving (if every still shows the same bg frame, `timeline.json` lost the
`n` frame counts → rerun build.py).

## 8. Sound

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

## 9. Render and deliver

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

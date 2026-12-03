# reel-maker

A Claude skill for making 9:16 promo reels (Instagram Reels / YouTube Shorts) from a script and a voiceover.
The instructions Claude follows are in `SKILL.md`.

```
SKILL.md                 the method: hook → voice timings → beat plan → stills check → sound → render
scripts/
  align.py               word timings for a real recording (forced alignment, works for Telugu)
  tts_placeholder.py     placeholder voice + word timings from ElevenLabs
  render.js              draws stage.html frame by frame and encodes a segment
  still.js               single frames for checking before a full render
  mix.py                 synthesised SFX + ducked music + voice → mix.wav
  finish_audio.sh        loudness to -14 LUFS
  runall.sh              4-way parallel render, concat, mux audio
  contact_sheet.py       strip of frames from a finished video
  pexels_probe.sh        direct mp4 URL for a Pexels video id
templates/
  build.py               beat plan → timeline.json (example: "The machine that stops")
  stage.html             the stage: overlays, product page, call screen, captions, end card
examples/machine-that-stops/
  lines.txt, words.json  the script and word timings that produced the TalkToSeller reel
```

Install it: copy this folder into `~/.claude/skills/reel-maker/`, or upload the zip under
claude.ai → Settings → Capabilities → Skills.

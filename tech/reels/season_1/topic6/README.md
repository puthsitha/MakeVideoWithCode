# Tech Reels Season 1 — Topic #6

**Can You Become an iOS Developer in Cambodia Without a $2,000 MacBook?**
*រៀន iOS Dev នៅកម្ពុជា អត់មាន MacBook $2,000 បានអត់?!*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Pop-Art Meme Comic (Halftone + Neo-Brutalist Hard Shadow)
- **Voices:** `assets/voices/stories/chavchet_male.wav`, `assets/voices/stories/khunneary_female.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`checkbox`, s3_checklist_b=`strikethrough`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic6/generate_vo.py
.venv/bin/python tech/reels/season_1/topic6/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic6/render_1080p.py
```

# Tech Reels Season 1 — Topic #4

**Building a Real KHQR / Bank Payment Flow in Mobile Apps (Under the Hood)**
*បង្កើតប្រព័ន្ធបង់ប្រាក់ KHQR ពិតប្រាកដក្នុង Mobile App (Under The Hood)*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Under The Hood (Cream Dot-Grid + Organic Ink)
- **Voices:** `assets/voices/fun/cg_voice_sample.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`checkbox`, s3_checklist_b=`strikethrough`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic4/generate_vo.py
.venv/bin/python tech/reels/season_1/topic4/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic4/render_1080p.py
```

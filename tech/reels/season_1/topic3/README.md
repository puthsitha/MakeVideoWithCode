# Tech Reels Season 1 — Topic #3

**Why Your App Runs Smooth on Your Phone, But Lags on a $100 Android**
*ហេតុអ្វី App រលូនលើទូរស័ព្ទអ្នក តែ Lag លើ Android $100?!*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Performance Profiler (Carbon + Amber-Crimson)
- **Voices:** `assets/voices/stories/khunneary_female.wav`, `assets/voices/stories/chavchet_male.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`checkbox`, s3_checklist_b=`strikethrough`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic3/generate_vo.py
.venv/bin/python tech/reels/season_1/topic3/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic3/render_1080p.py
```

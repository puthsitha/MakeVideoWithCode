# Tech Reels Season 1 — Topic #8

**Google Play & App Store Rejected My App?! Top 7 Reasons Juniors Get Blocked**
*Google Play & App Store Reject App?! មូលហេតុធំៗទាំង 7 ដែល Junior ត្រូវ Block!*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Kraft Sketchbook Stickman Explainer (Warm Kraft + Crimson Ink)
- **Voices:** `assets/voices/singers/4T5_Male.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`checkbox`, s3_checklist_b=`checkbox`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic8/generate_vo.py
.venv/bin/python tech/reels/season_1/topic8/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic8/render_1080p.py
```

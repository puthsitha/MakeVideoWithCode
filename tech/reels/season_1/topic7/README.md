# Tech Reels Season 1 — Topic #7

**Stop Building Todo Apps: Build This 1 Portfolio App to Get Hired**
*ឈប់ធ្វើ Todo App! ធ្វើ Portfolio App 1 នេះដើម្បីបានការងារ Junior ភ្លាម!*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Dry-Erase Whiteboard Studio (Crisp White + Marker Sketch)
- **Voices:** `assets/voices/stories/khunneary_female.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`strikethrough`, s3_checklist_b=`strikethrough`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic7/generate_vo.py
.venv/bin/python tech/reels/season_1/topic7/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic7/render_1080p.py
```

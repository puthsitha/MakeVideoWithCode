# Tech Reels Season 1 — Topic #2

**Fixing Broken Khmer Fonts & Line-Breaking in Mobile Apps 100%**
*បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់ក្នុង Mobile App — វិធីដោះស្រាយ 100%*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** Typography Lab (Dark Slate + Neon Cyan)
- **Voices:** `assets/voices/stories/chavchet_male.wav`
- **Checklist Effects (Blur-Reveal + Randomized Completion):** s2_checklist_a=`checkbox`, s3_checklist_b=`checkbox`
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/topic2/generate_vo.py
.venv/bin/python tech/reels/season_1/topic2/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/topic2/render_1080p.py
```

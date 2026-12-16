# Season 2 — Episode 19: Freelance vs Tech Job in Cambodia ($500 vs $5,000) & Avoiding Scams

**Visual Style:** Hand-Inked True-Story Comic (`vidraft-ai.com/skills/stickman-hand-inked-true-story-video-maker` inspiration)  
**Voices:** Dual-host Khmer VO (`Neay_Kroeun_Mad_male.wav` Senior Agency Veteran + `Neay_Kroeun_Pity_male.wav` Junior Freelancer) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom `112 BPM` Acoustic Gypsy-Jazz & Upright Bass Comic Song (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), warm sunlit sepia sketchbook background with red margin rule, hand-inked brush stickman drama panels in synchronized alternating split-stage layout, corner-only active ink brackets, animated bottom comic/freelance icon strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 112 BPM Acoustic Comic Song, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_comic.py`](engine_comic.py) — Hand-inked sepia sketchbook renderer with animated stickman vignettes, 18 synchronized comic/financial split-stage diagrams, corner-only ink brackets, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, animated bottom strip, and CoreText Khmer typography (`KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene comic curriculum covering Tech Job vs Freelance, `$500` ($2.50/hr) vs `$5,000` Breakdown & ROI, 3 Scammer Red Flags, `40/30/30` SOW + Git Hold Shield, 30-Day Bug Warranty + Retainers, High-Ticket B2B/Global Deals, Checklist, and Season 2 Finale EP #20 (*Junior \$400 to Senior \$2,000+ 2027 Roadmap — 35mm Archival Film*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders Hand-Inked Comic thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves multi-slot verification PNGs per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic19/generate_vo.py

# 2. Generate 2027 Hand-Inked Comic thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic19/generate_thumbnail.py

# 3. Render multi-slot preview keyframes first
.venv/bin/python tech/youtube/season_2/topic19/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic19/render_1080p.py
```

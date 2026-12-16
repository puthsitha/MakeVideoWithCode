# Season 2 — Episode 20 (Season Finale): Junior (\$400) to Senior (\$2,000+) Mobile Dev in Cambodia (2027 Roadmap)

**Visual Style:** 35mm Archival Prestige Documentary (`vidraft-ai.com/skills/documentary-archival-film-grade` inspiration)  
**Voices:** Dual-host Khmer VO (`king_male.wav` Staff Mobile Architect + `khunneary_female.wav` Junior Dev) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom `88 BPM` Cinematic Documentary Piano, Cello Drone & Soft Felt Score (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), warm golden-hour archival charcoal backdrop with 35mm outer sprocket rails, synchronized alternating split-stage documentary charts, corner-only active brackets, animated bottom 35mm strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 88 BPM Documentary Piano & Cello score, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_archival.py`](engine_archival.py) — Procedural 35mm Archival charcoal-gold documentary engine (drifting bokeh light pools, 35mm sprocket rails, career staircase vignettes, 18 synchronized documentary split-stage charts, corner-only active brackets, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, animated bottom strip, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene finale curriculum covering Cambodia 2027 Salary Tiers, Production Stack Hard Skills, End-to-End Ownership Mindset, Team Force Multiplier (PR/RFC/Mentoring), AI Era 2027 Judgment, English & Impact Negotiation Leverage, Senior Checklist, and Season 2 Wrap + Season 3 Preview outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders 35mm Archival Prestige Documentary thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves multi-slot verification PNGs in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic20/generate_vo.py

# 2. Generate 2027 35mm Archival thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic20/generate_thumbnail.py

# 3. Render multi-slot preview keyframes first
.venv/bin/python tech/youtube/season_2/topic20/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic20/render_1080p.py
```

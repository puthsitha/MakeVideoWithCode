# Season 2 — Episode 16: Shrink APK/IPA 60% & Cut Cold Start Time in Half

**Visual Style:** 3D X-Ray Cutaway Lab (`vidraft-ai.com/skills/zack-d-films-like-3d-video-prompt-engine` inspiration)  
**Voices:** Dual-host Khmer VO (`4T5_Male.wav` Senior Performance Lead + `tena_male.wav` Junior Dev) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom 122 BPM Clinical Electro-Pulse Lab Song (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), corner-only active brackets, animated clinical gradient backdrop, animated bottom X-Ray telemetry strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 122 BPM Clinical Electro-Pulse Lab Song, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_xray.py`](engine_xray.py) — Procedural 3D X-Ray Cutaway Lab renderer (animated orbiting clinical titanium-ice gradient, glowing translucent smartphone X-Ray layer dissection + sweeping scan beam, corner-only active brackets, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, animated bottom X-Ray telemetry rail & 5 icons, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene visual curriculum covering 120MB bloat diagnosis, Build Analyzer/`--analyze-size`, WebP/SVG/Font Diet, AAB & `--split-per-abi`, R8/Tree-Shaking/Hermes, Cold-Start white-screen anatomy, Parallel/Cache-First/Baseline Profiles speedups, Production Checklist, and Episode #17 (*Mobile CI/CD: GitHub Actions & Fastlane — Editorial Broadcast Telemetry*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders the 3D X-Ray Cutaway phone comparison thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves 1 verification PNG per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic16/generate_vo.py

# 2. Generate 2027 X-Ray Lab thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic16/generate_thumbnail.py

# 3. Render preview keyframes first (1 PNG per scene)
.venv/bin/python tech/youtube/season_2/topic16/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic16/render_1080p.py
```

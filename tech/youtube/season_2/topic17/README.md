# Season 2 — Episode 17: Mobile CI/CD (GitHub Actions & Fastlane!)

**Visual Style:** Editorial Broadcast Telemetry (`github.com/HeyChengC/wallstreet-explainer` inspiration)  
**Voice:** Authoritative Broadcast Khmer VO (`aba_male.wav`) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom 116 BPM Editorial Broadcast Newsroom Groove (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), corner-only active brackets, animated ivory/sage/gold studio backdrop, animated bottom CI/CD ticker strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 Khmer VO cues (`aba_male.wav`), mixes MyInstants meme SFX, ducks 116 BPM Editorial Broadcast Newsroom Groove, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_editorial.py`](engine_editorial.py) — Procedural Editorial Broadcast Telemetry renderer (animated ivory-cream/sage/brass studio backdrop, dark forest-slate Live CI/CD Pipeline Monitor stage, corner-only active targeting brackets, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, animated bottom CI/CD ticker strip & 5 icons, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene visual curriculum covering Friday night manual-build disasters, dirty-env/keystore risks, 3-stage CI/CD pipeline, smart GitHub Actions YAML caching & runners, Fastlane `match` / `.jks` Base64 / `.p8` store auth, QA vs Staged Rollout tracks, CI/CD stack comparison, Production Checklist, and Episode #18 (*Real-Time Tracking & Chat Under the Hood — 2.5D Phnom Penh Map Parallax*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders the Editorial Broadcast Telemetry thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves 1 verification PNG per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic17/generate_vo.py

# 2. Generate 2027 Editorial Telemetry thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic17/generate_thumbnail.py

# 3. Render preview keyframes first (1 PNG per scene)
.venv/bin/python tech/youtube/season_2/topic17/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic17/render_1080p.py
```

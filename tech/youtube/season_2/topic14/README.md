# Season 2 — Episode 14: Push Notifications (FCM/APNs) & Deep Links

**Visual Style:** 3D Paper-Cut Craft Shadowbox (`github.com/0xS4N4TG/papercut-explainer` inspiration)  
**Voices:** Dual-host Khmer VO (`like_male.wav` Senior Dev + `khunneary_female.wav` Junior Dev) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom 114 BPM F-Major Paper-Craft Marimba BGM (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 114 BPM F-Major Paper-Craft Marimba BGM, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_papercut.py`](engine_papercut.py) — Procedural 3D Paper-Cut Craft Shadowbox renderer (warm cream cardstock backdrop, multi-layered coral/sage/mustard cut-paper waves, tactile paper cards, frosted `LOCKED •••` upcoming blurs, randomized `strikethrough` / `checkbox ✓` completions, animated paper-cut host characters, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene structural curriculum covering FCM/APNs flow, 3 App States, Custom Schemes vs Universal/App Links, Telegram & FB In-App WebView fixes, Unified Central Router + Auth Guard, Android 13+/iOS `.p8` gotchas, Ship Checklist, and Episode #15 (*Clean Architecture vs Feature-First Folders — 3D Claymation Studio*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders the 3D Paper-Cut Shadowbox smartphone routing poster thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves 1 verification PNG per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic14/generate_vo.py

# 2. Generate 2027 Paper-Cut Shadowbox thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic14/generate_thumbnail.py

# 3. Render preview keyframes first (1 PNG per scene)
.venv/bin/python tech/youtube/season_2/topic14/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic14/render_1080p.py
```

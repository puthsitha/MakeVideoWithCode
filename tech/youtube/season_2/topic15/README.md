# Season 2 — Episode 15: Clean Architecture vs Feature-First Folders

**Visual Style:** 3D Claymation Studio (`github.com/jjietay/clayducation` inspiration)  
**Voices:** Dual-host Khmer VO (`pu_nouy_male.wav` Senior Dev + `tena_male.wav` Junior Dev) via MLX `VoxCPM2-8bit` (phonetic Khmer TTS: `BLoC → ប្លុក`, `Zustand → ហ្សូតាន់`)  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom 118 BPM G-Major Claymation Studio Song (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), animated pastel gradient backdrop, bottom animated clay conduit & icon strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 118 BPM G-Major Claymation Song, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_clay.py`](engine_clay.py) — Procedural 3D Claymation Studio renderer (animated orbiting pastel daylight clay backdrop, sculpted rounded clay pillow cards with glossy top-left bevels, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, squishy animated clay figurines, animated bottom clay strip & icons, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- [`scenes.py`](scenes.py) — 10-scene visual curriculum covering the 14-file Clean Arch maze, Layer-First traps, Pass-Through UseCase tax, Feature-First co-location, Pragmatic Hybrid topology, `core/` vs `shared/` vs `utils/`, Team-Size matrix (`1-2`, `3-8`, `10+`), Architect Checklist, and Episode #16 (*Shrink 120MB APK/IPA 60% & Cut Cold-Start 50% — 3D X-Ray Cutaway Lab*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders the 3D Claymation Studio comparison thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves 1 verification PNG per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic15/generate_vo.py

# 2. Generate 2027 Claymation Studio thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic15/generate_thumbnail.py

# 3. Render preview keyframes first (1 PNG per scene)
.venv/bin/python tech/youtube/season_2/topic15/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic15/render_1080p.py
```

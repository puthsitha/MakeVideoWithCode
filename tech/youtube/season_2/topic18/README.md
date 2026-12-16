# Season 2 — Episode 18: Real-Time Tracking & Chat Under the Hood

**Visual Style:** 2.5D Phnom Penh Map Parallax (`github.com/sanskarprajapati/parallax-doc` inspiration)  
**Voices:** Dual-host Khmer VO (`4T5_Male.wav` Senior Realtime Architect + `khunneary_female.wav` Junior Dev) via MLX `VoxCPM2-8bit`  
**Audio:** Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) + Custom 120 BPM Twilight Synthwave City-Drive Song (`-16 LUFS`)  
**Specs:** `1920×1080` (`30 fps`, `H.264` `bt709`), Safe Area (`X: 160..1760`, `Y: 96..984`), corner-only active brackets, drifting twilight Phnom Penh city-map backdrop, 2.5D live Rider pin route stage, animated bottom WebSocket/GPS strip (`y: 1004..1056`), top-right **Tech Time** watermark, external synced Khmer SRT (`output/subtitles.srt`), `2027`-stamped thumbnails (`1920×1080` & `<2 MB` `1280×720`).

---

## Files

- [`generate_vo.py`](generate_vo.py) — Synthesizes 28 dual-host Khmer VO cues, mixes MyInstants meme SFX, ducks 120 BPM Twilight Synthwave Song, normalizes master WAV to `-16 LUFS`, and writes `output/timings.json` + `output/subtitles.srt`.
- [`engine_map.py`](engine_map.py) — Procedural 2.5D Phnom Penh Map Parallax + synchronized split-stage Re-Motion explainer renderer (live typing IDE, Phnom Penh flyover/building `±30m` GPS jump, `lerp` curve, official web-sourced Android Foreground Service, Firebase FCM, & Redis Pub/Sub reference overlays, corner-only glowing targeting brackets, frosted `LOCKED •••` blur reveals, randomized `strikethrough` / `checkbox ✓` completions, animated bottom map/WS telemetry strip, CoreText Khmer renderer with `KhmerMN-Bold` `ៀវ` guard).
- `assets_ref/` — Verified web-sourced official reference diagrams (`android_fgs_manager.png`, `fcm_arch_ref.png`, `redis_pubsub_ref.png`) embedded inside the split-stage chapters.
- [`scenes.py`](scenes.py) — 10-scene visual curriculum covering Polling vs WebSockets vs SSE, Client-Side GPS `lerp` + Bearing + Map Snap, Battery Survival (`distanceFilter`, Foreground Service), Ping/Pong Heartbeat + Exponential Backoff + Jitter + Delta Sync, Optimistic Chat + `ACK`/`READ` + FCM Fallback, Redis GEO + Pub/Sub Scaling, Live Checklist, and Episode #19 (*Freelance vs Tech Job in Cambodia: $500 vs $5,000 — Hand-Inked Comic*) outro.
- [`generate_thumbnail.py`](generate_thumbnail.py) — Renders the 2.5D Phnom Penh Map Parallax thumbnails (`output/thumbnail_1920x1080.png` & `output/thumbnail_1280x720.png`).
- [`render_1080p.py`](render_1080p.py) — Pipes `1920×1080` RGB24 frames to `ffmpeg` (`--preview-only` saves multi-slot verification PNGs per scene in `output/preview_frames/`).
- [`METADATA.md`](METADATA.md) — Ready-to-upload YouTube titles, description with synced chapter timestamps, pinned comment, hashtags, and SEO tags.

---

## Usage

```bash
# 1. Synthesize VO + SFX + BGM master audio and SRT subtitles
.venv/bin/python tech/youtube/season_2/topic18/generate_vo.py

# 2. Generate 2027 2.5D Map thumbnails (1920x1080 & 1280x720)
.venv/bin/python tech/youtube/season_2/topic18/generate_thumbnail.py

# 3. Render preview keyframes first (1 PNG per scene)
.venv/bin/python tech/youtube/season_2/topic18/render_1080p.py --preview-only

# 4. Full 1080p render -> output/video_1080p.mp4
.venv/bin/python tech/youtube/season_2/topic18/render_1080p.py
```

# YouTube Season 2 Topic #12 — Mobile System Design (Junior → Senior): Caching, Pagination & Offline-First (Classic Dark-Green Chalkboard Edition)

## Production Specs
- **Format:** `1920×1080` Full HD Landscape (`16:9`), `30 fps`, `H.264` (`libx264`, `yuv420p`, `bt709`), `AAC` `256 kbps` `48 kHz` Stereo, `-16 LUFS`
- **Visual Style:** **Classic Dark-Green Chalkboard Studio** (`github.com/Atharva-Kanherkar/chalkboard` inspiration) — Textured slate-green chalkboard, chalk dust clouds, classroom wooden chalk rail with pastel chalk sticks & eraser, pastel chalk architecture cards, chalk flow arrows, animated **System Architect Professor** & **Junior Student** cast, blur-reveal upcoming cards, and randomized checklist completions
- **Watermark:** Top-right **Tech Time** logo (`assets/logos/tech/tech_time_transparent.png`) outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- **Voices:** Dual-host Khmer narration via local MLX `VoxCPM2-8bit`:
  - `senior`: `assets/voices/stories/king_male.wav`
  - `junior`: `assets/voices/fun/pu_nouy_male.wav`
- **SFX:** Real **MyInstants** meme SFX (`assets/sound_meme/*.mp3`)
- **BGM:** Custom **104 BPM G-Minor Chalkboard Lo-Fi Song** (`0.19 RMS`, `0.36` gain, `0.55` ducking)
- **Duration:** `6:00` (`360.91s`, 10 scenes, 29 cues)

## Outputs (`output/`)
- `output/video_1080p.mp4` — Master 1080p30 video
- `output/subtitles.srt` — External synced Khmer subtitles
- `output/thumbnail_1280x720.png` & `output/thumbnail_1920x1080.png` — Stamped `2027`
- `METADATA.md` — YouTube titles, description with chapters, pinned comment, and SEO tags

## Re-run Commands
```bash
EP=tech/youtube/season_2/topic12
.venv/bin/python "$EP/generate_vo.py"
.venv/bin/python "$EP/generate_thumbnail.py"
.venv/bin/python "$EP/render_1080p.py"
```

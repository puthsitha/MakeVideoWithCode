# YouTube Season 2 Topic #13 — Mobile App Security: Hackers Steal Your API Keys in 60s! (Cyber-Noir Thriller Edition)

## Production Specs
- **Format:** `1920×1080` Full HD Landscape (`16:9`), `30 fps`, `H.264` (`libx264`, `yuv420p`, `bt709`), `AAC` `256 kbps` `48 kHz` Stereo, `-16 LUFS`
- **Visual Style:** **Cyber-Noir Thriller Surveillance Terminal** (`2d-horror-story-video-engine` inspiration) — Obsidian `#07090F` CRT scanline terminal backdrop, crimson radar halo, tactical targeting brackets, 2D hooded cyber-hacker silhouette + security defender cast, blur-reveal evidence cards, and randomized checklist completions
- **Watermark:** Top-right **Tech Time** logo (`assets/logos/tech/tech_time_transparent.png`) outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- **Voices:** Dual-host Khmer narration via local MLX `VoxCPM2-8bit`:
  - `senior`: `assets/voices/fun/Neay_Kroeun_Mad_male.wav`
  - `junior`: `assets/voices/stories/khunneary_female.wav`
- **SFX:** Real **MyInstants** meme SFX (`assets/sound_meme/*.mp3`)
- **BGM:** Custom **110 BPM C-Minor Cyber-Noir Thriller Dark-Synth Score** (`0.19 RMS`, `0.36` gain, `0.55` ducking)
- **Duration:** `5:37` (`337.76s`, 10 scenes, 28 cues)

## Outputs (`output/`)
- `output/video_1080p.mp4` — Master 1080p30 video
- `output/subtitles.srt` — External synced Khmer subtitles
- `output/thumbnail_1280x720.png` & `output/thumbnail_1920x1080.png` — Stamped `2027`
- `METADATA.md` — YouTube titles, description with chapters, pinned comment, and SEO tags

## Re-run Commands
```bash
EP=tech/youtube/season_2/topic13
.venv/bin/python "$EP/generate_vo.py"
.venv/bin/python "$EP/generate_thumbnail.py"
.venv/bin/python "$EP/render_1080p.py"
```

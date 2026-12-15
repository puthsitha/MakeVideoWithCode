# YouTube Season 2 Topic #11 — Production Crash Debugging: Firebase Crashlytics & Sentry (Crime-Board Forensics Edition)

## Production Specs
- **Format:** `1920×1080` Full HD Landscape (`16:9`), `30 fps`, `H.264` (`libx264`, `yuv420p`, `bt709`), `AAC` `256 kbps` `48 kHz` Stereo, `-16 LUFS`
- **Visual Style:** **Crime-Board Forensics** (`vox-style-crime-video-engine` inspiration) — Warm dark textured corkboard, overhead spotlight, 3D brass/crimson pushpins, red investigation yarn, aged Manila case dossiers, dark terminal Polaroids, animated detective cast (`Senior` fedora + `Junior`), blur-reveal upcoming evidence, and randomized checklist completion (`strikethrough` & emerald `checkbox ✓`)
- **Watermark:** Top-right **Tech Time** logo (`assets/logos/tech/tech_time_transparent.png`) outside Safe Area (`X: 160..1760`, `Y: 96..984`)
- **Voices:** Dual-host Khmer narration via local MLX `VoxCPM2-8bit`:
  - `senior`: `assets/voices/stories/aba_male.wav`
  - `junior`: `assets/voices/fun/Neay_Kroeun_Pity_male.wav`
- **SFX:** Real **MyInstants** meme SFX (`assets/sound_meme/*.mp3`)
- **BGM:** Custom **98 BPM D-Minor Noir Forensics Detective Score** (`0.19 RMS`, `0.36` mix gain, `0.55` speech ducking)
- **Duration:** `5:54` (`354.05s`, 10 scenes, 29 cues)

## Outputs (`output/`)
- `output/video_1080p.mp4` — Master 1080p30 video
- `output/subtitles.srt` — External synced Khmer subtitles
- `output/thumbnail_1280x720.png` & `output/thumbnail_1920x1080.png` — Stamped `2027`
- `METADATA.md` — YouTube titles, description with chapters, pinned comment, and SEO tags

## Re-run Commands
```bash
EP=tech/youtube/season_2/topic11
.venv/bin/python "$EP/generate_vo.py"
.venv/bin/python "$EP/generate_thumbnail.py"
.venv/bin/python "$EP/render_1080p.py"
```

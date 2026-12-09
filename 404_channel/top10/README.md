# 404 Channel — Top 10 Music Countdowns

Dedicated folder for curated **Top 10** rankings (Top 10 Khmer Rappers, Top 10 2000s R&B Hits, Top 10 Rock Anthems, Top 10 Pop Collaborations, etc.).

Planned episode structure:
- `ep01_<countdown_slug>/`
  - `episode.json` (ranked entries #10 → #1, clip previews, host commentary)
  - `generate_vo.py` (dual-host `reaksa404.wav` & `sitha404.wav`)
  - `generate_thumbnail.py` (404 countdown style using `assets/background/`)
  - `render_1080p.py` (`1080×1350` 4:5 or `1920×1080` 16:9 with circular `404_channel_profile` watermark)
  - `output/` (master MP4, thumbnails, `.srt`, `topic_metadata.md`)

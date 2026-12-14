# `404_channel/singer_history/` — Artist Biographies & Documentary Series

Chronological **404 Singer History** documentary episodes (`4:5` `1080×1350`, `30fps`) hosted by **Reaksa (Alex)** and **Sitha** with verified biographies, real Official Music Video clips, web-searched archival stills, documentary Rhodes/piano/string beds, symmetrical `-14.2 dBFS` dual voices, and bilingual Khmer/English presentation.

## Architecture

```text
404_channel/singer_history/
├── _core/
│   ├── history_audio.py       # 76 BPM documentary beds + 37 voice tunes + -16 LUFS master & SRT
│   ├── history_engine.py      # 5-era timeline header, auto-fitted chapter cards, MV/archive FX, studio hosts
│   ├── history_thumbnail.py   # YouTube 16:9 & Reels 4:5 thumbnails with archival portrait & 404 hosts
│   └── history_metadata.py    # Publishing kit (titles, chapter timestamps, Comment CTA, tags)
└── ep01_ruthko_legacy/
    ├── episode.json           # Script, era metadata, voice tunes & verified chronology
    ├── download_media.py      # Fetches Official MV clips + web archive photos via IPv4 yt-dlp/curl
    ├── generate_vo.py         # Synthesizes Reaksa & Sitha VO + resolved_timeline.json + SRT
    ├── generate_thumbnail.py  # Generates YouTube & Reels thumbnails + runs card bounds verification
    ├── render_1080p.py        # Renders final 1080x1350 documentary master MP4
    ├── media/                 # Chapter MV clip.mp4 + 3 evidence_*.png per era + cover_portrait.png
    └── output/                # Final MP4, thumbnails, SRT, resolved_timeline.json, topic_metadata.md
```

## Quick Run Commands

```bash
# 1. Fetch official MV clips & archival evidence photos (IPv4-safe)
.venv/bin/python 404_channel/singer_history/ep01_ruthko_legacy/download_media.py

# 2. Generate symmetrical Khmer VO + documentary audio master + SRT
.venv/bin/python 404_channel/singer_history/ep01_ruthko_legacy/generate_vo.py

# 3. Generate thumbnails + verify chapter card bounds (zero overlap)
.venv/bin/python 404_channel/singer_history/ep01_ruthko_legacy/generate_thumbnail.py

# 4. Render 1080x1350 (4:5) documentary video
.venv/bin/python 404_channel/singer_history/ep01_ruthko_legacy/render_1080p.py
```

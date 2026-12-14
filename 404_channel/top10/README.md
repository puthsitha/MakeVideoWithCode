# 404 Channel — Top 10 Music Countdowns

Dedicated folder for curated **Top 10** rankings (`1080×1350`, `4:5`, `30fps` — Reels/TikTok & YouTube compatible) featuring **Reaksa (Alex)** & **Sitha**, styled artist poster cards with spinning vinyl & beat-synced graphics, circular `404_channel_profile` watermark, and the 37-tune `voice_tunes.py` library.

---

## Folder Structure

```text
404_channel/top10/
├── README.md
├── _core/
│   ├── top10_audio.py       # Dual-host VoxCPM2-8bit + 92 BPM Hip-Hop countdown beat (-16 LUFS)
│   ├── top10_engine.py      # 1080×1350 (4:5) styled poster cards + spinning vinyl + glowing border
│   ├── top10_thumbnail.py   # 404-style 1280×720 & 1080×1350 Top 10 thumbnail builder
│   └── top10_metadata.py    # Publishing metadata kit (#10 -> #1 chapters, titles, tags)
└── ep01_top10_khmer_rappers/
    ├── episode.json
    ├── generate_vo.py
    ├── generate_thumbnail.py
    ├── render_1080p.py
    └── output/              # Master 4:5 MP4, thumbnails, SRT, topic_metadata.md
```

---

## Running a Top 10 Episode

```bash
EP=404_channel/top10/ep01_top10_khmer_rappers

# 1. Synthesize dual-host Khmer VO + Hip-Hop countdown audio (-16 LUFS) + subtitles
.venv/bin/python "$EP/generate_vo.py"

# 2. Generate 16:9 YouTube & 4:5 Reel thumbnails
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render final 1080×1350 (4:5) 30fps master video + topic_metadata.md
.venv/bin/python "$EP/render_1080p.py"
```

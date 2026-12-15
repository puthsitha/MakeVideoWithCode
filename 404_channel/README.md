# 404 Channel (Universe 404) — Music Video Production Studio

**404 Channel** is the music & pop-culture production hub inside `VideoCode`, covering **Hip-Hop, Pop, R&B, Rock**, and Cambodian & international music culture.

---

## Content Formats & Series

| Folder | Content Focus | Target Format |
| :--- | :--- | :--- |
| `branding/` | Unified Master (`Universe 404`) + `reaction`, `singer_history`, `top10` brand assets & guide | `2560×1440` YT banner, `1640×624` FB cover, `1080×1080` logos/avatars, `1920×1080` banners, `150×150` watermarks |
| `reaction/` | Dual-host Khmer music video reactions featuring **Reaksa (Alex)** & **Sitha** | `1080×1350` (`4:5`, `30fps`, supports both Facebook/IG Reels & YouTube) + `1280×720` YouTube & `1080×1350` 4:5 thumbnails |
| `singer_history/` | Deep-dive documentaries on iconic singers, rappers, and music eras (Hip-Hop, Pop, R&B, Rock) | `1920×1080` (`16:9`) & `1080×1350` (`4:5`) |
| `top10/` | Curated Top 10 singers, rappers, albums, and classic era countdowns | `1920×1080` (`16:9`) & `1080×1350` (`4:5`) |

---

## Cast & Branding (`reaction/`)

- **Hosts:**
  - **Reaksa (Alex)** — Top-knot bun cartoon persona (`assets/characters/reaksa_sheet.jpg`) · Voice: `assets/voices/reactions/reaksa404.wav`
  - **Sitha** — Short parted-hair cartoon persona (`assets/characters/sitha_sheet.jpg`) · Voice: `assets/voices/reactions/sitha404.wav`
- **Channel Watermark:** `assets/logos/reaction/404_channel_profile.jpg` rendered as a crisp circular badge in the top-right corner via `tools/watermark.py` (`channel="404"`).
- **Thumbnails:** Styled after Universe 404 reference covers (`assets/thumb_refs/`) over textured backgrounds from `assets/background/`.
- **Human Voice Tunes:** Full shared library of **37 real human voice tunes** across 6 categories (`voice_tunes.py` & `VOICE_TUNES.md`) reusable across `reaction/`, `singer_history/`, `top10/`, and future topics.

---

## Folder Structure

```text
404_channel/
├── README.md
├── VOICE_TUNES.md                  # Full reference guide of 37 human voice tunes
├── voice_tunes.py                  # Shared voice tune profiles (all topics & series)
├── branding/
│   ├── BRAND_GUIDE.md              # Unified color palette, typography, bios & asset guide
│   ├── generate_branding.py        # Generates master & per-series branding PNG packs
│   └── output/                     # channel/, reaction/, singer_history/, top10/, showcase sheet
├── assets/
│   ├── characters/
│   │   ├── reaksa_sheet.jpg
│   │   ├── sitha_sheet.jpg
│   │   ├── reaksa/                 # Extracted 440×440 transparent PNG expressions
│   │   └── sitha/                  # Extracted 440×440 transparent PNG expressions
│   └── thumb_refs/                 # Reference 404 thumbnail layouts
├── reaction/
│   ├── _core/
│   │   ├── character_sprites.py    # 3×3 expression extractor & sprite loader
│   │   ├── reaction_audio.py       # Dual-host VoxCPM2-8bit Khmer audio + -16 LUFS mix
│   │   ├── reaction_engine.py      # 1080×1350 (4:5) audio-reactive video renderer
│   │   ├── reaction_thumbnail.py   # 404-style 1280×720 & 1080×1350 thumbnail builder
│   │   └── reaction_metadata.py    # Publishing kit (titles, description, hashtags, tags)
│   └── ep01_all3rgy_2000s/
│       ├── episode.json
│       ├── download_mv.py
│       ├── generate_vo.py
│       ├── generate_thumbnail.py
│       ├── render_1080p.py
│       └── output/                 # Generated MV, VO, 4:5 MP4, thumbnails, SRT, metadata
├── singer_history/
│   └── README.md
└── top10/
    └── README.md
```

---

## Running a Reaction Episode

```bash
EP=404_channel/reaction/ep01_all3rgy_2000s

# 1. Extract character expression sprites (once)
.venv/bin/python 404_channel/reaction/_core/character_sprites.py

# 2. Download source official MV & key frames
.venv/bin/python "$EP/download_mv.py"

# 3. Synthesize dual-host Khmer VO + mixed audio + subtitles
.venv/bin/python "$EP/generate_vo.py"

# 4. Generate 16:9 YouTube & 4:5 Reel thumbnails
.venv/bin/python "$EP/generate_thumbnail.py"

# 5. Render final 1080×1350 (4:5) 30fps master video + topic_metadata.md
.venv/bin/python "$EP/render_1080p.py"
```

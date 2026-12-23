# Personal YouTube — Season 3 Finale, Topic #30 (Bubu & Dudu Edition)

## Episode Title
- **Khmer:** `ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ`
- **English:** *Growing Together Step by Step — Season 3 Finale*

## Visual Engine & Palette
- **Engine:** [`engine_sunset_finale.py`](file:///Users/htb/Documents/VideoCode/personal/youtube/season_3/topic30/engine_sunset_finale.py) — **Animated Golden Sunset Cream & Berry-Rose Finale Studio**
- **Widgets:**
  - `StormToCalmBalanceWidget` (Holding an umbrella in storms → Small daily habits → Peaceful happiness)
  - `TogetherGrowthTimelineWidget` (Year 1 → Year 3 → Year 5 shared growth curve)
  - `Season3RecapMatrixWidget` (4-Pillar Season 3 Finale recap: Finance, Career, Couple, Mindset)
- **Artwork:** All 10 vertical `768×1376` Bubu & Dudu illustrations from `personal/reels/season_3/topic30/topic30_scenes/`

## Audio & Voice Pipeline
- **TTS Model:** `mlx-community/VoxCPM2-8bit` (local Apple Silicon MLX `arm64`, automatic fallback when Colab T4 returned HTTP 503)
- **Voices:**
  - **Bubu:** `chavchet_male.wav`
  - **Dudu:** `khunneary_female.wav`
- **SFX:** `bubu_duriduri.wav`, `dudu.wav`, `anime-wow-sound.mp3`, `children-yaysound.mp3`, `click.mp3` + 88 BPM Golden Sunset Finale Lo-Fi bed
- **Target Loudness:** `-16 LUFS` stereo AAC `256k` `48 kHz`

## Chapters (`2:20` / `139.82s`)
- `00:00` — Cold Open: ក្តីសុខពិត គឺរីកចម្រើនជាមួយគ្នា (`yt_cold_open_finale`)
- `00:15` — Season 3 Finale Title & Highlights (`yt_title_cover`)
- `00:29` — Chapter 01: តាមផ្លូវជីវិត — ថ្ងៃហត់ ថ្ងៃខ្វល់ & ថ្ងៃភ្លាត់ខុស (`yt_hard_days`)
- `00:46` — Chapter 02: បើកឆ័ត្រឱ្យគ្នាពេលមានព្យុះភ្លៀង (`yt_storm_umbrella`)
- `01:03` — Chapter 03: ទម្លាប់តូចៗ ៣ យ៉ាងដែលបង្កើតក្តីសុខរាល់ថ្ងៃ (`yt_daily_habits`)
- `01:16` — Chapter 04: មួយជំហានតូចៗ ពី Y1 → Y5 (`yt_growth_timeline`)
- `01:31` — Chapter 05: មិនចាំបាច់ជាមហាសេដ្ឋីទេ ដើម្បីមានក្តីសុខ (`yt_money_heart`)
- `01:44` — Chapter 06: សង្ខេប ៤ វិស័យ Season 3 (EP 21–30) (`yt_season3_recap`)
- `02:02` — Finale Outro & Season 4 Tease (`yt_outro_s3_finale`)

## Output Files (`output/`)
- `yt_topic30_season3_finale_1080p.mp4` (`1920×1080`, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, AAC `256k` `48 kHz` stereo, `+faststart`)
- `thumbnail_1280x720.png` & `thumbnail_1920x1080.png`
- `subtitles.srt` & `timings.json`
- `audio_master.wav` & `vo_khmer.wav`

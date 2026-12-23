# Personal YouTube — Season 3, Topic #29 (Bubu & Dudu Edition)

## Episode Title
- **Khmer:** `ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ`
- **English:** *Asset or Liability? The 1 Question Before Every Big Purchase*

## Visual Engine & Palette
- **Engine:** [`engine_olive_vault.py`](file:///Users/htb/Documents/VideoCode/personal/youtube/season_3/topic29/engine_olive_vault.py) — **Animated Warm Ivory & Forest-Olive Vault Studio**
- **Widgets:**
  - `AssetVsLiabilityScaleWidget` (Asset `+INCOME` vs Liability `-DRAIN` vs Order)
  - `WealthGapCurveWidget` (10-year compounding wealth curve vs liability drain)
  - `PurchaseFilterMatrixWidget` (3-row pre-purchase swap filter)
- **Artwork:** Vertical `768×1376` Bubu & Dudu illustrations from `personal/reels/season_3/topic29/topic29_scenes/`

## Audio & Voice Pipeline (Hybrid Colab T4 CUDA)
- **TTS Model:** `openbmb/VoxCPM2` on Colab T4 (`bubu-t4`)
- **Voices:**
  - **Bubu:** `chavchet_male.wav`
  - **Dudu:** `khunneary_female.wav`
- **SFX:** `bubu_ataaata.wav`, `dudu.wav`, `cash-register.mp3`, `oh-no.mp3`, `click.mp3` + 92 BPM Vault Lo-Fi bed
- **Target Loudness:** `-16 LUFS` stereo AAC `256k` `48 kHz`

## Chapters (`2:28` / `148.09s`)
- `00:00` — Cold Open: ទិញ «ទ្រព្យ» ឬ «បន្ទុក»? (`yt_cold_open_asset`)
- `00:14` — Episode Title & 3 Tools Overview (`yt_title_cover`)
- `00:29` — Chapter 01: និយមន័យងាយចាំ — ទ្រព្យ vs បន្ទុក (`yt_asset_scale`)
- `00:43` — Chapter 02: ហេតុអ្វីរបស់ហ៊ឺហា ក្លាយជាទម្ងន់ធ្ងន់? (`yt_shiny_trap`)
- `01:01` — Chapter 03: ក្រាហ្វទ្រព្យ ១០ ឆ្នាំ (`yt_wealth_curve`)
- `01:16` — Chapter 04: ឧទាហរណ៍ «ទ្រព្យ» ៣ ប្រភេទដែលចាប់ផ្តើមបាន (`yt_smart_assets`)
- `01:33` — Chapter 05: តារាងប្តូរការចាយលុយធំ ៣ ចំណុច (`yt_filter_matrix`)
- `01:51` — Chapter 06: កុំភ្លេចមើល «ថ្លៃលាក់ខ្លួន» ក្រោយទិញរួច (`yt_hidden_cost`)
- `02:05` — Summary & Outro — Teasing Season 3 Finale EP 30 (`yt_outro_s3_ep29`)

## Output Files (`output/`)
- `yt_topic29_asset_liability_1080p.mp4` (`1920×1080`, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, AAC `256k` `48 kHz` stereo, `+faststart`)
- `thumbnail_1280x720.png` & `thumbnail_1920x1080.png`
- `subtitles.srt` & `timings.json`
- `audio_master.wav` & `vo_khmer.wav`

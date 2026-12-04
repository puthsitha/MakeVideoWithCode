# Personal YouTube Season 1 — Topic #4

**លុយតូចៗដែលស៊ីលុយធំ! របៀបបិទរន្ធលេចធ្លាយលុយ & សល់ជាង $2,000 ក្នុង ១ ឆ្នាំ**  
*(Small Expenses That Drain Big Money — Plugging Hidden Micro-Leaks Without Living Miserably)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `04:17` (`256.96s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Warm Terracotta-Sand & Espresso Craft-Paper Studio (`engine_leaks.py`) — distinct from Topic #1 Ledger, Topic #2 Blush Cafe & Topic #3 Mint Lab, featuring Rith & Sreyneang cast, live `LeakyBucketWidget`, animated 4-bar `CompoundLeakChartWidget`, and progressive `SwapMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Male & Female)** | **Rith (`រិទ្ធ`):** `assets/voices/stories/king_male.wav` • **Sreyneang (`ស្រីនាង`):** `assets/voices/stories/khunneary_female.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 104 BPM Upbeat Acoustic Bossa-Nova & Coffee-Shop Pluck Groove (`Dmaj7 → Bm7 → Em7 → A7`) + Water Drip / Receipt Zip / Coin Drop / Plug Seal / Vault Chime Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic4_small_leaks_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic4

# 1. Synthesize 26 dual-voice Khmer cues, 104 BPM Acoustic Bossa Groove + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Terracotta-vs-Emerald Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `លុយតូចៗដែលស៊ីលុយធំ! របៀបបិទរន្ធលេចធ្លាយលុយ & សល់ជាង $2,000 ក្នុង ១ ឆ្នាំ`
2. **Audit & Action Hook:** `អត់ទិញអីធំសោះ តែបាត់ $180 រាល់ខែ?! រន្ធលេចលុយទាំង ៥ & វិធីត្រួតពិនិត្យ ៣ ថ្ងៃ!`
3. **Relatable Coffee Math Hook:** `$6/ថ្ងៃ មើលទៅតិចតួច... តែ ៥ ឆ្នាំបាត់ $10,800! វិធីដោះដូរឆ្លាតវៃសន្សំលុយនៅកម្ពុជា`

### Copy-Paste YouTube Description (Khmer)

```text
ធ្លាប់ឆ្ងល់អត់? អត់បានទិញទូរស័ព្ទថ្មី អត់បានទិញកាបូបថ្លៃ តែបើកមើលកុងធនាគារចុងខែ ស្រាប់តែបាត់លុយ $150–$200 បាត់ស្រមោល! ដល់ពេលឆែកប្រវត្តិ KHQR មើល ទើបឃើញសុទ្ធតែកាហ្វេ $2.50 ថ្លៃដឹកជញ្ជូន $1 និងនំហូបលេង $2!

នាវាមិនដែលលិចដោយសាររលកធំតែ ១ មុខទេ — តែវាលិចដោយសារប្រហោងលេចទឹកតូចៗរាល់ថ្ងៃ។ ក្នុងវីដេអូនេះ យើងបើកមុខរន្ធលេចលុយទាំង ៥ នៅកម្ពុជា គណិតវិទ្យា $6/ថ្ងៃ ក្លាយជា $10,800 វិធីដោះដូរឆ្លាតវៃ ៣ យ៉ាងសល់ $150+/ខែ វិធីត្រួតពិនិត្យ ៣ ថ្ងៃ និងកញ្ចប់លុយរីករាយដោយមិនបាច់រស់វេទនាចិត្ត!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 អត់ទិញអីធំសោះ តែចុងខែបាត់ $150–$200 ទៅណាអស់?
00:26 ណែនាំមេរៀន៖ លុយតូចៗដែលស៊ីលុយធំ ($2,000+/ឆ្នាំ)
00:46 ធុងប្រាក់ខែធ្លុះ៖ ហេតុអ្វីឡើងប្រាក់ខែហើយ នៅតែអស់លុយ?
01:13 រន្ធលេចលុយសម្ងាត់ទាំង ៥ ដែលស៊ីប្រាក់ខែនៅកម្ពុជា
01:51 គណិតវិទ្យាគួរឲ្យភ្ញាក់ផ្អើល៖ ពី $6/ថ្ងៃ → $2,160/ឆ្នាំ → $10,800/៥ឆ្នាំ
02:17 វិធីដោះដូរឆ្លាតវៃ ៣ យ៉ាង (សន្សំ $150+/ខែ ដោយមិនវេទនា!)
02:47 វិធីត្រួតពិនិត្យលុយលេចធ្លាយ ៣ ថ្ងៃ (3-Day Leak Audit)
03:16 កញ្ចប់លុយរីករាយ $20–$25/សប្តាហ៍ & បាញ់លុយសល់ល្ងាចថ្ងៃសុក្រ
03:36 ច្បាប់មាស ៥ ចំណុចបិទរន្ធលេចលុយ (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ រាល់ថ្ងៃលុយតូចមួយណាដែលស៊ីលុយអ្នកច្រើនជាងគេ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៥៖ ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ!

#សន្សំលុយ #លុយតូចៗស៊ីលុយធំ #ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន #KHQR #គ្រប់គ្រងលុយ #កម្ពុជា #KhmerFinance #SmartSavingCambodia
```

### YouTube SEO Tags
`លុយតូចៗដែលស៊ីលុយធំ, បិទរន្ធលេចធ្លាយលុយ, សន្សំលុយ 2000 ដុល្លារ, ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន, វិធីសន្សំលុយនៅកម្ពុជា, កាហ្វេប្រចាំថ្ងៃសន្សំលុយ, Smart Swaps Money Khmer, 3 Day Expense Audit, Personal Finance Cambodia, Khmer Money Saving Tips`

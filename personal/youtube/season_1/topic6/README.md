# Personal YouTube Season 1 — Topic #6

**សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន?**  
*(Looking Rich vs. Being Rich — Stealth Wealth & Building Real Net Worth in Cambodia)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:54` (`234.12s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Cool Alabaster-Silver & Architectural Slate-Mist Studio (`engine_stealth_wealth.py`) — distinct from Topics #1–#5, featuring Dara & Sokha cast, live `IcebergNetWorthWidget`, animated `TenYearWealthDivergenceWidget` (`$1,000/mo → $60,000+`), and `AssetVsLiabilitySwapWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual Male)** | **Dara (`តារា`):** `assets/voices/stories/aba_male.wav` • **Sokha (`សុខា`):** `assets/voices/stories/king_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 100 BPM Smooth Jazzy Lo-Fi Rhodes & Upright Bass Groove (`Cm9 → Abmaj7 → Fm9 → G7b9`) + Cash Register / Debt Thud / Vault Unlock / Chart Rise / Gold Chime Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic6_looking_vs_being_rich_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic6

# 1. Synthesize 26 dual-voice Khmer cues, 100 BPM Lo-Fi Rhodes Groove + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Magenta-vs-Emerald Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន?`
2. **Comparison & Math Hook:** `ប្រាក់ខែ $1,000 ដូចគ្នា តែ ១០ ឆ្នាំក្រោយខុសគ្នា $60,000+! ភ្នំទឹកកកនៃទ្រព្យសម្បត្តិ`
3. **Stealth Wealth Mindset Hook:** `ឈប់ចាញ់អន្ទាក់មុខមាត់ទាំង ៣! ទម្លាប់ស្ងាត់ ៤ យ៉ាងរបស់អ្នកមានពិតប្រាកដនៅកម្ពុជា`

### Copy-Paste YouTube Description (Khmer)

```text
ឃើញអ្នកខ្លះកាន់ទូរស័ព្ទសេរីចុងក្រោយ ពាក់នាឡិកាប្រ៊េនថ្លៃ និងជិះឡានទំនើប តើអ្នកធ្លាប់គិតថាគាត់ជាអ្នកមានពិតប្រាកដមែនទេ? ការពិតក្រោយឆាក មនុស្សជាច្រើនដែលមើលទៅឡូយឆាយខាងក្រៅ កំពុងគេងមិនលក់ដោយសារបំណុលបង់រំលស់ប្រចាំខែពេញខ្លួន!

ក្នុងវីដេអូនេះ យើងបកអាក្រាតភ្នំទឹកកក ២០% លើផ្ទៃទឹក vs ៨០% ក្រោមទឹក អន្ទាក់សម្បកក្រៅទាំង ៣ គណិតវិទ្យាប្រាក់ខែ $1,000/ខែ រយៈពេល ១០ ឆ្នាំដែលខុសគ្នាដល់ $60,000+ ទម្លាប់ស្ងាត់ ៤ យ៉ាង និងតេស្តវាស់សេរីភាពហិរញ្ញវត្ថុពិត!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 ប្រើទូរស័ព្ទសេរីថ្មី ឡានទំនើប & នាឡិកាប្រ៊េន... តែគេងមិនលក់ចុងខែ?
00:24 ណែនាំមេរៀន៖ សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ
00:41 ភ្នំទឹកកកនៃទ្រព្យ៖ កុំជឿ ២០% លើផ្ទៃទឹក ត្រូវមើល ៨០% ក្រោមទឹក!
01:07 អន្ទាក់សម្បកក្រៅទាំង ៣ ដែលធ្វើឲ្យមនុស្សហត់ តែនៅតែគ្មានសល់
01:31 ប្រាក់ខែ $1,000/ខែ ដូចគ្នា — តែ ១០ ឆ្នាំក្រោយខុសគ្នាដល់ $60,000+!
01:55 ទម្លាប់ស្ងាត់ៗទាំង ៤ របស់អ្នកមានពិតប្រាកដ ដែលមិនចូលចិត្តអួត
02:26 ជំហានប្តូរខ្លួន ៣ យ៉ាង៖ ពីសម្បកក្រៅមកជាអ្នកមានពិត
02:50 តេស្តវាស់ភាពមានបានពិត៖ បើស្អែកឈប់ធ្វើការ រស់ស្ងប់ចិត្តបានប៉ុន្មានខែ?
03:17 ច្បាប់មាស ៥ ចំណុចនៃអ្នកមានពិតប្រាកដ (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើអ្នកជ្រើសរើសមើលទៅមានតែមួយភ្លែត ឬ មានពិតប្រាកដពេញមួយជីវិត? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៧៖ កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ!

#សម្បកក្រៅអ្នកមាន #អ្នកមានពិតប្រាកដ #ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន #StealthWealth #គ្រប់គ្រងលុយ #កម្ពុជា #KhmerFinance #NetWorthCambodia
```

### YouTube SEO Tags
`សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ, Looking Rich vs Being Rich Khmer, Stealth Wealth Cambodia, កសាងទ្រព្យពិតប្រាកដ, អន្ទាក់បង់រំលស់, Lifestyle Inflation Khmer, ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន, Personal Finance Cambodia, Pay Yourself First Khmer, 10 Year Compounding Cambodia`

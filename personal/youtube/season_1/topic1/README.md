# Personal YouTube Season 1 — Topic #1

**ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់! រូបមន្តគ្រប់គ្រងលុយ ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា**  
*(Payday Rich, Month-End Noodles — Practical 50/30/20 Personal Finance System for Cambodian Salary Earners)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `05:26` (`326.20s` across `9` voice-synced scenes / `27` Khmer cues) |
| **Visual Identity** | Warm Ivory-Cream Editorial Paper & Ledger Studio (`engine_finance.py`) — distinct personal-channel aesthetic with Sokha & Financial Mentor stickmen, filling 3-jar meters, live salary drain graph, and animated `$500` budget bars |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual-Host)** | **Sokha (`សុខា`):** `assets/voices/stories/chavchet_male.wav` • **Financial Mentor (`គ្រូហិរញ្ញវត្ថុ`):** `assets/voices/stories/king_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 98 BPM Warm Editorial Lo-Fi Rhodes & Acoustic Groove (`Cmaj7 → Am7 → Fmaj7 → G6`) + Cash/QR/Coin/Jar Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic1_payday_finance_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic1

# 1. Synthesize 27 dual-voice Khmer cues, Lo-Fi Rhodes BGM + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) VS Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់! រូបមន្តគ្រប់គ្រងលុយ ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា`
2. **Concrete Number Hook:** `ប្រាក់ខែ $500 នៅភ្នំពេញ៖ បែងចែកបែបណាឲ្យរស់ស្រួល ហើយសល់ $1,200 ក្នុង ១ ឆ្នាំ? (ក្បួន 50/30/20)`
3. **Relatable Pain Hook:** `ហេតុអ្វីទើបថ្ងៃទី ១២ អស់ប្រាក់ខែ? ឃាតករលុយទាំង ៤ & វិធីដោះស្រាយ ៥០/៣០/២០`

### Copy-Paste YouTube Description (Khmer)

```text
ធ្លាប់អត់? ថ្ងៃទី ១ ប្រាក់ខែទើបចូលគណនីភ្លាម អារម្មណ៍ដូចសេដ្ឋី — កាហ្វេប្រ៊េនក៏ហ៊ានផឹក សាច់អាំងក៏ហ៊ានប៉ាវ ស្កេន KHQR ឥតសួរតម្លៃ! តែទើបតែថ្ងៃទី ១២ សោះ គណនីសល់តែ ២,៥០០៛ ចុងខែអង្គុយកាច់មីកញ្ចប់!

ការពិតគឺ ការដាច់លុយចុងខែមិនមែនមកពីប្រាក់ខែតិចតែមួយមុខទេ តែមកពីយើងគ្មាន «ប្រព័ន្ធបែងចែកលុយ» តាំងពីថ្ងៃប្រាក់ខែចូល។ ក្នុងវីដេអូនេះ យើងបង្ហាញពីឃាតករលាក់មុខទាំង ៤ នៅកម្ពុជា ក្បួនកែវបី ៥០/៣០/២០ តារាងប្រាក់ខែ $500 ជាក់ស្តែងនៅភ្នំពេញ ប្រព័ន្ធគណនី ៣ ការពារកុំឲ្យស្កេនច្រឡំ និងច្បាប់មាស ៥ ចំណុចដែលអ្នកអាចអនុវត្តបានភ្លាមនៅដើមខែក្រោយ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ — តើលុយបាត់ទៅណា?
00:31 ណែនាំរូបមន្ត ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា
00:56 ក្រាហ្វលំហូរប្រាក់ខែ៖ ហេតុអ្វីថ្ងៃទី ១២ អស់លុយ?
01:27 ឃាតករលាក់មុខទាំង ៤ ដែលលួចស៊ីប្រាក់ខែ (KHQR, កាហ្វេ, Flash Sale, ប៉ាវមិត្ត)
02:14 ក្បួនកែវបី ៥០ / ៣០ / ២០ (Needs • Wants • Locked Savings)
02:53 ឧទាហរណ៍ជាក់ស្តែង៖ តារាងបែងចែកប្រាក់ខែ $500 នៅភ្នំពេញ
03:45 ប្រព័ន្ធគណនី ៣ (3-Account Auto-Split) ការពារកុំឲ្យស្កេនច្រឡំលុយសន្សំ
04:19 ខែលសុវត្ថិភាព ៣–៦ ខែ (Emergency Fund) មុនពេលវិនិយោគ
04:42 ច្បាប់មាស ៥ ចំណុច (Pause & Screenshot ទុកប្រើ!)

💬 សំណួរសហគមន៍៖ ចុះអ្នកវិញ រាល់ខែដាច់លុយតាំងពីថ្ងៃទីប៉ុន្មាន? Comment ខាងក្រោម ហើយកុំភ្លេចចុច Like & Subscribe ដើម្បីតាមដានភាគទី ២ អំពីទំនាក់ទំនងគូស្នេហ៍!

#ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន #គ្រប់គ្រងលុយ #503020 #សន្សំលុយ #ប្រាក់ខែ #កម្ពុជា #KhmerFinance #PersonalFinanceCambodia
```

### YouTube SEO Tags
`ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន, វិធីសន្សំលុយ, គ្រប់គ្រងប្រាក់ខែ, ក្បួន 50 30 20, ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់, ប្រាក់ខែ 500 ដុល្លារ, សន្សំលុយនៅកម្ពុជា, KHQR, មូលនិធិបន្ទាន់, Emergency Fund Khmer, Khmer Personal Finance, Money Management Cambodia`

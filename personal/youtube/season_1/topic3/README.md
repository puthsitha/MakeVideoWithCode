# Personal YouTube Season 1 — Topic #3

**លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់! របៀបឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍**  
*(Just 5 Minutes on the Phone... Suddenly 2 AM! The Dopamine Trap & Practical System to Reclaim Your Focus and Sleep)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `04:07` (`247.23s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Cool Twilight-Mint & Sage-Slate Focus Lab (`engine_focus.py`) — distinct from Topic #1 Finance Ledger & Topic #2 Blush Cafe, featuring Vichea & Coach cast, live `ClockDriftWidget`, animated `DopamineCurveWidget`, and progressive `FrictionLadderWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual-Host)** | **Vichea (`វិជ្ជា`):** `assets/voices/stories/king_male.wav` • **Coach (`គ្រូណែនាំ`):** `assets/voices/stories/aba_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 92 BPM Minimalist Chillwave & Ambient Focus Pulse (`Am9 → Fmaj7 → Cmaj9 → G6`) + Notification Buzz / Clock Tick / Dopamine Pop / Sunrise Bell Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic3_five_min_scroll_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic3

# 1. Synthesize 26 dual-voice Khmer cues, 92 BPM Chillwave Focus Pulse + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Night-vs-Morning Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់! របៀបឈ្នះទម្លាប់អូសអេក្រង់`
2. **Focus & System Hook:** `ហេតុអ្វីអានសៀវភៅ ១០ នាទីធុញ តែអូសទូរស័ព្ទ ៣ ម៉ោងមិនហត់? ក្បួន ៣ ជំហានស្តារការផ្តោតអារម្មណ៍!`
3. **Sleep & Detox Hook:** `ឈប់ដាច់យប់ដោយសារអេក្រង់៖ ផែនការ Detox ៧ ថ្ងៃ & រូបមន្តផ្តោត ២៥ នាទី (Khmer)`

### Copy-Paste YouTube Description (Khmer)

```text
ធ្លាប់អត់? ម៉ោង ១០ កន្លះយប់ឡើងគ្រែគេង ប្រាប់ខ្លួនឯងថា «សុំឆែកទូរស័ព្ទតែ ៥ នាទីទេ ចាំគេង!» — តែគ្រាន់តែអូសពី ១ វីដេអូទៅ ១ វីដេអូ ដឹងខ្លួនឡើងម៉ោង ២:១៥ យប់បាត់!

ការពិតគឺ អ្នកមិនមែនជាមនុស្សខ្ជិលទេ តែអាល់ហ្គោរីដឹមត្រូវបានរចនាឡើងជាពិសេសដើម្បីចាប់យកដូប៉ាមីន និងដំណេករបស់អ្នក។ ក្នុងវីដេអូនេះ យើងបកស្រាយពីនាឡិកាលួចពេលវេលា អន្ទាក់ «ដូប៉ាមីនថោក» ចោរលួចការផ្តោតទាំង ៤ ប្រព័ន្ធបង្កើតឧបសគ្គ ៣ ជំហាន រូបមន្តផ្តោតជ្រៅ ២៥ នាទី និងផែនការ Detox ៧ ថ្ងៃ ដើម្បីស្តារខួរក្បាល និងដំណេកស្កប់ស្កល់មកវិញ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់!
00:22 ណែនាំមេរៀន៖ ឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍
00:42 នាឡិកាលួចពេលវេលា៖ ពី 10:30 PM ដល់ 2:15 AM (1,095 ម៉ោង/ឆ្នាំ)
01:12 អន្ទាក់ «ដូប៉ាមីនថោក» vs ការផ្តោតអារម្មណ៍ជ្រៅ (Deep Focus)
01:40 ចោរលាក់មុខទាំង ៤ ដែលលួចការផ្តោតអារម្មណ៍ប្រចាំថ្ងៃ
02:16 ប្រព័ន្ធបង្កើតឧបសគ្គ ៣ ជំហាន (Friction System)
02:42 រូបមន្តផ្តោតអារម្មណ៍ ២៥ នាទី (Deep Focus Protocol)
03:11 ផែនការ Detox ៧ ថ្ងៃ & ជំនួសអេក្រង់យប់ដោយសៀវភៅ ១០ ទំព័រ
03:33 ច្បាប់មាស ៥ ចំណុច (Pause & Screenshot ទុកប្រើ!)

💬 សំណួរសហគមន៍៖ ចុះអ្នកវិញ យប់មិញចូលគេងម៉ោងប៉ុន្មានដោយសារទូរស័ព្ទ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៤៖ លុយតូចៗដែលស៊ីលុយធំ!

#ការផ្តោតអារម្មណ៍ #ដូប៉ាមីន #DigitalDetox #អភិវឌ្ឍខ្លួន #ដំណេកស្កប់ស្កល់ #ឈ្នះទូរស័ព្ទ #KhmerSelfImprovement #FocusCambodia
```

### YouTube SEO Tags
`លេងទូរស័ព្ទ ៥ នាទីសោះ, ដឹងខ្លួនម៉ោង ២ យប់, ឈ្នះទម្លាប់អូសអេក្រង់, ស្តារការផ្តោតអារម្មណ៍, ដូប៉ាមីនថោក, Dopamine Detox Khmer, Deep Focus 25 Minutes, ផែនការ 7 ថ្ងៃគ្មានទូរស័ព្ទ, គេងមិនលក់ព្រោះទូរស័ព្ទ, Khmer Productivity, Khmer Self Improvement`

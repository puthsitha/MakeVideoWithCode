# Personal YouTube Season 2 — Topic #11 (Season 2 Premiere)

**បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបកុំឲ្យបាត់បង់លុយចុងខែ**  
*(The 0% Installment & BNPL Trap — Hidden Costs & Cashflow Illusion)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:21` (`201.23s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Dark **Midnight Cobalt & Coral Receipt Audit Lab** (`engine_audit_lab.py`) — distinct Season 2 shift from Season 1, featuring chalk-outlined Rith & Nita cast, live `CashflowBleedStackWidget` (`5 plans = -$450/mo = 45%`), animated `CashVsBnplCurveWidget`, and `ZeroTrapSwapMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual)** | **Rith (`រិទ្ធ`):** `assets/voices/stories/aba_male.wav` • **Nita (`នីតា`):** `assets/voices/stories/khunneary_female.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 108 BPM Sleek Dark-Synth Audit & Lo-Fi Rhodes Pulse (`Em9 → Cmaj7 → Am7 → B7`) + Card Swipe / Receipt Print / Alert Ping / Shield Lock / Warm Chord / Soft Chime SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic11_zero_percent_trap_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `vo_khmer.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_2/topic11

# 1. Synthesize 26 dual-voice Khmer cues, 108 BPM Cobalt Audit Groove + SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Coral-vs-Mint Dark Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបកុំឲ្យបាត់បង់លុយចុងខែ`
2. **Receipt Audit Hook:** `វិក្កយបត្រ 0% តូចៗ 5 មុខ = បាត់ $450/ខែ (45% ប្រាក់ខែ)! ថ្លៃលាក់ខ្លួន 3 យ៉ាង`
3. **Safety Rule Hook:** `ឈប់ចាញ់ល្បិច 0% & BNPL! ច្បាប់សុវត្ថិភាព ≤ 10% & ក្បួនរង់ចាំ 72 ម៉ោង`

### Copy-Paste YouTube Description (Khmer)

```text
«ទូរស័ព្ទសេរីថ្មី បង់រំលស់ 0% មួយខែតែ $90! នាឡិកា $30/ខែ!» មើលដាច់ដោយឡែកមានអារម្មណ៍ដូចទិញ Free... តែដល់ថ្ងៃបើកប្រាក់ខែម្ដងៗ បូក 5 មុខចូលគ្នា ស្រាប់តែបាត់អស់ $450 មុនបានទិញបាយហូបផង!

ការពិត ការប្រាក់ 0% មិនមែនគ្មានតម្លៃទេ — វាខ្ចីប្រាក់ខែអនាគតរបស់អ្នកមកចាយសប្បាយថ្ងៃនេះ! ក្នុងភាគបើករដូវកាលទី ២ (Season 2 Premiere) នេះ យើងបើកមើលវិក្កយបត្រ 5 មុខដែលស៊ីអស់ 45% នៃប្រាក់ខែ ថ្លៃសេវាលាក់ខ្លួន 3 យ៉ាង និងច្បាប់សុវត្ថិភាព ≤ 10% ប្រាក់ខែ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 «បង់រំលស់ 0% មួយខែតែ $30–$90!»... តែចុងខែបាត់អស់ $450?
00:22 ណែនាំ Season 2 Premiere • ភាគទី 11៖ បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?
00:38 វិក្កយបត្រ 0% តូចៗ 5 មុខ... ស៊ីអស់ 45% នៃប្រាក់ខែ $1,000!
01:01 ថ្លៃសេវាលាក់ខ្លួន 3 យ៉ាង ក្រោយពាក្យ «ការប្រាក់ 0%»
01:26 ក្រាហ្វ 12 ខែ៖ បង់រំលស់តគ្នា vs ទិញលុយសុទ្ធ
01:49 ហេតុអ្វី 0% ធ្វើឲ្យអ្នកហ៊ានទិញថ្លៃជាងសមត្ថភាព 30–50%?
02:08 តារាងច្បាប់សុវត្ថិភាព 3 ជំហាន (≤ 10% Cap • Wait 72H • Read Fees)
02:29 ពេលណាបង់រំលស់ 0% ឆ្លាត vs ពេលណាជាអន្ទាក់ពុល?
02:50 ច្បាប់មាស 5 ចំណុចការពារខ្លួនពីអន្ទាក់ 0% (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើអ្នកធ្លាប់បង់រំលស់របស់អ្វីដែលក្រោយមកស្តាយក្រោយទេ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី 12៖ ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ!

#បង់រំលស់0ភាគរយ #អន្ទាក់បំណុល #ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន #BNPLCambodia #Season2Premiere #គ្រប់គ្រងលុយ #កម្ពុជា #KhmerFinance
```

### YouTube SEO Tags
`បង់រំលស់ 0%, 0% Installment Trap Khmer, BNPL Cambodia, អន្ទាក់បង់រំលស់, គ្រប់គ្រងលុយ, ថ្លៃសេវារដ្ឋបាល, ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន, Cashflow Bleed Khmer, ក្បួន 72 ម៉ោង, Personal Finance Cambodia, Season 2 Episode 11`

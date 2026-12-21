# Personal YouTube Season 1 — Topic #7

**កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ**  
*(Stop Comparing Your Behind-the-Scenes to Someone Else's Highlight Reel)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:50` (`230.69s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Soft Twilight-Lavender & Warm Ivory Mind-Studio (`engine_comparison.py`) — distinct from Topics #1–#6, featuring Lina & Piseth cast, live `HighlightVsBehindWidget` (`1% On Stage vs 99% Real Life`), animated `TimelineBloomWidget` (Early Bloom vs Bamboo Roots), and `ComparisonDetoxMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual)** | **Lina (`លីណា`):** `assets/voices/stories/khunneary_female.wav` • **Piseth (`ពិសិដ្ឋ`):** `assets/voices/stories/chavchet_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 96 BPM Soft Ambient Piano & Warm Lo-Fi Harp Groove (`Am9 → Fmaj7 → Cmaj7 → G6`) + Mirror Ping / Notification Mute / Bloom Rise / Warm Chord / Soft Chime / Page Flip SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic7_stop_comparing_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `vo_khmer.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic7

# 1. Synthesize 26 dual-voice Khmer cues, 96 BPM Ambient Piano & Harp Groove + SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Rose-Plum vs Calm-Teal/Lavender Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ`
2. **Highlight vs Reality Hook:** `1% លើឆាក vs 99% ជីវិតពិត! ហេតុអ្វីអូសមើល Feed ២ នាទី ធ្វើឲ្យអ្នកធ្លាក់ទឹកចិត្ត?`
3. **Mindset & Detox Hook:** `ឈ្នះអារម្មណ៍ច្រណែន & ស្តារសន្តិភាពចិត្ត៖ នាឡិកាជីវិតដើមឫស្សី & Detox 3 ជំហាន`

### Copy-Paste YouTube Description (Khmer)

```text
ព្រឹកឡើងអារម្មណ៍ល្អធម្មតាសោះ តែគ្រាន់តែអូសមើល Feed ២ នាទី ឃើញមិត្តភក្តិរៀបការ ទិញផ្ទះ ឡើងតំណែង... រំពេចនោះអារម្មណ៍យើងធ្លាក់ចុះភ្លាម ហើយចាប់ផ្តើមសួរខ្លួនឯងថា «ហេតុអ្វីអាយុប៉ុនគ្នា តែគេទៅមុខលឿនម្ល៉េះ?»

ការពិតអ្នកមិនបានយឺតទេ! អ្នកគ្រាន់តែកំពុងយកជីវិតពិត ៩៩% ក្រោយឆាករបស់អ្នក មកប្រៀបធៀបនឹងឈុតឆាកល្អបំផុត ១% របស់គេប៉ុណ្ណោះ។ ក្នុងវីដេអូនេះ យើងបកស្រាយល្បិច ១% លើអ៊ីនធឺណិត តម្លៃបង់សម្ងាត់ ៣ យ៉ាង ច្បាប់ដើមឫស្សីនៃនាឡិកាជីវិតផ្ទាល់ខ្លួន និងវិធី Detox ៣ ជំហានដើម្បីស្តារសន្តិភាពផ្លូវចិត្តឡើងវិញ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 ព្រឹកឡើងអារម្មណ៍ល្អសោះ តែអូសមើល Feed ២ នាទី... ស្រាប់តែធ្លាក់ទឹកចិត្ត?
00:23 ណែនាំមេរៀន៖ កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ
00:40 រូបភាពពិត៖ ១% លើឆាក (Highlight) vs ៩៩% ក្រោយឆាក (Reality)
01:09 តម្លៃបង់សម្ងាត់ ៣ យ៉ាង ពេលអ្នកប្រៀបធៀបខ្លួនឯងរាល់ថ្ងៃ
01:32 ជីវិតមិនមែនការប្រណាំងផ្លូវតែមួយទេ — រដូវកាលរីកផ្កា & ដើមឫស្សី
01:58 ការប្រៀបធៀបតែមួយដែលយុត្តិធម៌៖ អ្នកថ្ងៃនេះ vs ខ្លួនអ្នក ១ ឆ្នាំមុន!
02:18 វិធីបន្សាបការប្រៀបធៀប ៣ ជំហាន (Comparison Detox Matrix)
02:48 ឈប់ឈរមើលសួនផ្កាអ្នកដទៃ — ស្រោចទឹកសួនខ្លួនឯង & ពាក្យថា «គ្រប់គ្រាន់»
03:14 ច្បាប់មាស ៥ ចំណុចឈប់ប្រៀបធៀបជីវិត (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើរឿងល្អមួយណាដែលអ្នកចង់អរគុណខ្លួនឯងនៅថ្ងៃនេះ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៨៖ ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់!

#កុំប្រៀបធៀបជីវិត #សន្តិភាពផ្លូវចិត្ត #អភិវឌ្ឍខ្លួនឯង #MindsetKhmer #SelfWorth #Gratitude #HighlightVsReality #កម្ពុជា #KhmerMotivation
```

### YouTube SEO Tags
`កុំប្រៀបធៀបជីវិត, Stop Comparing Yourself Khmer, Highlight vs Behind the Scenes, សន្តិភាពផ្លូវចិត្ត, ឈប់ច្រណែនអ្នកដទៃ, នាឡិកាជីវិត, ច្បាប់ដើមឫស្សី, Comparison Detox Khmer, អភិវឌ្ឍខ្លួនឯង, Personal Mindset Cambodia, Gratitude Journal Khmer`

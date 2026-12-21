# Personal YouTube Season 1 — Topic #10 (Season 1 Finale)

**ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ**  
*(The Silent Weight of Working Far from Home — Personal YouTube Season 1 Finale)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:52` (`232.07s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Golden-Dusk Amber & Deep Indigo Home-Light Studio (`engine_home.py`) — distinct from Topics #1–#9, featuring lantern halo emblem, `អ្នកម៉ែ` (traditional bun + krama scarf) & `កូនប្រុស` cast, live `PhoneMaskVsTruthWidget`, animated `PaycheckSplitHeartWidget` (`40% / 45% / 15%`), and `FiveCallsMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual)** | **Son (`កូនប្រុស`):** `assets/voices/stories/chavchet_male.wav` • **Mom (`អ្នកម៉ែ`):** `assets/voices/stories/mom_female_old.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 78 BPM Nostalgic Felt Piano & Soft Cello Ballad (`Cmaj7 → Am7 → Fmaj7 → G6`) + Phone Tone / Soft Breath / Heart Swell / Warm Chord / Gentle Chime / Page Flip SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic10_silent_weight_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `vo_khmer.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic10

# 1. Synthesize 26 dual-voice Khmer cues, 78 BPM Felt Piano & Cello Ballad + SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Dusk-Indigo vs Lantern-Gold Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ (Season 1 Finale)`
2. **Emotional Hook:** `«កូនសុខសប្បាយទេម៉ែ!»... តែដាក់ទូរស័ព្ទចុះ យំស្ងាត់ៗ? រឿងពិតរបស់កូនអ្នកតស៊ូឆ្ងាយផ្ទះ`
3. **Home & Gratitude Hook:** `ម៉ែមិនរង់ចាំលុយធំទេ — រង់ចាំតែសំឡេងកូនតេមក ៥ នាទី! (Season 1 Finale)`

### Copy-Paste YouTube Description (Khmer)

```text
«អាឡូកូន! ហូបបាយហើយឬនៅ? ធ្វើការហត់ទេ?» — «កូនសុខសប្បាយទេម៉ែ!» ... តែដាក់ទូរស័ព្ទចុះភ្លាម សម្លឹងមើលចានមីកញ្ចប់ត្រជាក់ក្នុងបន្ទប់ជួលស្ងាត់ៗ។

វីដេអូភាគបញ្ចប់រដូវកាលទី ១ (Season 1 Finale) នេះ ផ្ញើជូនកូនៗគ្រប់រូបដែលកំពុងខំប្រឹងតស៊ូធ្វើការឆ្ងាយផ្ទះ និងឪពុកម្ដាយគ្រប់រូបដែលតែងតែរង់ចាំដោយក្តីស្រឡាញ់នៅឯស្រុកកំណើត។ អរគុណខ្លាំងណាស់ដែលបានរួមដំណើរជាមួយគ្នាពេញ Season 1 ទាំង ១០ ភាគ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 «កូនសុខសប្បាយទេម៉ែ!»... តែដាក់ទូរស័ព្ទចុះ សម្លឹងមីកញ្ចប់ស្ងាត់ៗ?
00:25 ណែនាំភាគបញ្ចប់ Season 1 Finale៖ ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ
00:42 ពាក្យលើទូរស័ព្ទ ≠ ការពិតក្រោយអេក្រង់
01:08 ទម្ងន់ស្ងាត់ ៣ យ៉ាង ដែលកូនអ្នកធ្វើការឆ្ងាយផ្ទះស្ពាយលើស្មា
01:37 ប្រាក់ខែកូនអ្នកធ្វើការឆ្ងាយផ្ទះ — បែងចែកដោយក្តីស្រឡាញ់ (40/45/15)
02:00 អ្វីដែលអ្នកផ្ទះរង់ចាំបំផុត មិនមែនលុយធំទេ — តែជាសំឡេងកូន!
02:26 វិធី ៣ យ៉ាងឲ្យទម្ងន់ស្រាលជាងមុន៖ ស្រឡាញ់ផ្ទះ + មើលថែខ្លួនឯង
02:52 អ្នកកំពុងធ្វើបានល្អណាស់ហើយ — ម៉ែមានមោទនភាពចំពោះកូនគ្រប់ដង្ហើម!
03:14 ពាក្យសន្យាទាំង ៥ ជូនផ្ទះ & អរគុណសម្រាប់ Season 1 ទាំង ១០ ភាគ!

💬 សំណួរសហគមន៍៖ សូម Comment ផ្ញើសារ ១ ឃ្លាជូនម៉ែប៉ា & អ្នកផ្ទះខាងក្រោម ហើយចុច Like & Subscribe រង់ចាំជួបគ្នាក្នុង Season 2!

#ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ #កូនធ្វើការឆ្ងាយផ្ទះ #ស្រឡាញ់ម៉ែប៉ា #Season1Finale #គ្រួសារខ្មែរ #កម្ពុជា #KhmerFamily #FilialLove
```

### YouTube SEO Tags
`ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ, កូនធ្វើការឆ្ងាយផ្ទះ, រឿងក្នុងចិត្តកូន, ស្រឡាញ់ម៉ែប៉ា, Working Far From Home Khmer, Cambodian Family Love, Season 1 Finale, តេទៅផ្ទះ 5 នាទី, កតញ្ញូ, Khmer Motivation`

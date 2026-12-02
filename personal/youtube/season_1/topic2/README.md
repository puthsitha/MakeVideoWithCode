# Personal YouTube Season 1 — Topic #2

**អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ**  
*(Sitting Close, Hearts Far Apart — Overcoming "Phubbing" & 5 Daily Habits to Rebuild Deep Emotional Presence)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `05:11` (`311.06s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Warm Dusk Rose-Cream & Sunset Cafe Editorial Studio (`engine_relationship.py`) — distinct from Topic #1 Finance Ledger, featuring Dara & Bopha couple cast, live `DistanceMeterWidget`, animated `PresencePyramidWidget`, and Gottman Bid branching cards |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Male & Female Couple)** | **Dara (`ដារ៉ា`):** `assets/voices/stories/chavchet_male.wav` • **Bopha (`បុប្ផា`):** `assets/voices/stories/khunneary_female.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 84 BPM Warm Sunset Acoustic Guitar & Felt-Piano Ballad (`Fmaj7 → Dm7 → Bbmaj7 → C6`) + Notification Ping / Screen-Lock / Warm Heart Swell Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic2_sitting_close_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic2

# 1. Synthesize 26 dual-voice Khmer cues, 84 BPM Sunset Acoustic Ballad + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Emotional Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ`
2. **Concrete Habit Hook:** `ពិធី ២០ នាទី គ្មានទូរស័ព្ទ៖ ៥ ទម្លាប់ធ្វើឲ្យគូស្នេហ៍កក់ក្តៅឡើងវិញដូចថ្ងៃដំបូង!`
3. **Emotional Psychology Hook:** `ហេតុអ្វីអង្គុយជិតគ្នា 0.5m តែមានអារម្មណ៍ឯកា? អាការៈ Phubbing & វិធីព្យាបាលស្នេហា`

### Copy-Paste YouTube Description (Khmer)

```text
ធ្លាប់មានអារម្មណ៍បែបនេះអត់? អង្គុយតុបាយជាមួយមនុស្សដែលយើងស្រឡាញ់ ចម្ងាយគ្នាត្រឹមតែ 0.5 ម៉ែត្រសោះ តែម្នាក់ៗបែរជាឱនមុខមើលទូរស័ព្ទរៀងៗខ្លួន ស្ងាត់ជ្រងំដូចអ្នកដទៃ!

ការពិតគឺ ក្តីស្រឡាញ់កម្រនឹងបែកបាក់ដោយសារជម្លោះធំៗតែ ១ លើកណាស់ តែវាសាបរលាបទៅបន្តិចម្តងៗដោយសារភាពព្រងើយកន្តើយតូចៗជារៀងរាល់ថ្ងៃ។ ក្នុងវីដេអូនេះ យើងស្វែងយល់ពីអាការៈ Phubbing សញ្ញាស្ងាត់ទាំង ៤ ចិត្តវិទ្យា «សំណើតូចៗដើម្បីតភ្ជាប់ចិត្ត» (Small Bids) របស់ Dr. John Gottman កម្រិតវត្តមានទាំង ៣ និងពិធី ២០ នាទីគ្មានទូរស័ព្ទរាល់ល្ងាច ដើម្បីស្តារក្តីស្រឡាញ់ឲ្យកក់ក្តៅឡើងវិញ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ — អារម្មណ៍ឯកាបំផុតក្នុងស្នេហា
00:30 ណែនាំមេរៀន៖ របៀបស្តារក្តីស្រឡាញ់ក្នុងសម័យទូរស័ព្ទ
00:53 អាការៈ «Phubbing»៖ រាងកាយ 0.5m តែចិត្តឆ្ងាយ 1,000 km
01:25 ទម្លាប់ស្ងាត់ទាំង ៤ ដែលកំពុងបង្កកក្តីស្រឡាញ់
02:11 ចិត្តវិទ្យា «សំណើតូចៗដើម្បីតភ្ជាប់ចិត្ត» (Small Bids • 86%)
02:50 កម្រិតវត្តមានទាំង ៣៖ ពីអង្គុយជិត ដល់សុវត្ថិភាពផ្លូវចិត្ត
03:33 ពិធី «២០ នាទី គ្មានទូរស័ព្ទ» & សំណួរកក់ក្តៅទាំង ៣ រាល់ល្ងាច
04:04 របៀបនិយាយប្រាប់ដៃគូដោយក្តីស្រឡាញ់ & ណាត់កាហ្វេចុងសប្តាហ៍
04:27 ទម្លាប់មាសទាំង ៥ (Pause & Screenshot ផ្ញើឲ្យដៃគូ!)

💬 សំណួរសហគមន៍៖ ល្ងាចនេះអ្នកហ៊ានដាក់ទូរស័ព្ទចុះ ២០ នាទីដើម្បីជជែកជាមួយមនុស្សជាទីស្រឡាញ់អត់? Comment ខាងក្រោម ហើយកុំភ្លេចចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៣៖ លេងទូរស័ព្ទ ៥ នាទីសោះ... របៀបឈ្នះទម្លាប់អូសអេក្រង់!

#ស្នេហា #ទំនាក់ទំនងគូស្នេហ៍ #អង្គុយជិតគ្នាតែចិត្តនៅឆ្ងាយ #Phubbing #គ្រួសារកក់ក្តៅ #ចិត្តវិទ្យាស្នេហា #KhmerRelationship #EmotionalPresence
```

### YouTube SEO Tags
`អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ, ទំនាក់ទំនងគូស្នេហ៍, ស្តារក្តីស្រឡាញ់, ចិត្តវិទ្យាស្នេហា, Phubbing Khmer, ពិធី 20 នាទី គ្មានទូរស័ព្ទ, គូស្នេហ៍សម័យថ្មី, គ្រួសារកក់ក្តៅ, Small Bids Gottman Khmer, Khmer Relationship Advice, Emotional Presence Cambodia`

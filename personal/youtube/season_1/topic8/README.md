# Personal YouTube Season 1 — Topic #8

**ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» ដើម្បីរក្សាស្នេហាឲ្យរឹងមាំ**  
*(How to Fight Without Breaking Up — Team vs. Problem & Healthy Conflict Repair)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:33` (`213.29s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Warm Linen-Coral & Ocean-Teal Harmony Studio (`engine_conflict.py`) — distinct from Topics #1–#7, featuring Srey & Ratana cast, live `YouVsTeamWidget` (`Me vs You ≠ Us vs Problem`), animated `AngerCooldownCurveWidget` (`20-Min Pause Rule`), and `FightRepairMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual)** | **Srey (`ស្រីនាថ`):** `assets/voices/stories/khunneary_female.wav` • **Ratana (`រតនា`):** `assets/voices/stories/chavchet_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 92 BPM Warm Acoustic Guitar & Soft Rhodes Duet (`Dmaj7 → Bm7 → Gmaj7 → A6`) + Bell Pause / Heart Chime / Bridge Rise / Warm Chord / Soft Ping / Page Flip SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic8_healthy_fights_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `vo_khmer.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic8

# 1. Synthesize 26 dual-voice Khmer cues, 92 BPM Acoustic Guitar & Rhodes Duet + SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Coral-Fire vs Harmony-Teal Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» ដើម្បីរក្សាស្នេហាឲ្យរឹងមាំ`
2. **Conflict Hook:** `រឿងតូចតាច ៥ នាទីសោះ តែឈ្លោះដល់បែក? អន្ទាក់ពុល ៣ យ៉ាង & ក្បួនសម្រាក ២០ នាទី!`
3. **Repair Hook:** `កុំផ្ដើមដោយ «អ្នកតែងតែ...»! របៀបនិយាយ & អោបគ្នាឲ្យស្នេហារឹងមាំជាងមុនក្រោយឈ្លោះ`

### Copy-Paste YouTube Description (Khmer)

```text
គ្រាន់តែរឿងតូចតាចដូចជា តបសារយឺត ៥ នាទី ឬ ភ្លេចចាក់សោផ្ទះ តែឈ្លោះគ្នារហូតនិយាយពាក្យឈឺចាប់ដាក់គ្នា! ពេលខឹង ម្នាក់ៗចង់តែឈ្នះដើម្បីបង្ហាញថាខ្លួនឯងត្រូវ តែភ្លេចគិតថា បើឈ្នះសម្ដីហើយបាត់បង់បេះដូងដៃគូ តើចំណេញអ្វី?

ការពិត គូស្នេហ៍រឹងមាំមិនមែនជាគូដែលមិនដែលឈ្លោះគ្នាទេ — តែជាគូដែលចេះឈ្លោះគ្នាដោយមិនបំផ្លាញគ្នា! ក្នុងវីដេអូនេះ យើងចែករំលែកគោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» អន្ទាក់ពុល ៣ យ៉ាងពេលឈ្លោះ ក្បួនសម្រាក ២០ នាទី របៀបប្រើប្រយោគ «ខ្ញុំមានអារម្មណ៍...» និងតារាង Repair ៣ ជំហាន!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 រឿងតូចតាច ៥ នាទីសោះ... តែឈ្លោះគ្នារហូតនិយាយពាក្យឈឺចាប់?
00:23 ណែនាំមេរៀន៖ ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់!
00:38 គោលការណ៍ស្នេហា៖ កុំយកដៃគូជាសត្រូវ — យកបញ្ហាជាសត្រូវរួម!
01:02 អន្ទាក់ពុល ៣ យ៉ាងពេលឈ្លោះគ្នា ដែលបំផ្លាញទំនុកចិត្តស្ងាត់ៗ
01:30 ក្បួនសម្រាក ២០ នាទី៖ កាត់បន្ថយកំហឹង មុននិយាយពាក្យស្តាយក្រោយ
01:54 ពាក្យចាប់ផ្ដើម ១ ម៉ាត់៖ «អ្នកតែងតែ...» vs «ខ្ញុំមានអារម្មណ៍...»
02:16 តារាងផ្លាស់ប្តូរ ៣ ជំហាន (3-Step Healthy Repair Matrix)
02:37 ក្រោយឈ្លោះគ្នារួច៖ អ្នកសុំទោសមុន ≠ ចាញ់ & ការអោបរំលាយកំហឹង
02:57 ច្បាប់មាស ៥ ចំណុចឈ្លោះគ្នាកុំឲ្យបែកបាក់ (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើចំណុចមួយណាដែលគូស្នេហ៍អ្នកគួរសាកអនុវត្តមុនគេ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៩៖ ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ!

#ឈ្លោះគ្នាកុំឲ្យបែក #ស្នេហារឹងមាំ #ទំនាក់ទំនងល្អ #TeamVsProblem #HealthyRelationships #KhmerLoveAdvice #កម្ពុជា #IStatement
```

### YouTube SEO Tags
`ឈ្លោះគ្នាបែបណាកុំឲ្យបែកបាក់, Team vs Problem Khmer, Healthy Couple Fights Cambodia, វិធីរក្សាស្នេហាឲ្យរឹងមាំ, ក្បួនសម្រាក ២០ នាទី, Silent Treatment Khmer, I Statements Relationship, គូស្នេហ៍មានសុភមង្គល, សុំទោសមុន, Khmer Relationship Advice`

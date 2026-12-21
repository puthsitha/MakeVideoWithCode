# Personal YouTube Season 1 — Topic #9

**ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ?**  
*(Why 1% Every Day Beats Overnight Change — The Compound Power of Atomic Habits)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `03:19` (`199.77s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Crisp Nordic-Mint & Warm Ochre Habit-Lab Studio (`engine_habits.py`) — distinct from Topics #1–#8, featuring ascending stair motif, Vichea & Dara cast, live `DailyVsCrashWidget` (`100% Crash ≠ 1% System`), animated `Compound1PercentChartWidget` (`1.01^365 = 37.8× vs 0.99^365 = 0.03`), and `TwoMinuteRuleMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Dual Male)** | **Vichea (`វិជ្ជា`):** `assets/voices/stories/king_male.wav` • **Dara (`តារា`):** `assets/voices/stories/aba_male.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 104 BPM Bright Lo-Fi Marimba & Warm Rhodes Groove (`Fmaj7 → Dm7 → Bbmaj7 → C6`) + Tick Step / Spark Up / Compound Rise / Warm Chord / Soft Chime / Page Flip SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic9_one_percent_daily_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `vo_khmer.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic9

# 1. Synthesize 26 dual-voice Khmer cues, 104 BPM Marimba & Rhodes Groove + SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Rust-Red vs Emerald-Mint Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ?`
2. **Compound Math Hook:** `1.01^365 = 37.8× vs 0.99^365 = 0.03! គណិតវិទ្យានៃទម្លាប់តូចៗដែលផ្លាស់ប្តូរជីវិត`
3. **2-Minute Rule Hook:** `ឈប់ប្តេជ្ញាធំហើយបោះបង់ថ្ងៃទី ៧! ក្បួន ២ នាទី & «កុំខក ២ ដងជាប់គ្នា»`

### Copy-Paste YouTube Description (Khmer)

```text
ថ្ងៃទី ១ ភ្លើងឡើងពេញខ្លួន! ស្បថថានឹងក្រោកម៉ោង ៥ រត់ 5km អានសៀវភៅ ១ ម៉ោង... តែមិនដល់ ១ សប្តាហ៍ផង ក៏ហត់ អារម្មណ៍ធ្លាក់ ហើយត្រឡប់ទៅទម្លាប់ចាស់វិញទាំងអស់!

ការពិតអ្នកមិនមែនខ្ជិលទេ — អ្នកគ្រាន់តែចាប់ផ្តើមធំពេករហូតខួរក្បាលភ័យប៉ុណ្ណោះ! ក្នុងវីដេអូនេះ យើងបកស្រាយគណិតវិទ្យា 1.01^365 = 37.8× vs 0.99^365 = 0.03 អន្ទាក់ ៣ យ៉ាងដែលសម្លាប់ទម្លាប់ថ្មី របៀបបង្កើត «អត្តសញ្ញាណថ្មី» ក្បួន ២ នាទី & Never Miss Twice និងវិធីរៀបចំបរិយាកាសឲ្យទម្លាប់ល្អកើតឡើងដោយស្វ័យប្រវត្តិ!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 ថ្ងៃទី ១ ភ្លើងពេញខ្លួន... តែដល់ថ្ងៃទី ៧ ត្រឡប់ទៅទម្លាប់ចាស់វិញ?
00:20 ណែនាំមេរៀន៖ ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ
00:35 ភាពទៀងទាត់ (System) ឈ្នះភាពខ្លាំងក្លាមួយឆាវ (Motivation)!
00:58 អន្ទាក់ ៣ យ៉ាងដែលសម្លាប់ទម្លាប់ល្អ មុនដល់សប្តាហ៍ទី ២
01:20 គណិតវិទ្យា ៣៦៥ ថ្ងៃ៖ 1.01^365 = 37.8× vs 0.99^365 = 0.03
01:45 កុំផ្តោតតែលើគោលដៅ — ចូរកសាង «អត្តសញ្ញាណថ្មី» របស់អ្នក!
02:06 ក្បួន ២ នាទី & «កុំខក ២ ដងជាប់គ្នា» (Two-Minute Rule Matrix)
02:30 បរិយាកាសល្អ ឈ្នះកម្លាំងចិត្ត! រៀបចំម្ដង រីកចម្រើនរាល់ថ្ងៃ
02:50 ច្បាប់មាស ៥ ចំណុចនៃទម្លាប់ ១% (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើទម្លាប់តូច ១% ណាដែលអ្នកនឹងចាប់ផ្តើមថ្ងៃនេះ? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគបញ្ចប់ ភាគទី ១០៖ ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!

#ទម្លាប់តូច #ផ្លាស់ប្តូរ1ភាគរយ #AtomicHabitsKhmer #អភិវឌ្ឍខ្លួនឯង #ក្បួន2នាទី #NeverMissTwice #វិន័យខ្លួនឯង #កម្ពុជា #KhmerMotivation
```

### YouTube SEO Tags
`ការផ្លាស់ប្តូរ 1% រាល់ថ្ងៃ, Atomic Habits Khmer, 1.01 to the 365, ទម្លាប់តូចៗ, ក្បួន 2 នាទី, Never Miss Twice Khmer, វិធីបង្កើតទម្លាប់ល្អ, ឈប់ខ្ជិល, Identity Habits Khmer, Environment Design Cambodia, អភិវឌ្ឍខ្លួនឯង`

# Personal YouTube Season 1 — Topic #5

**ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតបាន?**  
*(Love Doesn't Have to Be Expensive — Why Thoughtful Presence Beats Luxury Price Tags)*

---

## Production Specs

| Parameter | Specification |
| :--- | :--- |
| **Format** | `1920×1080` (`16:9` Full HD, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, `+faststart`) |
| **Duration** | `04:16` (`255.92s` across `9` voice-synced scenes / `26` Khmer cues) |
| **Visual Identity** | Honey-Linen & Botanical Sage-Gold Editorial Studio (`engine_love_value.py`) — distinct from Topics #1–#4, featuring Vannak & Kanha cast, live `PriceVsValueScaleWidget`, animated `HappinessDecayCurveWidget` (Hedonic Adaptation vs Compounding Safety), and `ZeroCostLoveMatrixWidget` |
| **Viewport & Safe Area** | Strictly clean viewport (no top bar, no bottom visualizer, no burned-in subtitles); Safe Area `X: 160..1760`, `Y: 96..984` |
| **Voices (Male & Female)** | **Vannak (`វណ្ណៈ`):** `assets/voices/stories/chavchet_male.wav` • **Kanha (`កញ្ញា`):** `assets/voices/stories/khunneary_female.wav` (MLX `VoxCPM2-8bit`) |
| **Soundtrack & Audio** | Original 92 BPM Warm Acoustic Fingerstyle & Soft Rhodes Groove (`Fmaj7 → Dm7 → Bbmaj7 → C9sus`) + Page Flip / Rain Drop / Heartbeat Pulse / Scale Clink / Sparkle Pop Foley SFX, speech-ducked & mastered to **`-16 LUFS`** (`AAC 256 kbps`, `48 kHz` stereo) |
| **Outputs (`output/`)** | `yt_topic5_love_not_expensive_1080p.mp4`, `thumbnail_1280x720.png`, `thumbnail_1920x1080.png`, `subtitles.srt`, `audio_master.wav`, `timings.json` |

---

## Re-render Commands

Run from workspace root (`/Users/htb/Documents/VideoCode`):

```bash
EP=personal/youtube/season_1/topic5

# 1. Synthesize 26 dual-voice Khmer cues, 92 BPM Acoustic Fingerstyle Groove + Foley SFX, timings.json & subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Render 1920x1080 & 1280x720 (<2MB) Berry-vs-Botanical Split Thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render Full HD 1920x1080 @ 30fps H.264 + AAC 256k master video
.venv/bin/python "$EP/render_1080p.py"
```

---

## YouTube Publishing Kit

### Title Options (Pick 1)
1. **Recommended (High CTR):** `ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតបាន?`
2. **Comparison & Emotion Hook:** `កាដូថ្លៃ $500 vs ការជិះម៉ូតូកាត់ភ្លៀង! ភស្តុតាង ៥ យ៉ាងបង្ហាញពីស្នេហាពិត!`
3. **Psychology & Lifestyle Hook:** `ឈប់ប្រៀបធៀបស្នេហានឹង Social Media! ចិត្តសាស្ត្រសុភមង្គល & ទម្លាប់កក់ក្តៅ ៣ យ៉ាង`

### Copy-Paste YouTube Description (Khmer)

```text
រាល់ពេលបើក Facebook ឬ TikTok ម្ដងៗ ឃើញគេបង្ហោះបាច់ផ្កាធំៗ កាបូបប្រ៊េនថ្លៃៗ និងអាហារពេលល្ងាចនៅហាងប្រណីត... ដល់ពេលងាកមកមើលខ្លួនឯងជិះម៉ូតូហូបអាហារធម្មតា ពេលខ្លះក៏លួចប្រៀបធៀប និងតូចចិត្តមែនទេ?

ការពិតគឺស្នេហាពិតមិនដែលវាស់ដោយវិក្កយបត្រថ្លៃឡើយ! ក្នុងវីដេអូនេះ យើងបកស្រាយអន្ទាក់ Highlight ១៥ វិនាទីលើបណ្តាញសង្គម ជញ្ជីងប្រៀបធៀបកាដូថ្លៃ $500 ជាមួយទង្វើពិតប្រចាំថ្ងៃ ចិត្តសាស្ត្រ Hedonic Adaptation ដែលធ្វើឲ្យវត្ថុថ្លៃរសាយរំភើបក្នុង ២ សប្តាហ៍ ភស្តុតាងស្ងាត់ៗទាំង ៥ នៃស្នេហាពិត និងទម្លាប់កក់ក្តៅចំណាយតិចនៅកម្ពុជា!

📌 ជំពូកក្នុងវីដេអូ (Chapters):
00:00 ឃើញគេបង្ហោះកាដូថ្លៃៗលើ Social Media... តើលួចតូចចិត្តមែនទេ?
00:26 ណែនាំមេរៀន៖ ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! សុភមង្គលពិតទិញអត់បានទេ
00:45 អន្ទាក់ Social Media៖ Highlight ១៥ វិនាទី vs ជីវិតពិត ២៤ ម៉ោង
01:13 ជញ្ជីងប្រៀបធៀប៖ កាដូថ្លៃ $500 vs ការជិះម៉ូតូកាត់ភ្លៀងមករកអ្នក
01:39 ចិត្តសាស្ត្រ Hedonic Adaptation៖ វត្ថុថ្លៃរសាយលឿន vs ភាពកក់ក្តៅកើនរាល់ឆ្នាំ
02:04 ភស្តុតាងស្ងាត់ៗទាំង ៥ បង្ហាញថាស្នេហាអ្នកមានតម្លៃមហាសាល
02:33 ទម្លាប់កក់ក្តៅ ៣ យ៉ាងនៅកម្ពុជា (ចំណាយតិច តែសុភមង្គលពេញបេះដូង!)
03:05 វិធីឲ្យកាដូដ៏ឆ្លាតវៃ៖ ចេញពីក្តីរីករាយពិត មិនមែនចេញពីបំណុល
03:33 គោលការណ៍មាស ៥ ចំណុចនៃស្នេហាកក់ក្តៅ (Pause & Screenshot!)

💬 សំណួរសហគមន៍៖ តើទង្វើតូចៗអ្វីដែលមនុស្សជាទីស្រឡាញ់ធ្លាប់ធ្វើ ហើយអ្នកចាំអត់ភ្លេច? Comment ខាងក្រោម ហើយចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៦៖ សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ!

#ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ #ស្នេហាពិត #សុភមង្គលគ្រួសារ #ចិត្តសាស្ត្រស្នេហា #ហិរញ្ញវត្ថុគូស្នេហ៍ #កម្ពុជា #KhmerRelationship #SmartLoveCambodia
```

### YouTube SEO Tags
`ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ, សុភមង្គលពិត, កាដូថ្លៃ vs ការយកចិត្តទុកដាក់, ស្នេហាពិតនៅកម្ពុជា, ចិត្តសាស្ត្រស្នេហា, Hedonic Adaptation Khmer, អន្ទាក់ Social Media ស្នេហា, Relationship Finance Cambodia, ទម្លាប់គូស្នេហ៍ ២០ នាទី, Khmer Life Advice`

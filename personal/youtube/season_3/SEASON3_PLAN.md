# Personal Channel Series — Season 3 YouTube Plan (Bubu & Dudu Edition, Topics #21 – #30)

**Channel:** `My Experience | បទពិសោធន៍ខ្ញុំ`  
**Format:** `1920×1080` Full HD (`16:9`, `30 fps`, H.264 `yuv420p` `bt709` CRF 18, AAC `256 kbps` `48 kHz` stereo, `-16 LUFS`, `+faststart`)  
**Cast:** **Bubu** (white kawaii panda bear — `chavchet_male.wav`) & **Dudu** (brown kawaii bear — `khunneary_female.wav`)  
**Selective Reaction SFX:** `assets/voices/bubududu/*.wav` (`bubu_ataaata.wav`, `bubu_duriduri.wav`, `dudu.wav`, `dudu_ringtone.wav`) — placed sparingly on 2–3 comedic/emotional beats per episode  
**Compute Pipeline:** **Google Colab CLI (`google-colab-cli`) with T4 GPU**
1. **Remote CUDA T4:** `VoxCPM2` zero-shot Khmer voice cloning (`vo_segments/*.wav` → `audio_master.wav` `-16 LUFS`)
2. **Remote CUDA T4:** FFmpeg `h264_nvenc` (with automatic `libx264` fallback) Full HD `1920×1080 @ 30fps` rendering
3. **Local macOS:** Native CoreText Khmer typography (`bin/khmer_text_render_flex`), visual QA previews, thumbnail packaging, `ffprobe`/`ebur128` verification & docs

---

## Standing Production Standards (Season 3 YouTube)
- **Clean Viewport:** NO top chapter/timestep bar, NO bottom audio visualizer, NO burned-in subtitles (`subtitles.srt` exported separately).
- **Safe Area:** Strict `X: 160..1760`, `Y: 96..984` on `1920×1080`.
- **Top-Right Watermark:** `assets/logos/personal/my_experience_logo.png` (subtle transparent overlay in final pass or composited cleanly).
- **Voice-Synced Focus:** Every card, animated widget, reaction SFX, and Bubu/Dudu character pose tracks exact `focus_timeline` timestamps.
- **Character Art Integration:** Reference sheets from `personal/reels/season_3/character_sheets/` + episode scene art (`personal/reels/season_3/topic{N}/topic{N}_scenes/`) framed neatly inside rounded kawaii polaroid/story panels alongside procedural animated widgets.

---

## Season 3 Episode Roadmap (Topics #21 – #30)

| # | Folder | Pillar | Topic (KH & EN Title) | Core Animated Widget | Visual Studio Style | BubuDudu SFX |
| :-: | :--- | :--- | :--- | :--- | :--- | :--- |
| **21** | `topic21/` | Personal Finance | **ប្រាក់ខែឡើង តែលុយសល់សូន្យ? អន្ទាក់ Lifestyle Inflation**<br>*Salary Goes Up, Savings Stay Zero?* | `InflationTrapBarWidget` (Salary $500→$800→$1,200 vs Auto-Growing Expenses vs Fixed Lifestyle Gap) | **Warm Cream & Matcha Boba Ledger Studio** | `bubu_ataaata.wav`, `dudu.wav` |
| **22** | `topic22/` | Couple & Relationships | **កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់**<br>*Stop Expecting Your Partner to Read Your Mind* | `MindReadVsDirectWidget` (Silent Hints -> Hurt Cycle vs Clear Soft Request) | **Blush Peach & Cocoa Cozy Cafe Studio** | `bubu_duriduri.wav`, `dudu.wav` |
| **23** | `topic23/` | Mindset & Daily Habits | **៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ**<br>*The First 30 Minutes of Your Morning* | `Morning30MinTimelineWidget` (Doomscroll Morning vs Water/Light/Top-1 Priority) | **Buttercream Sunrise & Sky-Mint Morning Studio** | `dudu_ringtone.wav`, `bubu_ataaata.wav` |
| **24** | `topic24/` | Career & Work | **កុំខ្លាចសួរ កុំខ្លាចខុស — របៀបរៀនលឿនជាងគេនៅកន្លែងធ្វើការ**<br>*Learn 2x Faster at Work* | `FeedbackGrowthCurveWidget` (Hiding Questions vs Asking Early 2x Growth) | **Soft Oat & Periwinkle Desk Studio** | `bubu_ataaata.wav`, `dudu.wav` |
| **25** | `topic25/` | Personal Finance | **គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ!**<br>*Talking About Money as a Couple* | `CoupleBucketSplitWidget` (Yours / Mine / Shared Dreams Transparency Jar) | **Honey Linen & Sage Couple Planner Studio** | `bubu_duriduri.wav`, `dudu.wav` |
| **26** | `topic26/` | Mindset & Daily Habits | **ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់**<br>*Stop Overthinking at Midnight* | `ThoughtLoopBreakerWidget` (Control vs No-Control Filter + Brain Dump) | **Soft Twilight Lavender & Moon-Cream Room** | `dudu.wav` |
| **27** | `topic27/` | Career & Work | **ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក**<br>*The '10% Extra' Habit at Work* | `Extra10CompoundWidget` (100% Baseline vs 110% Trust & Promotion Multiplier) | **Warm Caramel & Slate Craft Studio** | `bubu_ataaata.wav` |
| **28** | `topic28/` | Couple & Relationships | **ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប**<br>*Listen to Understand, Not Just to Reply* | `ListenLoopWidget` (Interrupt/Fix Trap vs Pause -> Reflect -> Support) | **Rosewood Cream & Teal Tea Table Studio** | `bubu_duriduri.wav`, `dudu.wav` |
| **29** | `topic29/` | Personal Finance | **ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ**<br>*Asset or Liability? Before Every Big Purchase* | `AssetVsLiabilityScaleWidget` (Adds Income/Peace vs Eats Monthly Cashflow) | **Warm Ivory & Forest-Olive Vault Studio** | `bubu_ataaata.wav`, `dudu.wav` |
| **30** | `topic30/` | Relationships & Family *(Season 3 Finale)* | **ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ**<br>*Growing Together Step by Step — Season 3 Finale* | `TogetherGrowthTimelineWidget` (Year 1 -> Year 3 -> Year 5 Shared Milestones) | **Golden Sunset Cream & Berry-Rose Finale Studio** | `bubu_duriduri.wav`, `dudu.wav` |

---

## Colab CLI T4 Workflow (Standard Command Pattern)

```bash
# 1. Start a persistent T4 GPU session
colab new --gpu T4

# 2. Install GPU dependencies once per session
colab install voxcpm torch torchaudio soundfile scipy numpy

# 3. Upload episode bundle (scripts, voice refs, pre-rendered Khmer text PNGs / images)
colab upload bundle_topic21.tar.gz

# 4. Run CUDA VoxCPM2 Khmer TTS + FFmpeg h264_nvenc 1080p render on T4
colab exec -f personal/youtube/season_3/topic21/colab_runner.py

# 5. Download finished MP4, WAV stems, timings.json & SRT back locally
colab download outputs_topic21.tar.gz

# 6. Always stop the Colab VM to preserve GPU quota
colab stop
```

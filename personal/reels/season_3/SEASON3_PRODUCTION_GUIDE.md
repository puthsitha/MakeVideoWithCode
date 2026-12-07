# Personal Channel — Reels Season 3 Production Guide

**Channel:** `My Experience | បទពិសោធន៍ខ្ញុំ`  
**Format:** `9:16` Vertical Reels (`1080×1920`, `30fps`, `68s–76s`, 10 scenes per episode)  
**Cast:** **Bubu** (white kawaii panda bear) & **Dudu** (brown kawaii bear)  
**Voiceovers:** `chavchet_male.wav` (Bubu) & `khunneary_female.wav` (Dudu) + selective `assets/voices/bubududu/*.wav` reaction SFX

---

## 1. Cast & Visual References (`character_sheets/`)

Every episode references the dedicated Season 3 character sheets under `personal/reels/season_3/character_sheets/`:

| Character / Sheet | File | Dimensions | Usage |
|---|---|---|---|
| **Bubu** (Panda Bear) | `personal/reels/season_3/character_sheets/khmer_reel_bubu_sheet.jpg` | `1376×768` | Solo Bubu beats (`bubu`) |
| **Dudu** (Brown Bear) | `personal/reels/season_3/character_sheets/khmer_reel_dudu_sheet.jpg` | `1376×768` | Solo Dudu beats (`dudu`) |
| **Bubu & Dudu Couple** | `personal/reels/season_3/character_sheets/khmer_reel_bubududu_couple_sheet.jpg` | `1376×768` | Couple dialogue & finale scenes |

---

## 2. Audio & Selective Bubu/Dudu Reaction SFX

- **Primary Khmer Voiceovers (`assets/voices/stories/`):**
  - `bubu` → `assets/voices/stories/chavchet_male.wav`
  - `dudu` → `assets/voices/stories/khunneary_female.wav`
- **Selective Reaction SFX (`assets/voices/bubududu/*.wav`, `48000 Hz`, `pcm_s16le`, stereo):**
  - `bubu_ataaata.wav`
  - `bubu_duriduri.wav`
  - `dudu.wav`
  - `dudu_ringtone.wav`
  - Mixed selectively onto 1–3 comedic/cute reaction scenes per episode via `bubududu_sfx` inside `personal/reels/season_3/_core/season3_engine.py` (`build_final_audio()`), rather than every scene.
- **Branding & Packaging:**
  - Top-right channel watermark: `assets/logos/personal/my_experience_logo.png` via `tools/watermark.py`
  - Auto-generated `1080×1920` thumbnail stamped `SEASON 3 • EP NN`
  - Voice-synced `.srt` subtitles and publishing `_metadata.md`

---

## 3. Season 3 Episode Lineup (Topics #21–#30)

Balanced across the 4 core channel pillars: **Personal Finance**, **Career & Work**, **Couple & Relationships / Family**, and **Mindset & Daily Habits**.

| Episode | Folder | Pillar | Duration | BubuDudu SFX Scenes | Khmer / English Title |
|---|---|---|---|---|---|
| **Topic #21** | `topic21/` | Personal Finance | `70s` (`1:10`) | 2 | ប្រាក់ខែឡើង តែលុយសល់សូន្យ? អន្ទាក់ Lifestyle Inflation (*Salary Goes Up, Savings Stay Zero? The Lifestyle Inflation Trap*) |
| **Topic #22** | `topic22/` | Couple & Relationships | `70s` (`1:10`) | 2 | កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់ (*Stop Expecting Your Partner to Read Your Mind*) |
| **Topic #23** | `topic23/` | Mindset & Daily Habits | `68s` (`1:08`) | 2 | ៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ (*The First 30 Minutes of Your Morning Decide Your Whole Day*) |
| **Topic #24** | `topic24/` | Career & Work | `70s` (`1:10`) | 2 | កុំខ្លាចសួរ កុំខ្លាចខុស — របៀបរៀនលឿនជាងគេនៅកន្លែងធ្វើការ (*Don't Fear Asking or Making Mistakes — Learn 2x Faster at Work*) |
| **Topic #25** | `topic25/` | Personal Finance | `70s` (`1:10`) | 2 | គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ! (*Talking About Money as a Couple Protects Your Future*) |
| **Topic #26** | `topic26/` | Mindset & Daily Habits | `68s` (`1:08`) | 1 | ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់ (*Stop Overthinking at Midnight — 2 Rules to Calm Your Mind*) |
| **Topic #27** | `topic27/` | Career & Work | `70s` (`1:10`) | 1 | ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក (*The '10% Extra' Habit That Makes Bosses & Clients Remember You*) |
| **Topic #28** | `topic28/` | Couple & Relationships | `70s` (`1:10`) | 2 | ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប (*Listen to Understand, Not Just to Reply*) |
| **Topic #29** | `topic29/` | Personal Finance | `70s` (`1:10`) | 2 | ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ (*Asset or Liability? The 1 Question Before Every Big Purchase*) |
| **Topic #30** | `topic30/` | Relationships & Family *(Season 3 Finale)* | `76s` (`1:16`) | 2 | ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ (*Real Happiness Is Growing Together Step by Step — Season 3 Finale*) |

---

## 4. Per-Episode Kit Contents

Each `personal/reels/season_3/topic{N}/` folder contains:
- `topic{N}_generate_vo.py` — Generates dual-voice Khmer TTS WAV segments + timing metadata
- `render_topic{N}_reel.py` — Assembles scenes, selective `bubududu_sfx`, BGM, `.srt` subtitles, watermark, thumbnail, and `_metadata.md`
- `topic{N}_scenes/topic{N}_prompts.json` — Master scene timing, speaker, visual prompt, character reference, and `bubududu_sfx` manifest
- `topic{N}_scenes/topic{N}_prompts.md` — Scene-by-scene visual prompt sheet
- `topic{N}_scenes/topic{N}_gemini_video_prompts.md` — Veo / Gemini Flow video generation prompts
- `topic{N}_scenes/topic{N}_vo_script.md` — Dual-voice Khmer/English voiceover script

---

## 5. Production Workflow

1. **Generate the 10 animated `9:16` scene clips** (e.g., via Veo / Gemini Flow) using `topic{N}_scenes/topic{N}_gemini_video_prompts.md` and the cast sheets in `character_sheets/`, and save them into `personal/reels/season_3/topic{N}/video/` (or `scenes/`).
2. **Generate voiceovers** for an episode (e.g., Topic #21):
   ```bash
   .venv/bin/python personal/reels/season_3/topic21/topic21_generate_vo.py
   ```
3. **Render the final reel, thumbnail, subtitles, and metadata**:
   ```bash
   .venv/bin/python personal/reels/season_3/topic21/render_topic21_reel.py
   ```

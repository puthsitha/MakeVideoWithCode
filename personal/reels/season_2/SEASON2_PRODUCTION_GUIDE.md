# Personal Reels — Season 2 Master Production Guide (Topics #11–#20)

**Channel:** **My Experience | បទពិសោធន៍ខ្ញុំ** (`Learning • Practice • Purpose • Growth`)  
**Theme:** Balanced 4-Pillar Khmer Life & Growth Series (*Personal Finance, Career & Work, Relationships & Family, Mindset & Daily Habits*)

---

## Cast Reference Sheets (`personal/reels/season_1/character_sheets/`)
Season 2 reuses the established Season 1 cast sheets for consistent character identity across episodes (`../../../season_1/character_sheets/...`):
- **Male v1 (Pastel-Blue Shirt):** `personal/reels/season_1/character_sheets/khmer_reel_character_sheet.jpg`
- **Female v1 (Pastel-Peach Shirt + Gold Clip):** `personal/reels/season_1/character_sheets/khmer_reel_female_character_sheet.jpg`
- **Male v2 (Sage-Green Overshirt + Round Glasses):** `personal/reels/season_1/character_sheets/khmer_reel_character_sheet_v2.jpg`
- **Male v3 (Mustard-Yellow Hoodie):** `personal/reels/season_1/character_sheets/khmer_reel_topic5_male_sheet.jpg`
- **Female v3 (Lavender Cardigan + Sky-Blue Ribbon):** `personal/reels/season_1/character_sheets/khmer_reel_topic5_female_sheet.jpg`
- **Cambodian Mom (Pastel-Teal Blouse + Patterned Sampot):** `personal/reels/season_1/character_sheets/khmer_reel_mom_sheet.jpg`

---

## Season 2 Episodes (`personal/reels/season_2/`)

| Ep | Folder | Title (Khmer / English) | Pillar / Category | Duration | Cast | Voiceover Sample(s) | Status |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- | :---: |
| **11** | `topic11/` | លុយបន្ទាន់ ៦ ខែ — សន្សំមុនវិនិយោគ (*6-Month Emergency Fund: Build Your Safety Net First*) | Finance | `1:10` | Male v2 | `stories/king_male.wav` | Kit Ready |
| **12** | `topic12/` | ធ្វើការហត់ តែប្រាក់ខែនៅដដែល? (*Working Hard But Salary Never Grows? Increase Your Value*) | Career & Work | `1:10` | Male v1 vs. Male v2 | `stories/chavchet_male.wav` | Kit Ready |
| **13** | `topic13/` | ជំងឺ «ចាំថ្ងៃស្អែក» — ក្បួន ៥ នាទីឈ្នះភាពខ្ជិល (*Beating Procrastination With the 5-Minute Rule*) | Mindset & Habits | `1:08` | Male v1 | `stories/king_male.wav` | Kit Ready |
| **14** | `topic14/` | កុំយកកំហឹងពីកន្លែងធ្វើការ មកបង្ហូរលើមនុស្សនៅផ្ទះ (*Don't Bring Work Anger Home to Loved Ones*) | Couple & Family | `1:10` | Male v1 + Female v1 | `chavchet_male` + `khunneary_female` | Kit Ready |
| **15** | `topic15/` | អន្ទាក់បង់រំលស់ ០% — របស់ថោកក្លាយជាបំណុលធំ (*The 0% Installment Trap Stealing Your Future*) | Finance | `1:10` | Male v1 vs. Male v2 | `stories/king_male.wav` | Kit Ready |
| **16** | `topic16/` | ចេះនិយាយថា «ទេ» ដោយសុជីវធម៌ (*The Art of Saying 'No' Politely Without Burnout*) | Career & Work | `1:08` | Female v1 + Male v2 | `khunneary_female` + `chavchet_male` | Kit Ready |
| **17** | `topic17/` | មិត្តភក្តិ ៥ នាក់ជុំវិញអ្នក កំណត់អនាគតអ្នក (*The 5 People Around You Shape Your Future*) | Mindset & Habits | `1:08` | Male v2 + Male v1 | `stories/aba_male.wav` | Kit Ready |
| **18** | `topic18/` | កុំពឹងប្រាក់ខែតែមួយប្រភព (*Don't Rely on One Paycheck — Build a Second Income*) | Finance | `1:10` | Male v1 vs. Male v2 | `stories/king_male.wav` | Kit Ready |
| **19** | `topic19/` | ពាក្យតូចៗ ២ ដែលរក្សាស្នេហាឱ្យនៅយូរ (*2 Small Words That Protect Long-Term Love: Thank You & Sorry*) | Couple & Relationships | `1:10` | Male v3 + Female v3 | `chavchet_male` + `khunneary_female` | Kit Ready |
| **20** | `topic20/` | ពេលវេលាជាមួយឪពុកម្តាយ មិនរង់ចាំថ្ងៃអ្នកជោគជ័យទេ (*Time With Parents Won't Wait — Season 2 Finale*) | Family (Finale) | `1:16` | Male v1 + Cambodian Mom | `chavchet_male` + `mom_female_old` | Kit Ready |

---

## One-Command Render Workflow (Topics #11–#20)

Drop your generated stills (`scene_<id>.jpg`) into `personal/reels/season_2/topic{N}/topic{N}_scenes/` and animated clips (`scene_<id>.mp4`) into either `personal/reels/season_2/topic{N}/clips/` or `personal/reels/season_2/topic{N}/topic{N}_scenes/clips/`, then run:

```bash
# Example: Topic 11 (replace 11 with 11..20)
EP=personal/reels/season_2/topic11
.venv/bin/python "$EP/topic11_generate_vo.py" && .venv/bin/python "$EP/render_topic11_reel.py"
```

### Automatic Outputs per Episode (`topic{N}/output/`)
All Topics 11–20 share `personal/reels/season_2/_core/season2_engine.py`, which automatically produces:
- `topic{N}_reel_final.mp4` (`1080×1920 @ 24fps`, H.264 + AAC 48 kHz, speech-ducked SFX/BGM, Khmer badges, and top-right `assets/logos/my_experience_logo.png` watermark)
- `topic{N}_thumbnail.png` (`1080×1920` vertical Reels/Shorts cover stamped `SEASON 2 • EP NN`)
- `topic{N}_subtitles.srt` (voice-synced Khmer subtitles)
- `topic{N}_metadata.md` (copy-paste titles, Khmer description with highlights, hashtags, and SEO tags)
- `topic{N}_vo_khmer.wav` & `topic{N}_vo_timings.json`

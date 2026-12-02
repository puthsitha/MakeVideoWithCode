# Personal Reels — Season 1 Master Production Guide (Topics #1–#10)

## Cast Reference Sheets (`personal/reels/season_1/character_sheets/`)
- **Male v1 (Pastel-Blue Shirt):** `character_sheets/khmer_reel_character_sheet.jpg`
- **Female v1 (Pastel-Peach Shirt + Gold Clip):** `character_sheets/khmer_reel_female_character_sheet.jpg`
- **Male v2 (Sage-Green Overshirt + Round Glasses):** `character_sheets/khmer_reel_character_sheet_v2.jpg`
- **Male v3 (Mustard-Yellow Hoodie):** `character_sheets/khmer_reel_topic5_male_sheet.jpg`
- **Female v3 (Lavender Cardigan + Sky-Blue Ribbon):** `character_sheets/khmer_reel_topic5_female_sheet.jpg`
- **Cambodian Mom (Pastel-Teal Blouse + Patterned Sampot):** `character_sheets/khmer_reel_mom_sheet.jpg`

---

## Season 1 Episodes (`personal/reels/season_1/`)

| Ep | Folder | Title (Khmer / English) | Category | Duration | Cast | Voiceover Sample(s) | Status |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- | :---: |
| **1** | `topic1/` | ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ (*Payday King vs. Month-End Noodles*) | Finance | `1:15` | Male v1 | `stories/chavchet_male.wav` | Rendered |
| **2** | `topic2/` | អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ (*Sitting Together, Worlds Apart*) | Couple | `1:12` | Male v1 + Female v1 | `chavchet_male` + `khunneary_female` | Rendered |
| **3** | `topic3/` | លេងទូរស័ព្ទ ៥ នាទីសោះ... (*The "Just 5 More Minutes" Scroll Trap*) | Self-Improvement | `1:06` | Male v1 | `stories/chavchet_male.wav` | Rendered |
| **4** | `topic4/` | លុយតូចៗដែលស៊ីលុយធំ (*The Invisible Leaks Eating Your Savings*) | Finance | `1:08` | Male v2 | `stories/king_male.wav` | Rendered |
| **5** | `topic5/` | ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ (*Love Isn't Measured by Expensive Gifts*) | Couple | `1:10` | Male v3 + Female v3 | `fun/kid_boy` + `fun/kid_girl` | Rendered |
| **6** | `topic6/` | សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ (*Looking Rich vs. Being Rich*) | Finance | `1:10` | Male v1 vs. Male v2 | `stories/king_male.wav` | Kit Ready |
| **7** | `topic7/` | កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ (*Stop Comparing Your Behind-the-Scenes*) | Self-Improvement | `1:08` | Male v2 | `stories/chavchet_male.wav` | Kit Ready |
| **8** | `topic8/` | ឈ្លោះគ្នាបែបណា កុំឱ្យបែកបាក់ (*Team vs. Problem: Healthy Couple Fights*) | Couple | `1:10` | Male v1 + Female v1 | `chavchet_male` + `khunneary_female` | Kit Ready |
| **9** | `topic9/` | ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ (*Why 1% Every Day Beats Overnight Change*) | Self-Improvement | `1:08` | Male v1 vs. Male v2 | `stories/king_male.wav` | Kit Ready |
| **10** | `topic10/` | ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ (*Working Far from Home — Season Finale*) | Family & Mindset | `1:16` | Male v1 + Cambodian Mom | `chavchet_male` + `mom_female_old` | Kit Ready |

---

## One-Command Render Workflow (Topics 6–10)

Once you place your generated stills (`scene_<id>.jpg`) and animated clips (`clips/scene_<id>.mp4`) into `personal/reels/season_1/topic{N}/topic{N}_scenes/`:

```bash
# Topic 6 -> personal/reels/season_1/topic6/output/topic6_reel_final.mp4
.venv/bin/python personal/reels/season_1/topic6/topic6_generate_vo.py && .venv/bin/python personal/reels/season_1/topic6/render_topic6_reel.py

# Topic 7 -> personal/reels/season_1/topic7/output/topic7_reel_final.mp4
.venv/bin/python personal/reels/season_1/topic7/topic7_generate_vo.py && .venv/bin/python personal/reels/season_1/topic7/render_topic7_reel.py

# Topic 8 -> personal/reels/season_1/topic8/output/topic8_reel_final.mp4
.venv/bin/python personal/reels/season_1/topic8/topic8_generate_vo.py && .venv/bin/python personal/reels/season_1/topic8/render_topic8_reel.py

# Topic 9 -> personal/reels/season_1/topic9/output/topic9_reel_final.mp4
.venv/bin/python personal/reels/season_1/topic9/topic9_generate_vo.py && .venv/bin/python personal/reels/season_1/topic9/render_topic9_reel.py

# Topic 10 (Season 1 Finale) -> personal/reels/season_1/topic10/output/topic10_reel_final.mp4
.venv/bin/python personal/reels/season_1/topic10/topic10_generate_vo.py && .venv/bin/python personal/reels/season_1/topic10/render_topic10_reel.py
```

All Topics 6–10 share `personal/reels/season_1/_core/season1_engine.py` (VoxCPM2 MLX zero-shot voice cloning, pitch-preserving `atempo`, native SFX/BGM leveling + speech ducking, `1080×1920 @ 24fps` Lanczos upscaling, animated still fallback, and `bin/khmer_text_render` badges).

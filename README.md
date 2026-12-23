# Khmer Video Production Studio (`VideoCode`)

An automated Khmer-language video production workspace for both **short-form vertical Reels (`1080×1920`, `9:16`)** and **long-form landscape YouTube videos (`1920×1080`, `16:9`, `30 fps`)**.

The studio combines:
- **Zero-shot Khmer voice cloning** via local Apple Silicon MLX `VoxCPM2-8bit` (single-host and dual-host dialogues using samples in `assets/voices/`)
- **Native macOS CoreText / AppKit Khmer typography rendering** (`bin/khmer_text_render` & `bin/khmer_text_render_flex` with `Battambang` / `Khmer MN`) for accurate Khmer shaping and subscripts
- **Custom procedural animation engines** (whiteboard, stickman explainer, modern stickman documentary, 3D articulated mannequin diorama, Vox cut-paper editorial, under-the-hood ink diagrams, cartoon shorts, and I2V clip assembly)
- **Procedural background music & Foley SFX** with automatic speech-synced ducking and `-16 LUFS` loudness mastering
- **Automated thumbnails & external `subtitles.srt` generation**

---

## Project Structure

Content is organized by **niche** (`personal/` vs `tech/`) → **format** (`reels/` vs `youtube/`) → **season** (`season_1/`, `season_2/`) → **episode** (`topicN/`):

```text
.
├── assets/
│   ├── background/                  # Textured paper & dark grunge backgrounds for 404 Channel
│   ├── fonts/                       # Battambang-{Regular,Bold,Black}.ttf
│   ├── logos/                       # Channel watermarks (personal/, tech/, reaction/404_channel_profile.jpg) + tech PNG/SVG logos
│   └── voices/
│       ├── fun/                     # Expressive & comedy voice samples (pu_nouy_male, sdach_game_male, kid_boy, ...)
│       ├── reactions/               # 404 Channel dual-host voice samples (reaksa404.wav, sitha404.wav)
│       ├── singers/                 # Singer-style voice samples (4T5_Male, tena_male)
│       └── stories/                 # Storytelling & narration voices (chavchet_male, khunneary_female, aba_male, ...)
├── 404_channel/                     # Niche 3: Music & Pop-Culture Studio (Reaction, Singer History, Top 10)
│   ├── README.md                    # 404 Channel (Universe 404) architecture & workflow
│   ├── assets/                      # Reaksa (Alex) & Sitha character sheets/sprites + 404 thumbnail references
│   ├── reaction/                    # 4:5 (1080×1350) Dual-Host MV Reactions (Reels & YouTube)
│   │   ├── _core/                   # Shared sprite extractor, VoxCPM2 audio, 4:5 video, 404 thumbnails & metadata
│   │   └── ep01_all3rgy_2000s/      # Ep 1: All3rgy ft. Songha & Khat Sokhim - 2000s [Official MV]
│   ├── singer_history/              # Singer & rapper biographical documentaries (Hip-Hop, Pop, R&B, Rock)
│   └── top10/                       # Curated Top 10 singers, rappers & classic era countdowns
├── bin/                             # Compiled macOS Khmer text renderers (gitignored)
│   ├── khmer_text_render
│   └── khmer_text_render_flex
├── tools/
│   ├── render_khmer_text.swift      # Legacy AppKit Khmer caption renderer
│   ├── render_khmer_text_flex.swift # Flexible CoreText Khmer PNG renderer (font, size, wrap, alignment, shadow)
│   ├── setup_env.sh                 # System dependency checker
│   └── watermark.py                 # Shared Reel & YouTube transparent watermark overlay helper
├── personal/                        # Niche 1: Self-Improvement, Motivation & Social Living
│   ├── reels/                       # 9:16 Short-Form Vertical Videos (1080×1920)
│   │   ├── season_1/
│   │   │   ├── _core/               # Shared Personal Reels Season 1 engine (Topics 6–10 VO + 9:16 assembler)
│   │   │   ├── character_sheets/    # Character reference sheets for reels
│   │   │   ├── topic0_filial_duty/  # Prototype 120s 9:16 procedural motion-graphics & QA pipeline
│   │   │   ├── topic1/ … topic10/   # Complete 10-episode Khmer social-living & motivation reels season
│   │   ├── season_2/
│   │   │   ├── _core/               # Shared Personal Reels Season 2 engine (Topics 11–20 + watermark + publishing kit)
│   │   │   └── topic11/ … topic20/  # Balanced 4-Pillar Season 2 kits (Finance, Career, Relationships, Mindset)
│   │   └── season_3/
│   │       ├── _core/               # Shared Personal Reels Season 3 engine (Topics 21–30 + BubuDudu SFX + watermark + publishing kit)
│   │       ├── character_sheets/    # Bubu, Dudu, and Bubu & Dudu couple reference sheets
│   │       └── topic21/ … topic30/  # Balanced 4-Pillar Bubu & Dudu Season 3 kits (Finance, Career, Relationships, Mindset)
│   └── youtube/                     # 16:9 Long-Form Videos (1920×1080)
│       ├── season_1/
│       │   ├── topic1/              # Ep 1: ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ (50/30/20 Personal Finance, 1080p)
│       │   ├── topic2/              # Ep 2: អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ (Phubbing & Emotional Presence, 1080p)
│       │   ├── topic3/              # Ep 3: លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់ (Dopamine & Focus, 1080p)
│       │   ├── topic4/              # Ep 4: លុយតូចៗដែលស៊ីលុយធំ (Micro-Leaks & Smart Swaps, 1080p)
│       │   ├── topic5/              # Ep 5: ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ (True Love vs Price Tags, 1080p)
│       │   ├── topic6/              # Ep 6: សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ (Looking vs Being Rich, 1080p)
│       │   ├── topic7/              # Ep 7: កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ (Stop Comparing Your Life, 1080p)
│       │   ├── topic8/              # Ep 8: ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់ (Team vs Problem Fights, 1080p)
│       │   ├── topic9/              # Ep 9: ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ (1% Daily Habits, 1080p)
│       │   └── topic10/             # Ep 10 (Finale): ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ (Silent Weight, 1080p)
│       ├── season_2/
│       │   ├── SEASON2_PLAN.md      # Season 2 Roadmap (Topics #11–#20)
│       │   ├── topic11/             # EP 11: 0% Installment & BNPL Trap (Midnight Cobalt Audit Lab)
│       │   ├── topic12/             # EP 12: Working Hard vs. High-Value Impact (Warm Walnut Blueprint)
│       │   ├── topic13/             # EP 13: Lending Money to Friends (Olive-Parchment Dialogue Table)
│       │   ├── topic14/             # EP 14: Renting vs. Buying a Home (Architectural Cream Blueprint)
│       │   ├── topic15/             # EP 15: Burnout vs. Laziness (Dusk Lavender-Mist Tea Sanctuary)
│       │   ├── topic16/             # EP 16: 5 Green Flags Before Marriage (Apricot-Ivory & Burgundy)
│       │   ├── topic17/             # EP 17: 6-Month Emergency Fund (Slate-Teal & Gold Vault Shield)
│       │   ├── topic18/             # EP 18: How to Say No Without Guilt (Sand-Paper & Deep Indigo)
│       │   ├── topic19/             # EP 19: Supporting Parents Without Going Broke (Hearth Amber & Sage)
│       │   └── topic20/             # EP 20 (Finale): 5 Decisions in Your 20s (Golden-Hour Documentary)
│       ├── season_3/
│       │   ├── SEASON3_PLAN.md      # Season 3 Bubu & Dudu Edition Roadmap (Topics #21–#30, Colab T4)
│       │   ├── topic21/             # EP 21: Lifestyle Inflation Trap (Warm Cream & Matcha Boba Studio)
│       │   ├── topic22/             # EP 22: Stop Expecting Mind-Reading (Animated Blush Peach Cafe Studio)
│       │   ├── topic23/             # EP 23: First 30 Minutes of Morning (Animated Sunrise Studio)
│       │   ├── topic24/             # EP 24: Learn 2x Faster at Work (Animated Soft Oat & Periwinkle Studio)
│       │   ├── topic25/             # EP 25: Couple Money Talk & 3 Pots (Animated Honey Linen Planner Studio)
│       │   ├── topic26/             # EP 26: Stop Overthinking at Midnight (Animated Twilight Lavender Room)
│       │   ├── topic27/             # EP 27: The '10% Extra' Habit at Work (Animated Caramel & Slate Craft Studio)
│       │   ├── topic28/             # EP 28: Listen to Understand (Animated Rosewood Cream & Teal Tea Table)
│       │   ├── topic29/             # EP 29: Asset or Liability? (Animated Warm Ivory & Forest-Olive Vault Studio)
│       │   └── topic30/             # EP 30 (Finale): Growing Together (Animated Golden Sunset & Berry-Rose Finale Studio)
│       └── season_4/
│           ├── SEASON4_PLAN.md      # Season 4 Doomsday Roadmap & 4-Reel Atomization (Topics #31–#40)
│           └── character_sheets/    # Avengers: Doomsday-inspired 2D character reference sheets (4 archetypes)
├── tech/                            # Niche 2: Mobile Development (Flutter, React Native, iOS, Android)
│   ├── reels/                       # 9:16 Short-Form Tech Reels (1080×1920)
│   │   ├── season_1/
│   │   │   ├── _core/               # Shared 9:16 engine (blur-reveal, strikethrough/checkbox, themes, audio, thumbs)
│   │   │   ├── build_all.py         # Single-load batch builder for Season 1 Tech Reels
│   │   │   └── topic2/ … topic10/   # All 9 Tech Season 1 Reels (matching YouTube order & voices)
│   │   └── season_2/
│   │       ├── _core/               # Shared Season 2 9:16 engine (blur-reveal, strikethrough/checkbox, themes, audio, thumbs)
│   │       ├── REELS_METADATA.md    # Ready-to-post Reels/Shorts titles, descriptions & tags (EP 11–EP 20)
│   │       ├── build_all.py         # Single-load batch builder for Season 2 Tech Reels
│   │       └── topic11/ … topic20/  # All 10 Tech Season 2 Reels (EP 11–EP 20, MyInstants SFX, top-right watermark)
│   ├── season_1_branding/           # Season 1 Facebook cover, YouTube banner & playlist kit
│   ├── season_2_branding/           # Season 2 (2027) Facebook cover, YouTube banner & playlist kit
│   └── youtube/                     # 16:9 Long-Form Tech YouTube Series (1920×1080)
│       ├── season_1/
│       │   └── topic2/ … topic10/   # Season 1 episodes (scripts, engines, episode READMEs)
│       └── season_2/
│           ├── SEASON2_PLAN.md      # Season 2 Roadmap (Topics #11–#20)
│           ├── topic11/             # EP 11: Production Crash Debugging (Crime-Board Forensics)
│           ├── topic12/             # EP 12: Mobile System Design (Dark-Green Chalkboard)
│           ├── topic13/             # EP 13: Mobile App Security (Cyber-Noir Thriller)
│           ├── topic14/             # EP 14: Push Notifications & Deep Links (3D Paper-Cut Shadowbox)
│           ├── topic15/             # EP 15: Clean Architecture vs Feature-First (3D Claymation Studio)
│           ├── topic16/             # EP 16: Shrink APK/IPA 60% & Cold-Start 2X (3D X-Ray Cutaway Lab)
│           ├── topic17/             # EP 17: Mobile CI/CD (Editorial Broadcast Telemetry)
│           ├── topic18/             # EP 18: Real-Time Tracking & Chat (2.5D Phnom Penh Map Parallax)
│           ├── topic19/             # EP 19: Freelance vs Tech Job $500 vs $5,000 (Hand-Inked Comic)
│           └── topic20/             # EP 20 (Finale): Junior $400 -> Senior $2,000+ (35mm Archival Documentary)
├── video-skill-links.txt            # Catalog of visual storytelling & video engine skills
├── package.json                     # Node utility scripts
├── .env.example                     # Optional API keys for cloud I2V generation
└── .gitignore                       # Ignores secrets, .venv, bin/, output/, and rendered media
```

> **Note on `output/` folders:** Rendered videos, WAV audio stems, thumbnails, and frame caches are written inside each episode's local `output/` directory when you run its scripts, and are kept out of the clean repository (gitignored and safe to delete anytime to save disk space).

---

## Content Catalog

### 1. Tech — YouTube (`1920×1080`, `16:9`)

#### Season 1 (`tech/youtube/season_1/`)
| Episode | Folder | Topic | Visual Style / Skill | Voice Sample(s) |
| :--- | :--- | :--- | :--- | :--- |
| **Topic #2** | `topic2/` | បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់ក្នុង Mobile App | Clean Technical Diagram & Typography Demo | `chavchet_male` |
| **Topic #3** | `topic3/` | Why Your App Runs Smooth on Your Phone, But Lags on a \$100 Android | Dual-Host Tech Performance Explainer | Dual-Host Khmer VO |
| **Topic #4** | `topic4/` | Building a Real KHQR / Bank Payment Flow in Mobile Apps | `under-the-hood` (Cream Dot-Grid & Hand-Drawn Ink) | Narration VO |
| **Topic #5** | `topic5/` | 5 Mistakes That Make Junior Mobile Devs Fail Technical Interviews | `vox-editorial` (Cut-Paper Archival Documentary) | Narration VO |
| **Topic #6** | `topic6/` | Can You Become an iOS Developer in Cambodia Without a \$2,000 MacBook? | `memes-video-director` + `cartoon-shorts-skill` | `chavchet_male` + `khunneary_female` |
| **Topic #7** | `topic7/` | Stop Building Todo Apps: Build This 1 Portfolio App to Get Hired | `whiteboard-video-skill` (Dry-Erase Whiteboard Studio) | `khunneary_female` |
| **Topic #8** | `topic8/` | Google Play & App Store Rejected My App?! Top 7 Reasons Juniors Get Blocked | `stickman-animation-video-generator-prompt` (Warm Kraft Sketchbook) | `4T5_Male` |
| **Topic #9** | `topic9/` | Stop Guessing State Management: BLoC vs Riverpod vs Zustand vs ViewModel | `modern-stickman-documentary-engine` (Midnight Obsidian-Emerald) | `tena_male` + `pu_nouy_male` |
| **Topic #10** | `topic10/` | AI Coding (Cursor / Copilot / Gemini) Is Making Junior Mobile Devs Worse?! | `vidraft-3d-mannequin-documentary-video-engine` (3D Mannequin Diorama) | `sdach_game_male` |

#### Season 2 (`tech/youtube/season_2/`)
- Full 10-episode production roadmap (**Topics #11–#20**): see [`tech/youtube/season_2/SEASON2_PLAN.md`](tech/youtube/season_2/SEASON2_PLAN.md).
- **Topic #11 (`topic11/`):** *Production Crash Debugging: Firebase Crashlytics & Sentry* — `vox-style-crime-video-engine` (Crime-Board Forensics), Dual Voices (`aba_male` + `Neay_Kroeun_Pity_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:54`, metadata in [`tech/youtube/season_2/topic11/METADATA.md`](tech/youtube/season_2/topic11/METADATA.md)).
- **Topic #12 (`topic12/`):** *Mobile System Design (Junior → Senior): Caching, Pagination & Offline-First* — `Atharva-Kanherkar/chalkboard` (Classic Dark-Green Chalkboard), Dual Voices (`king_male` + `pu_nouy_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`6:00`, metadata in [`tech/youtube/season_2/topic12/METADATA.md`](tech/youtube/season_2/topic12/METADATA.md)).
- **Topic #13 (`topic13/`):** *Mobile App Security: Hackers Steal Your API Keys in 60s!* — `2d-horror-story-video-engine` (Cyber-Noir Thriller), Dual Voices (`Neay_Kroeun_Mad_male` + `khunneary_female`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:37`, metadata in [`tech/youtube/season_2/topic13/METADATA.md`](tech/youtube/season_2/topic13/METADATA.md)).
- **Topic #14 (`topic14/`):** *Push Notifications (FCM/APNs) & Deep Links (Open Exact Screen from Telegram/FB!)* — `0xS4N4TG/papercut-explainer` (3D Paper-Cut Craft Shadowbox), Dual Voices (`like_male` + `khunneary_female`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:43`, metadata in [`tech/youtube/season_2/topic14/METADATA.md`](tech/youtube/season_2/topic14/METADATA.md)).
- **Topic #15 (`topic15/`):** *Clean Architecture vs Feature-First Folders (Stop Over-Engineering!)* — `jjietay/clayducation` (3D Claymation Studio), Dual Voices (`pu_nouy_male` + `tena_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:43`, metadata in [`tech/youtube/season_2/topic15/METADATA.md`](tech/youtube/season_2/topic15/METADATA.md)).
- **Topic #16 (`topic16/`):** *Why Is Your APK 120MB?! Shrink App Size 60% & Cut Cold Start Time in Half* — `zack-d-films-like-3d-video-prompt-engine` (3D X-Ray Cutaway Lab), Dual Voices (`4T5_Male` + `tena_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:49`, metadata in [`tech/youtube/season_2/topic16/METADATA.md`](tech/youtube/season_2/topic16/METADATA.md)).
- **Topic #17 (`topic17/`):** *Mobile CI/CD: Stop Building APKs on Your Laptop (GitHub Actions & Fastlane!)* — `HeyChengC/wallstreet-explainer` (Editorial Broadcast Telemetry), Broadcast Voice (`aba_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:01`, metadata in [`tech/youtube/season_2/topic17/METADATA.md`](tech/youtube/season_2/topic17/METADATA.md)).
- **Topic #18 (`topic18/`):** *Real-Time Tracking & Chat Under the Hood (Grab / Foodpanda / WebSockets)* — `sanskarprajapati/parallax-doc` (2.5D Phnom Penh Map Parallax + Split-Stage Re-Motion Explainers & Official Reference Overlays), Dual Voices (`4T5_Male` + `khunneary_female`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`5:05`, metadata in [`tech/youtube/season_2/topic18/METADATA.md`](tech/youtube/season_2/topic18/METADATA.md)).
- **Topic #19 (`topic19/`):** *Freelance vs Tech Job in Cambodia: Pricing Apps (\$500 vs \$5,000) & Avoiding Scams* — `stickman-hand-inked-true-story-video-maker` (Hand-Inked True-Story Comic), Dual Voices (`Neay_Kroeun_Mad_male` + `Neay_Kroeun_Pity_male`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`4:52`, metadata in [`tech/youtube/season_2/topic19/METADATA.md`](tech/youtube/season_2/topic19/METADATA.md)).
- **Topic #20 (`topic20/`, Season Finale):** *Junior (\$400) to Senior (\$2,000+) Mobile Dev in Cambodia — Complete 2027 Roadmap* — `documentary-archival-film-grade` (35mm Archival Prestige Documentary), Dual Voices (`king_male` + `khunneary_female`), MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark (`4:56`, metadata in [`tech/youtube/season_2/topic20/METADATA.md`](tech/youtube/season_2/topic20/METADATA.md)).

---

### 2. Tech — Reels (`1080×1920`, `9:16`)

#### Season 1 (`tech/reels/season_1/`)
Mirrors all 9 Tech YouTube Season 1 episodes (`topic2`–`topic10`) with matching topics, voices, and distinct visual themes, adapted strictly for the vertical Reels Safe Area (`X: 84..948`, `Y: 216..1580`), `1080×1920` `2027`-badged vertical thumbnails, progressive **Gaussian blur-reveal** on not-yet-described sections, randomized **animated strike-through / emerald checkbox (`✓`)** checklist completions, and **ordered next-episode outros** (`#2 → #3 → … → #10 → Season 2 #11`). Ready-to-post titles, descriptions, hashtags, and YouTube Shorts tags are documented in [`tech/reels/season_1/REELS_METADATA.md`](tech/reels/season_1/REELS_METADATA.md).

| Episode | Folder | Voice Sample(s) | Checklist Styles | Next Episode Teased |
| :--- | :--- | :--- | :--- | :--- |
| **EP 02** | `topic2/` | `chavchet_male` | `checkbox`, `checkbox` | EP 03 ($100 Android Lag) |
| **EP 03** | `topic3/` | `khunneary_female` + `chavchet_male` | `checkbox`, `strikethrough` | EP 04 (KHQR Under The Hood) |
| **EP 04** | `topic4/` | `cg_voice_sample` | `checkbox`, `strikethrough` | EP 05 (5 Interview Mistakes) |
| **EP 05** | `topic5/` | `mom_female_old` + `angry_male_old` | `strikethrough`, `checkbox` | EP 06 (iOS Without \$2K Mac) |
| **EP 06** | `topic6/` | `chavchet_male` + `khunneary_female` | `checkbox`, `strikethrough` | EP 07 (Stop Todo Apps) |
| **EP 07** | `topic7/` | `khunneary_female` | `strikethrough`, `strikethrough` | EP 08 (Store Rejections Top 7) |
| **EP 08** | `topic8/` | `4T5_Male` | `checkbox`, `checkbox` | EP 09 (State Management) |
| **EP 09** | `topic9/` | `tena_male` + `pu_nouy_male` | `checkbox`, `strikethrough` | EP 10 (AI Coding 10X) |
| **EP 10** | `topic10/` | `sdach_game_male` | `strikethrough`, `strikethrough` | Season 2 EP 11 (Offline-First) |

#### Season 2 (`tech/reels/season_2/`)
Mirrors all 10 Tech YouTube Season 2 episodes (`topic11`–`topic20`) with distinct themes, matching voices, MyInstants SFX (`assets/sound_meme/`), top-right **Tech Time** watermark, vertical Safe Area (`X: 84..948`, `Y: 216..1580`), `1080×1920` `2027`-stamped vertical covers, progressive **Gaussian blur-reveal** on upcoming items, randomized **`strikethrough` / `checkbox`** completions, and ordered next-episode outros (`EP 11 → … → EP 20 → Season 3`). Ready-to-post Reels/Shorts metadata is documented in [`tech/reels/season_2/REELS_METADATA.md`](tech/reels/season_2/REELS_METADATA.md).

| Episode | Folder | Topic | Theme | Voice Sample(s) | Checklist Styles | Next Episode Teased |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **EP 11** | `topic11/` | Production Crash Debugging (Crashlytics & Sentry) (`60.97s`) | Crime-Board Forensics | `aba_male` + `Neay_Kroeun_Pity_male` | `strikethrough`, `strikethrough` | EP 12 (Mobile System Design) |
| **EP 12** | `topic12/` | Mobile System Design (Caching, Pagination & Offline-First) (`64.21s`) | Classic Dark-Green Chalkboard | `king_male` + `pu_nouy_male` | `checkbox`, `strikethrough` | EP 13 (Mobile App Security) |
| **EP 13** | `topic13/` | Mobile App Security (Hackers Steal API Keys in 60s!) (`63.41s`) | Cyber-Noir Thriller | `Neay_Kroeun_Mad_male` + `khunneary_female` | `checkbox`, `checkbox` | EP 14 (Push Noti & Deep Links) |
| **EP 14** | `topic14/` | Push Notifications (FCM/APNs) & Deep Links (`67.29s`) | 3D Paper-Cut Craft Shadowbox | `like_male` + `khunneary_female` | `strikethrough`, `strikethrough` | EP 15 (Clean Arch vs Feature-First) |
| **EP 15** | `topic15/` | Clean Architecture vs Feature-First Folders (`68.14s`) | 3D Claymation Studio | `pu_nouy_male` + `tena_male` | `checkbox`, `strikethrough` | EP 16 (Shrink APK 60% & 2X Start) |
| **EP 16** | `topic16/` | Shrink APK/IPA 60% & Cut Cold Start Time 2X (`71.78s`) | 3D X-Ray Cutaway Lab | `4T5_Male` + `tena_male` | `strikethrough`, `strikethrough` | EP 17 (Mobile CI/CD) |
| **EP 17** | `topic17/` | Mobile CI/CD (GitHub Actions & Fastlane) (`59.64s`) | Editorial Broadcast Telemetry | `aba_male` | `checkbox`, `checkbox` | EP 18 (Grab Live Map WebSockets) |
| **EP 18** | `topic18/` | Real-Time Tracking & Chat (Grab / WebSockets) (`71.19s`) | 2.5D Phnom Penh Map Parallax | `4T5_Male` + `khunneary_female` | `checkbox`, `checkbox` | EP 19 (Freelance \$500 vs \$5K) |
| **EP 19** | `topic19/` | Freelance vs Tech Job (\$500 vs \$5,000) & Avoiding Scams (`66.40s`) | Hand-Inked True-Story Comic | `Neay_Kroeun_Mad_male` + `Neay_Kroeun_Pity_male` | `checkbox`, `strikethrough` | EP 20 (Senior \$2,000+ Roadmap) |
| **EP 20** | `topic20/` | Junior (\$400) to Senior (\$2,000+) 2027 Roadmap (`70.89s`) | 35mm Archival Documentary | `king_male` + `khunneary_female` | `checkbox`, `checkbox` | Season 3 (AI & Scale) |

---

### 3. Personal — YouTube (`1920×1080`, `16:9`)

#### Season 1 (`personal/youtube/season_1/`)
| Episode | Folder | Title (Khmer / English) | Visual Style / Engine | Voice Sample(s) |
| :--- | :--- | :--- | :--- | :--- |
| **Topic #1** | `topic1/` | ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់! រូបមន្តគ្រប់គ្រងលុយ ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា (*Payday Rich, Month-End Noodles — 50/30/20 Finance System*, 5:26) | Warm Ivory Editorial Paper & Ledger Studio (`engine_finance.py`) | `chavchet_male` + `king_male` |
| **Topic #2** | `topic2/` | អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ (*Sitting Close, Hearts Far Apart — Phubbing & Emotional Presence*, 5:11) | Warm Dusk Rose-Cream Cafe Editorial Studio (`engine_relationship.py`) | `chavchet_male` + `khunneary_female` |
| **Topic #3** | `topic3/` | លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់! របៀបឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍ (*5-Min Scroll to 2 AM — Dopamine & Deep Focus*, 4:07) | Cool Twilight-Mint & Sage-Slate Focus Lab (`engine_focus.py`) | `king_male` + `aba_male` |
| **Topic #4** | `topic4/` | លុយតូចៗដែលស៊ីលុយធំ! របៀបបិទរន្ធលេចធ្លាយលុយ & សល់ជាង \$2,000 ក្នុង ១ ឆ្នាំ (*Small Expenses Drain Big Money — Plugging Micro-Leaks*, 4:17) | Warm Terracotta-Sand & Espresso Craft Studio (`engine_leaks.py`) | `king_male` + `khunneary_female` |
| **Topic #5** | `topic5/` | ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតបាន? (*Love Doesn't Have to Be Expensive — Thoughtful Presence vs Luxury Price Tags*, 4:16) | Honey-Linen & Botanical Sage Editorial Studio (`engine_love_value.py`) | `chavchet_male` + `khunneary_female` |
| **Topic #6** | `topic6/` | សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន? (*Looking Rich vs. Being Rich — Stealth Wealth & Real Net Worth*, 3:54) | Cool Alabaster-Silver & Architectural Slate Studio (`engine_stealth_wealth.py`) | `aba_male` + `king_male` |
| **Topic #7** | `topic7/` | កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ (*Stop Comparing Your Behind-the-Scenes to Someone Else's Highlight Reel*, 3:50) | Soft Twilight-Lavender & Warm Ivory Mind-Studio (`engine_comparison.py`) | `khunneary_female` + `chavchet_male` |
| **Topic #8** | `topic8/` | ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» ដើម្បីរក្សាស្នេហាឲ្យរឹងមាំ (*Team vs. Problem — Healthy Couple Fights & Repair*, 3:33) | Warm Linen-Coral & Ocean-Teal Harmony Studio (`engine_conflict.py`) | `khunneary_female` + `chavchet_male` |
| **Topic #9** | `topic9/` | ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ? (*Why 1% Every Day Beats Overnight Change — Atomic Habits*, 3:19) | Crisp Nordic-Mint & Warm Ochre Habit-Lab Studio (`engine_habits.py`) | `king_male` + `aba_male` |
| **Topic #10** | `topic10/` | ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ (*The Silent Weight of Working Far from Home — Season 1 Finale*, 3:52) | Golden-Dusk Amber & Deep Indigo Home-Light Studio (`engine_home.py`) | `chavchet_male` + `mom_female_old` |

#### Season 2 (`personal/youtube/season_2/`)
- Full 10-episode production roadmap (**Topics #11–#20**): see [`personal/youtube/season_2/SEASON2_PLAN.md`](personal/youtube/season_2/SEASON2_PLAN.md).

| Episode | Folder | Title (Khmer / English) | Visual Style / Engine | Voice Sample(s) |
| :--- | :--- | :--- | :--- | :--- |
| **Topic #11** | `topic11/` | បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបកុំឲ្យបាត់បង់លុយចុងខែ (*The 0% Installment & BNPL Trap — Season 2 Premiere*, 3:21) | Midnight Cobalt & Coral Receipt Audit Lab (`engine_audit_lab.py`) | `aba_male` + `khunneary_female` |
| **Topic #12** | `topic12/` | ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ? ក្បួនបង្កើនតម្លៃខ្លួន & ប្រាក់ខែ ២–៣ ដង (*Working Hard vs. High-Value Impact — Earning Raises in Cambodia*, 3:52) | Warm Walnut & Amber Career Blueprint Studio (`engine_career_blueprint.py`) | `king_male` + `chavchet_male` |
| **Topic #13** | `topic13/` | មិត្តភក្តិខ្ចីលុយ៖ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត! (*Lending Money to Friends & Relatives Without Ruining Trust*, 3:34) | Soft Olive-Parchment & Terracotta Dialogue Table (`engine_dialogue_table.py`) | `chavchet_male` + `khunneary_female` |
| **Topic #14** | `topic14/` | ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិត ១០ ឆ្នាំនៅកម្ពុជា! (*Renting vs. Buying a Borey/Home in Cambodia — Real 10-Year Math*, 3:30) | Architectural Cream & Forest-Green Blueprint Studio (`engine_arch_blueprint.py`) | `king_male` + `aba_male` |
| **Topic #15** | `topic15/` | អស់កម្លាំងផ្លូវចិត្ត (Burnout)៖ មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ! (*Burnout vs. Laziness — 5 Silent Signs & Weekend Recovery Reset*, 3:34) | Soft Dusk Lavender-Mist & Warm Tea Sanctuary (`engine_tea_sanctuary.py`) | `khunneary_female` + `chavchet_male` |
| **Topic #16** | `topic16/` | ជ្រើសរើសដៃគូជីវិត៖ សញ្ញា ៥ យ៉ាងដែលត្រូវមើលមុនរៀបការ! (*5 Green Flags Before Marriage — Money, Conflict & Respect Under Stress*, 3:32) | Warm Apricot-Ivory & Burgundy Editorial Studio (`engine_apricot_studio.py`) | `chavchet_male` + `khunneary_female` |
| **Topic #17** | `topic17/` | មូលនិធិបម្រុង ៦ ខែ៖ ហេតុអ្វីអ្នកប្រាក់ខែ \$1,000 ក៏នៅតែខ្លាចឈឺ? (*Building a 6-Month Emergency Fund from \$0 in Cambodia*, 3:33) | Crisp Slate-Teal & Gold Vault Shield Studio (`engine_vault_shield.py`) | `king_male` + `khunneary_female` |
| **Topic #18** | `topic18/` | ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស! (*How to Say No Without Guilt — Escaping People-Pleasing*, 3:08) | Clean Sand-Paper & Deep Indigo Studio (`engine_sand_indigo.py`) | `khunneary_female` + `aba_male` |
| **Topic #19** | `topic19/` | ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល? (*Supporting Parents Without Going Broke — Sustainable Filial Duty*, 3:22) | Warm Hearth Amber & Sage Family Ledger Studio (`engine_family_ledger.py`) | `chavchet_male` + `mom_female_old` |
| **Topic #20** | `topic20/` | អាយុ ២០–៣០ ឆ្នាំ៖ រឿង ៥ យ៉ាងដែលមនុស្សស្ដាយក្រោយបំផុត! (*5 Decisions in Your 20s That Shape Your Entire 30s — Season 2 Finale*, 3:25) | Golden-Hour Editorial Documentary Studio (`engine_golden_hour.py`) | `king_male` + `khunneary_female` |

#### Season 3 (`personal/youtube/season_3/`) — Bubu & Dudu Edition (Hybrid Colab T4 CUDA)
- Full 10-episode production roadmap (**Topics #21–#30**): see [`personal/youtube/season_3/SEASON3_PLAN.md`](personal/youtube/season_3/SEASON3_PLAN.md).

| Episode | Folder | Title (Khmer / English) | Visual Style / Engine | Voice Sample(s) |
| :--- | :--- | :--- | :--- | :--- |
| **Topic #21** | `topic21/` | ប្រាក់ខែឡើង តែលុយសល់សូន្យ? អន្ទាក់ Lifestyle Inflation (*Salary Goes Up, Savings Stay Zero? — Season 3 Premiere*, 3:06) | Warm Cream & Matcha Boba Ledger Studio (`engine_matcha_boba.py` + Bubu & Dudu polaroid art) | `chavchet_male` (Bubu) + `khunneary_female` (Dudu) + `bubududu` SFX |
| **Topic #22** | `topic22/` | កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់ (*Stop Expecting Your Partner to Read Your Mind*, 3:06) | Animated Blush Peach & Cocoa Cozy Cafe Studio (`engine_blush_cafe.py` — bokeh, hearts & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & meme SFX |
| **Topic #23** | `topic23/` | ៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ (*The First 30 Minutes of Your Morning*, 2:53) | Animated Sunrise & Morning Dew Studio (`engine_sunrise_morning.py` — clouds, sunrise glow & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & meme SFX |
| **Topic #24** | `topic24/` | កុំខ្លាចសួរ កុំខ្លាចខុស — របៀបរៀនលឿនជាងគេនៅកន្លែងធ្វើការ (*Learn 2x Faster at Work*, 2:39) | Animated Soft Oat & Periwinkle Desk Studio (`engine_oat_periwinkle.py` — bokeh motes, lamp glow & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & meme SFX |
| **Topic #25** | `topic25/` | គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ! (*Talking About Money as a Couple*, 2:32) | Animated Honey Linen & Sage Couple Planner Studio (`engine_honey_planner.py` — bokeh, hearts & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & meme SFX |
| **Topic #26** | `topic26/` | ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់ (*Stop Overthinking at Midnight*, 2:23) | Animated Soft Twilight Lavender & Moon-Cream Room (`engine_twilight_lavender.py` — clouds, moon glow & stars) | `chavchet_male` + `khunneary_female` + `bubududu` & night SFX |
| **Topic #27** | `topic27/` | ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក (*The '10% Extra' Habit at Work*, 2:20) | Animated Warm Caramel & Slate Craft Studio (`engine_caramel_craft.py` — bokeh orbs, glow & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & craft SFX |
| **Topic #28** | `topic28/` | ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប (*Listen to Understand, Not Just to Reply*, 2:20) | Animated Rosewood Cream & Teal Tea Table Studio (`engine_rosewood_tea.py` — hearts, orbs & sparkles) | `chavchet_male` + `khunneary_female` + `bubududu` & cozy SFX |
| **Topic #29** | `topic29/` | ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ (*Asset or Liability? The 1 Question Before Every Big Purchase*, 2:28) | Animated Warm Ivory & Forest-Olive Vault Studio (`engine_olive_vault.py` — bokeh, scale & wealth curve) | `chavchet_male` + `khunneary_female` + `bubududu` & vault SFX |
| **Topic #30** | `topic30/` | ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ (*Growing Together Step by Step — Season 3 Finale*, 2:20) | Animated Golden Sunset Cream & Berry-Rose Finale Studio (`engine_sunset_finale.py` — hearts, bokeh, Y1→Y5 & recap) | `chavchet_male` + `khunneary_female` + `bubududu` & finale SFX |

#### Season 4 (`personal/youtube/season_4/`)
- **Doomsday Mindset** roadmap & **1-Topic → 1 YT Long + 4 Standalone Micro-Reels** blueprint (**Topics #31–#40**): see [`personal/youtube/season_4/SEASON4_PLAN.md`](personal/youtube/season_4/SEASON4_PLAN.md).
- Synced weekly posting flow (`GMT+7`): see [`personal/POSTING_SCHEDULE.md`](personal/POSTING_SCHEDULE.md).

---

### 4. Personal — Reels (`1080×1920`, `9:16`)

#### Season 1 (`personal/reels/season_1/`)
| Episode | Folder | Title (Khmer / English) | Pipeline |
| :--- | :--- | :--- | :--- |
| **Topic #0** | `topic0_filial_duty/` | កាតព្វកិច្ចកូន ឬ ក្តីសុបិនខ្លួនឯង (*Filial Duty vs Your Own Dreams*, 120s) | Procedural 2.5D/3D stickman, BGM/SFX, `index.html` player & `qa_gate.py` |
| **Topic #1** | `topic1/` | ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ (*Payday Rich, Month-End Noodles*, 75s) | I2V (`Veo`/`fal.ai`/`Runway`) or local 2D animator + Khmer VO |
| **Topic #2** | `topic2/` | អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ (*Sitting Close, Hearts Far Apart*, 72s) | Dual-voice Khmer VO + video clip reel assembler |
| **Topic #3** | `topic3/` | លេងទូរស័ព្ទ ៥ នាទីសោះ... (*Just 5 Minutes on the Phone...*) | Single-voice Khmer VO + reel assembler |
| **Topic #4** | `topic4/` | លុយតូចៗដែលស៊ីលុយធំ (*Small Expenses That Drain Big Money*) | Single-voice Khmer VO + reel assembler |
| **Topic #5** | `topic5/` | ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ (*Love Doesn't Have to Be Expensive*) | Dual-voice (`kid_boy` / `kid_girl`) Khmer VO + reel assembler |
| **Topic #6** | `topic6/` | សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ (*Looking Rich vs. Being Rich*, 70s) | Side-by-side Male v1 vs. v2, `king_male` VO + shared `_core/season1_engine.py` |
| **Topic #7** | `topic7/` | កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ (*Stop Comparing Your Behind-the-Scenes*, 68s) | Male v2, `chavchet_male` VO + shared `_core/season1_engine.py` |
| **Topic #8** | `topic8/` | ឈ្លោះគ្នាបែបណា កុំឱ្យបែកបាក់ (*Team vs. Problem: Healthy Couple Fights*, 70s) | Dual-voice (`chavchet_male` / `khunneary_female`) + shared `_core/season1_engine.py` |
| **Topic #9** | `topic9/` | ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ (*Why 1% Every Day Beats Overnight Change*, 68s) | Side-by-side Male v1 vs. v2, `king_male` VO + shared `_core/season1_engine.py` |
| **Topic #10** | `topic10/` | ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ (*The Silent Weight of Working Far from Home*, 76s) | Season 1 Finale — Dual-voice (`chavchet_male` / `mom_female_old`) + `_core/season1_engine.py` |

#### Season 2 (`personal/reels/season_2/`)
Balanced 4-Pillar Series (*Finance, Career & Work, Relationships & Family, Mindset & Habits*) — see [`personal/reels/season_2/SEASON2_PRODUCTION_GUIDE.md`](personal/reels/season_2/SEASON2_PRODUCTION_GUIDE.md).

| Episode | Folder | Title (Khmer / English) | Pipeline |
| :--- | :--- | :--- | :--- |
| **Topic #11** | `topic11/` | លុយបន្ទាន់ ៦ ខែ — សន្សំមុនវិនិយោគ (*6-Month Emergency Fund*, 70s) | Male v2, `king_male` VO + shared `_core/season2_engine.py` |
| **Topic #12** | `topic12/` | ធ្វើការហត់ តែប្រាក់ខែនៅដដែល? (*Increase Your Value*, 70s) | Male v1 vs. v2, `chavchet_male` VO + shared `_core/season2_engine.py` |
| **Topic #13** | `topic13/` | ជំងឺ «ចាំថ្ងៃស្អែក» — ក្បួន ៥ នាទី (*5-Minute Rule*, 68s) | Male v1, `king_male` VO + shared `_core/season2_engine.py` |
| **Topic #14** | `topic14/` | កុំយកកំហឹងពីកន្លែងធ្វើការ មកបង្ហូរលើមនុស្សនៅផ្ទះ (*Leave Work Anger Outside*, 70s) | Dual-voice (`chavchet_male` / `khunneary_female`) + `_core/season2_engine.py` |
| **Topic #15** | `topic15/` | អន្ទាក់បង់រំលស់ ០% (*The 0% Installment Trap*, 70s) | Male v1 vs. v2, `king_male` VO + shared `_core/season2_engine.py` |
| **Topic #16** | `topic16/` | ចេះនិយាយថា «ទេ» ដោយសុជីវធម៌ (*Saying 'No' Politely*, 68s) | Dual-voice (`khunneary_female` / `chavchet_male`) + `_core/season2_engine.py` |
| **Topic #17** | `topic17/` | មិត្តភក្តិ ៥ នាក់ជុំវិញអ្នក កំណត់អនាគតអ្នក (*Your Circle Shapes Your Future*, 68s) | Male v2 + v1, `aba_male` VO + shared `_core/season2_engine.py` |
| **Topic #18** | `topic18/` | កុំពឹងប្រាក់ខែតែមួយប្រភព (*Build a Second Income*, 70s) | Male v1 vs. v2, `king_male` VO + shared `_core/season2_engine.py` |
| **Topic #19** | `topic19/` | ពាក្យតូចៗ ២ ដែលរក្សាស្នេហាឱ្យនៅយូរ (*Thank You & Sorry*, 70s) | Dual-voice (`chavchet_male` / `khunneary_female`) + `_core/season2_engine.py` |
| **Topic #20** | `topic20/` | ពេលវេលាជាមួយឪពុកម្តាយ មិនរង់ចាំថ្ងៃអ្នកជោគជ័យទេ (*Time With Parents — Season 2 Finale*, 76s) | Season 2 Finale — Dual-voice (`chavchet_male` / `mom_female_old`) + `_core/season2_engine.py` |

#### Season 3 (`personal/reels/season_3/`) — Bubu & Dudu Edition

| Episode | Folder | Title | Format / Features |
|---|---|---|---|
| **Topic #21** | `topic21/` | ប្រាក់ខែឡើង តែលុយសល់សូន្យ? អន្ទាក់ Lifestyle Inflation (*The Lifestyle Inflation Trap*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #22** | `topic22/` | កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់ (*Stop Expecting Your Partner to Read Your Mind*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #23** | `topic23/` | ៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ (*The First 30 Minutes of Your Morning*, 68s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #24** | `topic24/` | កុំខ្លាចសួរ កុំខ្លាចខុស — របៀបរៀនលឿនជាងគេនៅកន្លែងធ្វើការ (*Learn 2x Faster at Work*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #25** | `topic25/` | គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ! (*Talking About Money as a Couple*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #26** | `topic26/` | ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់ (*Stop Overthinking at Midnight*, 68s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #27** | `topic27/` | ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក (*The '10% Extra' Habit at Work*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #28** | `topic28/` | ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប (*Listen to Understand, Not Just to Reply*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #29** | `topic29/` | ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ (*Asset or Liability?*, 70s) | Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |
| **Topic #30** | `topic30/` | ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ (*Growing Together Step by Step — Season 3 Finale*, 76s) | Season 3 Finale — Bubu & Dudu (`chavchet_male` / `khunneary_female`) + selective `bubududu` SFX + `_core/season3_engine.py` |

---

## Prerequisites

- **OS:** macOS (Apple Silicon recommended for MLX `VoxCPM2-8bit` voice cloning and native CoreText/AppKit Khmer text rendering)
- **System Tools:** `ffmpeg` & `ffprobe`, Python `3.10+`, Swift compiler (`swiftc`), Node.js & `npm` (optional)
- **Python Packages:** `numpy`, `scipy`, `soundfile`, `opencv-python`, `Pillow`, `requests`, `huggingface_hub`, and `mlx-audio` (Apple Silicon) or `voxcpm` + `torch` (CUDA)

---

## Setup

### 1. Check system dependencies
```bash
bash tools/setup_env.sh
```

### 2. Create the Python virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy scipy soundfile opencv-python Pillow requests huggingface_hub
# Apple Silicon (MLX):
pip install mlx-audio
# Or CUDA / PyTorch:
# pip install voxcpm torch
```

### 3. Build the macOS Khmer text renderers
```bash
mkdir -p bin
swiftc tools/render_khmer_text.swift -o bin/khmer_text_render
swiftc tools/render_khmer_text_flex.swift -o bin/khmer_text_render_flex
```

### 4. Configure optional API keys (for cloud I2V Reels)
Only needed if generating new cloud Image-to-Video clips (e.g., `personal/reels/season_1/topic1/generate_topic1_i2v.py`):
```bash
cp .env.example .env
```
Set one of `GEMINI_API_KEY` (Google Veo), `FAL_KEY` (fal.ai), or `RUNWAYML_API_SECRET` (Runway).

---

## Usage

### Re-rendering a Tech YouTube Episode (`1920×1080`)
Each episode folder (for example, `tech/youtube/season_1/topic10/`) is self-contained and writes its outputs to its own `output/` subdirectory:

```bash
EP=tech/youtube/season_1/topic10

# 1. Synthesize Khmer voiceover, procedural BGM + Foley SFX, and subtitles.srt
.venv/bin/python "$EP/generate_vo.py"

# 2. Generate the 1280×720 YouTube thumbnail
.venv/bin/python "$EP/generate_thumbnail.py"

# 3. Render the final 1920×1080 30fps H.264 + AAC master video
.venv/bin/python "$EP/render_1080p.py"
```

*(Older Season 1 episodes such as `topic2`–`topic7` use topic-prefixed script filenames—check the `README.md` inside each episode folder for its exact commands.)*

### Re-rendering a Tech Reel (`1080×1920`)
Run any single episode standalone, or rebuild the entire season in one model load:
```bash
# Single episode (e.g. topic9)
EP=tech/reels/season_1/topic9
.venv/bin/python "$EP/generate_vo.py"
.venv/bin/python "$EP/generate_thumbnail.py"
.venv/bin/python "$EP/render_1080p.py"

# Or batch-build all Season 1 Tech Reels (topic2..topic10)
.venv/bin/python tech/reels/season_1/build_all.py
```

### Re-rendering a Personal Reel (`1080×1920`)
Example for `personal/reels/season_1/topic1/`:
```bash
EP=personal/reels/season_1/topic1

# Generate local 2D motion clips (or use generate_topic1_i2v.py for cloud I2V)
.venv/bin/python "$EP/animate_topic1_scenes.py" --force

# Assemble the 1080×1920 reel and synthesize/mix Khmer VO
.venv/bin/python "$EP/render_topic1_reel.py"
.venv/bin/python "$EP/topic1_generate_vo.py"
```

### Rendering a 404 Channel Reaction Episode (`1080×1350`, `4:5`)
Example for `404_channel/reaction/ep01_all3rgy_2000s/`:
```bash
EP=404_channel/reaction/ep01_all3rgy_2000s

.venv/bin/python "$EP/download_mv.py"
.venv/bin/python "$EP/generate_vo.py"
.venv/bin/python "$EP/generate_thumbnail.py"
.venv/bin/python "$EP/render_1080p.py"
```

---

## Production Standards (Season 2+)

- **Clean Viewport:** No top chapter/timestep bar, no bottom audio visualizer, and no burned-in bottom subtitle bar (always export `subtitles.srt` separately).
- **Safe Area:** Keep all visual elements inside `X: 160..1760`, `Y: 96..984` on `1920×1080`.
- **Voice-Synced Focus:** Active card glows, zoom, arrows, and character gestures stay synchronized to exact spoken segment timestamps (`focus_timeline`).
- **Audio Mix:** Audible custom procedural background music with gentle speech ducking + Foley SFX, mastered to `-16 LUFS` (`AAC 256 kbps`, `48 kHz` stereo).
- **Channel Watermark:** All vertical Reels (`1080×1920`), 4:5 404 Channel videos (`1080×1350`), and landscape YouTube videos (`1920×1080`) automatically overlay `assets/logos/personal/my_experience_logo.png` (Personal), `assets/logos/tech/tech_time_transparent.png` (Tech), or a circular `assets/logos/reaction/404_channel_profile.jpg` (404 Channel) in the top-right corner via `tools/watermark.py`.
- **Root Path Convention:** All scripts inside `<niche>/<format>/<season>/<topic>/` resolve the workspace root via `ROOT_DIR = Path(__file__).resolve().parents[4]`.

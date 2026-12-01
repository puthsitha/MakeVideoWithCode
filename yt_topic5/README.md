# YouTube Topic 5 — 5 Mistakes That Make Junior Mobile Devs Fail Technical Interviews (Live Code Review)

- **Folder:** `yt_topic5/`
- **Applied Skill from `video-skill-links.txt`:** [`jaredcassoutt/vox-editorial`](https://github.com/jaredcassoutt/vox-editorial) (Vox Editorial Cut-Paper Documentary Style)
  - Archival editorial paper backdrop (`#F2EFE9`) with subtle halftone dot grain, column hairlines, and depth-layered cut-paper collage cards
  - Signature **Vox Highlighter Yellow (`#FFF200`)** animated swipe-underlines, bold charcoal editorial ink (`#141619`), crimson `REJECTED` stamps (`#D92B2B`), and emerald `HIRED` stamps (`#15803D`)
  - **100% Voice-Synced Active Focus & Pointer Symmetry:** Every card highlight, scale-up zoom, highlighter swipe, and animated pointer move is mathematically locked to the exact synthesized cue timestamps (`focus_timeline` in `timings.json`) — never moving from Item 1 to Item 2 until the narrator finishes Item 1 and begins Item 2!
- **Format:** `1920x1080` (`16:9` Landscape Full HD), `30 fps`, `6:22` (`382.7s`)
- **Dual Voices:** Khmer zero-shot mentorship dialogue cloned from `assets/mom_female_old.wav` (Reviewer / Interviewer) & `assets/angry_male_old.wav` (Strict Senior Architect) via **VoxCPM2 MLX**
- **Typography & Logos:** Google Font **Battambang** + Apple Color Emojis + official transparent brand logos (**Flutter, Dart, React, Swift, Android, Kotlin, TypeScript**)

---

## 1. Best High-CTR & SEO YouTube Titles

### Option A — Bilingual Hybrid ⭐ *(Recommended)*
> **កំហុស ៥ យ៉ាងដែលធ្វើឲ្យ Junior Mobile Dev ធ្លាក់ Interview (Live Code Review — Flutter, RN, iOS, Android)**

### Option B — Curiosity / Story Hook
> **ហេតុអ្វី Senior បើកមើលកូដ Take-Home តែ ៣០ វិនាទីក៏ Reject?! 5 កំហុសធំៗ & វិធីកែ**

### Option C — Short & Punchy
> **5 Mistakes Failing Mobile Dev Interviews in Cambodia! Junior Code ❌ vs Senior Refactor ✅**

---

## 2. Copy-Paste SEO YouTube Description

```text
ធ្លាប់ឆ្ងល់ទេ? ធ្វើ Take-Home Project រួចរាល់ រត់ដើរធម្មតា តែផ្ញើទៅក្រុមហ៊ុនហើយបែរជាត្រូវ Reject ស្ងាត់ៗ?! 📋❌

ក្នុងវីដេអូ Vox Editorial Live Code Review នេះ យើងនឹងបើកមើលកូដ Junior ពិតៗទល់នឹងកូដ Senior Refactor ដើម្បីឲ្យអ្នកដឹងច្បាស់ពីកំហុស ៥ យ៉ាងដែល Senior Interviewer នៅកម្ពុជាមើលឃើញក្នុង ៣០ វិនាទីដំបូង (សម្រាប់ Flutter, React Native, iOS SwiftUI និង Android Kotlin)៖
1. God Screen 800 បន្ទាត់ — លាយ UI, API, State ក្នុង File តែមួយ
2. Hardcoded API Keys & Base URL ក្នុង GitHub Repo (ងាយ Decompile APK!)
3. ធ្វើតែ Happy Path — ភ្លេច Loading, Empty, Error & Offline Retry State
4. មិនខ្វល់ពី App Lifecycle — ភ្លេច dispose(), mounted check & Memory Leaks
5. គ្មានការបំបែក Layer (UI / State / Repository) + Bonus GitHub README & Clean Commits!

⏱️ Timestamps / Chapters:
00:00 Intro — App ដើរធម្មតា ហេតុអ្វី Senior Reject ក្នុង 30 វិនាទី? + 5 Red Flags
01:12 Mistake #1: 800-Line God Screen & Messy Folder Tree (Junior ❌ vs Senior ✅)
02:08 Mistake #2: Hardcoded API Keys, .env & APK Decompile Reality Check
02:54 Mistake #3: Happy-Path Trap — Loading, Empty & Offline Error Retry States
03:46 Mistake #4: App Lifecycle, Memory Leaks, dispose() & mounted Check
04:17 Mistake #5: Zero Separation of Concerns + 3 GitHub Interview Boosters
05:15 5-Point Pre-Submit Interview Checklist (Pause & Screenshot!) & Next Video Vote

💬 Comment ខាងក្រោម៖ តើអ្នកធ្លាប់ជួបសំណួរ Interview មួយណាពិបាកជាងគេ? ហើយវីដេអូក្រោយចង់មើល៖
1️⃣ ចង់ធ្វើ iOS / Android Native Dev នៅខ្មែរ អត់មាន MacBook $2,000 ធ្វើបានទេ?
2️⃣ ឈប់ធ្វើ Todo App ទៀត! ធ្វើ Project 1 នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!

🔔 Subscribe ដើម្បីទទួលបានមេរៀន Mobile Development & Code Review ជាក់ស្តែងនៅកម្ពុជា!

#MobileDeveloper #TechnicalInterview #CodeReview #FlutterCambodia #ReactNative #iOSDev #AndroidDev #JuniorDeveloper #CodingKhmer #CleanArchitecture
```

---

## 3. Copy-Paste YouTube Tags *(~475 chars, under 500-char limit)*

```text
junior mobile developer interview,mobile dev interview mistakes,flutter interview tips khmer,react native interview review,junior vs senior code review,clean architecture flutter,hardcoded api key apk,app lifecycle memory leak,loading empty error state mobile,រៀនសរសេរកូដ,សម្ភាសន៍ការងារ IT នៅខ្មែរ,mobile developer cambodia,coding khmer,flutter tutorial khmer,react native tutorial khmer,take home project tips,software engineer interview cambodia
```

---

## 4. Pipeline Usage (Run from workspace root `/Users/htb/Documents/VideoCode`)

```bash
# 1. Synthesize 36 cue-exact dual-voice Khmer clips (mom_female_old + angry_male_old) + BGM/SFX (-16 LUFS)
.venv/bin/python yt_topic5/generate_vo.py

# 2. Generate 16:9 Vox Editorial YouTube thumbnails (1280x720 + 1920x1080)
.venv/bin/python yt_topic5/generate_thumbnail.py

# 3. Render final 1920x1080 30fps voice-synced Vox Editorial MP4
.venv/bin/python yt_topic5/render_1080p.py
```

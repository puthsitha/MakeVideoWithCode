"""
YouTube Topic 7 — Cue-Exact Khmer VO (khunneary_female.wav) + Audible Lo-Fi Acoustic Study Song BGM
+ Dry-Erase Marker Foley SFX (-16 LUFS)
Topic: ឈប់ធ្វើ Todo App ទៀត! ធ្វើ Project ១ នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!
Skill applied: https://github.com/Matteoikarieth96/whiteboard-video-skill
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLE_PATH = ROOT_DIR / "assets/khunneary_female.wav"
REF_MONO_PATH = OUT_DIR / "ref_khunneary_female_mono.wav"

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 33 cue-exact Khmer narration lines across 12 Whiteboard Sketch scenes!
# Every single item / pillar / week / checklist row has its own exact `focus_slot`.
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: HOOK — THE TODO APP GRAVEYARD ─────────────────────────
    {
        "id": "00a_todo_graveyard",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_todo_graveyard",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "marker_draw",
        "tts_text": "សួស្តីអ្នកទាំងអស់គ្នា! ធ្លាប់ឆ្ងល់ទេ ហេតុអ្វីដាក់ CV រាប់សិបក្រុមហ៊ុន តែស្ងាត់ឈឹង? ក្រឡេកមើល GitHub ខ្លួនឯងសិន៖ Todo App, Weather App, Calculator App... និស្សិតហាសិបនាក់ទៀតក៏ដាក់បីហ្នឹងដូចគ្នាបេះបិទ!",
        "subtitle": "Todo App, Weather App, Calculator... និស្សិត 50 នាក់ទៀតក៏ដាក់ដូចគ្នាបេះបិទ!",
    },
    {
        "id": "00b_hr_truth",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_todo_graveyard",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "marker_circle",
        "tts_text": "HR និង Tech Lead នៅភ្នំពេញបើកមើល Todo App ឡើងសាំភ្នែកហើយ! ការពិតគឺ៖ កម្មវិធីពិតប្រាកដដែលដោះស្រាយបញ្ហាជាក់ស្តែងតែមួយ ឈ្នះ Todo App ដប់ដាច់តែម្តង!",
        "subtitle": "ការពិត: Real Production Portfolio App តែ 1 ឈ្នះ Todo App 10 ដាច់!",
    },

    # ───────────────────────── SCENE 02: WHITEBOARD TITLE COVER ─────────────────────────
    {
        "id": "00c_title_main",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_whiteboard",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "board_pan",
        "tts_text": "ថ្ងៃនេះ យើងមកគូរប្លង់លើ Whiteboard ទាំងអស់គ្នា អំពី Portfolio Project តែមួយគត់ ដែលធានាទាក់ទាញក្រុមហ៊ុន ហើយជួយឲ្យអ្នកជាប់ការងារ Mobile Dev ដំបូង!",
        "subtitle": "Whiteboard Blueprint: ធ្វើ Portfolio Project 1 នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!",
    },
    {
        "id": "00d_title_stacks",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_whiteboard",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "ប្លង់នេះអ្នកអាចយកទៅសរសេរបានទាំង Flutter, React Native, iOS SwiftUI និង Android Kotlin ទាំងអស់! តោះ ចាប់ផ្តើមគូរប្លង់!",
        "subtitle": "Build បានទាំង Flutter, React Native, iOS SwiftUI & Android Kotlin!",
    },

    # ───────────────────────── SCENE 03: THE 1 KILLER LOCAL APP IDEA ─────────────────────────
    {
        "id": "01a_idea_local",
        "chapter_idx": 1,
        "chapter_label": "02 The Killer App Idea",
        "visual": "idea_khmer_receipt_app",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "សូមណែនាំគំរូ Project កំពូលប្រចាំកម្ពុជា៖ កម្មវិធីកត់ត្រាចំណាយ និងស្កេនវិក្កយបត្រខ្មែរ បែប Offline-First ឈ្មោះថា លុយខ្ញុំ! ព្រោះមនុស្សនៅខ្មែរប្រើលុយដុល្លារ លាយលុយរៀល និងស្កេន KHQR រាល់ថ្ងៃ!",
        "subtitle": "The 1 App: «លុយខ្ញុំ» — Offline-First Khmer Expense & Receipt Tracker (USD ⇄ KHR)!",
    },
    {
        "id": "01b_idea_real",
        "chapter_idx": 1,
        "chapter_label": "02 The Killer App Idea",
        "visual": "idea_khmer_receipt_app",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "ទីពីរ ពេល HR ឬ Senior បើកសាកប្រើ App នេះ វាមើលទៅដូចកម្មវិធី Fintech ពិតៗនៅលើ App Store មិនមែនដូចកិច្ចការសាលា ឬ Tutorial លំៗឡើយ!",
        "subtitle": "មើលទៅដូច Fintech App ពិតៗលើ App Store — មិនមែនដូច Tutorial លំៗ!",
    },
    {
        "id": "01c_idea_skills",
        "chapter_idx": 1,
        "chapter_label": "02 The Killer App Idea",
        "visual": "idea_khmer_receipt_app",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "និងទីបី កម្មវិធីតែមួយនេះ បង្ហាញជំនាញកម្រិត Senior ទាំងប្រាំដែលក្រុមហ៊ុនធំៗតែងសួរក្នុង Interview ដូចជា Offline Sync, Security, Camera, Architecture និង Testing!",
        "subtitle": "Project តែ 1 បង្ហាញជំនាញ Senior ទាំង 5: Offline Sync, Security, Camera, Arch & Tests!",
    },

    # ───────────────────────── SCENE 04: PILLAR #1 — AUTH, BIOMETRICS & DUAL CURRENCY ─────────────────────────
    {
        "id": "02a_p1_auth",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar1_auth_biometric",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "មុខងារទីមួយ៖ ប្រព័ន្ធ Auth និងសុវត្ថិភាព! ដាក់ប៊ូតុងចាក់សោ App ដោយ Face ID ឬស្កេនម្រាមដៃ ហើយរក្សាទុក Token ក្នុង Secure Storage ឬ Keychain — នេះជាចំណុចដែលធនាគារស្រឡាញ់ខ្លាំងណាស់!",
        "subtitle": "Feature #1A: Biometric App Lock (FaceID/Fingerprint) + Secure Storage / Keychain!",
    },
    {
        "id": "02b_p1_currency",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar1_auth_biometric",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "marker_circle",
        "tts_text": "បន្ថែមមុខងារគណនាលុយពីររូបិយប័ណ្ណ ដុល្លារ និងរៀល ដោយស្វ័យប្រវត្តិ ព្រមទាំងបម្លែងលេខខ្មែរទៅលេខអង់គ្លេស និងគាំទ្រអក្សរខ្មែរស្អាតមិនដាច់ជើង!",
        "subtitle": "Feature #1B: Dual Currency USD ⇄ KHR (4,100៛) + Khmer Digits & Clean Khmer Font!",
    },

    # ───────────────────────── SCENE 05: PILLAR #2 — OFFLINE-FIRST LOCAL DB & SYNC ─────────────────────────
    {
        "id": "02c_p2_localdb",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar2_offline_sync",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "marker_draw",
        "tts_text": "មុខងារទីពីរដែលធ្វើឲ្យអ្នកដាច់គេភ្លាម៖ Offline-First! ពេលភ្ញៀវបញ្ចូលចំណាយនៅកន្លែងដាច់សេវា 4G កម្មវិធីត្រូវរក្សាទុកភ្លាមៗក្នុង Local Database ដូចជា SQLite, Drift, Room ឬ SwiftData!",
        "subtitle": "Step 1: Save ភ្លាមៗ (0ms) ទៅ Local DB (SQLite / Drift / Room / SwiftData) ទោះអត់អ៊ីនធឺណិត!",
    },
    {
        "id": "02d_p2_optimistic",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar2_offline_sync",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "រួចដាក់ស្លាក sync status ស្មើ PENDING ហើយបង្ហាញលើអេក្រង់ភ្លាមៗដោយមិនបាច់រង់ចាំ Loading Spinner ឡើយ!",
        "subtitle": "Step 2: Tag syncStatus = PENDING + Optimistic UI Update ភ្លាមៗ!",
    },
    {
        "id": "02e_p2_cloudsync",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar2_offline_sync",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "ដល់ពេលទូរស័ព្ទមានអ៊ីនធឺណិតវិញ កម្មវិធីបញ្ជូនទិន្នន័យទៅ Cloud ដូចជា Supabase ឬ Firebase ដោយស្វ័យប្រវត្តិ! គ្រាន់តែមានមុខងារនេះមួយ Senior ដឹងភ្លាមថាអ្នកមានកម្រិតលើស Junior ធម្មតា!",
        "subtitle": "Step 3: ពេលមាន 4G វិញ → Auto-Sync ទៅ Cloud (Supabase / Firebase) ✅!",
    },

    # ───────────────────────── SCENE 06: PILLAR #3 — CAMERA RECEIPT OCR & ANALYTICS CHARTS ─────────────────────────
    {
        "id": "02f_p3_camera",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar3_camera_ocr",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "marker_draw",
        "tts_text": "មុខងារទីបី៖ ថតរូបវិក្កយបត្រកាហ្វេ ឬផ្សារទំនើប រួចបង្រួមទំហំរូបភាពឲ្យតូច និងប្រើ Google ML Kit OCR លើទូរស័ព្ទផ្ទាល់ ដើម្បីអានតួលេខសរុបចេញមកដោយស្វ័យប្រវត្តិ!",
        "subtitle": "Feature #3A: Camera Receipt Scan + Compress Image + On-Device ML Kit OCR!",
    },
    {
        "id": "02g_p3_charts",
        "chapter_idx": 2,
        "chapter_label": "03 Core Senior Features",
        "visual": "pillar3_camera_ocr",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "check_ding",
        "tts_text": "ហើយគូរក្រាហ្វិកសង្ខេបចំណាយប្រចាំខែស្អាតៗ តាមប្រភេទ អាហារ កាហ្វេ និងធ្វើដំណើរ ភ្ជាប់ជាមួយ Dark Mode និង Light Mode រលូន!",
        "subtitle": "Feature #3B: Interactive Monthly Spending Charts + Smooth Dark / Light Mode!",
    },

    # ───────────────────────── SCENE 07: PILLAR #4 — CLEAN 3-LAYER ARCHITECTURE & TESTS ─────────────────────────
    {
        "id": "03a_arch_ui",
        "chapter_idx": 3,
        "chapter_label": "04 Clean Architecture & Tests",
        "visual": "pillar4_clean_arch",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "មុខងារទីបួន៖ រចនាសម្ព័ន្ធកូដបីស្រទាប់ស្អាតៗ! ស្រទាប់ទីមួយ UI Layer៖ មានតែអេក្រង់តូចៗដែលគាំទ្រគ្រប់ស្ថានភាព Loading, Empty និង Error Retry!",
        "subtitle": "Layer 1 (UI): Small Reusable Widgets + Loading, Empty, Error & Dark Mode!",
    },
    {
        "id": "03b_arch_state",
        "chapter_idx": 3,
        "chapter_label": "04 Clean Architecture & Tests",
        "visual": "pillar4_clean_arch",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "ស្រទាប់ទីពីរ State និង Logic ដោយប្រើ Riverpod, Bloc, Zustand ឬ ViewModel! ហើយសូមសរសេរ Unit Test តែប្រាំករណីសម្រាប់ការគណនាលុយ និង Sync Logic!",
        "subtitle": "Layer 2 (State/ViewModel): Clean Logic + 5 Unit Tests (Currency & Sync)!",
    },
    {
        "id": "03c_arch_data",
        "chapter_idx": 3,
        "chapter_label": "04 Clean Architecture & Tests",
        "visual": "pillar4_clean_arch",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "ស្រទាប់ទីបី Data Repository៖ គ្រប់គ្រងទាំង Local DB និង Remote API នៅកន្លែងតែមួយ ងាយ Mock និងងាយពន្យល់ពេលសម្ភាសន៍!",
        "subtitle": "Layer 3 (Repository): Local DB + Remote API + Typed Models (Easy to Mock!)",
    },

    # ───────────────────────── SCENE 08: PILLAR #5 — GITHUB README & APK SHOWCASE ─────────────────────────
    {
        "id": "04a_gh_gif",
        "chapter_idx": 4,
        "chapter_label": "05 Killer GitHub Showcase",
        "visual": "pillar5_github_showcase",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "ទោះកូដល្អប៉ុណ្ណាក៏ដោយ បើគ្មានអ្នកមើលក៏ឥតប្រយោជន៍ដែរ! ចំណុចទីមួយលើ GitHub៖ ដាក់រូប Screenshot និងវីដេអូ GIF សាកប្រើ App នៅខាងលើគេបង្អស់នៃ README!",
        "subtitle": "Showcase #1: ដាក់ Screenshots & Demo GIF នៅខាងលើគេនៃ README.md!",
    },
    {
        "id": "04b_gh_apk",
        "chapter_idx": 4,
        "chapter_label": "05 Killer GitHub Showcase",
        "visual": "pillar5_github_showcase",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_circle",
        "tts_text": "ទីពីរ៖ ភ្ជាប់ Link ទាញយក Release APK លើ GitHub Releases ឬ TestFlight! HR មិនអង្គុយ Clone កូដមក Build ទេ — បើគេចុចដំឡើងលើទូរស័ព្ទបានភ្លាម អ្នកឈ្នះ 90% ហើយ!",
        "subtitle": "Showcase #2: ភ្ជាប់ Direct APK / TestFlight Link ឲ្យ HR ដំឡើង Test ក្នុង 10 វិនាទី!",
    },
    {
        "id": "04c_gh_notes",
        "chapter_idx": 4,
        "chapter_label": "05 Killer GitHub Showcase",
        "visual": "pillar5_github_showcase",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "និងទីបី៖ គូររូប Architecture ខ្លីមួយ និងសរសេរពន្យល់ថា អ្នកជួបបញ្ហាអ្វីខ្លះពេលធ្វើ Offline Sync ហើយដោះស្រាយយ៉ាងម៉េច!",
        "subtitle": "Showcase #3: Architecture Diagram + Engineering Decisions & Challenges Solved!",
    },

    # ───────────────────────── SCENE 09: REJECTED CV VS HIRED PORTFOLIO ─────────────────────────
    {
        "id": "04d_cv_rejected",
        "chapter_idx": 4,
        "chapter_label": "05 Killer GitHub Showcase",
        "visual": "compare_rejected_vs_hired",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "marker_draw",
        "tts_text": "មើលភាពខុសគ្នាលើក្តារនេះ! ខាងឆ្វេង៖ CV ដែលមាន ៥ Repo តែសុទ្ធជា Todo និង Weather គ្មាន README គ្មាន APK និងបិទអ៊ីនធឺណិតភ្លាម Crash!",
        "subtitle": "Rejected CV ❌: 5 Tutorial Clones, គ្មាន README/APK, Crash ពេល Offline!",
    },
    {
        "id": "04e_cv_hired",
        "chapter_idx": 4,
        "chapter_label": "05 Killer GitHub Showcase",
        "visual": "compare_rejected_vs_hired",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "check_ding",
        "tts_text": "ខាងស្តាំ៖ CV មានតែ ១ Project ពេញលេញ ដោះស្រាយបញ្ហាជាក់ស្តែងនៅខ្មែរ មាន Offline Sync, Unit Tests, Demo GIF និង Link APK — ធានាបានទូរស័ព្ទហៅសម្ភាសន៍ភ្លាម!",
        "subtitle": "Hired Portfolio ✅: 1 Complete Local App + Offline Sync + Tests + APK Link!",
    },

    # ───────────────────────── SCENE 10: 4-WEEK REALISTIC BUILD ROADMAP ─────────────────────────
    {
        "id": "05a_week_1",
        "chapter_idx": 5,
        "chapter_label": "06 4-Week Build Plan",
        "visual": "roadmap_4_weeks",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "ខ្លាចធ្វើមិនចប់មែនទេ? នេះជាផែនការ ៤ សប្តាហ៍ងាយៗ! សប្តាហ៍ទីមួយ៖ គូរ UI ស្អាតៗ, ដាក់ប្រព័ន្ធលុយដុល្លារនិងរៀល, Local DB CRUD និង Dark Mode!",
        "subtitle": "Week 1: Clean UI + USD ⇄ KHR Input + Local DB CRUD + Dark Mode!",
    },
    {
        "id": "05b_week_2",
        "chapter_idx": 5,
        "chapter_label": "06 4-Week Build Plan",
        "visual": "roadmap_4_weeks",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "សប្តាហ៍ទីពីរ៖ តភ្ជាប់ Offline Sync Queue ទៅ Supabase ឬ Firebase, ដាក់ Biometric Lock និងក្រាហ្វិកសង្ខេបចំណាយ!",
        "subtitle": "Week 2: Offline Sync Queue + Biometric Lock + Spending Analytics Charts!",
    },
    {
        "id": "05c_week_3",
        "chapter_idx": 5,
        "chapter_label": "06 4-Week Build Plan",
        "visual": "roadmap_4_weeks",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "សប្តាហ៍ទីបី៖ បន្ថែម Camera Receipt Scan និង ML Kit OCR, សម្អាត Loading Empty Error State និងសរសេរ Unit Test ប្រាំករណី!",
        "subtitle": "Week 3: Camera Receipt OCR + Polish All UI States + 5 Unit Tests!",
    },
    {
        "id": "05d_week_4",
        "chapter_idx": 5,
        "chapter_label": "06 4-Week Build Plan",
        "visual": "roadmap_4_weeks",
        "focus_slot": 3,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "និងសប្តាហ៍ទីបួន៖ ថត Demo GIF, សរសេរ README ឲ្យទាក់ទាញ, Build Release APK ដាក់លើ GitHub ហើយបន្ថែមចូល CV របស់អ្នក!",
        "subtitle": "Week 4: Record Demo GIF + Killer README.md + Release APK + Update CV ✅!",
    },

    # ───────────────────────── SCENE 11: 5-POINT WHITEBOARD CHECKLIST (1-TO-1 VOICE SYNC!) ─────────────────────────
    {
        "id": "06a_chk_1",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_5_portfolio_rules",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "board_pan",
        "tts_text": "សូម Pause ថតអេក្រង់ Checklist ទាំងប្រាំនេះទុកធ្វើតាម! ទីមួយ៖ ឈប់ធ្វើ Todo App — ជ្រើសរើសបញ្ហាពិតនៅខ្មែរដូចកម្មវិធីលុយខ្ញុំ!",
        "subtitle": "01: ឈប់ធ្វើ Todo App — សង់ App ដោះស្រាយបញ្ហាពិតនៅខ្មែរ (USD ⇄ KHR)!",
    },
    {
        "id": "06b_chk_2",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_5_portfolio_rules",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "ទីពីរ៖ ដាក់ Offline-First Local DB + Background Sync ដើម្បីបង្ហាញកម្រិត Production!",
        "subtitle": "02: Offline-First Local DB (SQLite/Drift/Room) + Auto Cloud Sync!",
    },
    {
        "id": "06c_chk_3",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_5_portfolio_rules",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "ទីបី៖ បន្ថែមមុខងារពិតៗដូច Biometric Lock, Camera Receipt OCR, Charts និង Dark Mode!",
        "subtitle": "03: Real Device Features — Biometrics, Camera OCR, Charts & Dark Mode!",
    },
    {
        "id": "06d_chk_4",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_5_portfolio_rules",
        "focus_slot": 3,
        "gap_before": 0.28,
        "sfx": "marker_draw",
        "tts_text": "ទីបួន៖ រៀប Clean 3 Layers ឲ្យស្អាត ហើយភ្ជាប់ Unit Tests យ៉ាងតិច ៥ ករណី!",
        "subtitle": "04: Clean 3-Layer Architecture (UI → State → Repo) + 5 Unit Tests!",
    },
    {
        "id": "06e_chk_5",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_5_portfolio_rules",
        "focus_slot": 4,
        "gap_before": 0.28,
        "sfx": "check_ding",
        "tts_text": "និងទីប្រាំ៖ ដាក់ Demo GIF, Architecture Diagram និង Link APK លើ README ឲ្យ HR សាកភ្លាម!",
        "subtitle": "05: Killer README.md + Demo GIF + Direct APK / TestFlight Download ✅!",
    },

    # ───────────────────────── SCENE 12: OUTRO CTA & VOTE (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "06f_cta_1",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "board_pan",
        "tts_text": "បើវីដេអូ Whiteboard នេះផ្តល់គំនិតល្អសម្រាប់ Portfolio របស់អ្នក កុំភ្លេចចុច Like, Share និង Subscribe ផង! Comment លេខមួយ បើចង់ដឹងប្រាំពីរមូលហេតុដែល Google Play និង App Store Reject App ដំបូងរបស់អ្នក!",
        "subtitle": "Comment 1: 7 មូលហេតុដែល Google Play & App Store Reject កម្មវិធីដំបូងរបស់អ្នក!",
    },
    {
        "id": "06g_cta_2",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "outro_swell",
        "tts_text": "ឬ Comment លេខពីរ បើចង់យល់ច្បាស់ពី State Management ទាំងអស់ Bloc, Riverpod, Zustand និង ViewModel ក្នុងវីដេអូតែមួយ! ជួបគ្នាវីដេអូក្រោយ សូមអរគុណ!",
        "subtitle": "Comment 2: ឈប់វង្វេង State Management! Bloc vs Riverpod vs Zustand vs ViewModel!",
    },
]


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def ensure_voxcpm2_local(repo_id: str) -> Path:
    from huggingface_hub import snapshot_download
    from huggingface_hub.utils import LocalEntryNotFoundError

    try:
        local_dir = snapshot_download(repo_id=repo_id, local_files_only=True)
        print(f"[OK] Found local VoxCPM2 cache: {local_dir}")
        return Path(local_dir)
    except LocalEntryNotFoundError:
        return Path(snapshot_download(repo_id=repo_id, local_files_only=False))


def prepare_reference_voice() -> Path:
    if not VOICE_SAMPLE_PATH.exists():
        raise FileNotFoundError(f"Voice sample not found: {VOICE_SAMPLE_PATH}")
    REF_MONO_PATH.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(VOICE_SAMPLE_PATH), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
        "-af", "highpass=f=75,loudnorm=I=-18:TP=-1.5:LRA=9",
        str(REF_MONO_PATH),
    ])
    print(f"[VOICE] Prepared khunneary_female reference -> {REF_MONO_PATH}")
    return REF_MONO_PATH


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012) -> np.ndarray:
    if wav.size == 0:
        return wav
    env = uniform_filter1d(np.abs(wav), size=max(1, int(sr * 0.025)))
    idx = np.where(env > thresh)[0]
    if idx.size == 0:
        return wav
    s0 = max(0, int(idx[0]) - int(sr * 0.035))
    s1 = min(len(wav), int(idx[-1]) + int(sr * 0.075))
    return wav[s0:s1]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-10))
    if rms < 1e-5:
        return wav
    return np.clip(wav * min(4.0, target_rms / rms), -0.94, 0.94)


def synthesize_all_cues(ref_path: Path, force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]

    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning 'khunneary_female.wav' ({len(pending)} cues)...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] Synthesizing {cid}...")
            chunks: List[np.ndarray] = []
            sr = TARGET_SAMPLE_RATE
            for res in model.generate(
                text=str(cue["tts_text"]),
                ref_audio=str(ref_path),
                cfg_value=2.0,
                inference_timesteps=10,
            ):
                audio_chunk = np.asarray(res.audio, dtype=np.float32).squeeze()
                if audio_chunk.ndim > 1:
                    audio_chunk = audio_chunk.mean(axis=-1)
                chunks.append(audio_chunk)
                sr = int(getattr(res, "sample_rate", TARGET_SAMPLE_RATE))
            wav = np.concatenate(chunks) if chunks else np.zeros(int(sr * 1.0), dtype=np.float32)
            wav = normalize_segment(trim_silence(wav, sr))
            if sr != TARGET_SAMPLE_RATE:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                    tmp_p = Path(tf.name)
                sf.write(str(tmp_p), wav, sr)
                subprocess.check_call([
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(tmp_p), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE), str(out_p),
                ])
                tmp_p.unlink(missing_ok=True)
                wav, sr = sf.read(str(out_p), dtype="float32")
            else:
                sf.write(str(out_p), wav, TARGET_SAMPLE_RATE)
            print(f"    -> {cid}: {len(wav) / TARGET_SAMPLE_RATE:.2f}s saved")

    for cue in CUES:
        cid = str(cue["id"])
        wav, sr = sf.read(str(SEGMENTS_DIR / f"{cid}.wav"), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=-1)
        results[cid] = (wav, int(sr))
    return results


# ───────────────────────── AUDIBLE LO-FI ACOUSTIC WHITEBOARD SONG + MARKER SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_whiteboard_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Tactile dry-erase whiteboard marker scribble & crisp pop Foley SFX."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "marker_draw":
        # Soft dry-erase felt tip gliding on whiteboard!
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        felt = uniform_filter1d(noise, size=6) - uniform_filter1d(noise, size=34)
        squeak = 0.14 * np.sin(2 * np.pi * (1650.0 + 380.0 * np.sin(2 * np.pi * 12 * t)) * t)
        return (0.28 * felt + squeak) * _env(n, 0.02, 0.10, sr)
    if kind == "marker_circle":
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        felt = uniform_filter1d(noise, size=5) - uniform_filter1d(noise, size=28)
        swoosh = 0.22 * np.sin(2 * np.pi * np.linspace(520, 980, n) * t)
        return (0.24 * felt + swoosh) * _env(n, 0.02, 0.12, sr)
    if kind == "board_pan":
        n = int(0.30 * sr)
        noise = rng.standard_normal(n).astype(np.float32)
        w = uniform_filter1d(noise, size=10) - uniform_filter1d(noise, size=60)
        return 0.32 * w * _env(n, 0.04, 0.14, sr)
    if kind == "check_ding":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        s1 = 0.24 * np.sin(2 * np.pi * 587.33 * t) * np.exp(-t * 10.0)
        s2 = 0.28 * np.sin(2 * np.pi * 880.00 * np.maximum(0.0, t - 0.08)) * np.exp(-np.maximum(0.0, t - 0.08) * 8.5) * (t >= 0.08)
        return (s1 + s2) * _env(n, 0.005, 0.10, sr)
    # outro_swell
    n = int(1.4 * sr)
    t = np.linspace(0, 1.4, n, dtype=np.float32)
    chord = 0.16 * np.sin(2 * np.pi * 293.66 * t) + 0.14 * np.sin(2 * np.pi * 369.99 * t) + 0.14 * np.sin(2 * np.pi * 440.00 * t) + 0.12 * np.sin(2 * np.pi * 587.33 * t)
    return chord * _env(n, 0.22, 0.65, sr)


def synth_whiteboard_study_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    Warm, inspiring, clearly audible Lo-Fi Acoustic Study Song (112 BPM, D Major):
    - Lush warm Rhodes electric piano chord progression (Dmaj7 -> Bm7 -> Gmaj7 -> A6)
    - Melodic acoustic guitar / bell-plucked fingerstyle song hook (8-bar A/B phrasing!)
    - Warm upright bassline + soft lo-fi kick/rimshot/brush groove
    - Normalized to 0.19 RMS so the song is unmistakably audible & pleasant under voice!
    """
    print(f"[BGM] Synthesizing inspiring Lo-Fi Acoustic Whiteboard Song ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 112.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Warm uplifting D Major progression: Dmaj7 -> Bm7 -> Gmaj7 -> A6
    chords = [
        (293.66, 369.99, 440.00, 554.37),
        (246.94, 293.66, 369.99, 440.00),
        (196.00, 246.94, 293.66, 369.99),
        (220.00, 277.18, 329.63, 369.99),
    ]
    bass = [146.83, 123.47, 98.00, 110.00]
    # 8-bar melodic song hook (Part A bars 0-3, Part B uplifting variation bars 4-7)
    melodies = [
        [(0.0, 587.33), (0.75, 659.25), (1.5, 739.99), (2.5, 659.25), (3.25, 587.33)],
        [(0.0, 554.37), (1.0, 587.33), (2.0, 493.88), (3.0, 554.37)],
        [(0.0, 493.88), (0.75, 587.33), (1.5, 659.25), (2.5, 739.99), (3.5, 659.25)],
        [(0.0, 659.25), (1.0, 587.33), (2.0, 554.37), (3.0, 440.00)],
        [(0.0, 739.99), (0.75, 880.00), (1.5, 739.99), (2.5, 659.25), (3.25, 587.33)],
        [(0.0, 587.33), (1.0, 659.25), (2.0, 739.99), (3.0, 587.33)],
        [(0.0, 659.25), (0.75, 739.99), (1.5, 880.00), (2.5, 739.99), (3.5, 659.25)],
        [(0.0, 587.33), (1.0, 554.37), (2.0, 587.33), (3.0, 659.25)],
    ]
    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(707)

    for b in range(n_bars):
        t0 = b * bar_sec
        i0 = int(t0 * sr)
        if i0 >= n:
            break
        ch = chords[b % len(chords)]
        bn = bass[b % len(bass)]

        # 1. Lush warm Rhodes electric piano pad across the entire bar
        blen = min(n - i0, int(bar_sec * sr))
        bt = np.arange(blen, dtype=np.float32) / sr
        pad = np.zeros(blen, dtype=np.float32)
        for fi, freq in enumerate(ch):
            # Subtle warm tremolo on Rhodes
            trem = 1.0 + 0.08 * np.sin(2 * np.pi * 3.2 * bt)
            pad += (0.10 - fi * 0.012) * trem * (np.sin(2 * np.pi * freq * bt) + 0.22 * np.sin(2 * np.pi * freq * 2.0 * bt) * np.exp(-bt * 1.4))
        pad *= _env(blen, 0.05, 0.25, sr)
        bgm[i0 : i0 + blen, 0] += pad * 0.94
        bgm[i0 : i0 + blen, 1] += pad * 1.06

        # 2. Gentle acoustic guitar fingerstyle arpeggio on eighth notes
        for step_i in range(8):
            st = int((t0 + step_i * 0.5 * beat) * sr)
            plen = min(n - st, int(0.38 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                gf = ch[step_i % len(ch)] * (1.0 if step_i < 4 else 2.0)
                gtr = 0.075 * (np.sin(2 * np.pi * gf * pt) + 0.40 * np.sin(4 * np.pi * gf * pt) + 0.15 * np.sin(6 * np.pi * gf * pt)) * np.exp(-pt * 6.5)
                pan_l = 0.85 if (step_i % 2 == 0) else 1.15
                bgm[st : st + plen, 0] += gtr * pan_l
                bgm[st : st + plen, 1] += gtr * (2.0 - pan_l)

        # 3. Warm smooth bassline (beats 0, 1.5, 2, 3)
        for sub_b, mult in [(0.0, 1.0), (1.5, 1.0), (2.0, 1.5), (3.0, 1.25)]:
            st = int((t0 + sub_b * beat) * sr)
            plen = min(n - st, int(0.42 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                bs = 0.24 * (np.sin(2 * np.pi * bn * mult * pt) + 0.25 * np.sin(4 * np.pi * bn * mult * pt)) * np.exp(-pt * 5.2)
                bgm[st : st + plen, 0] += bs
                bgm[st : st + plen, 1] += bs

        # 4. Inspiring song melody (soft bell-marimba lead!)
        for sub_b, mfreq in melodies[b % len(melodies)]:
            st = int((t0 + sub_b * beat) * sr)
            plen = min(n - st, int(0.45 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                lead = 0.105 * (np.sin(2 * np.pi * mfreq * pt) + 0.18 * np.sin(4 * np.pi * mfreq * pt)) * np.exp(-pt * 6.0)
                bgm[st : st + plen, 0] += lead * 1.08
                bgm[st : st + plen, 1] += lead * 0.92

        # 5. Soft lo-fi study beat (warm kick on 0 & 2.5, soft rimshot on 1 & 3, gentle hat)
        for sub_b in (0.0, 2.5):
            st = int((t0 + sub_b * beat) * sr)
            klen = min(n - st, int(0.15 * sr))
            if klen > 20:
                kt = np.arange(klen, dtype=np.float32) / sr
                kf = 115.0 * np.exp(-kt * 24.0) + 48.0
                kick = 0.22 * np.sin(2 * np.pi * np.cumsum(kf) / sr) * np.exp(-kt * 15.0)
                bgm[st : st + klen, 0] += kick
                bgm[st : st + klen, 1] += kick
        for sub_b in (1.0, 3.0):
            st = int((t0 + sub_b * beat) * sr)
            slen = min(n - st, int(0.08 * sr))
            if slen > 20:
                st_t = np.arange(slen, dtype=np.float32) / sr
                nz = rng.standard_normal(slen).astype(np.float32)
                rim = (nz - uniform_filter1d(nz, size=6)) * 0.07 * np.exp(-st_t * 36.0) + 0.09 * np.sin(2 * np.pi * 420.0 * st_t) * np.exp(-st_t * 48.0)
                bgm[st : st + slen, 0] += rim
                bgm[st : st + slen, 1] += rim

    # Normalize song stem to 0.19 RMS so it is ALWAYS clearly heard!
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-10))
    if rms > 1e-5:
        bgm = np.clip(bgm * (0.19 / rms), -0.92, 0.92)

    fi = min(n, int(1.0 * sr))
    fo = min(n, int(2.4 * sr))
    bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return bgm


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000.0))
    hh = ms // 3_600_000
    ms %= 3_600_000
    mm = ms // 60_000
    ms %= 60_000
    ss = ms // 1000
    ms %= 1000
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def build_master_and_timings(clips: Dict[str, Tuple[np.ndarray, int]]) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sr = TARGET_SAMPLE_RATE

    cursor = 0.0
    cue_records: List[Dict] = []
    placed_wavs: List[Tuple[int, np.ndarray]] = []
    sfx_events: List[Tuple[int, str]] = []

    for cue in CUES:
        cid = str(cue["id"])
        wav, _ = clips[cid]
        cursor += float(cue["gap_before"])
        start_sec = cursor
        dur_sec = len(wav) / sr
        end_sec = start_sec + dur_sec

        placed_wavs.append((int(round(start_sec * sr)), wav))
        sfx_kind = str(cue.get("sfx", ""))
        if sfx_kind:
            sfx_events.append((int(round(max(0.05, start_sec - 0.14) * sr)), sfx_kind))

        cue_records.append({
            "id": cid,
            "chapter_idx": int(cue["chapter_idx"]),
            "chapter_label": str(cue["chapter_label"]),
            "visual": str(cue["visual"]),
            "focus_slot": int(cue["focus_slot"]),
            "sfx": sfx_kind,
            "start": round(start_sec, 3),
            "end": round(end_sec, 3),
            "duration": round(dur_sec, 3),
            "subtitle": str(cue["subtitle"]),
            "tts_text": str(cue["tts_text"]),
        })
        cursor = end_sec

    total_sec = cursor + 2.2
    total_n = int(math.ceil(total_sec * sr))
    vo = np.zeros(total_n, dtype=np.float32)
    for pos, wav in placed_wavs:
        end = min(total_n, pos + len(wav))
        vo[pos:end] += wav[: end - pos]

    sf.write(str(VO_TIMELINE_PATH), vo, sr)
    print(f"[VO] Saved khunneary_female Khmer VO -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec // 60)}m {int(total_sec % 60):02d}s)")

    # Group consecutive cues sharing `visual` into continuous whiteboard scenes with exact `focus_timeline`
    scene_blocks: List[Dict] = []
    for rec in cue_records:
        if not scene_blocks or scene_blocks[-1]["visual"] != rec["visual"]:
            scene_blocks.append({
                "visual": rec["visual"],
                "chapter_idx": rec["chapter_idx"],
                "chapter_label": rec["chapter_label"],
                "scene_start": 0.0 if not scene_blocks else scene_blocks[-1]["scene_end"],
                "scene_end": rec["end"],
                "cues": [rec],
            })
        else:
            scene_blocks[-1]["cues"].append(rec)
            scene_blocks[-1]["scene_end"] = rec["end"]

    if scene_blocks:
        scene_blocks[-1]["scene_end"] = round(total_sec, 3)

    for sb in scene_blocks:
        st = float(sb["scene_start"])
        se = float(sb["scene_end"])
        cues_in = sb["cues"]
        ft: List[Dict] = []
        for idx, c in enumerate(cues_in):
            loc_s = 0.0 if idx == 0 else max(0.0, round(float(c["start"]) - st - 0.12, 3))
            loc_e = round(se - st, 3) if idx == len(cues_in) - 1 else max(loc_s + 0.1, round(float(cues_in[idx + 1]["start"]) - st - 0.12, 3))
            ft.append({
                "cue_id": c["id"],
                "focus_slot": int(c["focus_slot"]),
                "local_start": loc_s,
                "local_end": loc_e,
                "abs_start": float(c["start"]),
                "abs_end": float(c["end"]),
            })
        sb["focus_timeline"] = ft

    # Mix clearly audible background music song + marker SFX + voice -> -16 LUFS
    bgm = synth_whiteboard_study_song(total_sec, sr)
    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for pos, kind in sfx_events:
        sw = make_whiteboard_sfx(kind, sr)
        end = min(total_n, pos + len(sw))
        if end > pos:
            sfx_track[pos:end, 0] += sw[: end - pos]
            sfx_track[pos:end, 1] += sw[: end - pos]

    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo), size=int(0.16 * sr)), size=int(0.32 * sr))
    duck = np.clip(1.0 - (vo_env / 0.05) * 0.44, 0.55, 1.0).astype(np.float32)

    mix = np.zeros((total_n, 2), dtype=np.float32)
    mix[:, 0] = vo * 0.95 + bgm[:, 0] * 0.36 * duck + sfx_track[:, 0] * 0.46
    mix[:, 1] = vo * 0.95 + bgm[:, 1] * 0.36 * duck + sfx_track[:, 1] * 0.46
    mix = np.clip(mix, -0.96, 0.96)
    sf.write(str(MASTER_RAW_PATH), mix, sr)

    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(MASTER_RAW_PATH),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(sr), "-ac", "2",
        str(MASTER_AUDIO_PATH),
    ])
    MASTER_RAW_PATH.unlink(missing_ok=True)
    print(f"[MASTER] Mixed & normalized to -16 LUFS -> {MASTER_AUDIO_PATH}")

    chapters: List[Dict] = []
    seen_ch = set()
    for sb in scene_blocks:
        ci = int(sb["chapter_idx"])
        if ci not in seen_ch:
            seen_ch.add(ci)
            chapters.append({
                "index": ci,
                "label": sb["chapter_label"],
                "start": round(float(sb["scene_start"]), 3),
            })

    TIMING_REPORT_PATH.write_text(
        json.dumps(
            {
                "title": "ឈប់ធ្វើ Todo App ទៀត! ធ្វើ Project ១ នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!",
                "skill": "Matteoikarieth96/whiteboard-video-skill",
                "resolution": "1920x1080",
                "fps": 30,
                "sample_rate": sr,
                "voice": "khunneary_female.wav",
                "voice_synced_focus": True,
                "total_duration_sec": round(total_sec, 3),
                "chapters": chapters,
                "scenes": scene_blocks,
                "cues": cue_records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    srt_lines = [f"{idx}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{c['subtitle']}\n" for idx, c in enumerate(cue_records, start=1)]
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[META] Wrote {TIMING_REPORT_PATH} ({len(scene_blocks)} scenes, {len(cue_records)} voice-synced cues) & {SRT_PATH}")
    print(f"\n[ALL DONE] Topic 7 khunneary_female + Study Song master (-16 LUFS) ready! Duration: {int(total_sec // 60)}:{int(total_sec % 60):02d}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    ref_p = prepare_reference_voice()
    clips = synthesize_all_cues(ref_p, force=args.force)
    build_master_and_timings(clips)


if __name__ == "__main__":
    main()

"""
YouTube Topic 6 — Cue-Exact Playful Dual-Voice Khmer VO (kid_boy + kid_girl)
+ Upbeat Comedy BGM & Meme Foley SFX (-16 LUFS)
Topic: អត់មាន MacBook $2,000 ធ្វើ iOS / Android Native Dev នៅខ្មែរបានទេ?!
Skills applied: templates.memes.com/skills/memes-video-director + Matteoikarieth96/cartoon-shorts-skill

100% VOICE-SYNCED ACTIVE FOCUS:
Every meme tier, budget option, cartoon speaker reaction, and checklist item has its
own synthesized cue (`focus_slot`, `voice`), exported to `timings.json["scenes"][i]["focus_timeline"]`.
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

VOICE_SAMPLES = {
    "boy": ROOT_DIR / "assets/chavchet_male.wav",
    "girl": ROOT_DIR / "assets/khunneary_female.wav",
}
REF_MONO_PATHS = {
    "boy": OUT_DIR / "ref_chavchet_male_mono.wav",
    "girl": OUT_DIR / "ref_khunneary_female_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 31 energetic, funny, relatable Khmer banter cues across 12 Pop-Art Meme/Comic scenes!
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: HOOK — WALLET VS $2,000 MACBOOK MEME ─────────────────────────
    {
        "id": "00a_wallet_cry",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_wallet_shock",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.35,
        "sfx": "vine_boom",
        "tts_text": "អូយ! ចង់ធ្វើ iOS Developer តែបើកមើលតម្លៃ MacBook Pro ពីរពាន់ដុល្លារ... ងាកមើលកាបូបលុយខ្លួនឯងសល់តែដប់ពីរដុល្លារកន្លះ និងមីកញ្ចប់! ចប់ហើយ!",
        "subtitle": "MacBook Pro $2,000 vs កាបូបលុយសល់ $12.50 + មីកញ្ចប់! 😭💻",
    },
    {
        "id": "00b_girl_wait",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_wallet_shock",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.28,
        "sfx": "record_scratch",
        "tts_text": "ឈប់ៗៗ! កុំទាន់លក់តម្រងនោមអី! អ្នកណាប្រាប់ថារៀន iOS ត្រូវទិញ MacBook ពីរពាន់ដុល្លារនោះ? នោះគ្រាន់តែជាពាក្យចចាមអារ៉ាមទេ!",
        "subtitle": "ឈប់សិន! 🛑 អ្នកណាប្រាប់ថារៀន iOS ត្រូវទិញ MacBook $2,000?!",
    },

    # ───────────────────────── SCENE 02: POP-ART MEME TITLE COVER ─────────────────────────
    {
        "id": "00c_title_boy",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_meme",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.40,
        "sfx": "boing_pop",
        "tts_text": "ថ្ងៃនេះពួកយើងនឹងឆ្លើយសំណួរក្ដៅបំផុតនៅខ្មែរ៖ អត់មាន MacBook ពីរពាន់ដុល្លារ អាចធ្វើ iOS និង Android Native Dev បានទេ?",
        "subtitle": "អត់មាន MacBook $2,000 — ធ្វើ iOS / Android Native Dev នៅខ្មែរបានទេ?!",
    },
    {
        "id": "00d_title_girl",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_meme",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.28,
        "sfx": "level_up",
        "tts_text": "ហើយសំខាន់ជាងនេះទៀត តើរៀន Native Swift និង Kotlin នៅឆ្នាំ ២០២៦ នៅមានតម្លៃទេ ឬ Flutter ស៊ីដាច់អស់ហើយ? តោះ មើល Meme ការពិត!",
        "subtitle": "តើ Native (Swift / Kotlin) នៅមានតម្លៃទេ ឬ Flutter ស៊ីដាច់អស់ហើយ? 🤔🔥",
    },

    # ───────────────────────── SCENE 03: EXPANDING BRAIN MEME — MAC OPTIONS ─────────────────────────
    {
        "id": "01a_brain_1",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "myth_vs_reality_mac",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.80,
        "sfx": "vine_boom",
        "tts_text": "កម្រិតទីមួយ៖ ខ្ចីលុយគេទិញ MacBook Pro M4 Max ពីរពាន់ដុល្លារ ទាំងមិនទាន់ចេះបើក Xcode ផង! ចុងខែដេកហូបតែមីកញ្ចប់!",
        "subtitle": "Small Brain ❌: ទិញ MacBook Pro $2,000 ទាំងអត់ទាន់ចេះបើក Xcode!",
    },
    {
        "id": "01b_brain_2",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "myth_vs_reality_mac",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "boing_pop",
        "tts_text": "កម្រិតឆ្លាត៖ ទិញ MacBook Air M1 ឬ M2 មួយទឹក RAM ដប់ប្រាំមួយជីហ្គាបៃ តម្លៃតែប្រាំរយ ទៅប្រាំមួយរយដុល្លារនៅភ្នំពេញ! Run Xcode ឡើងរលូន!",
        "subtitle": "Big Brain ✅: Used MacBook Air M1/M2 16GB (~$520–$650 នៅភ្នំពេញ)!",
    },
    {
        "id": "01c_brain_3",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "myth_vs_reality_mac",
        "focus_slot": 2,
        "voice": "boy",
        "gap_before": 0.30,
        "sfx": "level_up",
        "tts_text": "កម្រិតអធិរាជ Galaxy Brain៖ ទិញ Mac Mini M2 ឬ M4 តម្លៃតែបួនរយហាសិប ទៅប្រាំរយដុល្លារ ដោតជាមួយអេក្រង់ចាស់នៅផ្ទះ! កម្លាំងខ្លាំង ថោកជាងគេដាច់!",
        "subtitle": "Galaxy Brain 🧠: Mac Mini M2/M4 (~$450–$550) + Monitor ចាស់នៅផ្ទះ!",
    },

    # ───────────────────────── SCENE 04: CAN I CODE iOS ON WINDOWS? (3 OPTIONS) ─────────────────────────
    {
        "id": "01d_win_hackintosh",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "hack_cloud_windows",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.45,
        "sfx": "record_scratch",
        "tts_text": "ចុះបើមានតែកុំព្យូទ័រ Windows វិញ? ជម្រើសទីមួយ៖ ដំឡើង Hackintosh ឬ VMware? អូយ កុំអី! អង្គុយ Fix Driver អស់បីថ្ងៃ ដល់ Apple Update មួយភ្លែត គាំងចោល!",
        "subtitle": "Option 1: Hackintosh / VM 💀 → អង្គុយ Fix Driver អស់ 3 ថ្ងៃ គាំងរហូត!",
    },
    {
        "id": "01e_win_cloud",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "hack_cloud_windows",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "boing_pop",
        "tts_text": "ជម្រើសទីពីរ៖ ជួល Cloud Mac ដូចជា MacinCloud ឬប្រើ GitHub Actions macOS Runner ដើម្បី Build iOS App ពេលចាំបាច់! ចំណាយតិច តែអាចយឺតបន្តិចតាមអ៊ីនធឺណិត!",
        "subtitle": "Option 2: Cloud Mac / GitHub Actions ☁️ → ល្អសម្រាប់ Build IPA ពេលចាំបាច់!",
    },
    {
        "id": "01f_win_smart",
        "chapter_idx": 1,
        "chapter_label": "02 Budget Mac Hacks",
        "visual": "hack_cloud_windows",
        "focus_slot": 2,
        "voice": "boy",
        "gap_before": 0.30,
        "sfx": "level_up",
        "tts_text": "ជម្រើសល្អបំផុត៖ បើមានតែ Windows រៀន Android Kotlin Compose ឲ្យខ្លាំងសិនដោយមិនបាច់អស់លុយមួយសេន! ពេលបានការងារដំបូង សន្សំលុយទិញ Mac តាមក្រោយ!",
        "subtitle": "Best Move 🏆: រៀន Android Kotlin លើ Windows ហ្វ្រី $0 → បានការងារសិនចាំទិញ Mac!",
    },

    # ───────────────────────── SCENE 05: XCODE 42GB STORAGE HORROR MEME! ─────────────────────────
    {
        "id": "02a_xcode_pain",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "meme_xcode_storage",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.80,
        "sfx": "vine_boom",
        "tts_text": "អន្ទាក់ទីមួយដែលគ្មានអ្នកណាប្រាប់៖ ទិញ MacBook 256GB មកដំឡើង Xcode បូក iOS Simulator តែមួយភ្លែត អស់ជិតសែសិបជីហ្គាបៃ! ទើប Update បានម្តង Disk ពេញ 99% ហើយ!",
        "subtitle": "Trap #1: Mac 256GB + Xcode & Simulators (42GB) = Disk ពេញ 99% ភ្លាម! 😱",
    },
    {
        "id": "02b_xcode_fix",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "meme_xcode_storage",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "level_up",
        "tts_text": "វិធីរស់រានមានជីវិត៖ ត្រូវជ្រើស RAM 16GB ជាចាំបាច់! បើ SSD 256GB តូចពេក កុំភ័យ ទិញ External NVMe SSD 1TB តែហុកសិបដុល្លារ មកទុក Simulator និង DerivedData បាន!",
        "subtitle": "Survival Hack ✅: យក RAM 16GB ជាចាំបាច់ + ប្រើ External SSD ($60) បើ Disk តូច!",
    },

    # ───────────────────────── SCENE 06: APPLE $99/YEAR VS GOOGLE PLAY $25 MEME! ─────────────────────────
    {
        "id": "02c_fee_cry",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "meme_apple_99_fee",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.45,
        "sfx": "vine_boom",
        "tts_text": "អន្ទាក់ទីពីរ៖ Apple យកថ្លៃ Developer Account កៅសិបប្រាំបួនដុល្លារ រាល់ឆ្នាំ! ចំណែក Google Play យកម្ភៃប្រាំដុល្លារតែម្តងគត់មួយជីវិត! ឃើញហើយចង់យំ!",
        "subtitle": "Apple: $99/រាល់ឆ្នាំ 💸 vs Google Play: $25 តែ 1 ដងមួយជីវិត!",
    },
    {
        "id": "02d_fee_secret",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "meme_apple_99_fee",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "cha_ching",
        "tts_text": "តែចាំទុកអាថ៌កំបាំងនេះ! ពេលកំពុងរៀន និងធ្វើ Portfolio អ្នកមិនបាច់បង់កៅសិបប្រាំបួនដុល្លារទេ! ប្រើ Apple ID ហ្វ្រីដោតខ្សែ Run App លើ iPhone ពិតបាន ហើយពេលចូលក្រុមហ៊ុន ក្រុមហ៊ុនជាអ្នកបង់ឲ្យ!",
        "subtitle": "Secret ✅: រៀន & Test លើ iPhone ពិត = ហ្វ្រី $0! ពេលចូលធ្វើការ ក្រុមហ៊ុនអ្នកបង់!",
    },

    # ───────────────────────── SCENE 07: REAL CAMBODIA BUDGET RECEIPT (3 TIERS) ─────────────────────────
    {
        "id": "02e_tier_android",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "cost_receipt_breakdown",
        "focus_slot": 0,
        "voice": "girl",
        "gap_before": 0.45,
        "sfx": "cha_ching",
        "tts_text": "មើលវិក្កយបត្រចំណាយពិតនៅខ្មែរ! ឈុតទីមួយ Android Native Starter៖ ប្រើ Laptop Windows មានស្រាប់ បូក Android Studio ហ្វ្រី! ចំណាយបន្ថែម សូន្យដុល្លារ!",
        "subtitle": "Tier 1 (Android Native): Windows មានស្រាប់ + Android Studio = $0 បន្ថែម!",
    },
    {
        "id": "02f_tier_ios",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "cost_receipt_breakdown",
        "focus_slot": 1,
        "voice": "boy",
        "gap_before": 0.30,
        "sfx": "boing_pop",
        "tts_text": "ឈុតទីពីរ iOS Budget Starter៖ Mac Mini ឬ Used MacBook M1 16GB ប្រហែលប្រាំរយដុល្លារ បូក Xcode ហ្វ្រី! សន្សំបានមួយពាន់ប្រាំរយដុល្លារភ្លាម!",
        "subtitle": "Tier 2 (Budget iOS): Used M1 / Mac Mini (~$500) + Free Xcode = សន្សំ $1,500!",
    },
    {
        "id": "02g_tier_publish",
        "chapter_idx": 2,
        "chapter_label": "03 Hidden Costs & Traps",
        "visual": "cost_receipt_breakdown",
        "focus_slot": 2,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "level_up",
        "tts_text": "ឈុតទីបី ពេលចង់ Launch App ផ្ទាល់ខ្លួន៖ ទើបថែមម្ភៃប្រាំដុល្លារឲ្យ Play Store ឬកៅសិបប្រាំបួនដុល្លារឲ្យ App Store! ចំណាយតាមដំណាក់កាល មិនឈឺក្បាលទេ!",
        "subtitle": "Tier 3 (Indie Launch): ពេល Ready ទើបបង់ +$25 Play Store ឬ +$99 App Store!",
    },

    # ───────────────────────── SCENE 08: IS NATIVE DEAD? BANKS & SUPER-APPS TRUTH! ─────────────────────────
    {
        "id": "03a_rumor_dead",
        "chapter_idx": 3,
        "chapter_label": "04 Is Native Still Worth It?",
        "visual": "native_worth_it_banks",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.80,
        "sfx": "record_scratch",
        "tts_text": "តែមិត្តភក្តិខ្ញុំលើ Facebook ថា ឥឡូវគេប្រើតែ Flutter និង React Native ទេ — Native iOS និង Android ស្លាប់អស់ហើយ! ពិតមែនអត់?",
        "subtitle": "ពាក្យចចាមអារ៉ាម 🤡: «Flutter & RN ជំនួសអស់ហើយ Native ស្លាប់បាត់!»",
    },
    {
        "id": "03b_banks_truth",
        "chapter_idx": 3,
        "chapter_label": "04 Is Native Still Worth It?",
        "visual": "native_worth_it_banks",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "cha_ching",
        "tts_text": "កុំជឿពាក្យចចាមអារ៉ាម! មើលធនាគារធំៗ និង Super App នៅភ្នំពេញដូច ABA, ACLEDA, Wing និង Bakong! កម្មវិធីលុយកាក់ត្រូវការសុវត្ថិភាពខ្ពស់, Biometric, Camera Scan និងល្បឿន 120Hz — គេនៅតែជួល Native iOS និង Android យ៉ាងខ្លាំង!",
        "subtitle": "ការពិត 🏦: ធនាគារ & Super-App នៅខ្មែរនៅតែជួល Native Swift & Kotlin ខ្លាំង!",
    },

    # ───────────────────────── SCENE 09: SUPPLY & DEMAND SALARY MEME CHART! ─────────────────────────
    {
        "id": "03c_crowded_flutter",
        "chapter_idx": 3,
        "chapter_label": "04 Is Native Still Worth It?",
        "visual": "supply_demand_salary",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.45,
        "sfx": "vine_boom",
        "tts_text": "អូហូ! និស្សិតទើបចប់ភាគច្រើនសម្រុករៀនតែ Cross Platform ដូចគ្នាទាំងអស់ ដល់ពេលដាក់ CV មួយតំណែងមានអ្នកប្រកួតគ្នាជិតមួយរយនាក់!",
        "subtitle": "Cross-Platform Junior: អ្នកដាក់ពាក្យ 100+ នាក់ប្រជែងគ្នា 1 កៅអី! 😅",
    },
    {
        "id": "03d_rare_native",
        "chapter_idx": 3,
        "chapter_label": "04 Is Native Still Worth It?",
        "visual": "supply_demand_salary",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "cha_ching",
        "tts_text": "ចំណែក Native iOS SwiftUI និង Android Kotlin វិញ មនុស្សចេះតិចជាងឆ្ងាយ! បើអ្នកចេះច្បាស់ គូប្រជែងតិច ងាយជាប់សម្ភាសន៍ ហើយប្រាក់ខែ Senior នៅធនាគារឡើងខ្ពស់កប់ពពក!",
        "subtitle": "Native Swift / Kotlin: កម្រមានអ្នកចេះ → ងាយជាប់ & ប្រាក់ខែ Senior ខ្ពស់! 💰🚀",
    },

    # ───────────────────────── SCENE 10: 3-PATH CAREER DECISION MAP (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "04a_path_1",
        "chapter_idx": 4,
        "chapter_label": "05 Pick Your Path",
        "visual": "decision_tree_3paths",
        "focus_slot": 0,
        "voice": "girl",
        "gap_before": 0.80,
        "sfx": "boing_pop",
        "tts_text": "តោះ ជ្រើសរើសផ្លូវតាមកាបូបលុយអ្នក! ផ្លូវទីមួយ៖ មានតែ Windows PC និងថវិកាតិច → ចាប់ផ្តើមពី Android Kotlin Compose ឬ Flutter ភ្លាម មិនបាច់រង់ចាំ Mac ទេ!",
        "subtitle": "Path 1 (Windows + Low Budget): រៀន Android Kotlin Compose ឬ Flutter ភ្លាម!",
    },
    {
        "id": "04b_path_2",
        "chapter_idx": 4,
        "chapter_label": "05 Pick Your Path",
        "visual": "decision_tree_3paths",
        "focus_slot": 1,
        "voice": "boy",
        "gap_before": 0.30,
        "sfx": "boing_pop",
        "tts_text": "ផ្លូវទីពីរ៖ មានលុយប្រហែលប្រាំរយដុល្លារទិញ Used M1 ឬ Mac Mini ហើយស្រឡាញ់ Apple → ដាក់ចិត្តរៀន iOS SwiftUI ឲ្យច្បាស់ គូប្រជែងតិចណាស់នៅខ្មែរ!",
        "subtitle": "Path 2 (Used Mac ~$500): រៀន iOS SwiftUI → គូប្រជែងតិច & តម្លៃខ្លួនខ្ពស់!",
    },
    {
        "id": "04c_path_3",
        "chapter_idx": 4,
        "chapter_label": "05 Pick Your Path",
        "visual": "decision_tree_3paths",
        "focus_slot": 2,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "level_up",
        "tts_text": "ផ្លូវទីបី កម្រិត Super Power៖ ចេះ Flutter ឬ React Native ផង និងចេះសរសេរ Native Swift Kotlin Module ផង! ក្រុមហ៊ុនណាក៏ដណ្ដើមគ្នាជួលដែរ!",
        "subtitle": "Path 3 (Super-Power Combo 🔥): Flutter/RN + Native Swift/Kotlin Bridging!",
    },

    # ───────────────────────── SCENE 11: 5-POINT MEME SURVIVAL CHECKLIST (1-TO-1 VOICE SYNC!) ─────────────────────────
    {
        "id": "05a_chk_1",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_meme_checklist",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.80,
        "sfx": "boing_pop",
        "tts_text": "សង្ខេប ៥ ចំណុចទុកថតអេក្រង់! ទីមួយ៖ មិនបាច់ទិញ MacBook ពីរពាន់ដុល្លារទេ — Used M1 16GB ឬ Mac Mini ប្រាំរយដុល្លារគឺគ្រប់គ្រាន់ហើយ!",
        "subtitle": "01: Used MacBook M1 16GB ឬ Mac Mini (~$500) គ្រប់គ្រាន់ 100%!",
    },
    {
        "id": "05b_chk_2",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_meme_checklist",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.28,
        "sfx": "boing_pop",
        "tts_text": "ទីពីរ៖ RAM 16GB សំខាន់ជាងគេ! បើ SSD 256GB តូច អាចដោត External SSD បន្ថែមសម្រាប់ Xcode!",
        "subtitle": "02: RAM 16GB ជាចាំបាច់ + ប្រើ External SSD បើ Disk ពេញដោយសារ Xcode!",
    },
    {
        "id": "05c_chk_3",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_meme_checklist",
        "focus_slot": 2,
        "voice": "boy",
        "gap_before": 0.28,
        "sfx": "boing_pop",
        "tts_text": "ទីបី៖ រៀន និង Test លើ iPhone ពិតគឺហ្វ្រី សូន្យដុល្លារ — កុំទាន់ប្រញាប់បង់កៅសិបប្រាំបួនដុល្លារឲ្យ Apple!",
        "subtitle": "03: រៀន & Test លើ iPhone ហ្វ្រី $0 — ចាំ Publish សិនចាំបង់ $99!",
    },
    {
        "id": "05d_chk_4",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_meme_checklist",
        "focus_slot": 3,
        "voice": "girl",
        "gap_before": 0.28,
        "sfx": "boing_pop",
        "tts_text": "ទីបួន៖ Native Swift និង Kotlin មិនស្លាប់ទេ — ធនាគារ និង Fintech នៅខ្មែរនៅតែជួលប្រាក់ខែខ្ពស់!",
        "subtitle": "04: Native Swift & Kotlin មិនស្លាប់ទេ — ធនាគារ & Fintech ត្រូវការខ្លាំង!",
    },
    {
        "id": "05e_chk_5",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_meme_checklist",
        "focus_slot": 4,
        "voice": "boy",
        "gap_before": 0.28,
        "sfx": "level_up",
        "tts_text": "និងទីប្រាំ៖ មានអ្វីប្រើហ្នឹង រៀនសរសេរកូដថ្ងៃនេះភ្លាម កុំចាំទិញម៉ាស៊ីនថ្លៃទើបចាប់ផ្តើម!",
        "subtitle": "05: ចាប់ផ្តើមរៀនថ្ងៃនេះជាមួយម៉ាស៊ីនមានស្រាប់ — កុំចាំទិញ Mac ថ្លៃ! 🔥",
    },

    # ───────────────────────── SCENE 12: FUN OUTRO CTA & VOTE (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "05f_cta_1",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 0,
        "voice": "boy",
        "gap_before": 0.45,
        "sfx": "boing_pop",
        "tts_text": "បើសើចផង ហើយយល់ច្បាស់ផង កុំភ្លេចចុច Like, Share និង Subscribe ណា! Comment លេខមួយ បើចង់ឈប់ធ្វើ Todo App ហើយមើលគំរូ Portfolio ១ ដែលទាក់ទាញក្រុមហ៊ុនភ្លាម!",
        "subtitle": "Comment 1: ឈប់ធ្វើ Todo App! ធ្វើ Project 1 នេះដាក់ CV ធានាជាប់!",
    },
    {
        "id": "05g_cta_2",
        "chapter_idx": 5,
        "chapter_label": "06 Cheat Sheet & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 1,
        "voice": "girl",
        "gap_before": 0.30,
        "sfx": "outro_fanfare",
        "tts_text": "ឬ Comment លេខពីរ បើចង់ដឹងប្រាំពីរមូលហេតុដែល Google Play និង App Store Reject App ដំបូងរបស់អ្នក! ជួបគ្នាវីដេអូក្រោយ បាយៗ!",
        "subtitle": "Comment 2: 7 មូលហេតុដែល Google Play & App Store Reject App របស់អ្នក! 👋🎉",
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


def prepare_reference_voices() -> Dict[str, Path]:
    out: Dict[str, Path] = {}
    for key, src in VOICE_SAMPLES.items():
        if not src.exists():
            raise FileNotFoundError(f"Voice sample not found: {src}")
        dst = REF_MONO_PATHS[key]
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
            "-af", "highpass=f=80,loudnorm=I=-18:TP=-1.5:LRA=9",
            str(dst),
        ])
        print(f"[VOICE] Prepared '{key}' reference -> {dst}")
        out[key] = dst
    return out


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


def synthesize_all_cues(
    refs: Dict[str, Path],
    force: bool = False,
    force_voice: str | None = None,
) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [
        c for c in CUES
        if force
        or (force_voice is not None and str(c["voice"]) == force_voice)
        or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()
    ]
    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} for dual voices (chavchet_male + khunneary_female), {len(pending)} cues...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            vkey = str(cue["voice"])
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] ({vkey}) Synthesizing {cid}...")
            chunks: List[np.ndarray] = []
            sr = TARGET_SAMPLE_RATE
            for res in model.generate(
                text=str(cue["tts_text"]),
                ref_audio=str(refs[vkey]),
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


# ───────────────────────── COMEDY / MEME BGM + FOLEY SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_meme_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Playful Meme & Cartoon Foley SFX (vine_boom, boing_pop, record_scratch, cha_ching, level_up)."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "vine_boom":
        # Classic comedic low sub-bass drop!
        n = int(0.55 * sr)
        t = np.linspace(0, 0.55, n, dtype=np.float32)
        f = 135.0 * np.exp(-t * 8.5) + 42.0
        sub = 0.58 * np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-t * 4.5)
        return sub * _env(n, 0.004, 0.14, sr)
    if kind == "boing_pop":
        # Bouncy cartoon pop-up!
        n = int(0.26 * sr)
        t = np.linspace(0, 0.26, n, dtype=np.float32)
        f = 280.0 + 460.0 * (1.0 - np.exp(-t * 18.0)) + 90.0 * np.sin(2 * np.pi * 16.0 * t)
        s = 0.34 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 8.0)
        return s * _env(n, 0.005, 0.06, sr)
    if kind == "record_scratch":
        # Classic comedic "WAIT A SECOND!" record zip!
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        f = 1400.0 - 1050.0 * np.sin(np.pi * (t / 0.30))
        sig = 0.30 * np.sin(2 * np.pi * np.cumsum(f) / sr)
        grit = 0.14 * (rng.standard_normal(n).astype(np.float32) - uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=6))
        return (sig + grit) * _env(n, 0.01, 0.08, sr)
    if kind == "cha_ching":
        # Cash register bell ding!
        n = int(0.45 * sr)
        t = np.linspace(0, 0.45, n, dtype=np.float32)
        b1 = 0.22 * np.sin(2 * np.pi * 1567.98 * t) * np.exp(-t * 12.0)
        b2 = 0.30 * (np.sin(2 * np.pi * 2093.00 * np.maximum(0.0, t - 0.07)) + 0.4 * np.sin(2 * np.pi * 4186.0 * np.maximum(0.0, t - 0.07))) * np.exp(-np.maximum(0.0, t - 0.07) * 7.5) * (t >= 0.07)
        return (b1 + b2) * _env(n, 0.004, 0.10, sr)
    if kind == "level_up":
        # 8-bit Big-Brain / Galaxy-Brain arpeggio (C5 -> E5 -> G5 -> C6)!
        n = int(0.48 * sr)
        t = np.linspace(0, 0.48, n, dtype=np.float32)
        notes = [(0.0, 523.25), (0.08, 659.25), (0.16, 783.99), (0.24, 1046.50)]
        out = np.zeros(n, dtype=np.float32)
        for st_t, freq in notes:
            dt = np.maximum(0.0, t - st_t)
            m = (t >= st_t).astype(np.float32)
            out += m * 0.22 * (np.sin(2 * np.pi * freq * dt) + 0.25 * np.sign(np.sin(2 * np.pi * freq * dt))) * np.exp(-dt * 14.0)
        return out * _env(n, 0.005, 0.10, sr)
    # outro_fanfare
    n = int(1.2 * sr)
    t = np.linspace(0, 1.2, n, dtype=np.float32)
    chord = 0.16 * np.sin(2 * np.pi * 523.25 * t) + 0.14 * np.sin(2 * np.pi * 659.25 * t) + 0.14 * np.sin(2 * np.pi * 783.99 * t) + 0.12 * np.sin(2 * np.pi * 1046.5 * t)
    return chord * _env(n, 0.08, 0.55, sr)


def synth_playful_comedy_bgm(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Rich, clearly audible upbeat cartoon/meme ukulele + electric piano + xylophone + light beat (116 BPM)."""
    print(f"[BGM] Synthesizing rich upbeat cartoon-meme BGM ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 116.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Cheerful bright major progression: Cmaj7 -> G6 -> Am7 -> Fmaj7
    chords = [
        (261.63, 329.63, 392.00, 493.88),
        (196.00, 246.94, 293.66, 329.63),
        (220.00, 261.63, 329.63, 392.00),
        (174.61, 220.00, 261.63, 329.63),
    ]
    bass = [130.81, 98.00, 110.00, 87.31]
    mel_patterns = [
        [(0.0, 523.25), (0.75, 659.25), (1.5, 783.99), (2.5, 659.25), (3.25, 587.33)],
        [(0.0, 587.33), (1.0, 493.88), (2.0, 587.33), (3.0, 659.25)],
        [(0.0, 659.25), (0.75, 523.25), (1.5, 587.33), (2.5, 659.25), (3.5, 523.25)],
        [(0.0, 698.46), (1.0, 659.25), (2.0, 523.25), (3.0, 587.33)],
    ]
    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(606)

    for b in range(n_bars):
        t0 = b * bar_sec
        i0 = int(t0 * sr)
        if i0 >= n:
            break
        ch = chords[b % len(chords)]
        bn = bass[b % len(bass)]

        # 1. Warm sustained Rhodes/keys chord bed across the whole bar (gives steady audible music body!)
        blen = min(n - i0, int(bar_sec * sr))
        bt = np.arange(blen, dtype=np.float32) / sr
        pad = np.zeros(blen, dtype=np.float32)
        for fi, freq in enumerate(ch):
            pad += (0.095 - fi * 0.012) * (np.sin(2 * np.pi * freq * bt) + 0.18 * np.sin(4 * np.pi * freq * bt))
        pad *= _env(blen, 0.06, 0.22, sr)
        bgm[i0 : i0 + blen, 0] += pad * 0.94
        bgm[i0 : i0 + blen, 1] += pad * 1.06

        # 2. Bouncy fuller ukulele strums on off-beats (0.5, 1.5, 2.5, 3.5)
        for sub_b in (0.5, 1.5, 2.5, 3.5):
            st = int((t0 + sub_b * beat) * sr)
            plen = min(n - st, int(0.34 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                strum = np.zeros(plen, dtype=np.float32)
                for freq in ch:
                    strum += 0.085 * (np.sin(2 * np.pi * freq * pt) + 0.35 * np.sin(4 * np.pi * freq * pt))
                strum *= np.exp(-pt * 7.5)
                bgm[st : st + plen, 0] += strum * 0.88
                bgm[st : st + plen, 1] += strum * 1.12

        # 3. Warm bouncy bassline on every beat
        for idx_b, mult in [(0.0, 1.0), (1.0, 1.5), (2.0, 1.0), (3.0, 1.25)]:
            st = int((t0 + idx_b * beat) * sr)
            plen = min(n - st, int(0.32 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                plk = 0.22 * (np.sin(2 * np.pi * bn * mult * pt) + 0.30 * np.sin(4 * np.pi * bn * mult * pt)) * np.exp(-pt * 7.0)
                bgm[st : st + plen, 0] += plk
                bgm[st : st + plen, 1] += plk

        # 4. Playful marimba/xylophone hook melody!
        for sub_b, mfreq in mel_patterns[b % len(mel_patterns)]:
            st = int((t0 + sub_b * beat) * sr)
            plen = min(n - st, int(0.28 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                xy = 0.11 * (np.sin(2 * np.pi * mfreq * pt) + 0.22 * np.sin(6 * np.pi * mfreq * pt)) * np.exp(-pt * 10.5)
                bgm[st : st + plen, 0] += xy * 1.10
                bgm[st : st + plen, 1] += xy * 0.88

        # 5. Soft kick (beats 0, 2) + crisp woodblock/snare pop (beats 1, 3) + light shaker
        for sub_b in (0.0, 2.0):
            st = int((t0 + sub_b * beat) * sr)
            klen = min(n - st, int(0.14 * sr))
            if klen > 20:
                kt = np.arange(klen, dtype=np.float32) / sr
                kf = 120.0 * np.exp(-kt * 26.0) + 48.0
                kick = 0.22 * np.sin(2 * np.pi * np.cumsum(kf) / sr) * np.exp(-kt * 16.0)
                bgm[st : st + klen, 0] += kick
                bgm[st : st + klen, 1] += kick
        for sub_b in (1.0, 3.0):
            st = int((t0 + sub_b * beat) * sr)
            slen = min(n - st, int(0.08 * sr))
            if slen > 20:
                st_t = np.arange(slen, dtype=np.float32) / sr
                sn = (rng.standard_normal(slen).astype(np.float32) - uniform_filter1d(rng.standard_normal(slen).astype(np.float32), size=6)) * 0.08 * np.exp(-st_t * 36.0)
                sn += 0.10 * np.sin(2 * np.pi * 340.0 * st_t) * np.exp(-st_t * 42.0)
                bgm[st : st + slen, 0] += sn
                bgm[st : st + slen, 1] += sn

    # Normalize BGM stem cleanly to consistent RMS=0.18 so music is ALWAYS clearly heard!
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-10))
    if rms > 1e-5:
        bgm = np.clip(bgm * (0.18 / rms), -0.92, 0.92)

    fi = min(n, int(1.0 * sr))
    fo = min(n, int(2.2 * sr))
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
            "voice": str(cue["voice"]),
            "sfx": sfx_kind,
            "start": round(start_sec, 3),
            "end": round(end_sec, 3),
            "duration": round(dur_sec, 3),
            "subtitle": str(cue["subtitle"]),
            "tts_text": str(cue["tts_text"]),
        })
        cursor = end_sec

    total_sec = cursor + 2.0
    total_n = int(math.ceil(total_sec * sr))
    vo = np.zeros(total_n, dtype=np.float32)
    for pos, wav in placed_wavs:
        end = min(total_n, pos + len(wav))
        vo[pos:end] += wav[: end - pos]

    sf.write(str(VO_TIMELINE_PATH), vo, sr)
    print(f"[VO] Saved chavchet_male + khunneary_female Khmer VO -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec // 60)}m {int(total_sec % 60):02d}s)")

    # Group consecutive cues sharing `visual` into continuous scenes with exact `focus_timeline`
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
                "voice": c["voice"],
                "local_start": loc_s,
                "local_end": loc_e,
                "abs_start": float(c["start"]),
                "abs_end": float(c["end"]),
            })
        sb["focus_timeline"] = ft

    bgm = synth_playful_comedy_bgm(total_sec, sr)
    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for pos, kind in sfx_events:
        sw = make_meme_sfx(kind, sr)
        end = min(total_n, pos + len(sw))
        if end > pos:
            sfx_track[pos:end, 0] += sw[: end - pos]
            sfx_track[pos:end, 1] += sw[: end - pos]

    # Audible, balanced YouTube music-under-voice mix:
    # BGM sits ~13-14 dB below VO during speech (clearly heard, never masks Khmer) and rises gently in pauses!
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo), size=int(0.16 * sr)), size=int(0.32 * sr))
    duck = np.clip(1.0 - (vo_env / 0.05) * 0.44, 0.54, 1.0).astype(np.float32)

    mix = np.zeros((total_n, 2), dtype=np.float32)
    mix[:, 0] = vo * 0.95 + bgm[:, 0] * 0.34 * duck + sfx_track[:, 0] * 0.50
    mix[:, 1] = vo * 0.95 + bgm[:, 1] * 0.34 * duck + sfx_track[:, 1] * 0.50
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
                "title": "អត់មាន MacBook $2,000 ធ្វើ iOS / Android Native Dev នៅខ្មែរបានទេ?!",
                "skill": "memes-video-director + cartoon-shorts-skill",
                "resolution": "1920x1080",
                "fps": 30,
                "sample_rate": sr,
                "voices": ["chavchet_male.wav", "khunneary_female.wav"],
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
    print(f"\n[ALL DONE] Topic 6 playful dual-voice master (-16 LUFS) ready! Duration: {int(total_sec // 60)}:{int(total_sec % 60):02d}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--force-voice", type=str, default=None)
    args = parser.parse_args()
    refs = prepare_reference_voices()
    clips = synthesize_all_cues(refs, force=args.force, force_voice=args.force_voice)
    build_master_and_timings(clips)


if __name__ == "__main__":
    main()

"""
YouTube Season 2 Topic #15 — 3D Claymation Studio Edition
Clean Architecture vs Feature-First Folders (Stop Over-Engineering!)
- Dual-Host Khmer VO (`pu_nouy_male.wav` Senior Mobile Lead + `tena_male.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Phonetic Khmer TTS compliance: BLoC -> ប្លុក, Zustand -> ហ្សូតាន់
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) leveled cleanly via ffmpeg
- Custom 118 BPM G-Major Claymation Studio Pluck/Marimba Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
- Mastered to EBU R128 `-16 LUFS` (`48 kHz` stereo) + `timings.json` & `subtitles.srt`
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
from typing import Any, Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

VOICES = {
    "senior": ROOT_DIR / "assets/voices/fun/pu_nouy_male.wav",
    "junior": ROOT_DIR / "assets/voices/singers/tena_male.wav",
}
REF_MONO_DIR = OUT_DIR / "ref_voices"
SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"


CUES: List[Dict[str, Any]] = [
    # ───────────────────────── SCENE 01: COLD OPEN ─────────────────────────
    {
        "id": "01a_cold_14_files",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: 14 Files Just to Add 1 Button?!",
        "visual": "clay_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "បងអើយ! ខ្ញុំគ្រាន់តែចង់បន្ថែមប៊ូតុង Edit Profile មួយសោះ តែត្រូវបើក File ឡើង 14 ដុំរាយប៉ាយពេញ `domain`, `data`, `presentation` វង្វេង Folder វិលមុខចង់ឈប់សរសេរកូដហើយ!",
        "subtitle": "គ្រាន់តែថែមប៊ូតុង 1 ប៉ុន្តែត្រូវលោតចូល 14 Folders ឆ្លង `data` / `domain` / `presentation`?!",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: 14 Files Just to Add 1 Button?!",
        "visual": "clay_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "bruh-sound.mp3",
        "tts_text": "អាហ្នឹងហើយដែលគេហៅថា Over-Engineering តាមក្បួនពេក! ថ្ងៃនេះក្នុងស្ទូឌីយ៉ូ Claymation 3D យើងនឹងបកស្រាយឲ្យដាច់រវាង Clean Architecture និង Feature-First ឲ្យរៀប Project ស្អាត លឿន មិនឈឺក្បាលពេល Team ធំ!",
        "subtitle": "ឈប់ Over-Engineer! ស្វែងយល់ Clean Architecture vs Feature-First ឲ្យត្រូវតាមទំហំ Team!",
    },

    # ───────────────────────── SCENE 02: CLAYMATION TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Clay Studio: Architecture Without Pain",
        "visual": "clay_title_studio",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 15៖ Clean Architecture ឬ Feature-First Folders?! គន្លឹះរៀបចំរចនាសម្ព័ន្ធ Folder កម្រិត Production សម្រាប់ Flutter, React Native, Kotlin និង Swift!",
        "subtitle": "Season 2 EP 15: Clean Architecture vs Feature-First Folders កម្រិត Production!",
    },
    {
        "id": "02b_title_stacks",
        "chapter_idx": 1,
        "chapter_label": "02 Clay Studio: Architecture Without Pain",
        "visual": "clay_title_studio",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "មិនថាបងប្អូនប្រើ ប្លុក លើ Flutter ប្រើ ហ្សូតាន់ លើ React Native ឬ ViewModel លើ Native ក៏ដោយ មេរៀននេះជួយឲ្យកូដងាយរក ងាយបំបែក Module និង Onboarding អ្នកថ្មីត្រឹម 10 នាទី!",
        "subtitle": "ប្រើបានទាំង BLoC (Flutter), Zustand (RN), Kotlin & Swift — Onboarding អ្នកថ្មីត្រឹម 10 នាទី!",
    },

    # ───────────────────────── SCENE 03: THE LAYER-FIRST TRAP ─────────────────────────
    {
        "id": "03a_layer_scatter",
        "chapter_idx": 2,
        "chapter_label": "03 Trap #1: Why Layer-First Explodes",
        "visual": "clay_layer_first_trap",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "huh.mp3",
        "tts_text": "កំហុសលេខមួយរបស់ Junior គឺរៀប Folder តាមប្រភេទបច្ចេកទេស ឬ Layer-First៖ ដាក់ Screen ទាំង 50 នៅ `screens/` ទាំងអស់ ដាក់ Model ទាំង 50 នៅ `models/` និង ប្លុក នៅ `blocs/` ទាំងអស់!",
        "subtitle": "Trap #1 (Layer-First): ញាត់ Screen, Model & BLoC 50 មុខចូល Folder រួមតែ 1!",
    },
    {
        "id": "03b_yoyo_scroll",
        "chapter_idx": 2,
        "chapter_label": "03 Trap #1: Why Layer-First Explodes",
        "visual": "clay_layer_first_trap",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "មែនតើបង! ពេលកែ Feature មួយ ដូចជា Checkout យើងត្រូវ Scroll ឡើងចុះ VS Code 5 ដងក្នុង 1 នាទី ដើម្បីរក File ចំនួន 6 ដែលឈ្មោះស្រដៀងគ្នាពាសពេញ Project!",
        "subtitle": "Yo-Yo Scrolling Bug: កែ Feature 1 ត្រូវបិទបើក File ឆ្លង Folder 5 ដងក្នុង 1 នាទី!",
    },
    {
        "id": "03c_merge_conflict",
        "chapter_idx": 2,
        "chapter_label": "03 Trap #1: Why Layer-First Explodes",
        "visual": "clay_layer_first_trap",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "កាន់តែយ៉ាប់ពេល Team 4 នាក់ធ្វើការព្រមគ្នា៖ Git Merge Conflict កើតរាល់ថ្ងៃលើ File `routes.dart` ឬ `di_container.dart` រួមតែមួយ ហើយចង់លុប Feature ចាស់ចោលក៏មិនដឹងដក File ណាខ្លះ!",
        "subtitle": "Git Conflict & Dead Code: Team កាន់តែធំ  càng Conflict លើ Folder រួម & មិនហ៊ានលុប Code ចាស់!",
    },

    # ───────────────────────── SCENE 04: OVER-ENGINEERING CHECK ─────────────────────────
    {
        "id": "04a_boilerplate_hell",
        "chapter_idx": 3,
        "chapter_label": "04 Trap #2: Clean Architecture Boilerplate Tax",
        "visual": "clay_over_engineering",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.65,
        "sfx": "emotional-damage.mp3",
        "tts_text": "អ៊ីចឹងបើយក Pure Clean Architecture មកដាក់ទាំងដុំតែម្ដងល្អអត់? បង្កើត Entity, Model, Mapper, Repository Interface, Implementation និង UseCase សម្រាប់គ្រប់ API តូចធំ!",
        "subtitle": "អន្ទាក់ Boilerplate: Entity + Model + Mapper + Repo + UseCase 6 ស្រទាប់សម្រាប់ CRUD ធម្មតា!",
    },
    {
        "id": "04b_yagni_cost",
        "chapter_idx": 3,
        "chapter_label": "04 Trap #2: Clean Architecture Boilerplate Tax",
        "visual": "clay_over_engineering",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "awkward-silence-crickets-chirping.mp3",
        "tts_text": "សម្រាប់ App គ្រាន់តែទាញ JSON មកបង្ហាញ ការសរសេរ UseCase បញ្ជូនត 1 បន្ទាត់ដូចជា `GetProfileUseCase` គ្រាន់តែបង្កើនកូដ 3 ដង ធ្វើឲ្យ Startup ឬ Freelance Project យឺតដំណើរ Deadlines!",
        "subtitle": "Pass-Through UseCase Tax: 80% ជាកូដបញ្ជូនតទទេ — ខាតពេល Ship Product 3 ដង!",
    },
    {
        "id": "04c_dependency_rule",
        "chapter_idx": 3,
        "chapter_label": "04 Trap #2: Clean Architecture Boilerplate Tax",
        "visual": "clay_over_engineering",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "ចងចាំថា Clean Architecture ពិតប្រាកដគឺ Dependency Rule៖ គឺកុំឲ្យ UI Import Database ផ្ទាល់ មិនមែនបង្ខំឲ្យអ្នកបង្កើត Folder ចំនួន 40 ទទេៗសម្រាប់ Feature តូចមួយនោះទេ!",
        "subtitle": "ច្បាប់ពិត Clean Arch: គឺដាច់ Dependency (UI កុំប៉ះ DB ផ្ទាល់) មិនមែនគរ Folder ឲ្យច្រើនទេ!",
    },

    # ───────────────────────── SCENE 05: FEATURE-FIRST GOLD ─────────────────────────
    {
        "id": "05a_colocation",
        "chapter_idx": 4,
        "chapter_label": "05 Why Feature-First Wins Daily Speed",
        "visual": "clay_feature_first_gold",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ឥឡូវមើល Feature-First ម្ដង៖ រាល់ File ដែលទាក់ទងនឹងមុខងារមួយដូចជា `features/khqr_pay/` ត្រូវបានដាក់ជុំគ្នានៅក្នុង Folder តែមួយដូចប្រអប់ដីឥដ្ឋដាច់ដោយឡែក!",
        "subtitle": "Feature-First Co-location: អ្វីពាក់ព័ន្ធ Checkout / KHQR ដាក់ជុំគ្នាក្នុង 1 Folder!",
    },
    {
        "id": "05b_plug_unplug",
        "chapter_idx": 4,
        "chapter_label": "05 Why Feature-First Wins Daily Speed",
        "visual": "clay_feature_first_gold",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "អូហូ! អ៊ីចឹងបើខ្ញុំកាន់ Feature Cart ហើយមិត្តភក្តិខ្ញុំកាន់ Feature Orders គឺយើងធ្វើការក្នុង Folder រៀងខ្លួន ស្ទើរតែ Zero Merge Conflict ហើយចង់លុប Feature ណាក៏ Delete តែ 1 Folder!",
        "subtitle": "Team Isolation: 1 Dev = 1 Feature Folder -> Zero Git Conflict & ងាយលុប ឬ Extract Package!",
    },
    {
        "id": "05c_domain_language",
        "chapter_idx": 4,
        "chapter_label": "05 Why Feature-First Wins Daily Speed",
        "visual": "clay_feature_first_gold",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "បើក Project ភ្លាម មើលឃើញ `auth/`, `catalog/`, `cart/`, `khqr/`, `orders/` — ដឹងភ្លាមថា App នេះលក់ទំនិញ មិនមែនឃើញតែពាក្យ `controllers/` ទទេគ្មានន័យអាជីវកម្មទេ!",
        "subtitle": "Screaming Architecture: បើក Folder ដឹងភ្លាមថា App ធ្វើអ្វី (`auth`, `cart`, `khqr`, `orders`)!",
    },

    # ───────────────────────── SCENE 06: PRAGMATIC HYBRID ─────────────────────────
    {
        "id": "06a_hybrid_tree",
        "chapter_idx": 5,
        "chapter_label": "06 The Sweet Spot: Pragmatic Feature-First Hybrid",
        "visual": "clay_hybrid_pragmatic",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "រូបមន្តមាសឆ្នាំ 2027 គឺ Feature-First ខាងក្រៅ បូក Layer-Light ខាងក្នុង! មានន័យថាក្នុង `features/orders/` យើងមានត្រឹម 3 Folder តូចៗគឺ `data/`, `logic/` និង `ui/`!",
        "subtitle": "Sweet Spot 2027: Feature-First ខាងក្រៅ + 3 Clean Layers សាមញ្ញខាងក្នុង (`data`, `logic`, `ui`)!",
    },
    {
        "id": "06b_adaptive_complexity",
        "chapter_idx": 5,
        "chapter_label": "06 The Sweet Spot: Pragmatic Feature-First Hybrid",
        "visual": "clay_hybrid_pragmatic",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "អូខេបង! បើ Feature ងាយៗដូច `settings/` ដាក់តែ 2 File គឺ `settings_page` និង `settings_state` បានហើយ! ទាល់តែ Feature ស្មុគស្មាញដូច `khqr_payment/` ទើបដាក់ `domain/` បន្ថែម!",
        "subtitle": "Scale Per Feature: Feature តូចដាក់ 2 Files — Feature លុយកាក់ទើបដាក់ `domain/` Unit Test!",
    },
    {
        "id": "06c_no_cross_import",
        "chapter_idx": 5,
        "chapter_label": "06 The Sweet Spot: Pragmatic Feature-First Hybrid",
        "visual": "clay_hybrid_pragmatic",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ច្បាប់ដែកតែមួយគត់៖ ហាម `features/cart/` Import ចូលទៅកូដខាងក្នុងនៃ `features/auth/` ផ្ទាល់! ត្រូវទាក់ទងគ្នាតាម Public Barrel File ឬ Shared Event/Router ទើបមិនពាក់សរសៃរញ៉េរញ៉ៃ!",
        "subtitle": "Strict Rule: ហាម Import ចូលពោះ Feature ផ្សេងផ្ទាល់ — ប្រើ Barrel API ឬ Shared Router!",
    },

    # ───────────────────────── SCENE 07: CORE VS SHARED ─────────────────────────
    {
        "id": "07a_core_infra",
        "chapter_idx": 6,
        "chapter_label": "07 Core vs Shared: Stop the Dumping Ground",
        "visual": "clay_shared_vs_core",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.65,
        "sfx": "thinking-theme.mp3",
        "tts_text": "បង! ចុះ File ដូចជា Dio HTTP Client, Secure Storage, Custom Button និង `formatCurrency()` តើដាក់ក្នុង `core/` ឬដាក់ក្នុង `shared/`? ខ្ញុំច្រឡំដាក់ចូល `utils/` ទាំងអស់រហូត!",
        "subtitle": "សំណួរបុរាណ: `core/` vs `shared/` vs `utils/` — ញែកយ៉ាងម៉េចកុំឲ្យក្លាយជាធុងសំរាម?",
    },
    {
        "id": "07b_core_rule",
        "chapter_idx": 6,
        "chapter_label": "07 Core vs Shared: Stop the Dumping Ground",
        "visual": "clay_shared_vs_core",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "`core/` គឺសម្រាប់ហេដ្ឋារចនាសម្ព័ន្ធ App-wide ដែលគ្មាន UI Business ទេ ដូចជា Network Interceptor, Router Config, Env, Logger និង Local Storage!",
        "subtitle": "`core/` = ហេដ្ឋារចនាសម្ព័ន្ធគ្មាន Business UI (Network, Router, Storage, Theme, Logger)!",
    },
    {
        "id": "07c_shared_rule",
        "chapter_idx": 6,
        "chapter_label": "07 Core vs Shared: Stop the Dumping Ground",
        "visual": "clay_shared_vs_core",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ឯ `shared/` គឺសម្រាប់ UI Components និង Formatters ដែលប្រើចាប់ពី 2 Features ឡើងទៅដូចជា `PrimaryButton`, `KhqrBadge`, `EmptyStateCard`! បើប្រើតែ 1 Feature ត្រូវរក្សាទុកក្នុង Feature នោះដដែល!",
        "subtitle": "Rule of 2+: ប្រើ 2+ Features ទើបលើកចូល `shared/` — ប្រើតែ 1 កន្លែង ទុកក្នុង Feature នោះ!",
    },

    # ───────────────────────── SCENE 08: TEAM SIZE MATRIX ─────────────────────────
    {
        "id": "08a_solo_mvp",
        "chapter_idx": 7,
        "chapter_label": "08 Choosing by Team & App Scale",
        "visual": "clay_scale_by_team",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "តោះជ្រើសរើសតាមទំហំ Team៖ ទីមួយ បើធ្វើម្នាក់ឯង ឬ MVP រហ័ស 1 ទៅ 2 នាក់ ប្រើ Feature-First សាមញ្ញជាមួយ state ប្លុក ឬ ហ្សូតាន់ និង Repository ត្រង់ៗ មិនបាច់ UseCase ច្រើនទេ!",
        "subtitle": "Solo / Startup (1-2 Devs): Feature-First + UI + State (BLoC/Zustand) + Repo ត្រង់ៗ = លឿនបំផុត!",
    },
    {
        "id": "08b_growth_team",
        "chapter_idx": 7,
        "chapter_label": "08 Choosing by Team & App Scale",
        "visual": "clay_scale_by_team",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ Team កណ្ដាល 3 ទៅ 8 នាក់ ដូច App លក់ទំនិញ ឬ Delivery៖ ប្រើ Feature-First Hybrid ដោយមាន `data / logic / ui` ច្បាស់ និងដាក់ Domain UseCase តែលើ Logic ស្មុគស្មាញដូចគិតលុយ និង Promotion!",
        "subtitle": "Growth Team (3-8 Devs): Pragmatic Hybrid + Domain Logic តែកន្លែង Payment & Pricing!",
    },
    {
        "id": "08c_enterprise_monorepo",
        "chapter_idx": 7,
        "chapter_label": "08 Choosing by Team & App Scale",
        "visual": "clay_scale_by_team",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ទីបី Team ធំ 10 នាក់ឡើង ឬ Super-App ធនាគារ៖ បំបែក Feature នីមួយៗទៅជា Local Packages ក្នុង Monorepo ដូចជា Melos ឬ Turborepo ដើម្បីអនុវត្ត Boundary 100 ភាគរយដោយ Compiler!",
        "subtitle": "Enterprise / Banking (10+ Devs): Monorepo Feature Packages (Melos / Turborepo) + Clean Core!",
    },

    # ───────────────────────── SCENE 09: ARCHITECT CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Clean Folder Checklist",
        "visual": "clay_refactor_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "Checklist ទាំង 4 ដើម្បី Project ស្អាតមិនឈឺក្បាល! ទីមួយ៖ ដាក់ Top-Level ជា `core/`, `shared/` និង `features/` ជំនួស Folder តាមប្រភេទបច្ចេកទេស!",
        "subtitle": "Check #01: Top-Level `core/`, `shared/`, `features/` (Screaming Domain Folders)!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Clean Folder Checklist",
        "visual": "clay_refactor_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ហាមបង្កើត Empty Folders ឬ Pass-Through UseCase ចោលឥតប្រយោជន៍ — រាល់ File ត្រូវមានហេតុផលពិត!",
        "subtitle": "Check #02: No Pass-Through Tax — ថែម Layer តែពេលមាន Business Rule ពិត!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Clean Folder Checklist",
        "visual": "clay_refactor_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ហាម Cross-Feature Direct Import និងដាច់ខាតកុំឲ្យ UI Import JSON Parsing ឬ HTTP Client ផ្ទាល់!",
        "subtitle": "Check #03: Zero Cross-Feature Internal Imports & UI កុំប៉ះ Raw HTTP/DB ផ្ទាល់!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Clean Folder Checklist",
        "visual": "clay_refactor_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ ប្រើ Automated Lint ឬ Import Rules ដើម្បី Lock Boundary កុំឲ្យសមាជិក Team ថ្មី Import ឆ្លងផ្លូវខុស!",
        "subtitle": "Check #04: Enforce Rules ដោយ Custom Lint / Package Boundary (មិនមែនមាត់ទទេ!)",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #16 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 16",
        "visual": "clay_outro_next16",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "Architecture ល្អបំផុតគឺ Architecture ដែលជួយឲ្យ Team អ្នក Ship លឿន ជួសជុល Bug ស្រួល និងអាច Delete Feature ចាស់ចោលបានក្នុង 5 វិនាទី! កុំភ្លេច Save និង Share ឲ្យ Lead ឬមិត្តភក្តិ Dev!",
        "subtitle": "Save ទុកប្រើ & Subscribe Tech Time! ល្អបំផុតគឺ Code ស្អាត + ងាយកែ + លឿន!",
    },
    {
        "id": "10b_next_topic16",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 16",
        "visual": "clay_outro_next16",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 16៖ App អ្វីធំដល់ 120 Megabyte?! មកវះកាត់ APK និង IPA ក្នុងស្ទូឌីយ៉ូ X-Ray 3D ដើម្បីបង្រួម App ឲ្យតូច 60 ភាគរយ និងបើក App លឿនទ្វេដង ជួបគ្នាភាគ 16!",
        "subtitle": "ភាគបន្ទាប់ EP 16: Shrink 120MB APK/IPA 60% & Cut Cold-Start 50% (3D X-Ray Cutaway Lab)!",
    },
]


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine().lower() in ("arm64", "aarch64")


def ensure_voxcpm2_local(repo_id: str = HF_MLX_REPO_ID) -> Path:
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(repo_id=repo_id))


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.008, pad_sec: float = 0.06) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(pad_sec * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms > 1e-6:
        wav = wav * (target_rms / rms)
    peak = float(np.max(np.abs(wav)) + 1e-8)
    if peak > 0.92:
        wav = wav * (0.92 / peak)
    return wav.astype(np.float32)


def prepare_reference_voices() -> Dict[str, Path]:
    REF_MONO_DIR.mkdir(parents=True, exist_ok=True)
    refs: Dict[str, Path] = {}
    for key, src in VOICES.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample '{key}': {src}")
        dst = REF_MONO_DIR / f"ref_{key}_mono.wav"
        if not dst.exists():
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-t", "12", "-ac", "1", "-ar", "24000", str(dst),
            ])
        refs[key] = dst
    return refs


def synthesize_all_cues(refs: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]

    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} ({len(pending)} pending cues)...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            spk = str(cue["speaker"])
            ref_p = refs[spk]
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] ({spk}) {cid}...")
            chunks: List[np.ndarray] = []
            sr = TARGET_SAMPLE_RATE
            for res in model.generate(
                text=str(cue["tts_text"]),
                ref_audio=str(ref_p),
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


_SFX_CACHE: Dict[str, np.ndarray] = {}


def load_myinstants_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if filename in _SFX_CACHE:
        return _SFX_CACHE[filename]
    src = ROOT_DIR / "assets/sound_meme" / filename
    if not src.exists():
        raise FileNotFoundError(f"Missing MyInstants SFX asset: {src}")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_p = Path(tf.name)
    try:
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-t", "1.9", "-ac", "2", "-ar", str(sr), str(tmp_p),
        ])
        wav, _ = sf.read(str(tmp_p), dtype="float32")
    finally:
        tmp_p.unlink(missing_ok=True)
    if wav.ndim == 1:
        wav = np.stack([wav, wav], axis=-1)
    mag = np.max(np.abs(wav), axis=1)
    nz = np.where(mag > 0.004)[0]
    if len(nz) > 0 and nz[0] > 0:
        wav = wav[int(nz[0]):]
    n = len(wav)
    if n > int(0.10 * sr):
        fi = min(n, int(0.005 * sr))
        fo = min(n, int(0.09 * sr))
        wav[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
        wav[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms > 1e-6:
        wav = wav * (0.16 / rms)
    peak = float(np.max(np.abs(wav)) + 1e-8)
    if peak > 0.90:
        wav = wav * (0.90 / peak)
    wav = wav.astype(np.float32)
    _SFX_CACHE[filename] = wav
    return wav


def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def synth_clay_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    118 BPM G-Major Playful Claymation Studio Pluck/Marimba Song:
    - Cheerful studio felt-keyboard chords (GMaj7 -> Em7 -> CMaj7 -> D6)
    - Playful bouncing kalimba/pizzicato plucks + bouncy bass + light shaker groove
    - Normalized to 0.19 RMS for unmistakably audible, bright stop-motion vibe
    """
    print(f"[BGM] Synthesizing 118 BPM G-Major Claymation Studio Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 118.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # GMaj7 -> Em7 -> CMaj7 -> D6
    chords = [
        (196.00, 246.94, 293.66, 369.99),
        (164.81, 196.00, 246.94, 293.66),
        (261.63, 329.63, 392.00, 493.88),
        (220.00, 293.66, 369.99, 493.88),
    ]
    bass_notes = [98.00, 82.41, 130.81, 146.83]
    plucks = [
        [(0.0, 783.99), (0.5, 659.25), (1.0, 587.33), (2.0, 739.99), (3.0, 587.33)],
        [(0.0, 587.33), (0.75, 659.25), (1.5, 783.99), (2.5, 659.25), (3.25, 587.33)],
        [(0.0, 880.00), (0.75, 783.99), (1.5, 659.25), (2.5, 587.33)],
        [(0.0, 659.25), (1.0, 739.99), (2.0, 783.99), (3.0, 880.00)],
    ]

    rng = np.random.default_rng(15015)
    kn = int(0.15 * sr)
    kt = np.linspace(0, 0.15, kn, dtype=np.float32)
    kick = 0.23 * np.sin(2 * np.pi * (108 * np.exp(-kt * 25) + 48) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=4) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=16)
    snare = (0.10 * sn_n + 0.09 * np.sin(2 * np.pi * 255 * st)) * np.exp(-st * 28)

    hn = int(0.026 * sr)
    ht = np.linspace(0, 0.026, hn, dtype=np.float32)
    hat = 0.042 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4)) * np.exp(-ht * 76)

    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.04, 0.20, sr)
        for j, freq in enumerate(chord):
            tone = 0.084 * np.sin(2 * np.pi * freq * t) + 0.024 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.6)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Crisp clay-mallet eighth plucks
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.20 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            mar = (0.056 * np.sin(2 * np.pi * pf * tp) + 0.015 * np.sin(2 * np.pi * pf * 3.0 * tp) * np.exp(-tp * 24.0)) * np.exp(-tp * 13.0) * _env(pl, 0.003, 0.04, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += mar * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += mar * pan_a

        # Bouncy pizzicato bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.0), (2.5, 1.122), (3.5, 1.0)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.60 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.7) * _env(bl, 0.01, 0.09, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Lead kalimba hook
        for step_b, mf in plucks[b % len(plucks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.50 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.088 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.2) + 0.022 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 24.0)) * _env(ml, 0.004, 0.07, sr)
            bgm[ms0 : ms0 + ml, 0] += mw * 0.46
            bgm[ms0 : ms0 + ml, 1] += mw * 0.54

        for k_b in (0.0, 2.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for s_b in (1.0, 3.0):
            ss0 = b0 + int(round(s_b * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += snare[:sl] * 0.88
                bgm[ss0 : ss0 + sl, 1] += snare[:sl] * 1.12
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                g = 0.72 if h_i % 2 == 0 else 0.42
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * g * 1.06
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * g * 0.94

    fade_in = min(n, int(0.8 * sr))
    fade_out = min(n, int(2.4 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.19 / rms)
    return np.clip(bgm, -0.92, 0.92)


def fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000.0))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_master_audio(force_tts: bool = False) -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    refs = prepare_reference_voices()
    segs = synthesize_all_cues(refs, force=force_tts)

    cursor = 0.0
    placed: List[Dict[str, Any]] = []
    for cue in CUES:
        cid = str(cue["id"])
        wav, _ = segs[cid]
        dur = len(wav) / TARGET_SAMPLE_RATE
        cursor += float(cue["gap_before"])
        start = cursor
        end = start + dur
        placed.append({
            "id": cid,
            "chapter_idx": int(cue["chapter_idx"]),
            "chapter_label": str(cue["chapter_label"]),
            "visual": str(cue["visual"]),
            "focus_slot": int(cue["focus_slot"]),
            "speaker": str(cue["speaker"]),
            "sfx": str(cue["sfx"]),
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": round(dur, 3),
            "subtitle": str(cue["subtitle"]),
        })
        cursor = end

    total_sec = cursor + 2.4
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = load_myinstants_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.18 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, :] += sfx[: fx1 - fx0, :] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_clay_song(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.20 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.45 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.55, 1.0).astype(np.float32)

    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo_track * 0.96 + bgm[:n_total, 0] * 0.36 * duck + sfx_track[:, 0]
    master[:, 1] = vo_track * 0.96 + bgm[:n_total, 1] * 0.36 * duck + sfx_track[:, 1]
    peak = float(np.max(np.abs(master)) + 1e-8)
    if peak > 0.94:
        master *= 0.94 / peak
    sf.write(str(MASTER_RAW_PATH), master, TARGET_SAMPLE_RATE)

    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(MASTER_RAW_PATH),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2",
        str(MASTER_AUDIO_PATH),
    ])

    scenes: List[Dict[str, Any]] = []
    for item in placed:
        if not scenes or scenes[-1]["visual"] != item["visual"]:
            scenes.append({
                "visual": item["visual"],
                "chapter_idx": item["chapter_idx"],
                "chapter_label": item["chapter_label"],
                "scene_start": 0.0 if not scenes else round(max(0.0, item["start"] - 0.35), 3),
                "scene_end": item["end"],
                "cues": [item],
            })
        else:
            scenes[-1]["cues"].append(item)
            scenes[-1]["scene_end"] = item["end"]

    for i, sc in enumerate(scenes):
        if i + 1 < len(scenes):
            sc["scene_end"] = scenes[i + 1]["scene_start"]
        else:
            sc["scene_end"] = round(total_sec, 3)
        s0 = float(sc["scene_start"])
        s1 = float(sc["scene_end"])
        tl = []
        for idx, c in enumerate(sc["cues"]):
            ls = 0.0 if idx == 0 else max(0.0, round(c["start"] - s0 - 0.04, 3))
            le = (
                round(s1 - s0, 3)
                if idx == len(sc["cues"]) - 1
                else max(ls + 0.1, round(sc["cues"][idx + 1]["start"] - s0 - 0.04, 3))
            )
            spoken_end = min(le, max(ls + 0.2, round(c["end"] - s0 + 0.04, 3)))
            tl.append({
                "focus_slot": int(c["focus_slot"]),
                "speaker": str(c["speaker"]),
                "local_start": ls,
                "local_end": le,
                "spoken_end": spoken_end,
                "cue_id": c["id"],
            })
        sc["focus_timeline"] = tl

    report = {
        "topic": "Topic 15 — Clean Architecture vs Feature-First Folders (Stop Over-Engineering!)",
        "voices": {k: str(v.relative_to(ROOT_DIR)) for k, v in VOICES.items()},
        "sfx_source": "https://www.myinstants.com/ (assets/sound_meme/)",
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines = [
        f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['subtitle']}\n"
        for idx, item in enumerate(placed, start=1)
    ]
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    m_wav, _ = sf.read(str(MASTER_AUDIO_PATH), dtype="float32")
    m_mono = m_wav.mean(axis=1)
    speech_mask = vo_env > 0.015
    pause_mask = (vo_env < 0.002) & (np.arange(len(m_mono)) > TARGET_SAMPLE_RATE * 2) & (np.arange(len(m_mono)) < len(m_mono) - TARGET_SAMPLE_RATE * 3)
    s_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[speech_mask] ** 2) + 1e-12))) if speech_mask.any() else -99.0
    p_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[pause_mask] ** 2) + 1e-12))) if pause_mask.any() else -99.0
    print(f"[DONE] Master audio: {MASTER_AUDIO_PATH} ({total_sec:.2f}s / {int(total_sec // 60)}:{int(total_sec % 60):02d})")
    print(f"[AUDIO CHECK] Speech+Song RMS: {s_db:.1f} dBFS | Pause Song-only RMS: {p_db:.1f} dBFS")
    print(f"[DONE] Timings: {TIMING_REPORT_PATH} ({len(scenes)} scenes, {len(placed)} cues) | SRT: {SRT_PATH}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_master_audio(force_tts=args.force_tts)


if __name__ == "__main__":
    main()

"""
YouTube Season 2 Topic #16 — 3D X-Ray Cutaway Lab Edition
Why Is Your APK 120MB?! Shrink App Size 60% & Cut Cold Start Time in Half
- Dual-Host Khmer VO (`4T5_Male.wav` Senior Performance Lead + `tena_male.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 122 BPM D-Minor / F-Major Clinical Electro-Pulse Lab Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "senior": ROOT_DIR / "assets/voices/singers/4T5_Male.wav",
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
        "id": "01a_cold_120mb",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Why Is My APK 120MB?!",
        "visual": "xr_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "បងអើយ! ខ្ញុំ Build App លក់កាហ្វេតូចមួយសោះ ហេតុអ្វី File APK ឡើងដល់ 120 Megabyte?! ភ្ញៀវនៅតាមខេត្តប្រើ 4G ទាញយូរពេក បោះបង់ចោលអស់ហើយ ហើយពេលបើក App ចាំ 5 វិនាទីទើបចេញផ្ទាំង!",
        "subtitle": "App តូចសោះ តែ APK ដល់ 120MB & បើកចាំ 5 វិនាទី?! ភ្ញៀវ Delete ចោលមុនទិញ!",
    },
    {
        "id": "01b_cold_xray",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Why Is My APK 120MB?!",
        "visual": "xr_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ដល់ពេលយកទូរស័ព្ទចូលមន្ទីរពិសោធន៍ X-Ray 3D ហើយ! ថ្ងៃនេះយើងនឹងវះកាត់ APK និង IPA ឲ្យឃើញគ្រប់ស្រទាប់ខាងក្នុង ដើម្បីបង្រួម App ឲ្យតូច 60 ភាគរយ និងបើកលឿនទ្វេដង!",
        "subtitle": "វះកាត់ APK/IPA ក្នុង X-Ray Lab 3D: បង្រួមទំហំ 60% & កាត់បន្ថយ Cold-Start 50%!",
    },

    # ───────────────────────── SCENE 02: X-RAY LAB TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 3D X-Ray Cutaway Lab: App Size & Cold Start",
        "visual": "xr_title_lab",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 16៖ បង្រួម APK និង IPA ពី 120 Megabyte ចុះក្រោម 40 Megabyte និងកាត់បន្ថយពេលវេលា Cold-Start ឲ្យបើកក្រោម 1 វិនាទីកន្លះ!",
        "subtitle": "Season 2 EP 16: បង្រួម APK/IPA 60% & កាត់ Cold-Start ក្រោម 1.5 វិនាទី!",
    },
    {
        "id": "02b_title_stacks",
        "chapter_idx": 1,
        "chapter_label": "02 3D X-Ray Cutaway Lab: App Size & Cold Start",
        "visual": "xr_title_lab",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ប្រើបានគ្រប់ម៉ាស៊ីនទាំង Flutter, React Native, Kotlin Android និង Swift iOS ដោយប្រើ Android App Bundle, R8 Shrinking, WebP, Font Subsetting និង Lazy Initialization!",
        "subtitle": "គន្លឹះ R8, WebP, AAB, Tree-Shaking & Lazy Init សម្រាប់ Flutter, RN, Kotlin & Swift!",
    },

    # ───────────────────────── SCENE 03: X-RAY APK DISSECTION ─────────────────────────
    {
        "id": "03a_inspect_tool",
        "chapter_idx": 2,
        "chapter_label": "03 X-Ray Dissection: What Is Inside 120MB?",
        "visual": "xr_apk_dissection",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ជំហានទីមួយ កុំស្មានដោយភ្នែកទទេ! ទាញ APK ទម្លាក់ចូល Android Studio Build Analyzer ឬវាយ Command `flutter build apk --analyze-size` ដើម្បីស្កេន X-Ray រកឃើញអ្នកលេប Megabyte ពិត!",
        "subtitle": "ស្កេន X-Ray មុនកែ: ប្រើ Build Analyzer ឬ `--analyze-size` មើល MB ពិត!",
    },
    {
        "id": "03b_three_culprits",
        "chapter_idx": 2,
        "chapter_label": "03 X-Ray Dissection: What Is Inside 120MB?",
        "visual": "xr_apk_dissection",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "huh.mp3",
        "tts_text": "អូហូ! ស្កេនមើលទៅឃើញតែ ៣ មុខទេដែលធំជាងគេ៖ រូបភាព PNG ជាប់ 68 Megabyte, Native Libraries ក្នុង Folder `lib/` ចំនួន 34 Megabyte និង Font ខ្មែរច្រើនទម្ងន់ 12 Megabyte!",
        "subtitle": "៣ ចំណុចធំបំផុតក្នុង 120MB: PNG Assets (68MB), Native `.so` (34MB) & Fonts (12MB)!",
    },
    {
        "id": "03c_no_debug_apk",
        "chapter_idx": 2,
        "chapter_label": "03 X-Ray Dissection: What Is Inside 120MB?",
        "visual": "xr_apk_dissection",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "oh-no.mp3",
        "tts_text": "ហើយកំហុសកំប្លែងបំផុតគឺ Dev ខ្លះបាញ់ APK Debug ទៅឲ្យភ្ញៀវតេស្ត ដែលមានទំហំធំជាង Release 3 ដងដោយសារ Debug Symbols និង Uncompiled Engine!",
        "subtitle": "Warning: កុំវាស់ទំហំពី Debug APK (ធំ 3 ដង!) — ត្រូវវាស់ Release Download Size!",
    },

    # ───────────────────────── SCENE 04: ASSETS, WEBP & FONTS ─────────────────────────
    {
        "id": "04a_png_to_webp",
        "chapter_idx": 3,
        "chapter_label": "04 Diet #1: WebP Images, SVGs & Lottie",
        "visual": "xr_assets_webp_fonts",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "កាប់ដុំទីមួយគឺរូបភាព! ដូររូប PNG ធំៗទាំងអស់ទៅជា Lossy WebP នៅគុណភាព 85 ភាគរយ — រូបមើលភ្នែកទទេស្អាតដូចដើម ប៉ុន្តែទំហំស្រកពី 68 Megabyte ចុះមកសល់ត្រឹម 12 Megabyte!",
        "subtitle": "PNG -> WebP (85% Quality): ច្បាស់ដូចដើម តែបង្រួមពី 68MB ចុះត្រឹម 12MB (-82%)!",
    },
    {
        "id": "04b_svg_cdn",
        "chapter_idx": 3,
        "chapter_label": "04 Diet #1: WebP Images, SVGs & Lottie",
        "visual": "xr_assets_webp_fonts",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ចុះ Icon 1x, 2x, 3x និង Video Intro ក្នុង Assets វិញបង? យើងដូរ Icons ទៅជា Vector SVG តែ 1 ដុំ ហើយបង្ហោះរូប Banner និង Video ធំៗទៅលើ Cloud CDN ជំនួសការញាត់ចូល APK!",
        "subtitle": "Vector SVG ជំនួស 2x/3x PNG + រុញ Banner/GIF/Lottie ធំៗទៅ Cloud CDN!",
    },
    {
        "id": "04c_font_subset",
        "chapter_idx": 3,
        "chapter_label": "04 Diet #1: WebP Images, SVGs & Lottie",
        "visual": "xr_assets_webp_fonts",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "Font ខ្មែរ និង Font អក្សរច្រើនទម្ងន់ដូចជា Thin, Light, ExtraBold៖ ទុកតែ Regular និង Bold បានហើយ ហើយបើអាចប្រើ `fonttools` Subset កាត់តួអក្សរដែលមិនប្រើចោល ទំហំស្រក 80 ភាគរយ!",
        "subtitle": "Font Diet: ទុកតែ Regular & Bold + Subset Glyphs ឬដាក់ Google Fonts Dynamic Cache!",
    },

    # ───────────────────────── SCENE 05: AAB & ABI SPLITS ─────────────────────────
    {
        "id": "05a_fat_apk_problem",
        "chapter_idx": 4,
        "chapter_label": "05 Diet #2: AAB Dynamic Delivery & ABI Splits",
        "visual": "xr_aab_abi_splits",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "emotional-damage.mp3",
        "tts_text": "ហេតុអ្វី Folder `lib/` មានទំហំដល់ 34 Megabyte? ព្រោះ Universal APK តែមួយដុំខ្ចប់ Engine ទាំង ៣ ស្ថាបត្យកម្មគឺ `arm64-v8a`, `armeabi-v7a` និង `x86_64` ចូលទូរស័ព្ទភ្ញៀវទាំងអស់!",
        "subtitle": "Fat APK Trap: ខ្ចប់ CPU Engine ទាំង 3 (`arm64`, `armeabi`, `x86_64`) ចូលទូរស័ព្ទតែ 1!",
    },
    {
        "id": "05b_aab_solution",
        "chapter_idx": 4,
        "chapter_label": "05 Diet #2: AAB Dynamic Delivery & ABI Splits",
        "visual": "xr_aab_abi_splits",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ពេលបោះឡើង Google Play ត្រូវ Build ជា Android App Bundle (`.aab`)! Play Store នឹងដឹកជញ្ជូនតែ Code សម្រាប់ CPU និងអេក្រង់ទូរស័ព្ទភ្ញៀវនោះ កាត់បន្ថយបាន 20 ទៅ 30 Megabyte ភ្លាម!",
        "subtitle": "Android App Bundle (`.aab`): Play Store ផ្ញើតែ ABI & Density ត្រូវនឹងទូរស័ព្ទ (-25MB)!",
    },
    {
        "id": "05c_split_per_abi",
        "chapter_idx": 4,
        "chapter_label": "05 Diet #2: AAB Dynamic Delivery & ABI Splits",
        "visual": "xr_aab_abi_splits",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ឯពេលចែកភ្ញៀវ Sideload ផ្ទាល់ក្រៅ Play Store ត្រូវប្រើ Flag `--split-per-abi` លើ Flutter ឬ `splits.abi` ក្នុង Gradle ដើម្បីចែក APK តូចស្ដើងសម្រាប់ទូរស័ព្ទ `arm64-v8a`!",
        "subtitle": "Direct APK Share: បើក `--split-per-abi` ឲ្យ APK 64-bit តូចជាងមុន 2 ដង!",
    },

    # ───────────────────────── SCENE 06: R8, PROGUARD & TREE-SHAKING ─────────────────────────
    {
        "id": "06a_r8_shrink",
        "chapter_idx": 5,
        "chapter_label": "06 Diet #3: R8 Shrinking, Hermes & Tree-Shaking",
        "visual": "xr_r8_treeshake",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "លើ Android កុំភ្លេចបើក `minifyEnabled = true` និង `shrinkResources = true` ក្នុង Gradle ដើម្បីឲ្យ Compiler R8 លុប Class, Method និង Resource ខ្មោចដែល Libraries រាប់សិបខ្ចប់មកតែមិនប្រើ!",
        "subtitle": "Android R8 Shrinking: បើក `minifyEnabled` & `shrinkResources` លុប Code + Res ឥតប្រើ!",
    },
    {
        "id": "06b_icon_treeshake",
        "chapter_idx": 5,
        "chapter_label": "06 Diet #3: R8 Shrinking, Hermes & Tree-Shaking",
        "visual": "xr_r8_treeshake",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "លើ Flutter ត្រូវប្រាកដថា Icon Tree-Shaker ដើរ និងបើក `--split-debug-info` ដើម្បីបំបែក Debugging Symbols ចេញពី APK ទុក Upload ទៅ Sentry ឬ Crashlytics ដាច់ដោយឡែក!",
        "subtitle": "Flutter Pro Flags: Icon Tree-Shake + `--split-debug-info` + `--obfuscate`!",
    },
    {
        "id": "06c_rn_hermes_ios",
        "chapter_idx": 5,
        "chapter_label": "06 Diet #3: R8 Shrinking, Hermes & Tree-Shaking",
        "visual": "xr_r8_treeshake",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ឯ React Native ត្រូវបើក Hermes Engine (Bytecode តូច & លឿន) និងលើ iOS ត្រូវពិនិត្យ On-Demand Resources និងកុំ Build `arm64` Duplicate Dynamic Frameworks ច្រើន!",
        "subtitle": "RN & iOS: បើក Hermes Bytecode + កាត់ Dynamic Frameworks ស្ទួនក្នុង iOS `.ipa`!",
    },

    # ───────────────────────── SCENE 07: COLD START ANATOMY (WHY 5 SECONDS?) ─────────────────────────
    {
        "id": "07a_splash_freeze",
        "chapter_idx": 6,
        "chapter_label": "07 Cold-Start X-Ray: Why Opening Takes 5 Seconds",
        "visual": "xr_cold_start_anatomy",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.65,
        "sfx": "thinking-theme.mp3",
        "tts_text": "បង! ចុះឥឡូវ APK ចុះសល់ 38 Megabyte ហើយ តែហេតុអ្វីចុចបើក App ដំបូងនៅតែគាំងលើផ្ទាំងពណ៌ស ៤ ទៅ ៥ វិនាទីទើបលោតដល់ Home Screen?",
        "subtitle": "APK តូចហើយ តែពេលចុចបើក App នៅតែគាំង White Screen 4–5 វិនាទី?!",
    },
    {
        "id": "07b_await_chain",
        "chapter_idx": 6,
        "chapter_label": "07 Cold-Start X-Ray: Why Opening Takes 5 Seconds",
        "visual": "xr_cold_start_anatomy",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ព្រោះនៅក្នុង `main()` ឬ `Application.onCreate()` អ្នកដាក់ `await` តគ្នាដូចរទេះភ្លើង៖ ចាំ Firebase Init, ចាំបើក DB, ចាំទាញ Remote Config និងចាំ Call API User Profile មុន `runApp()`!",
        "subtitle": "Main-Thread Traffic Jam: `await` Firebase, DB, RemoteConfig & API តគ្នាមុន Render UI!",
    },
    {
        "id": "07c_huge_first_frame",
        "chapter_idx": 6,
        "chapter_label": "07 Cold-Start X-Ray: Why Opening Takes 5 Seconds",
        "visual": "xr_cold_start_anatomy",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "ម្យ៉ាងទៀត Android DEX Loading ឬ Pre-compiling Shader លើ Frame ដំបូងត្រូវការ CPU ច្រើន ប្រសិនបើ Home Screen គូរ Widget រាប់រយស្មុគស្មាញភ្លាមៗពេល App បើក!",
        "subtitle": "Shader / JS Parse + Heavy First Frame: គូរ Skeleton សាមញ្ញជំនួសការគូរ Home ធ្ងន់ទាំងដុំ!",
    },

    # ───────────────────────── SCENE 08: CUT COLD START IN HALF ─────────────────────────
    {
        "id": "08a_parallel_boot",
        "chapter_idx": 7,
        "chapter_label": "08 Cold-Start Speedup: 3 Engineering Fixes",
        "visual": "xr_cold_start_fixes",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "វិធីកាត់បន្ថយ Cold-Start 50 ភាគរយ៖ ទីមួយ រុញ SDK ដែលមិនចាំបាច់ភ្លាមៗដូច Analytics, Ads និង Push Init ទៅហៅក្រោយ Frame ដំបូង Render រួច ឬប្រើ `Future.wait()` បាញ់ព្រមគ្នា!",
        "subtitle": "Speed Fix #1: Defer Non-Critical SDKs (Analytics/Ads) + `Future.wait()` Parallel Init!",
    },
    {
        "id": "08b_native_splash_cache",
        "chapter_idx": 7,
        "chapter_label": "08 Cold-Start Speedup: 3 Engineering Fixes",
        "visual": "xr_cold_start_fixes",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ទីពីរ ប្រើ Native Splash Screen (`SplashScreen API` / LaunchStoryboard) ហើយបើក Home មកបង្ហាញ Cache ចាស់ក្នុង 0.3 វិនាទីភ្លាម មុន API ថ្មីទាញមកដល់!",
        "subtitle": "Speed Fix #2: Native Splash + Local Cache First (User ឃើញ Data ក្នុង 0.3s!)",
    },
    {
        "id": "08c_baseline_hermes",
        "chapter_idx": 7,
        "chapter_label": "08 Cold-Start Speedup: 3 Engineering Fixes",
        "visual": "xr_cold_start_fixes",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបី ប្រើ Android Baseline Profiles (AOT Pre-compile ផ្លូវ Startup សំខាន់ៗ), Flutter Impeller Engine និង Hermes Bytecode លើ React Native កាត់ Startup ចុះ 30 ទៅ 50 ភាគរយ!",
        "subtitle": "Speed Fix #3: Android Baseline Profiles + Flutter Impeller + RN Hermes = បើកលឿន 2X!",
    },

    # ───────────────────────── SCENE 09: RELEASE SLIM CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Production Size & Startup Checklist",
        "visual": "xr_release_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "Checklist ទាំង 4 មុនចេញ Release! ទីមួយ៖ ស្កេន APK/IPA Size ដោយ Build Analyzer ហើយដូរ PNG ទៅ WebP 85 ភាគរយ និងប្រើ SVG!",
        "subtitle": "Lab #01: Scan `--analyze-size` + Convert PNG -> WebP (85%) & Vector SVGs!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Production Size & Startup Checklist",
        "visual": "xr_release_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ Upload Play Store ជា `.aab` និងបើក `minifyEnabled`, `shrinkResources` បូក `--split-debug-info`!",
        "subtitle": "Lab #02: Ship `.aab` + R8 `minifyEnabled` / `shrinkResources` + Split Symbols!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Production Size & Startup Checklist",
        "visual": "xr_release_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ដកការ `await` SDK រាប់សិបចេញពី `main()` — បើក Home Cache ភ្លាម ហើយទើប Lazy Init តាមក្រោយ!",
        "subtitle": "Lab #03: Strip Blocking `await` ពី `main()` + Render Cached Home Immediately!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Production Size & Startup Checklist",
        "visual": "xr_release_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ វាស់ Cold-Start Time ពិតលើទូរស័ព្ទ Android តម្លៃ 100 ដុល្លារ ដោយប្រើ Macrobenchmark ឬ Perfetto Trace!",
        "subtitle": "Lab #04: Measure Cold-Start លើ Android $100 Real Device ដោយ Perfetto / Profile Mode!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #17 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 17",
        "visual": "xr_outro_next17",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "បង្រួម App តូច 60 ភាគរយ & បើកលឿនទ្វេដង ជួយបង្កើនអត្រា Install នៅកម្ពុជាបានយ៉ាងច្រើន! កុំភ្លេច Save និង Share វីដេអូ X-Ray Lab នេះទៅឲ្យក្រុម Dev របស់អ្នក!",
        "subtitle": "App តូច + បើកលឿន = មនុស្ស Install ច្រើន & មិនលុប App! Save & Share Tech Time!",
    },
    {
        "id": "10b_next_topic17",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 17",
        "visual": "xr_outro_next17",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 17៖ ឈប់ Build APK ដោយដៃលើ Laptop ទៀត! មករៀបប្រព័ន្ធ Mobile CI/CD ស្វ័យប្រវត្តិជាមួយ GitHub Actions និង Fastlane ក្នុង Editorial Telemetry Studio ជួបគ្នាភាគ 17!",
        "subtitle": "ភាគបន្ទាប់ EP 17: Mobile CI/CD — GitHub Actions & Fastlane (Editorial Telemetry Edition)!",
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


def synth_xray_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    122 BPM D-Minor / F-Major Clinical Electro-Pulse Lab Song:
    - Sleek laboratory synth pads (Dm7 -> BbMaj7 -> F -> Csus4)
    - Crisp glass-bell arpeggio pulses + punchy sub bass + precision hi-hat ticks
    - Normalized to 0.19 RMS for unmistakably audible, sleek X-Ray Lab energy
    """
    print(f"[BGM] Synthesizing 122 BPM Clinical Electro-Pulse Lab Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 122.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Dm7 -> BbMaj7 -> FMaj7 -> Csus4
    chords = [
        (146.83, 174.61, 220.00, 261.63),
        (116.54, 174.61, 220.00, 293.66),
        (174.61, 220.00, 261.63, 329.63),
        (130.81, 174.61, 196.00, 261.63),
    ]
    bass_notes = [73.42, 58.27, 87.31, 65.41]
    bell_hooks = [
        [(0.0, 587.33), (0.75, 698.46), (1.5, 880.00), (2.5, 698.46), (3.25, 587.33)],
        [(0.0, 587.33), (0.5, 698.46), (1.5, 783.99), (2.5, 698.46)],
        [(0.0, 659.25), (0.75, 698.46), (1.5, 880.00), (2.75, 783.99)],
        [(0.0, 523.25), (1.0, 587.33), (2.0, 698.46), (3.0, 783.99)],
    ]

    rng = np.random.default_rng(16016)
    kn = int(0.15 * sr)
    kt = np.linspace(0, 0.15, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (115 * np.exp(-kt * 26) + 46) * kt) * np.exp(-kt * 15)

    sn = int(0.075 * sr)
    st = np.linspace(0, 0.075, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=14)
    snare = (0.11 * sn_n + 0.08 * np.sin(2 * np.pi * 240 * st)) * np.exp(-st * 30)

    hn = int(0.024 * sr)
    ht = np.linspace(0, 0.024, hn, dtype=np.float32)
    hat = 0.045 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4)) * np.exp(-ht * 80)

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
        pad_env = _env(b_len, 0.05, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.082 * np.sin(2 * np.pi * freq * t) + 0.022 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.5)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Clinical glass-arp sixteenth/eighth steps
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.18 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            arp = (0.054 * np.sin(2 * np.pi * pf * tp) + 0.018 * np.sin(2 * np.pi * pf * 3.0 * tp) * np.exp(-tp * 26.0)) * np.exp(-tp * 14.0) * _env(pl, 0.002, 0.035, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += arp * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += arp * pan_a

        # Tight sub bass pulse
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.0, 1.0), (2.0, 1.189), (3.0, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.45 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.045 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 3.0) * _env(bl, 0.008, 0.08, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Telemetry bell melody
        for step_b, mf in bell_hooks[b % len(bell_hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.52 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.082 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.0) + 0.020 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 24.0)) * _env(ml, 0.003, 0.07, sr)
            bgm[ms0 : ms0 + ml, 0] += mw * 0.46
            bgm[ms0 : ms0 + ml, 1] += mw * 0.54

        for k_b in (0.0, 2.0, 2.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for s_b in (1.0, 3.0):
            ss0 = b0 + int(round(s_b * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += snare[:sl] * 0.90
                bgm[ss0 : ss0 + sl, 1] += snare[:sl] * 1.10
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

    bgm = synth_xray_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 16 — Shrink 120MB APK/IPA 60% & Cut Cold-Start Time in Half",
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

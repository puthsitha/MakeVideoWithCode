"""
YouTube Season 2 Topic #11 — Crime-Board Forensics Edition
Production Crash Debugging: Firebase Crashlytics & Sentry
- Dual-Host Khmer VO (`aba_male.wav` Senior Detective + `Neay_Kroeun_Pity_male.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 98 BPM D-Minor Noir Forensics BGM (`0.19 RMS`, `0.36` gain, `0.55` ducking floor)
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
    "senior": ROOT_DIR / "assets/voices/stories/aba_male.wav",
    "junior": ROOT_DIR / "assets/voices/fun/Neay_Kroeun_Pity_male.wav",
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
        "id": "01a_cold_panic",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Production Crash",
        "visual": "cb_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "បងធំអើយ! ជួយខ្ញុំផង! ម៉ោងដប់យប់ហើយ User រាប់រយនាក់កំពុងខឹងបិទ App អត់កើតទេ! តែលើ Simulator កុំព្យូទ័រខ្ញុំវិញ វាដើរស្រួលអត់មាន Error សូម្បីមួយបន្ទាត់!",
        "subtitle": "លើ Simulator ដើរស្រួល! តែលើទូរស័ព្ទភ្ញៀវ 10,000 គ្រឿងស្រាប់តែ Crash ពេញ!",
    },
    {
        "id": "01b_cold_hook",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Production Crash",
        "visual": "cb_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "emotional-damage.mp3",
        "tts_text": "ស្ងប់ស្ងាត់សិនអាប្អូន! អាការៈ 'ដើរលើម៉ាស៊ីនយើង តែងាប់លើទូរស័ព្ទភ្ញៀវ' គឺជាសុបិន្តអាក្រក់ធំបំផុតរបស់ Mobile Dev! ថ្ងៃនេះយើងនឹងបើកសំណុំរឿងស៊ើបអង្កេតរកឃើញគ្រប់ Crash ក្នុងពេល 10 នាទី!",
        "subtitle": "'ដើរលើម៉ាស៊ីនយើង តែងាប់លើទូរស័ព្ទភ្ញៀវ' -> វិធីចាប់ឃាតករ Crash ក្នុង 10 នាទី!",
    },

    # ───────────────────────── SCENE 02: CASE #011 TITLE BOARD ─────────────────────────
    {
        "id": "02a_case_open",
        "chapter_idx": 1,
        "chapter_label": "02 Case #011: Crime-Board Forensics",
        "visual": "cb_case_title",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 11! សំណុំរឿងទី 011៖ Production Crash Debugging ដោយប្រើ Firebase Crashlytics និង Sentry សម្រាប់ Flutter, React Native, iOS និង Android!",
        "subtitle": "Season 2 EP 11 (Case #011): Production Crash Debugging — Crashlytics & Sentry!",
    },
    {
        "id": "02b_case_goal",
        "chapter_idx": 1,
        "chapter_label": "02 Case #011: Crime-Board Forensics",
        "visual": "cb_case_title",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "capture_sound.mp3",
        "tts_text": "ដល់ពេលឈប់ទាយងងឹតងងល់ទៀតហើយ! ចប់វីដេអូនេះ ប្អូនៗនឹងចេះអាន Stack Trace ពិត បកលេខកូដសម្ងាត់ និងតាមដានដានជើង User មុនពេល App Crash!",
        "subtitle": "ឈប់ទាយ! រៀនអាន Stack Trace, Symbolication & Breadcrumbs ដូចអ្នកស៊ើបអង្កេត!",
    },

    # ───────────────────────── SCENE 03: WHY "WORKS ON MY MACHINE" FAILS ─────────────────────────
    {
        "id": "03a_oem_frag",
        "chapter_idx": 2,
        "chapter_label": "03 Why 'Works on My Machine' Fails",
        "visual": "cb_why_fails",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.75,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ជំពូកទីមួយ៖ ហេតុអ្វីទូរស័ព្ទយើងដើរស្រួល តែទូរស័ព្ទភ្ញៀវ Crash? ទីមួយគឺ OEM និង OS ខុសគ្នា! នៅកម្ពុជា User ប្រើទូរស័ព្ទ Xiaomi, Oppo, Vivo និង Samsung ច្រើនម៉ូដែល ដែលកាត់ដំណើរការ Background App ខ្លាំងណាស់!",
        "subtitle": "1. OEM Fragmentation: Oppo / Vivo / Xiaomi កាត់ Background Process ខុស Simulator!",
    },
    {
        "id": "03b_low_ram",
        "chapter_idx": 2,
        "chapter_label": "03 Why 'Works on My Machine' Fails",
        "visual": "cb_why_fails",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "awkward-silence-crickets-chirping.mp3",
        "tts_text": "ពិតមែនបង! Simulator របស់ខ្ញុំមាន RAM ដល់ 16 ជីហ្គាបៃ ឯទូរស័ព្ទភ្ញៀវខ្លះសល់ RAM តែ 3 ជីហ្គាបៃ! ពេលបើកកាមេរ៉ា ឬបើក App ធនាគារមួយភ្លែត OS បាញ់សម្លាប់ Memory App យើងភ្លាម!",
        "subtitle": "2. Low-RAM Reality: Dev 16GB RAM vs ភ្ញៀវ 3GB RAM -> OS សម្លាប់ Memory ភ្លាម!",
    },
    {
        "id": "03c_bad_4g",
        "chapter_idx": 2,
        "chapter_label": "03 Why 'Works on My Machine' Fails",
        "visual": "cb_why_fails",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ទីបីគឺបណ្តាញ 4G ដាច់ៗ និងទិន្នន័យ API ចម្លែកៗ! នៅកន្លែងការងារ Wi-Fi លឿនស្មើ តែពេលភ្ញៀវជិះតាមផ្លូវ Network Timeout ត្រឡប់ Null មកវិញ ហើយបើយើងមិនបានការពារ App ផ្ទុះ Crash ភ្លាម!",
        "subtitle": "3. Flaky 4G & Bad Payloads: នៅតាមផ្លូវ API Timeout / Return Null -> Crash!",
    },

    # ───────────────────────── SCENE 04: CRASHLYTICS VS SENTRY BOARD ─────────────────────────
    {
        "id": "04a_two_tools",
        "chapter_idx": 3,
        "chapter_label": "04 Evidence Board: Crashlytics vs Sentry",
        "visual": "cb_compare_board",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.75,
        "sfx": "click.mp3",
        "tts_text": "អ៊ីចឹងដើម្បីចាប់ Crash លើទូរស័ព្ទភ្ញៀវទាំងអស់នោះ តើត្រូវប្រើ Firebase Crashlytics ឬ Sentry ល្អជាងបង?",
        "subtitle": "Firebase Crashlytics vs Sentry — តើមួយណាជាឧបករណ៍ស៊ើបអង្កេតល្អជាង?",
    },
    {
        "id": "04b_crashlytics",
        "chapter_idx": 3,
        "chapter_label": "04 Evidence Board: Crashlytics vs Sentry",
        "visual": "cb_compare_board",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "among-us-reveal-sound.mp3",
        "tts_text": "Firebase Crashlytics គឺល្អដាច់សម្រាប់ Native iOS, Android និង Flutter ព្រោះវាឥតគិតថ្លៃ 100 ភាគរយ! វាចាប់ Native C++ ឬ NDK Crash បានលឿន ហើយផ្ញើ Velocity Alert មក Telegram ភ្លាមពេលមានកំណែថ្មី Crash ច្រើន!",
        "subtitle": "Firebase Crashlytics: ឥតគិតថ្លៃ 100%, Native NDK/iOS Deep Capture + Velocity Alerts!",
    },
    {
        "id": "04c_sentry",
        "chapter_idx": 3,
        "chapter_label": "04 Evidence Board: Crashlytics vs Sentry",
        "visual": "cb_compare_board",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ចំណែក Sentry វិញគឺដូចកាមេរ៉ាសុវត្ថិភាព! វាខ្លាំងបំផុតលើ React Native និង Flutter ដោយកត់ត្រា Breadcrumbs, HTTP Request យឺតៗ, Session Replay ថតអេក្រង់មុន Crash និង Crash-Free Session Rate!",
        "subtitle": "Sentry: ខ្លាំងលើ RN & Flutter — Network Tracing, Breadcrumbs & Session Replay!",
    },
    {
        "id": "04d_verdict",
        "chapter_idx": 3,
        "chapter_label": "04 Evidence Board: Crashlytics vs Sentry",
        "visual": "cb_compare_board",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "យល់ហើយបង! បើ Startup ឬ Flutter ធម្មតា ចាប់ផ្តើមជាមួយ Crashlytics ឥតគិតថ្លៃ! តែបើប្រើ React Native ឬ App E-Commerce និង Fintech ត្រូវការតាមដានដល់ Backend API ប្រើ Sentry ឈ្នះដាច់!",
        "subtitle": "ច្បាប់ជ្រើស: Startup / Native -> Crashlytics Free | RN / Fintech + API Trace -> Sentry!",
    },

    # ───────────────────────── SCENE 05: EVIDENCE #1 OBFUSCATION ─────────────────────────
    {
        "id": "05a_garbled_trace",
        "chapter_idx": 4,
        "chapter_label": "05 Evidence #1: Debug Symbols (ProGuard/dSYM)",
        "visual": "cb_symbols_evidence",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.75,
        "sfx": "oh-no.mp3",
        "tts_text": "បងមើល Stack Trace នេះហ្ន៎! ខ្ញុំដំឡើង Crashlytics រួចហើយ តែពេលវាលោត Error មក ឃើញតែអក្សរ 'a.b.c Unknown Source' ឬ 'libapp.so + 0x482f1' អានអត់ដឹងថា Crash ត្រង់ File ណាសោះ!",
        "subtitle": "បញ្ហាធំ: ឃើញតែ 'a.b.c(Unknown Source)' ឬ 'libapp.so + 0x482f1' អានមិនយល់!",
    },
    {
        "id": "05b_symbol_upload",
        "chapter_idx": 4,
        "chapter_label": "05 Evidence #1: Debug Symbols (ProGuard/dSYM)",
        "visual": "cb_symbols_evidence",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "keyboard.mp3",
        "tts_text": "ព្រោះពេលយើង Build Release App មានការបង្រួម និងលាក់ឈ្មោះកូដ! បើយើងមិន Upload File បកប្រែកូដទេ Crashlytics ឬ Sentry មើលឃើញតែលេខម៉ាស៊ីន!",
        "subtitle": "មូលហេតុ: Release Build ធ្វើ Obfuscation -> ត្រូវ Auto-Upload Symbol Files ដាច់ខាត!",
    },
    {
        "id": "05c_exact_cmds",
        "chapter_idx": 4,
        "chapter_label": "05 Evidence #1: Debug Symbols (ProGuard/dSYM)",
        "visual": "cb_symbols_evidence",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ដំណោះស្រាយ៖ Android ត្រូវ Upload ProGuard R8 mapping.txt ស្វ័យប្រវត្តិតាម Gradle Plugin, iOS ត្រូវ Upload dSYM ក្នុង Xcode Build Phase និង Flutter ត្រូវបញ្ជូន split-debug-info តាម Firebase CLI ឬ Sentry CLI!",
        "subtitle": "Android: R8 mapping.txt | iOS: dSYM auto-upload | Flutter: upload-symbols CLI!",
    },

    # ───────────────────────── SCENE 06: EVIDENCE #2 BREADCRUMBS & CONTEXT ─────────────────────────
    {
        "id": "06a_blind_trace",
        "chapter_idx": 5,
        "chapter_label": "06 Evidence #2: Breadcrumbs & Custom Keys",
        "visual": "cb_breadcrumbs_evidence",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.75,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ភស្តុតាងទីពីរ៖ បើឃើញតែបន្ទាត់កូដ Crash តែមិនដឹងថាភ្ញៀវចុចអ្វីខ្លះមុននោះ អ្នកនៅតែពិបាករក Bug! យើងត្រូវការ 'នំប៉័ងដានជើង' ឬ Breadcrumbs!",
        "subtitle": "Stack Trace តែឯងមិនគ្រប់ទេ! ត្រូវការ 'Breadcrumbs' (ដានជើងមុនពេល Crash)!",
    },
    {
        "id": "06b_breadcrumb_trail",
        "chapter_idx": 5,
        "chapter_label": "06 Evidence #2: Breadcrumbs & Custom Keys",
        "visual": "cb_breadcrumbs_evidence",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "click.mp3",
        "tts_text": "អូ! បានន័យថា យើងកត់ទុកជាជំហានដូចជា៖ ម៉ោង 10:01 User បើកអេក្រង់ Cart, ម៉ោង 10:02 ហៅ API Checkout, ទទួលកូដ 200, រួចម៉ោង 10:03 ចុច KHQR ហើយ OS បិទ App មួយភ្លែត!",
        "subtitle": "Breadcrumbs: Cart -> API Checkout 200 -> ចុច KHQR -> App Resumed -> Crash!",
    },
    {
        "id": "06c_custom_keys",
        "chapter_idx": 5,
        "chapter_label": "06 Evidence #2: Breadcrumbs & Custom Keys",
        "visual": "cb_breadcrumbs_evidence",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "capture_sound.mp3",
        "tts_text": "ត្រឹមត្រូវ! បូកបន្ថែម setUserId ដោយលេខ ID សម្ងាត់ កុំដាក់លេខទូរស័ព្ទ ឬ Password! ហើយបញ្ចូល Custom Keys ដូចជា payment_method, network_type និង build_flavor ដើម្បីត្រងរក Crash ក្នុងមួយប៉ប្រិចភ្នែក!",
        "subtitle": "Custom Keys (payment_method, app_env, device_ram) + Hashed UserID (ហាមដាក់ PII!)",
    },

    # ───────────────────────── SCENE 07: EVIDENCE #3 NON-FATAL & ANR ─────────────────────────
    {
        "id": "07a_silent_bugs",
        "chapter_idx": 6,
        "chapter_label": "07 Evidence #3: Non-Fatal Errors & ANR",
        "visual": "cb_nonfatal_anr",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.75,
        "sfx": "shocked-sound.mp3",
        "tts_text": "ចុះបើ App មិនបានបិទ Crash ទេ តែភ្ញៀវចុចប៊ូតុងបង់ប្រាក់ KHQR ហើយស្ងាត់ឈឹង ព្រោះកូដ try-catch លេប Error បាត់? អាហ្នឹងធ្វើម៉េចដឹងបង?",
        "subtitle": "ឃាតករលាក់ខ្លួន: try { ... } catch (e) { // ស្ងាត់ឈឹង! } — បង់លុយមិនចេញ តែអត់ Crash!",
    },
    {
        "id": "07b_record_error",
        "chapter_idx": 6,
        "chapter_label": "07 Evidence #3: Non-Fatal Errors & ANR",
        "visual": "cb_nonfatal_anr",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "siren.mp3",
        "tts_text": "កុំសរសេរ catch ទទេឲ្យសោះ! ត្រូវហៅ recordError ឬ Sentry captureException គ្រប់កន្លែងសំខាន់ៗដូចជា Payment, Login និង JSON Parsing! នោះ Crashlytics នឹងរាយការណ៍ជា Non-Fatal Error ទាំងអស់!",
        "subtitle": "ដំណោះស្រាយ: ដាក់ recordError() / Sentry.captureException() ក្នុង catch block សំខាន់ៗ!",
    },
    {
        "id": "07c_anr_watch",
        "chapter_idx": 6,
        "chapter_label": "07 Evidence #3: Non-Fatal Errors & ANR",
        "visual": "cb_nonfatal_anr",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "click.mp3",
        "tts_text": "មួយទៀតគឺ ANR លើ Android និង App Hang លើ iOS! ពេល UI Thread គាំងលើស 5 វិនាទី Google Play ទម្លាក់ពិន្ទុ App ភ្លាម! បើក ANR Watchdog លើ Crashlytics ឬ Sentry ដើម្បីចាប់មុខ Function ដែលធ្វើឲ្យគាំង!",
        "subtitle": "ចាប់ ANR (Android >5s freeze) & App Hang (iOS) កុំឲ្យ Google Play ទម្លាក់ Rank!",
    },

    # ───────────────────────── SCENE 08: REAL CASE WALKTHROUGH ─────────────────────────
    {
        "id": "08a_case_report",
        "chapter_idx": 7,
        "chapter_label": "08 Live Forensics: Real Checkout Crash",
        "visual": "cb_real_case",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.75,
        "sfx": "whatsapp-notification.mp3",
        "tts_text": "តោះបង! សាកបើកមើលករណី Crash យប់មិញមើល! App យើងផ្ទុះ NullPointerException នៅបន្ទាត់ 142 នៃ CheckoutScreen លើ Oppo A16 និង Vivo RAM 3GB ចំនួន 420 នាក់!",
        "subtitle": "Live Case: CheckoutScreen.kt:142 ផ្ទុះ NullPointerException លើ Android 3GB RAM!",
    },
    {
        "id": "08b_case_clue",
        "chapter_idx": 7,
        "chapter_label": "08 Live Forensics: Real Checkout Crash",
        "visual": "cb_real_case",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "thinking-theme.mp3",
        "tts_text": "មើលដានជើង Breadcrumbs ឃើញភ្លាម! ភ្ញៀវចុច 'បង់តាម App ធនាគារ' -> ទូរស័ព្ទស្វិចទៅ App ធនាគារ -> Android RAM 3GB សម្លាប់ Process App យើង -> ពេលត្រឡប់វិញ CartSingleton ក្លាយជា Null!",
        "subtitle": "ភស្តុតាង Breadcrumbs: Switch ទៅ Bank App -> OS Kill Process -> ត្រឡប់វិញ State Null!",
    },
    {
        "id": "08c_case_solved",
        "chapter_idx": 7,
        "chapter_label": "08 Live Forensics: Real Checkout Crash",
        "visual": "cb_real_case",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.30,
        "sfx": "children-yaysound.mp3",
        "tts_text": "បើគ្មាន Breadcrumbs អ្នករកបីថ្ងៃក៏មិនឃើញដែរ! ដល់ពេលឃើញដានជើងច្បាស់ យើងប្តូរពី RAM Singleton ទៅរក្សា Pending Order ID ក្នុង SQLite និង SavedStateHandle ត្រឹម 10 នាទី — ដោះស្រាយបាន 100 ភាគរយ!",
        "subtitle": "Case SOLVED ក្នុង 10 នាទី: រក្សា Order ID ក្នុង SQLite / SavedStateHandle ជំនួស RAM!",
    },

    # ───────────────────────── SCENE 09: PRODUCTION CRASH DEFENSE CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Production Crash Defense Checklist",
        "visual": "cb_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.75,
        "sfx": "click.mp3",
        "tts_text": "មុននឹងបិទសំណុំរឿង នេះគឺជា Checklist ការពារ Crash ទាំង 4 ចំណុចមុន Push ឡើង Store! ទីមួយ៖ Auto-Upload Symbol Files ទាំង R8 mapping, dSYM និង Flutter debug-info ក្នុង CI/CD រាល់ពេល Build!",
        "subtitle": "Checklist 1: Auto-Upload Symbols (mapping.txt / dSYM / debug-info) ក្នុង CI/CD!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Production Crash Defense Checklist",
        "visual": "cb_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ដាក់ Breadcrumbs គ្រប់ Screen ផ្លាស់ប្តូរ និង API សំខាន់ៗ បូក Custom Keys ដូចជា Payment Type និង OS Version — តែហាមដាក់ Password ឬលេខកាត!",
        "subtitle": "Checklist 2: Attach Breadcrumbs + Custom Keys (ហាមដាក់ PII / Password)!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Production Crash Defense Checklist",
        "visual": "cb_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ប្រើ recordError ឬ captureException លើគ្រប់ Payment, Login និង Parse Error ដើម្បីចាប់ Non-Fatal Error មុនភ្ញៀវរអ៊ូ!",
        "subtitle": "Checklist 3: Log Non-Fatal Errors លើ Payment, Auth & JSON Parse ទាំងអស់!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Production Crash Defense Checklist",
        "visual": "cb_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ ភ្ជាប់ Velocity Alert ចូល Telegram ឬ Slack! ពេល Crash-Free User Rate ធ្លាក់ក្រោម 99.5 ភាគរយ ដឹងភ្លាម និងអាចបញ្ឈប់ការ Rollout ទាន់ពេល!",
        "subtitle": "Checklist 4: ភ្ជាប់ Telegram/Slack Velocity Alert (< 99.5% Crash-Free -> ដឹងភ្លាម!)",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #12 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Case Solved & Next Episode (Topic #12)",
        "visual": "cb_outro",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "capture_sound.mp3",
        "tts_text": "សំណុំរឿងទី 011 ត្រូវបានដោះស្រាយរួចរាល់! សូមប្រើ Crashlytics ឬ Sentry ឲ្យក្លាយជាទម្លាប់ប្រចាំថ្ងៃ ដើម្បីឲ្យ App របស់អ្នកមានគុណភាពកម្រិត Senior Mobile Engineer!",
        "subtitle": "Case #011 SOLVED! ប្រើ Crashlytics / Sentry ជាទម្លាប់ដូច Senior Engineer!",
    },
    {
        "id": "10b_next_topic12",
        "chapter_idx": 9,
        "chapter_label": "10 Case Solved & Next Episode (Topic #12)",
        "visual": "cb_outro",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "cash-register.mp3",
        "tts_text": "កុំភ្លេច Subscribe និងបើកកណ្តឹងផង! ក្នុងភាគបន្ទាប់ ភាគទី 12៖ យើងនឹងឡើងក្តារខៀនបង្រៀន Mobile System Design ពី Junior ទៅ Senior — Caching, Pagination និង Offline-First ដូច App ធំៗ! ជួបគ្នាភាគបន្ទាប់!",
        "subtitle": "ភាគបន្ទាប់ EP 12: Mobile System Design (Caching, Pagination & Offline-First)!",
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
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(len(wav), int(idx[-1]) + pad)
    return wav[s0:s1]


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


# ───────────────────────── MYINSTANTS MEME SFX LOADER ─────────────────────────
_SFX_CACHE: Dict[str, np.ndarray] = {}


def load_myinstants_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Decode an asset from assets/sound_meme/<filename> via ffmpeg, cap at 1.9s, smooth fade-out, RMS=0.16."""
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

    # Trim leading digital silence so punch is frame-tight
    mag = np.max(np.abs(wav), axis=1)
    nz = np.where(mag > 0.004)[0]
    if len(nz) > 0 and nz[0] > 0:
        wav = wav[int(nz[0]):]

    # Smooth fade-in (5ms) & fade-out (90ms)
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


# ───────────────────────── NOIR FORENSICS DETECTIVE BGM SONG ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def synth_noir_crime_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    98 BPM D-Minor Noir Forensics Detective Investigation Score:
    - Moody Rhodes Dm9 -> BbMaj7 -> Gm7 -> A7sus4 chord bed
    - Ticking investigative clockwork eighth-note percussion & upright/sub bass pulse
    - Sparse noir vibraphone motif
    - Normalized to 0.19 RMS for clear audible atmosphere under ducked speech
    """
    print(f"[BGM] Synthesizing 98 BPM D-Minor Noir Forensics Score ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 98.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Dm9 -> BbMaj7 -> Gm7 -> A7sus4
    chords = [
        (146.83, 174.61, 220.00, 261.63, 329.63),
        (116.54, 146.83, 174.61, 220.00, 293.66),
        (196.00, 233.08, 293.66, 349.23),
        (220.00, 293.66, 329.63, 392.00),
    ]
    bass_notes = [73.42, 58.27, 98.00, 110.00]
    vibes = [
        [(0.0, 587.33), (1.5, 523.25), (2.5, 440.00), (3.5, 523.25)],
        [(0.0, 466.16), (1.0, 440.00), (2.25, 392.00), (3.25, 440.00)],
        [(0.0, 587.33), (1.0, 659.25), (2.0, 698.46), (3.25, 587.33)],
        [(0.0, 523.25), (1.5, 440.00), (2.75, 392.00)],
    ]

    rng = np.random.default_rng(11011)
    kn = int(0.18 * sr)
    kt = np.linspace(0, 0.18, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (96 * np.exp(-kt * 22) + 42) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=18)
    snare = (0.12 * sn_n + 0.08 * np.sin(2 * np.pi * 220 * st)) * np.exp(-st * 30)

    hn = int(0.032 * sr)
    ht = np.linspace(0, 0.032, hn, dtype=np.float32)
    hat = 0.048 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 72)

    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # Warm noir electric piano pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.06, 0.26, sr)
        for j, freq in enumerate(chord):
            det = 1.0 + 0.0018 * math.sin(j + 0.8)
            tone = 0.085 * np.sin(2 * np.pi * freq * t) + 0.028 * np.sin(2 * np.pi * freq * det * 2.0 * t) * np.exp(-t * 1.1)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Clockwork investigative plucked eighth-note pulse
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.24 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)]
            tick = 0.042 * np.sin(2 * np.pi * pf * tp) * np.exp(-tp * 12.0) * _env(pl, 0.004, 0.04, sr)
            pan_a = 0.36 if step_i % 2 == 0 else 0.64
            bgm[p0 : p0 + pl, 0] += tick * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += tick * pan_a

        # Deep noir upright/sub bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.498), (2.5, 1.0)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.85 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.17 * np.sin(2 * np.pi * bf * mult * tb) + 0.042 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.3) * _env(bl, 0.012, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Sparse noir vibraphone melody
        for step_b, vf in vibes[b % len(vibes)]:
            vs0 = b0 + int(round(step_b * beat * sr))
            vl = min(n - vs0, int(0.75 * sr))
            if vl <= 0:
                continue
            tv = np.arange(vl, dtype=np.float32) / sr
            trem = 0.85 + 0.15 * np.sin(2 * np.pi * 5.2 * tv)
            vm = (0.090 * np.sin(2 * np.pi * vf * tv) * np.exp(-tv * 3.8) + 0.022 * np.sin(2 * np.pi * vf * 2.0 * tv) * np.exp(-tv * 10.0)) * trem * _env(vl, 0.008, 0.12, sr)
            bgm[vs0 : vs0 + vl, 0] += vm * 0.45
            bgm[vs0 : vs0 + vl, 1] += vm * 0.55

        # Crisp ticking groove
        for k_b in (0.0, 2.25):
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
                g = 0.72 if h_i % 2 == 0 else 0.40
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
        # Land meme SFX right before/on cue onset so it elevates emotion without drowning Khmer speech
        fx0 = max(0, s0 - int(0.18 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, :] += sfx[: fx1 - fx0, :] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_noir_crime_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 11 — Production Crash Debugging: Firebase Crashlytics & Sentry",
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

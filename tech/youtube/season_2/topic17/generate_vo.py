"""
YouTube Season 2 Topic #17 — Editorial Broadcast Telemetry Edition
Mobile CI/CD: Stop Building APKs on Your Laptop (GitHub Actions & Fastlane!)
- Authoritative Broadcast Khmer VO (`aba_male.wav`) cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 116 BPM C-Major / A-Minor Editorial Broadcast Newsroom Groove Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "host": ROOT_DIR / "assets/voices/stories/aba_male.wav",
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
        "id": "01a_cold_laptop_fire",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Building Release APKs on Laptop?!",
        "visual": "ed_cold_open",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "ម៉ោង ១១ យប់ថ្ងៃសុក្រ៖ Boss ទារ App Update ភ្លាម តែ Laptop អ្នក Build ជាប់ 45 នាទី កង្ហាររោទ៍ដូចយន្តហោះ ហើយចុងក្រោយច្រឡំ Build យក Staging API URL បោះឡើង Store ពិត!",
        "subtitle": "ម៉ោង 11 យប់ Build លើ Laptop 45 នាទី -> ភ្លេចប្តូរ API URL ច្រឡំបាញ់ Staging ឡើង Production?!",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Building Release APKs on Laptop?!",
        "visual": "ed_cold_open",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.35,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ឈប់ Build APK និង IPA ដោយដៃលើ Laptop ទៀត! ថ្ងៃនេះក្នុងស្ទូឌីយ៉ូ Editorial Broadcast យើងនឹងរៀបប្រព័ន្ធ Mobile CI/CD ស្វ័យប្រវត្តិដោយ GitHub Actions និង Fastlane ចុច Push តែម្ដង Deploy ចំ Store 100 ភាគរយ!",
        "subtitle": "ឈប់ Manual Build! រៀប Mobile CI/CD (GitHub Actions + Fastlane): Push ភ្លាម ឡើង Store ស្វ័យប្រវត្តិ!",
    },

    # ───────────────────────── SCENE 02: EDITORIAL BROADCAST TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Editorial Broadcast: Mobile CI/CD Telemetry",
        "visual": "ed_title_broadcast",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 17៖ Mobile CI/CD កម្រិត Production សម្រាប់ Flutter, React Native, Kotlin Android និង Swift iOS ដោយចំណាយប្រាក់ 0 ដុល្លារនៅកម្រិត Startup!",
        "subtitle": "Season 2 EP 17: Mobile CI/CD កម្រិត Production (GitHub Actions, Fastlane & Codemagic)!",
    },
    {
        "id": "02b_title_speed",
        "chapter_idx": 1,
        "chapter_label": "02 Editorial Broadcast: Mobile CI/CD Telemetry",
        "visual": "ed_title_broadcast",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "បំបាត់កំហុសមនុស្ស 100 ភាគរយ ការពារ Keystore សម្ងាត់របស់ក្រុមហ៊ុន និងចំណេញពេល Dev ជាង 10 ម៉ោងរៀងរាល់សប្តាហ៍!",
        "subtitle": "Zero Human Error • ការពារ Keystore សម្ងាត់ • ចំណេញពេល Build & Deploy 10+ ម៉ោង/សប្ដាហ៍!",
    },

    # ───────────────────────── SCENE 03: MANUAL BUILD RISKS ─────────────────────────
    {
        "id": "03a_env_leak",
        "chapter_idx": 2,
        "chapter_label": "03 Why Manual Laptop Builds Fail Teams",
        "visual": "ed_manual_build_risks",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "oh-no.mp3",
        "tts_text": "ហានិភ័យទីមួយគឺ Local Dirty State៖ លើម៉ាស៊ីនអ្នកមាន Flutter SDK ផ្សេង ម៉ាស៊ីនមិត្តភក្តិមាន Xcode ផ្សេង ហើយភ្លេច Commit File ខ្លះ ឬច្រឡំដាក់ Dev Config ចូល Release!",
        "subtitle": "Risk #01 (Works on My Laptop): SDK ខុស Version & ច្រឡំយក Debug/Staging `.env` បោះឡើង Store!",
    },
    {
        "id": "03b_keystore_lost",
        "chapter_idx": 2,
        "chapter_label": "03 Why Manual Laptop Builds Fail Teams",
        "visual": "ed_manual_build_risks",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "emotional-damage.mp3",
        "tts_text": "ហានិភ័យទីពីរគឺ File Keystore ប្រគល់ដៃគ្នាតាម Telegram៖ បើ Junior លាលែងពីការងារ ឬ Laptop ខូច SSD ហើយបាត់ `upload-keystore.jks` គឺចប់ — Update App លើ Google Play មិនកើតទេ!",
        "subtitle": "Risk #02 (Shared `.jks` on Telegram): បាត់ Keystore ឬបែកធ្លាយ = Update App លែងបាន!",
    },
    {
        "id": "03c_mac_freeze",
        "chapter_idx": 2,
        "chapter_label": "03 Why Manual Laptop Builds Fail Teams",
        "visual": "ed_manual_build_risks",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "huh.mp3",
        "tts_text": "និងទីបី គឺខាតពេលជីវិត Dev៖ រាល់ពេល QA សុំ Build ថ្មីមួយត្រូវឈប់សរសេរ Code 40 នាទី អង្គុយចាំ Gradle ដំណើរការ និងអង្គុយរើស Archive ក្នុង Xcode!",
        "subtitle": "Risk #03 (40-Min Laptop Freeze): ឈប់ Code រាល់ពេល QA សុំតេស្ត — ខាតផលិតភាព Team!",
    },

    # ───────────────────────── SCENE 04: THE 4-STAGE CI/CD PIPELINE ─────────────────────────
    {
        "id": "04a_stage_pr_ci",
        "chapter_idx": 3,
        "chapter_label": "04 Anatomy of a Modern 4-Stage Mobile Pipeline",
        "visual": "ed_ci_pipeline_steps",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ប្រព័ន្ធ CI/CD ស្តង់ដារមាន ៤ ដំណាក់កាល! ទីមួយ On Pull Request៖ រាល់ពេល Dev បើក PR Cloud Server រត់ `flutter analyze`, ESLint, `format` និង Unit Test ដោយស្វ័យប្រវត្តិមុន Senior Review!",
        "subtitle": "Stage 01 (PR Gate): រត់ Lint, Format Check & Unit Tests ស្វ័យប្រវត្តិរាល់ Pull Request!",
    },
    {
        "id": "04b_stage_build_sign",
        "chapter_idx": 3,
        "chapter_label": "04 Anatomy of a Modern 4-Stage Mobile Pipeline",
        "visual": "ed_ci_pipeline_steps",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ Clean Cloud Build & Auto Sign៖ ពេល Merge ចូល Branch `main` ឬ Tag Version ថ្មី Server ទាញ Secrets មក Sign `.aab` និង `.ipa` ក្នុងបរិស្ថានស្អាត 100 ភាគរយ!",
        "subtitle": "Stage 02 (Clean Build + Sign): បង្កើត `.aab` & `.ipa` ស្អាតលើ Cloud + Sign ដោយ GitHub Secrets!",
    },
    {
        "id": "04c_stage_cd_notify",
        "chapter_idx": 3,
        "chapter_label": "04 Anatomy of a Modern 4-Stage Mobile Pipeline",
        "visual": "ed_ci_pipeline_steps",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបី Continuous Delivery + Telegram Alert៖ បញ្ជូនចូល TestFlight, Play Internal Testing ឬ Firebase App Distribution ហើយបាញ់ Link ចូល Group Telegram ក្រុមហ៊ុនដោយស្វ័យប្រវត្តិ!",
        "subtitle": "Stage 03 (CD + Alert): បោះចូល TestFlight / Play Internal & ផ្ញើសារចូល Telegram ភ្លាម!",
    },

    # ───────────────────────── SCENE 05: GITHUB ACTIONS YAML BLUEPRINT ─────────────────────────
    {
        "id": "05a_runners_cache",
        "chapter_idx": 4,
        "chapter_label": "05 GitHub Actions Blueprint: Runners, Cache & Triggers",
        "visual": "ed_github_actions_yaml",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "keyboard.mp3",
        "tts_text": "ក្នុង `.github/workflows/release.yml`៖ ប្រើ `ubuntu-latest` តម្លៃថោក និងលឿនសម្រាប់ Android APK/AAB ហើយប្រើ `macos-14` M1 runner តែពេល Build iOS `.ipa` ដើម្បីសន្សំ Minutes ១០ ដង!",
        "subtitle": "Smart Runners: ប្រើ `ubuntu-latest` សម្រាប់ Android (1x Min) — ប្រើ `macos-14` តែ iOS Build!",
    },
    {
        "id": "05b_cache_deps",
        "chapter_idx": 4,
        "chapter_label": "05 GitHub Actions Blueprint: Runners, Cache & Triggers",
        "visual": "ed_github_actions_yaml",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "បើក Caching សម្រាប់ `~/.pub-cache`, `~/.gradle/caches`, `node_modules` និង CocoaPods ដើម្បីកាត់បន្ថយពេល Build ពី 18 នាទី ចុះមកសល់ត្រឹម 5 ទៅ 6 នាទី!",
        "subtitle": "Dependency Cache: Cache Gradle, Pub, npm & Pods កាត់ពេល Cloud Build ពី 18m -> 6m!",
    },
    {
        "id": "05c_version_code_ci",
        "chapter_idx": 4,
        "chapter_label": "05 GitHub Actions Blueprint: Runners, Cache & Triggers",
        "visual": "ed_github_actions_yaml",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "កុំភ្លេច Auto-Increment Build Number ដោយប្រើ `${{ github.run_number }}`! ចាប់ពីពេលនេះមិនដែលជួប Error Play Console ថា 'Version Code Already Exists' ទៀតទេ!",
        "subtitle": "Auto Build Number: ប្រើ `github.run_number` — លែងភ្លេចដំឡើង Version Code រហូត!",
    },

    # ───────────────────────── SCENE 06: FASTLANE & SIGNING SECRETS ─────────────────────────
    {
        "id": "06a_fastlane_match",
        "chapter_idx": 5,
        "chapter_label": "06 Fastlane Match & Encrypted Signing Secrets",
        "visual": "ed_fastlane_signing",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ឈឺក្បាលរឿង Provisioning Profile iOS ផុតកំណត់លើ Cloud មែនទេ? ប្រើ `fastlane match` ទុក Certificates Encrypted ក្នុង Private Git Repo ឲ្យ Machine ថ្មី Sync ចូលក្នុង 5 វិនាទី!",
        "subtitle": "iOS Code Signing: `fastlane match` រក្សា Certs Encrypted ក្នុង Git — មិនបាត់/មិនជាន់គ្នា!",
    },
    {
        "id": "06b_android_base64",
        "chapter_idx": 5,
        "chapter_label": "06 Fastlane Match & Encrypted Signing Secrets",
        "visual": "ed_fastlane_signing",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "សម្រាប់ Android៖ បម្លែង File Keystore `.jks` ទៅជា Base64 String ទុកក្នុង GitHub Actions Secrets ហើយ Decode ចេញប្រើតែក្នុង Temp Memory ពេល CI រត់ រួចលុបចោលភ្លាម!",
        "subtitle": "Android Secrets: Encode `.jks` -> Base64 Secret ក្នុង GitHub (ហាម Commit Keystore ចូល Git!)",
    },
    {
        "id": "06c_store_api_keys",
        "chapter_idx": 5,
        "chapter_label": "06 Fastlane Match & Encrypted Signing Secrets",
        "visual": "ed_fastlane_signing",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ភ្ជាប់ App Store Connect `.p8` API Key និង Google Play Service Account JSON ជាមួយ Fastlane `pilot` និង `supply` — ចប់បញ្ហារឿង OTP 2FA គាំងកណ្ដាលផ្លូវ!",
        "subtitle": "Store API Auth: App Store `.p8` Key + Play Service Account = Zero 2FA Manual Blocking!",
    },

    # ───────────────────────── SCENE 07: STAGED ROLLOUTS & RELEASE TRACKS ─────────────────────────
    {
        "id": "07a_qa_track",
        "chapter_idx": 6,
        "chapter_label": "07 Safe Release Tracks & Staged Rollout Strategy",
        "visual": "ed_beta_store_tracks",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "Branch `develop` បាញ់ចូល Firebase App Distribution ឬ TestFlight Internal ឲ្យ QA តេស្តក្នុងក្រុមហ៊ុនជាមួយ Staging API ដោយគ្មានហានិភ័យប៉ះភ្ញៀវពិត!",
        "subtitle": "Track 01 (`develop`): Firebase App Distribution / TestFlight Internal + Staging API!",
    },
    {
        "id": "07b_staged_rollout",
        "chapter_idx": 6,
        "chapter_label": "07 Safe Release Tracks & Staged Rollout Strategy",
        "visual": "ed_beta_store_tracks",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ពេលឡើង Production ប្រើ Staged Rollout៖ ចាប់ផ្ដើមបើកឲ្យភ្ញៀវ 10 ភាគរយសិន ចាំមើល Crashlytics 24 ម៉ោង បើគ្មាន Crash ទើប Fastlane ដំឡើងទៅ 50 និង 100 ភាគរយ!",
        "subtitle": "Track 02 (`production`): Staged Rollout 10% -> 50% -> 100% + តាមដាន Crashlytics!",
    },
    {
        "id": "07c_dsym_upload",
        "chapter_idx": 6,
        "chapter_label": "07 Safe Release Tracks & Staged Rollout Strategy",
        "visual": "ed_beta_store_tracks",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "ហើយប្រយោជន៍បំផុត៖ CI នឹង Upload iOS dSYM និង Android ProGuard Mapping/Debug Symbols ទៅ Firebase Crashlytics ឬ Sentry ដោយស្វ័យប្រវត្តិជារៀងរាល់ Build!",
        "subtitle": "Track 03 (Auto Symbols): បាញ់ ProGuard & dSYM ទៅ Crashlytics/Sentry ស្វ័យប្រវត្តិរាល់ Build!",
    },

    # ───────────────────────── SCENE 08: CHOOSING YOUR CI/CD STACK ─────────────────────────
    {
        "id": "08a_github_fastlane",
        "chapter_idx": 7,
        "chapter_label": "08 CI/CD Stack Comparison for Mobile Teams",
        "visual": "ed_tool_comparison",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "okay.mp3",
        "tts_text": "ជម្រើសទីមួយ៖ GitHub Actions + Fastlane! ល្អបំផុតសម្រាប់ Startup & ក្រុមហ៊ុនទូទៅ ព្រោះ Free Tier ច្រើន កែ YAML បត់បែន 100 ភាគរយ និងនៅជាប់ Repo Git!",
        "subtitle": "Stack 01 (GitHub Actions + Fastlane): ល្អបំផុត & សន្សំលុយបំផុតសម្រាប់ Dev 90%!",
    },
    {
        "id": "08b_codemagic_eas",
        "chapter_idx": 7,
        "chapter_label": "08 CI/CD Stack Comparison for Mobile Teams",
        "visual": "ed_tool_comparison",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ជម្រើសទីពីរ៖ Codemagic សម្រាប់ Flutter ឬ Expo EAS Build សម្រាប់ React Native — Setup UI ងាយស្រួល 5 នាទីរួចរាល់ ដោយមិនបាច់សរសេរ Script Fastlane ច្រើនទេ!",
        "subtitle": "Stack 02 (Codemagic / Expo EAS): Zero-Config UI ងាយបំផុតសម្រាប់ Flutter & RN!",
    },
    {
        "id": "08c_shorebird_ota",
        "chapter_idx": 7,
        "chapter_label": "08 CI/CD Stack Comparison for Mobile Teams",
        "visual": "ed_tool_comparison",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ជម្រើសបន្ថែម៖ ផ្គួបជាមួយ Shorebird (Flutter) ឬ EAS Update (RN) ក្នុង CI ដើម្បី Patch Bug តូចៗភ្លាមៗ Over-The-Air ដោយមិនបាច់ចាំ Apple Review 3 ថ្ងៃទេ!",
        "subtitle": "Pro Add-on (OTA Patch): Shorebird / EAS Update បញ្ជូន Hotfix ភ្លាមមិនបាច់រង់ចាំ Review!",
    },

    # ───────────────────────── SCENE 09: PRODUCTION CI/CD CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Production Mobile CI/CD Checklist",
        "visual": "ed_cicd_checklist",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "Checklist ទាំង 4 មុនបិទ Laptop ឈប់ Build ដោយដៃ! ទីមួយ៖ ដាក់ Lint + Analyze + Test Gate លើគ្រប់ Pull Request!",
        "subtitle": "Pipe #01: Mandatory Lint + Analyze + Unit Test Gate on Every Pull Request!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Production Mobile CI/CD Checklist",
        "visual": "ed_cicd_checklist",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ទុក Android Keystore Base64, `.p8` Store Key និង `.env` Production ក្នុង GitHub Encrypted Secrets ទាំងអស់!",
        "subtitle": "Pipe #02: Lock Keystore Base64, `.p8` Key & `.env` Inside Encrypted CI Secrets!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Production Mobile CI/CD Checklist",
        "visual": "ed_cicd_checklist",
        "focus_slot": 2,
        "speaker": "host",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ Cache Dependencies + Auto-Increment Version Code ដោយ `github.run_number` + Upload Symbols ទៅ Crashlytics!",
        "subtitle": "Pipe #03: Cache Gradle/Pub/Pods + Auto `run_number` + Upload Debug Symbols!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Production Mobile CI/CD Checklist",
        "visual": "ed_cicd_checklist",
        "focus_slot": 3,
        "speaker": "host",
        "gap_before": 0.26,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបួន៖ Tag `v1.0.0` បាញ់ចូល Internal/TestFlight Track សិន រួច Staged Rollout 10% និងជូនដំណឹង Telegram Group!",
        "subtitle": "Pipe #04: Tag Release -> Internal Track -> Staged Rollout 10% + Telegram Notification!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #18 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 18",
        "visual": "ed_outro_next18",
        "focus_slot": 0,
        "speaker": "host",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "Git Push តែម្ដង បានទាំង Test, Build, Sign, Upload Symbols និងឡើង Store ស្អាត! កុំភ្លេច Save និង Share មេរៀន Editorial CI/CD នេះឲ្យ Team របស់អ្នក!",
        "subtitle": "Git Push តែ 1 -> Auto Test, Build, Sign & Store Deploy! Save & Share Tech Time!",
    },
    {
        "id": "10b_next_topic18",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 18",
        "visual": "ed_outro_next18",
        "focus_slot": 1,
        "speaker": "host",
        "gap_before": 0.30,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 18៖ App ដឹកជញ្ជូន Grab និង Foodpanda និង Chat Real-Time ដើរយ៉ាងម៉េច?! មកមើល WebSockets, Live GPS និង Battery Drain លើផែនទី 2.5D ភ្នំពេញ ជួបគ្នាភាគ 18!",
        "subtitle": "ភាគបន្ទាប់ EP 18: Real-Time Tracking & Chat (Grab / Foodpanda / WebSockets — 2.5D Map)!",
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


def synth_editorial_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    116 BPM C-Major / A-Minor Editorial Broadcast Newsroom Groove:
    - Sophisticated financial-broadcast electric piano chords (CMaj7 -> Am7 -> FMaj7 -> G6)
    - Tight muted marimba ticker pulse + warm upright-style bass + crisp newsroom shaker
    - Normalized to 0.19 RMS for unmistakably audible, sleek broadcast energy
    """
    print(f"[BGM] Synthesizing 116 BPM Editorial Broadcast Newsroom Groove ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 116.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # CMaj7 -> Am7 -> FMaj7 -> G6
    chords = [
        (130.81, 164.81, 196.00, 246.94),
        (110.00, 130.81, 164.81, 196.00),
        (174.61, 220.00, 261.63, 329.63),
        (196.00, 246.94, 293.66, 329.63),
    ]
    bass_notes = [65.41, 55.00, 87.31, 98.00]
    hooks = [
        [(0.0, 523.25), (0.75, 587.33), (1.5, 659.25), (2.5, 783.99), (3.25, 659.25)],
        [(0.0, 440.00), (0.75, 523.25), (1.5, 659.25), (2.5, 587.33)],
        [(0.0, 698.46), (0.75, 659.25), (1.5, 587.33), (2.5, 523.25)],
        [(0.0, 587.33), (1.0, 659.25), (2.0, 783.99), (3.0, 880.00)],
    ]

    rng = np.random.default_rng(17017)
    kn = int(0.15 * sr)
    kt = np.linspace(0, 0.15, kn, dtype=np.float32)
    kick = 0.24 * np.sin(2 * np.pi * (106 * np.exp(-kt * 25) + 46) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=4) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=16)
    snare = (0.10 * sn_n + 0.09 * np.sin(2 * np.pi * 235 * st)) * np.exp(-st * 28)

    hn = int(0.024 * sr)
    ht = np.linspace(0, 0.024, hn, dtype=np.float32)
    hat = 0.045 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4)) * np.exp(-ht * 78)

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
        pad_env = _env(b_len, 0.04, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.085 * np.sin(2 * np.pi * freq * t) + 0.025 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.5)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Crisp editorial telemetry ticker eighth steps
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.18 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            tick = (0.056 * np.sin(2 * np.pi * pf * tp) + 0.016 * np.sin(2 * np.pi * pf * 3.0 * tp) * np.exp(-tp * 26.0)) * np.exp(-tp * 14.0) * _env(pl, 0.002, 0.035, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += tick * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += tick * pan_a

        # Warm newsroom bass groove
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.0), (2.5, 1.122), (3.5, 1.0)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.55 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.6) * _env(bl, 0.008, 0.09, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Lead brassy chime motif
        for step_b, mf in hooks[b % len(hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.50 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.084 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.0) + 0.022 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 24.0)) * _env(ml, 0.003, 0.07, sr)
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

    bgm = synth_editorial_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 17 — Mobile CI/CD: Stop Building APKs on Your Laptop (GitHub Actions & Fastlane!)",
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

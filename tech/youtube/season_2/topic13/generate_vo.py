"""
YouTube Season 2 Topic #13 — Cyber-Noir Thriller Edition
Mobile App Security: Hackers Steal Your API Keys in 60s!
- Dual-Host Khmer VO (`Neay_Kroeun_Mad_male.wav` Security Lead + `khunneary_female.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 110 BPM C-Minor Cyber-Noir Dark-Synth Score (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "senior": ROOT_DIR / "assets/voices/fun/Neay_Kroeun_Mad_male.wav",
    "junior": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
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
        "id": "01a_cold_breach",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: The $4,000 API Key Leak",
        "visual": "cn_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "siren.mp3",
        "tts_text": "បងអើយ! វិក្កយបត្រ OpenAI និង Google Maps ខ្ញុំលោតដល់បួនពាន់ដុល្លារក្នុងមួយយប់! ខ្ញុំដាក់ Secret Key ក្នុង File dot-env ចូល Flutter App តើគេលួចយកបានដោយរបៀបណា?",
        "subtitle": "ដាក់ API Key ក្នុង .env ចូល Mobile App — មួយយប់អស់ $4,000?!",
    },
    {
        "id": "01b_cold_warn",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: The $4,000 API Key Leak",
        "visual": "cn_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "emotional-damage.mp3",
        "tts_text": "dot-env លើ Mobile មិនមែនសុវត្ថិភាពទេ! APK ឬ IPA គឺគ្រាន់តែជា Zip File! Hacker ពន្លាវាក្នុង 60 វិនាទីក៏ឃើញ Key អស់! ថ្ងៃនេះរៀនច្បាប់សុវត្ថិភាព Mobile ទាំង 7 ជាបន្ទាន់!",
        "subtitle": ".env លើ Mobile = ទ្វារចំហ! Hacker ពន្លា APK 60 វិនាទីឃើញអស់ -> រៀន 7 ច្បាប់ការពារ!",
    },

    # ───────────────────────── SCENE 02: CYBER-NOIR TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Cyber-Noir Title: 7 Security Laws",
        "visual": "cn_title_breach",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 13៖ Cyber-Noir Mobile Security! ច្បាប់សុវត្ថិភាពទាំង 7 សម្រាប់ Flutter, React Native, iOS និង Android ការពារកុំឲ្យ Hacker ប្លន់ API និងលុយ User!",
        "subtitle": "Season 2 EP 13: Mobile App Security — 7 ច្បាប់ការពារ Hacker លួច Key ក្នុង 60s!",
    },
    {
        "id": "02b_title_stakes",
        "chapter_idx": 1,
        "chapter_label": "02 Cyber-Noir Title: 7 Security Laws",
        "visual": "cn_title_breach",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ជាពិសេស App ធនាគារ E-Commerce និង Delivery នៅកម្ពុជា បើខ្វះ SSL Pinning និង Server Validation ទោះ UI ស្អាតប៉ុណ្ណាក៏ Hacker អាចបន្លំទិញទំនិញតម្លៃ 1 ដុល្លារបានដែរ!",
        "subtitle": "ខ្វះ SSL Pinning & Server Check -> Hacker បន្លំកែតម្លៃបង់ប្រាក់លើ Wi-Fi កាហ្វេ!",
    },

    # ───────────────────────── SCENE 03: HOW HACKERS CRACK AN APK IN 60S ─────────────────────────
    {
        "id": "03a_crack_unzip",
        "chapter_idx": 2,
        "chapter_label": "03 How Hackers Crack APKs in 60s",
        "visual": "cn_how_hackers_crack",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "keyboard.mp3",
        "tts_text": "មើលវិធី Hacker បំបែក APK ត្រឹម 60 វិនាទី៖ ជំហានទីមួយ គេទាញ APK ចេញពី Google Play រួចប្រើ apktool និង jadx-gui បំប្លែងមកជា Java ឬ Kotlin Code អានឡើងច្បាស់ទាំងអស់!",
        "subtitle": "Step 1 (15s): apktool / jadx-gui បំប្លែង Release APK ទៅជា Code ដើមវិញ!",
    },
    {
        "id": "03b_crack_strings",
        "chapter_idx": 2,
        "chapter_label": "03 How Hackers Crack APKs in 60s",
        "visual": "cn_how_hackers_crack",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "violin-screech-meme.mp3",
        "tts_text": "ជំហានទីពីរ គេវាយពាក្យ strings លើ libapp.so ឬ index.android.bundle! គ្រប់ API Key, URL សម្ងាត់ និង Firebase Config ដែលប្អូន Hardcode ឬប្រើ dart-define ក៏លោតចេញជាអក្សរពេញ Terminal!",
        "subtitle": "Step 2 (35s): strings libapp.so | grep sk_live -> លោតចេញ API Key ទាំងអស់!",
    },
    {
        "id": "03c_crack_proxy",
        "chapter_idx": 2,
        "chapter_label": "03 How Hackers Crack APKs in 60s",
        "visual": "cn_how_hackers_crack",
        "focus_slot": 2,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "និងជំហានទីបី គេដាក់ Proxy ដូច mitmproxy ឬ Charles Proxy លួចមើល និងកែ HTTPS Request-Response រវាងទូរស័ព្ទ និង Server របស់យើងភ្លាមៗ!",
        "subtitle": "Step 3 (60s): mitmproxy / Charles លួចមើល & កែ HTTPS Traffic ផ្ទាល់!",
    },

    # ───────────────────────── SCENE 04: LAWS #1 TO #3 ─────────────────────────
    {
        "id": "04a_law1_proxy",
        "chapter_idx": 3,
        "chapter_label": "04 Laws #1–#3: Keys, Trust & Keychain",
        "visual": "cn_laws_1_to_3",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "oh-no.mp3",
        "tts_text": "ច្បាប់ទីមួយ៖ ហាមដាក់ Secret API Key ក្នុង Mobile App ដាច់ខាត ទោះប្រើ dot-env ឬ dart-define ក៏ដោយ! ត្រូវទុក Key សម្ងាត់លើ Backend Proxy Server របស់យើង ហើយឲ្យ App ហៅតាម User Token!",
        "subtitle": "Law #01: កុំទុក Secret Key ក្នុង App (.env ក៏ដោយ!) -> ប្រើ Backend Proxy Server!",
    },
    {
        "id": "04b_law2_never_trust",
        "chapter_idx": 3,
        "chapter_label": "04 Laws #1–#3: Keys, Trust & Keychain",
        "visual": "cn_laws_1_to_3",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ច្បាប់ទីពីរ៖ Never Trust The Client! កុំផ្ញើតម្លៃទំនិញ សមតុល្យលុយ ឬ isAdmin=true ចេញពី Mobile App ឲ្យសោះ! Backend ត្រូវតែគណនាតម្លៃ និងផ្ទៀងផ្ទាត់សិទ្ធិម្តងទៀតលើ Server ជានិច្ច!",
        "subtitle": "Law #02: Never Trust Client! Server ត្រូវគណនាតម្លៃ & ពិនិត្យ Role ឡើងវិញ!",
    },
    {
        "id": "04c_law3_keychain",
        "chapter_idx": 3,
        "chapter_label": "04 Laws #1–#3: Keys, Trust & Keychain",
        "visual": "cn_laws_1_to_3",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ច្បាប់ទីបី៖ រក្សា JWT Token ក្នុង Hardware Vault! ហាមដាក់ Token ក្នុង SharedPreferences ឬ AsyncStorage ទទេ — ត្រូវប្រើ iOS Keychain និង Android Keystore តាម Flutter Secure Storage!",
        "subtitle": "Law #03: ទុក JWT ក្នុង Keychain / Keystore (ហាម SharedPrefs / AsyncStorage ទទេ!)",
    },

    # ───────────────────────── SCENE 05: LAWS #4 & #5 (SSL PINNING & OBFUSCATION) ─────────────────────────
    {
        "id": "05a_law4_pinning",
        "chapter_idx": 4,
        "chapter_label": "05 Laws #4–#5: SSL Pinning & Obfuscation",
        "visual": "cn_laws_4_to_5",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "shocked-sound.mp3",
        "tts_text": "ច្បាប់ទីបួន៖ បើក SSL Certificate Pinning! បើអត់ Pinning ទេ អ្នកណាដំឡើង Root Certificate ក្លែងក្លាយលើទូរស័ព្ទក៏អាចលួចមើល HTTPS Request បានដែរ!",
        "subtitle": "Law #04: SSL Certificate Pinning — បិទខ្ទប់ Charles & mitmproxy 100%!",
    },
    {
        "id": "05b_law4_spki",
        "chapter_idx": 4,
        "chapter_label": "05 Laws #4–#5: SSL Pinning & Obfuscation",
        "visual": "cn_laws_4_to_5",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "among-us-reveal-sound.mp3",
        "tts_text": "គន្លឹះសំខាន់បំផុត៖ ត្រូវ Pin Public Key Hash (SPKI) យ៉ាងតិច 2 គ្រាប់ រួមទាំង Backup Pin ការពារកុំឲ្យ App គាំងជាប់គ្នាពេល Server ប្តូរ SSL Certificate ថ្មី!",
        "subtitle": "Pro Rule: Pin SPKI Public Key + 1 Backup Key (ការពារគាំងពេល Renew SSL!)",
    },
    {
        "id": "05c_law5_obfuscate",
        "chapter_idx": 4,
        "chapter_label": "05 Laws #4–#5: SSL Pinning & Obfuscation",
        "visual": "cn_laws_4_to_5",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងច្បាប់ទីប្រាំ៖ Code Obfuscation! ត្រូវបើក R8 minifyEnabled លើ Android និង `--obfuscate --split-debug-info` លើ Flutter ដើម្បីកុំឲ្យ Hacker អានឈ្មោះ Class និង Logic ងាយៗ!",
        "subtitle": "Law #05: Enable R8 / ProGuard & Flutter --obfuscate --split-debug-info!",
    },

    # ───────────────────────── SCENE 06: LAWS #6 & #7 (INTEGRITY & HYGIENE) ─────────────────────────
    {
        "id": "06a_law6_attest",
        "chapter_idx": 5,
        "chapter_label": "06 Laws #6–#7: App Integrity & Clean Logs",
        "visual": "cn_laws_6_to_7",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ច្បាប់ទីប្រាំមួយ៖ App Integrity និង Root/Jailbreak Check! បើក Google Play Integrity API និង Apple App Attest ដើម្បីឲ្យ Server ដឹងថា Request ពិតជាចេញពី App ដើម មិនមែន Bot ឬ APK កែឆ្នៃទេ!",
        "subtitle": "Law #06: Play Integrity API & Apple App Attest + Root/Frida Check!",
    },
    {
        "id": "06b_law7_logs",
        "chapter_idx": 5,
        "chapter_label": "06 Laws #6–#7: App Integrity & Clean Logs",
        "visual": "cn_laws_6_to_7",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "ច្បាប់ទីប្រាំពីរ៖ លុប Debug Print និងបិទ Screenshot លើអេក្រង់សម្ងាត់! កុំ print Token ឬលេខទូរស័ព្ទចូល console ក្នុង Release Build ហើយប្រើ FLAG_SECURE លើអេក្រង់ OTP និង PIN!",
        "subtitle": "Law #07: Strip Release Logs (0 Token in print) + FLAG_SECURE លើអេក្រង់ OTP/PIN!",
    },
    {
        "id": "06c_law7_perms",
        "chapter_idx": 5,
        "chapter_label": "06 Laws #6–#7: App Integrity & Clean Logs",
        "visual": "cn_laws_6_to_7",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "មួយទៀតត្រូវបិទ `allowBackup=false` ក្នុង AndroidManifest កុំឲ្យគេ ADB Backup ទាញ Database ចេញពីទូរស័ព្ទតាមខ្សែ USB បានដោយងាយ!",
        "subtitle": "Bonus Android Lock: កំណត់ android:allowBackup='false' ការពារ ADB Extraction!",
    },

    # ───────────────────────── SCENE 07: LIVE MITM ATTACK DEMO ─────────────────────────
    {
        "id": "07a_mitm_wifi",
        "chapter_idx": 6,
        "chapter_label": "07 Live Attack Demo: $100 -> $1 Tamper",
        "visual": "cn_mitm_attack_demo",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.70,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "សាកមើលករណីពិតនៅហាងកាហ្វេ៖ ភ្ញៀវភ្ជាប់ Wi-Fi ឥតគិតថ្លៃ ហើយ Hacker ប្រើ App គ្មាន SSL Pinning ដើម្បីចាប់ Request Checkout ដែល App ផ្ញើ `price: 100`!",
        "subtitle": "Attack Demo: Hacker ភ្ជាប់ Free Wi-Fi កែ POST /checkout { price: 100 -> 1 }!",
    },
    {
        "id": "07b_mitm_tamper",
        "chapter_idx": 6,
        "chapter_label": "07 Live Attack Demo: $100 -> $1 Tamper",
        "visual": "cn_mitm_attack_demo",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "siren.mp3",
        "tts_text": "បើ Backend ជឿតម្លៃពី Mobile App ត្រង់ Hacker ប្តូរពី 100 ដុល្លារមក 1 ដុល្លារ ហើយទិញទំនិញថ្លៃៗបានសម្រេចដោយស្ងាត់ៗ!",
        "subtitle": "បើ Server ជឿ JSON Client -> Order តម្លៃ $100 ក្លាយជា $1 ភ្លាម! (CRITICAL)",
    },
    {
        "id": "07c_mitm_shield",
        "chapter_idx": 6,
        "chapter_label": "07 Live Attack Demo: $100 -> $1 Tamper",
        "visual": "cn_mitm_attack_demo",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "វិធីបិទទ្វារ 100 ភាគរយ៖ ទីមួយ Mobile បើក SSL SPKI Pinning ផ្តាច់ Proxy ចោលភ្លាម! ទីពីរ Backend ទទួលតែ `product_id` & `qty` រួចគណនាតម្លៃពី Database ផ្ទាល់!",
        "subtitle": "SECURED: SSL SPKI Pinning + Server គណនាតម្លៃពី Product ID ក្នុង Database ផ្ទាល់!",
    },

    # ───────────────────────── SCENE 08: SECURE AUTH & TOKEN LIFECYCLE ─────────────────────────
    {
        "id": "08a_short_jwt",
        "chapter_idx": 7,
        "chapter_label": "08 Token Lifecycle Hygiene",
        "visual": "cn_token_hygiene",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "thinking-theme.mp3",
        "tts_text": "សុវត្ថិភាព Auth Token៖ កុំបង្កើត Access Token អាយុមួយឆ្នាំឲ្យសោះ! Access Token គួរមានអាយុត្រឹម 15 នាទី ឯ Refresh Token រក្សាក្នុង Keychain ឬ Keystore!",
        "subtitle": "1. Short-Lived Access Token (15m) + Hardware-Encrypted Refresh Token!",
    },
    {
        "id": "08b_token_rotation",
        "chapter_idx": 7,
        "chapter_label": "08 Token Lifecycle Hygiene",
        "visual": "cn_token_hygiene",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "រួចប្រើ Refresh Token Rotation! រាល់ពេលប្តូរយក Access Token ថ្មី Refresh Token ចាស់ត្រូវចាត់ទុកជាមោឃៈ ហើយបើមានអ្នកលួចប្រើជាន់គ្នា Server បិទ Session ភ្លាម!",
        "subtitle": "2. Refresh Token Rotation + Reuse Detection -> ការពារ Session Hijack!",
    },
    {
        "id": "08c_biometric_wipe",
        "chapter_idx": 7,
        "chapter_label": "08 Token Lifecycle Hygiene",
        "visual": "cn_token_hygiene",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "និងពេលភ្ញៀវចុច Logout ត្រូវ Call Revoke Token លើ Backend ផង និងលុប Cache + SQLite + Secure Storage លើទូរស័ព្ទផង!",
        "subtitle": "3. Full Wipe on Logout: Revoke Server Session + Delete Local Cache & Keychain!",
    },

    # ───────────────────────── SCENE 09: PRE-RELEASE SECURITY CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Pre-Release Security Audit Checklist",
        "visual": "cn_security_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "Checklist ត្រួតពិនិត្យសុវត្ថិភាព 4 ចំណុចមុនដាក់ App ឡើង Store! ទីមួយ៖ តេស្តពន្លា Release APK ហើយរត់ `strings` មើលឲ្យប្រាកដថាគ្មាន Secret Key នៅសេសសល់!",
        "subtitle": "Audit #01: តេស្ត Strings / jadx លើ Release APK -> គ្មាន Secret Key!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Pre-Release Security Audit Checklist",
        "visual": "cn_security_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ បើក R8 / Flutter `--obfuscate`, ដាក់ `allowBackup=false`, និងបើក SSL Pinning SPKI ជាមួយ Backup Pin!",
        "subtitle": "Audit #02: Obfuscation + allowBackup=false + SSL Pinning (Dual SPKI)!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Pre-Release Security Audit Checklist",
        "visual": "cn_security_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ពិនិត្យថា JWT នៅក្នុង Keychain / Keystore, គ្មាន Password ក្នុង Console Log និង Server ជាអ្នកគណនាតម្លៃលុយ 100 ភាគរយ!",
        "subtitle": "Audit #03: Keychain Tokens + 0 Sensitive Logs + Server-Side Price Check!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Pre-Release Security Audit Checklist",
        "visual": "cn_security_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ ភ្ជាប់ Play Integrity / App Attest និងដាក់ FLAG_SECURE លើអេក្រង់ KHQR, OTP និង PIN!",
        "subtitle": "Audit #04: Play Integrity / App Attest + FLAG_SECURE លើ Screen សម្ងាត់!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #14 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Case Secured & Next Episode (Topic #14)",
        "visual": "cn_outro_next14",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "capture_sound.mp3",
        "tts_text": "ប្រព័ន្ធការពារទាំង 7 ត្រូវបានបំពាក់រួចរាល់! កុំទុកឲ្យវិក្កយបត្រ 4,000 ដុល្លារកើតឡើងលើប្អូនឡើយ — ចុច Like និង Subscribe Tech Time ឥឡូវនេះ!",
        "subtitle": "SECURED! អនុវត្ត 7 ច្បាប់នេះលើ App អ្នកថ្ងៃនេះ! Subscribe Tech Time!",
    },
    {
        "id": "10b_next_topic14",
        "chapter_idx": 9,
        "chapter_label": "10 Case Secured & Next Episode (Topic #14)",
        "visual": "cn_outro_next14",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 14៖ ធ្វើដូចម្តេចពេល User ចុច Notification ឬ Link ពី Telegram ហើយឲ្យ App បើកចំ Screen ភ្លាម? មករៀន Push Notifications FCM, APNs និង Deep Links នៅភាគបន្ទាប់!",
        "subtitle": "ភាគបន្ទាប់ EP 14: Push Notifications (FCM/APNs) & Deep Links ពី Telegram/FB!",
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


def synth_cyber_noir_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    110 BPM C-Minor Cyber-Noir Thriller Dark-Synth Score:
    - Tension analog pad chords (Cm -> AbMaj7 -> Fm7 -> G7sus4)
    - Tight rolling 16th/8th dark-synth bassline + cyber radar arpeggio
    - Sparse tense thriller bell motif & crisp electronic beat
    - Normalized to 0.19 RMS for unmistakably audible cinematic suspense
    """
    print(f"[BGM] Synthesizing 110 BPM C-Minor Cyber-Noir Dark-Synth Score ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 110.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Cm -> AbMaj7 -> Fm7 -> Gsus4
    chords = [
        (130.81, 155.56, 196.00, 261.63),
        (103.83, 130.81, 155.56, 196.00),
        (174.61, 207.65, 261.63, 311.13),
        (196.00, 261.63, 293.66, 392.00),
    ]
    bass_notes = [65.41, 51.91, 87.31, 98.00]
    lead_hooks = [
        [(0.0, 523.25), (1.0, 466.16), (2.0, 392.00), (3.0, 466.16)],
        [(0.0, 622.25), (1.0, 523.25), (2.0, 415.30), (3.0, 392.00)],
        [(0.0, 523.25), (0.75, 587.33), (1.5, 622.25), (2.75, 523.25)],
        [(0.0, 466.16), (1.0, 392.00), (2.5, 349.23), (3.25, 392.00)],
    ]

    rng = np.random.default_rng(13013)
    kn = int(0.16 * sr)
    kt = np.linspace(0, 0.16, kn, dtype=np.float32)
    kick = 0.27 * np.sin(2 * np.pi * (108 * np.exp(-kt * 25) + 42) * kt) * np.exp(-kt * 15)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=16)
    snare = (0.14 * sn_n + 0.10 * np.sin(2 * np.pi * 230 * st)) * np.exp(-st * 29)

    hn = int(0.030 * sr)
    ht = np.linspace(0, 0.030, hn, dtype=np.float32)
    hat = 0.050 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 72)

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
            tone = 0.082 * np.sin(2 * np.pi * freq * t) + 0.032 * np.tanh(1.6 * np.sin(2 * np.pi * freq * 2.0 * t)) * 0.45 * np.exp(-t * 1.1)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Tight rolling dark-synth eighth-note bass pulse
        bf = bass_notes[b % len(bass_notes)]
        for step_i in range(8):
            bs0 = b0 + int(round((step_i * 0.5) * beat * sr))
            bl = min(n - bs0, int(0.24 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            mult = 2.0 if step_i % 4 == 3 else 1.0
            bn = (0.14 * np.sin(2 * np.pi * bf * mult * tb) + 0.045 * np.tanh(2.0 * np.sin(2 * np.pi * bf * mult * 2 * tb))) * np.exp(-tb * 8.5) * _env(bl, 0.004, 0.05, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Crystalline radar arp
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.20 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            arp = 0.048 * np.sin(2 * np.pi * pf * tp) * np.exp(-tp * 12.0) * _env(pl, 0.003, 0.04, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += arp * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += arp * pan_a

        # Sparse thriller lead
        for step_b, lf in lead_hooks[b % len(lead_hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.60 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.088 * np.sin(2 * np.pi * lf * tm) * np.exp(-tm * 4.5) + 0.025 * np.sin(2 * np.pi * lf * 2.0 * tm) * np.exp(-tm * 12.0)) * _env(ml, 0.006, 0.08, sr)
            bgm[ms0 : ms0 + ml, 0] += mw * 0.46
            bgm[ms0 : ms0 + ml, 1] += mw * 0.54

        for k_b in (0.0, 2.0):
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

    bgm = synth_cyber_noir_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 13 — Mobile App Security: Hackers Steal Your API Keys in 60s!",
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

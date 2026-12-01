"""
YouTube Topic 8 — Cue-Exact Khmer VO (4T5_Male.wav) + Upbeat Indie-Pop Stickman Explainer Song
+ Cartoon Stickman Foley SFX (-16 LUFS)
Topic: Google Play & App Store បដិសេធ App?! មូលហេតុទាំង ៧ ដែល Junior ជាប់គាំង (វិធី Pass ភ្លាម!)
Skill applied: https://github.com/azeemgujjar/stickman-animation-video-generator-prompt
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

VOICE_SAMPLE_PATH = ROOT_DIR / "assets/voices/singers/4T5_Male.wav"
REF_MONO_PATH = OUT_DIR / "ref_4T5_Male_mono.wav"

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 34 cue-exact Khmer narration lines across 12 Stickman Explainer scenes!
# Every single item / reason / fix / checklist row has its own exact `focus_slot` so the
# animated Stickman actor, gestures, glow, and arrows lock 100% symmetrically to the voice.
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: HOOK — THE REJECTION EMAIL SHOCK ─────────────────────────
    {
        "id": "00a_hook_shock",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_rejection_email",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "stamp_reject",
        "tts_text": "សួស្តីអ្នកទាំងអស់គ្នា! ខំសរសេរកូដ App អត់ដេកអត់ពួនបីខែពេញ ចុច Upload ឡើង Google Play ឬ App Store ដោយមោទនភាព... ស្រាប់តែស្អែកឡើងលោតអ៊ីមែលក្រហមឆ្អៅ៖ Your App Has Been Rejected!",
        "subtitle": "ខំសរសេរកូដ 3 ខែពេញ... ស្អែកឡើងលោត Email ក្រហម៖ YOUR APP HAS BEEN REJECTED!",
    },
    {
        "id": "00b_hook_80pct",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_rejection_email",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "pop_bubble",
        "tts_text": "កុំបាក់ទឹកចិត្ត! ជាងប៉ែតសិបភាគរយនៃ Junior Mobile Dev នៅកម្ពុជាសុទ្ធតែធ្លាប់ត្រូវ Store បដិសេធលើកដំបូង ព្រោះអត់ដឹងច្បាប់សម្ងាត់ទាំងប្រាំពីរនេះទេ!",
        "subtitle": "ជាង 80% នៃ Junior Mobile Dev ត្រូវ Store Reject លើកដំបូង ព្រោះអត់ដឹងច្បាប់ 7 នេះ!",
    },

    # ───────────────────────── SCENE 02: STICKMAN TITLE COVER ─────────────────────────
    {
        "id": "00c_title_main",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_stickman",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "whoosh_stick",
        "tts_text": "ថ្ងៃនេះ ជាមួយវីដេអូ Stickman Explainer យើងមកបកស្រាយមូលហេតុទាំងប្រាំពីរដែលធ្វើឲ្យ App របស់អ្នកជាប់គាំង ព្រមទាំងវិធីកែឲ្យ Pass ការត្រួតពិនិត្យភ្លាមៗ!",
        "subtitle": "Google Play & App Store បដិសេធ App?! មូលហេតុទាំង 7 & វិធី Pass លើកដំបូង!",
    },
    {
        "id": "00d_title_stacks",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_stickman",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "មិនថាអ្នកសរសេរដោយ Flutter, React Native, SwiftUI ឬ Android Kotlin ទេ ដឹងចំណុចទាំងប្រាំពីរនេះ ធានាសន្សំពេលរាប់សប្តាហ៍! តោះ ចាប់ផ្តើម!",
        "subtitle": "អនុវត្តបានគ្រប់ Stack: Flutter, React Native, SwiftUI & Android Kotlin!",
    },

    # ───────────────────────── SCENE 03: REASON #1 — NO DEMO LOGIN / OTP ─────────────────────────
    {
        "id": "01a_r1_trap",
        "chapter_idx": 1,
        "chapter_label": "02 Reason #1: Login & OTP",
        "visual": "reason1_no_demo_login",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "stamp_reject",
        "tts_text": "មូលហេតុទីមួយ ដែលជួបញឹកញាប់ជាងគេបំផុត៖ App របស់អ្នកទាមទារ Login ឬផ្ញើលេខកូដ OTP តាមលេខទូរស័ព្ទខ្មែរ បូកប្រាំបីប្រាំប្រាំ តែអ្នកអត់ផ្តល់ Demo Account ឲ្យគេទេ!",
        "subtitle": "Reason #1: App ទាមទារ Login ឬ SMS OTP (+855) តែអត់ដាក់ Demo Account ឲ្យ Reviewer!",
    },
    {
        "id": "01b_r1_reviewer",
        "chapter_idx": 1,
        "chapter_label": "02 Reason #1: Login & OTP",
        "visual": "reason1_no_demo_login",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "pop_bubble",
        "tts_text": "គិតមើល! អ្នកត្រួតពិនិត្យ Apple ឬ Google នៅអាមេរិក គេគ្មានស៊ីមខ្មែរទទួល OTP ទេ! បើគេចូល App មិនបាន ត្រឹមសាមសិបវិនាទី គេចុច Reject Guideline 2.1 ភ្លាម!",
        "subtitle": "Reviewer នៅ USA គ្មានស៊ីមខ្មែរទេ! ចូល App មិនបាន 30 វិនាទី = Reject 2.1 ភ្លាម!",
    },
    {
        "id": "01c_r1_fix",
        "chapter_idx": 1,
        "chapter_label": "02 Reason #1: Login & OTP",
        "visual": "reason1_no_demo_login",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធីដោះស្រាយ៖ បង្កើតគណនី Reviewer ពិសេសមួយ ដាក់លេខកូដ OTP ថេរ ដូចជា មួយពីរបីបួនប្រាំប្រាំមួយ ហើយសរសេរប្រាប់ច្បាស់ៗក្នុងប្រអប់ App Review Notes!",
        "subtitle": "Fix: បង្កើត Demo Account + Fixed OTP (123456) សរសេរក្នុង App Review Notes!",
    },

    # ───────────────────────── SCENE 04: REASON #2 — PRIVACY & DELETE ACCOUNT ─────────────────────────
    {
        "id": "02a_r2_policy",
        "chapter_idx": 2,
        "chapter_label": "03 Reason #2: Privacy & Delete",
        "visual": "reason2_privacy_account_delete",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "whoosh_stick",
        "tts_text": "មូលហេតុទីពីរ៖ ខ្វះតំណភ្ជាប់ Privacy Policy ឬបំពេញទម្រង់ Data Safety មិនត្រង់! បើ App អ្នកប្រើ Firebase Analytics ឬ Google Login តែចុចប្រាប់ Store ថាអត់ប្រមូលទិន្នន័យសោះ ប្រព័ន្ធស្កេនដឹងភ្លាម!",
        "subtitle": "Reason #2: អត់មាន HTTPS Privacy Policy ឬបំពេញ Data Safety ខុសពី SDK ពិត!",
    },
    {
        "id": "02b_r2_delete",
        "chapter_idx": 2,
        "chapter_label": "03 Reason #2: Privacy & Delete",
        "visual": "reason2_privacy_account_delete",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_reject",
        "tts_text": "ហើយចំណុចធ្ងន់មួយទៀតដែល Junior តែងភ្លេច៖ បើ App របស់អ្នកអនុញ្ញាតឲ្យ Sign Up បង្កើតគណនីបាន ទាំង Apple និង Google តម្រូវដាច់ខាតឲ្យមានប៊ូតុង Delete Account ផ្ទាល់ក្នុង App!",
        "subtitle": "ច្បាប់ដាច់ខាត (5.1.1): មាន Sign Up ត្រូវតែមានប៊ូតុង Delete Account ផ្ទាល់ក្នុង App!",
    },
    {
        "id": "02c_r2_fix",
        "chapter_idx": 2,
        "chapter_label": "03 Reason #2: Privacy & Delete",
        "visual": "reason2_privacy_account_delete",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធី Pass៖ បង្ហោះទំព័រ Privacy Policy ជា HTTPS លើ GitHub Pages ឬវេបសាយអ្នក ហើយដាក់ប៊ូតុង Delete Account ក្នុងទំព័រ Settings ឲ្យលុបទិន្នន័យបានមែនទែន!",
        "subtitle": "Fix: Host Privacy Policy HTTPS + ដាក់ប៊ូតុង Delete Account ពិតក្នុង Settings!",
    },

    # ───────────────────────── SCENE 05: REASON #3 — PERMISSIONS & CRASHES ─────────────────────────
    {
        "id": "03a_r3_perm",
        "chapter_idx": 3,
        "chapter_label": "04 Reason #3: Permissions & Crash",
        "visual": "reason3_permissions_crash",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "whoosh_stick",
        "tts_text": "មូលហេតុទីបី៖ សុំសិទ្ធិ Camera, Location ឬ Contacts តែសរសេរពន្យល់ខ្លីពេក! ឧទាហរណ៍ដាក់ក្នុង Info.plist ត្រឹមពាក្យ App needs camera... Apple នឹង Reject ភ្លាមៗ!",
        "subtitle": "Reason #3: សុំសិទ្ធិ Camera/Location ដោយសរសេរខ្លីពេក ('App needs camera')!",
    },
    {
        "id": "03b_r3_crash",
        "chapter_idx": 3,
        "chapter_label": "04 Reason #3: Permissions & Crash",
        "visual": "reason3_permissions_crash",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_reject",
        "tts_text": "មិនតែប៉ុណ្ណោះ Reviewer តែងតេស្តលើ iPad អេក្រង់ធំ និងបណ្តាញ IPv6 ឬទូរស័ព្ទ Android ជំនាន់ថ្មី! បើបើកភ្លាម Crash ឬអេក្រង់បែក Layout លើ iPad ក៏ត្រូវបដិសេធដែរ!",
        "subtitle": "Crash ពេលបើកដំបូង ឬបែក Layout លើ iPad / Android 14+ = Reject ភ្លាម!",
    },
    {
        "id": "03c_r3_fix",
        "chapter_idx": 3,
        "chapter_label": "04 Reason #3: Permissions & Crash",
        "visual": "reason3_permissions_crash",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធី Pass៖ សរសេរប្រាប់មូលហេតុច្បាស់ៗ ដូចជា ប្រើកាមេរ៉ាសម្រាប់ស្កេន KHQR និងវិក្កយបត្រ លុបសិទ្ធិណាមិនប្រើចេញ ហើយតេស្ត Release Build លើទូរស័ព្ទពិតមុន Submit!",
        "subtitle": "Fix: ពន្យល់សិទ្ធិច្បាស់ៗ + លុប Unused Permissions + តេស្ត Release Build មុន Upload!",
    },

    # ───────────────────────── SCENE 06: REASON #4 — GOOGLE PLAY 12 TESTERS / 14 DAYS ─────────────────────────
    {
        "id": "04a_r4_shock",
        "chapter_idx": 4,
        "chapter_label": "05 Reason #4: 12 Testers Rule",
        "visual": "reason4_google_12_testers",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "stamp_reject",
        "tts_text": "មូលហេតុទីបួន ដែលធ្វើឲ្យ Dev ខ្មែរភ្ញាក់ផ្អើលខ្លាំងជាងគេ៖ ច្បាប់ថ្មីរបស់ Google Play សម្រាប់គណនី Personal! អ្នកមិនអាចបង្ហោះ App ឡើង Production ភ្លាមៗបានទៀតទេ!",
        "subtitle": "Reason #4: គណនី Personal Google Play ថ្មី មិនអាច Publish ឡើង Production ភ្លាមបានទេ!",
    },
    {
        "id": "04b_r4_rule",
        "chapter_idx": 4,
        "chapter_label": "05 Reason #4: 12 Testers Rule",
        "visual": "reason4_google_12_testers",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "pop_bubble",
        "tts_text": "Google តម្រូវឲ្យអ្នកធ្វើ Closed Testing ដោយមានអ្នកតេស្តយ៉ាងតិចដប់ពីរនាក់ ចុច Opt-in ជាប់គ្នាដប់បួនថ្ងៃពេញ! បើគ្រាន់តែដំឡើងចោលអត់បើកប្រើសោះ Google នឹង Reject Production Access ឲ្យរាប់ដប់បួនថ្ងៃសារថ្មី!",
        "subtitle": "ត្រូវមាន 12 Testers ជាប់គ្នា 14 ថ្ងៃពេញ + បើកតេស្តពិត! (ដំឡើងចោល = រាប់ 14 ថ្ងៃថ្មី!)",
    },
    {
        "id": "04c_r4_fix",
        "chapter_idx": 4,
        "chapter_label": "05 Reason #4: 12 Testers Rule",
        "visual": "reason4_google_12_testers",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធី Pass៖ រៀបចំមិត្តភក្តិ ឬសហគមន៍ Dev ដប់ប្រាំទៅម្ភៃនាក់ទុកការពារ ឲ្យគេបើកប្រើ និងបញ្ចេញ Feedback ខ្លះ រួច Push Update មួយលើកក្នុងអំឡុងដប់បួនថ្ងៃ ធានាជាប់ 100%!",
        "subtitle": "Fix: រក 15–20 Testers ពិត + ប្រមូល Feedback + Push 1 Update កំឡុង 14 ថ្ងៃ!",
    },

    # ───────────────────────── SCENE 07: REASON #5 — PAYMENT / KHQR VS IAP TRAP ─────────────────────────
    {
        "id": "05a_r5_physical",
        "chapter_idx": 5,
        "chapter_label": "06 Reason #5: KHQR vs IAP",
        "visual": "reason5_iap_payment_trap",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "whoosh_stick",
        "tts_text": "មូលហេតុទីប្រាំ សំខាន់ខ្លាំងណាស់សម្រាប់ App នៅកម្ពុជា៖ អន្ទាក់ការទូទាត់ប្រាក់! បើអ្នកលក់ទំនិញពិតខាងក្រៅ ដូចជាកាហ្វេ អាហារ សម្លៀកបំពាក់ ឬដឹកជញ្ជូន អ្នកប្រើ KHQR ឬ ABA PayWay បានសេរី 100%!",
        "subtitle": "Physical Goods (កាហ្វេ, អាហារ, សម្លៀកបំពាក់) → ប្រើ KHQR / ABA PayWay បាន 100%!",
    },
    {
        "id": "05b_r5_digital",
        "chapter_idx": 5,
        "chapter_label": "06 Reason #5: KHQR vs IAP",
        "visual": "reason5_iap_payment_trap",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_reject",
        "tts_text": "ប៉ុន្តែ! បើអ្នកលក់របស់ឌីជីថលក្នុង App ដូចជាកាក់ហ្គេម មេរៀនវីដេអូ ដោះសោរ VIP ឬបិទពាណិជ្ជកម្ម ហើយដាក់ KHQR គេចពីប្រព័ន្ធ Store ទាំង Apple 3.1.1 និង Google នឹង Reject ភ្លាមៗគ្មានការលើកលែង!",
        "subtitle": "Digital Goods (VIP, Coins, Courses, No-Ads) ដាក់ KHQR = Instant Reject (3.1.1)!",
    },
    {
        "id": "05c_r5_fix",
        "chapter_idx": 5,
        "chapter_label": "06 Reason #5: KHQR vs IAP",
        "visual": "reason5_iap_payment_trap",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធីដោះស្រាយ៖ សម្រាប់ Digital Subscription ឬ VIP ក្នុង App ត្រូវភ្ជាប់ Apple In-App Purchase និង Google Play Billing ដោយប្រើ RevenueCat ងាយស្រួល ហើយអនុលោមតាមច្បាប់ពេញលេញ!",
        "subtitle": "Fix: Digital Features ត្រូវប្រើ Apple IAP + Google Play Billing (ប្រើ RevenueCat ងាយ)!",
    },

    # ───────────────────────── SCENE 08: REASON #6 — WEBVIEW WRAPPER & PLACEHOLDERS ─────────────────────────
    {
        "id": "06a_r6_webview",
        "chapter_idx": 6,
        "chapter_label": "07 Reason #6: WebView & 4.2",
        "visual": "reason6_webview_minimum_func",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "stamp_reject",
        "tts_text": "មូលហេតុទីប្រាំមួយ៖ យកវេបសាយមករុំក្នុង WebView ទទេៗ ហើយបង្ហោះជា App! Apple ស្អប់រឿងនេះខ្លាំងណាស់ ហើយនឹងបដិសេធក្រោមច្បាប់ Guideline 4.2 Minimum Functionality!",
        "subtitle": "Reason #6: យក Website មករុំ WebView ទទេៗ → Apple Reject 4.2 Minimum Functionality!",
    },
    {
        "id": "06b_r6_placeholder",
        "chapter_idx": 6,
        "chapter_label": "07 Reason #6: WebView & 4.2",
        "visual": "reason6_webview_minimum_func",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "pop_bubble",
        "tts_text": "ដូចគ្នាដែរ បើក្នុង App របស់អ្នកនៅសល់អក្សរ Lorem Ipsum ប៊ូតុងចុចទៅលោត Coming Soon ឬទំព័រទទេអត់ទាន់ធ្វើហើយ Store ចាត់ទុកថាជា App មិនទាន់ពេញលេញ!",
        "subtitle": "នៅសល់ Lorem Ipsum, ប៊ូតុង 'Coming Soon' ឬទំព័រខូច → ត្រូវ Reject ភ្លាម!",
    },
    {
        "id": "06c_r6_fix",
        "chapter_idx": 6,
        "chapter_label": "07 Reason #6: WebView & 4.2",
        "visual": "reason6_webview_minimum_func",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធី Pass៖ បន្ថែមមុខងារ Native ពិតៗ ដូចជា Push Notifications, Offline Cache, Bottom Navigation ឬ Biometric Lock ហើយលាក់ប៊ូតុងណាដែលមិនទាន់ធ្វើហើយចេញសិន!",
        "subtitle": "Fix: បន្ថែម Native UX (Offline, Push, Tabs) + លាក់ Feature មិនទាន់រួចចេញសិន!",
    },

    # ───────────────────────── SCENE 09: REASON #7 — SCREENSHOTS & METADATA ─────────────────────────
    {
        "id": "07a_r7_shots",
        "chapter_idx": 7,
        "chapter_label": "08 Reason #7: Store Metadata",
        "visual": "reason7_screenshots_metadata",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "whoosh_stick",
        "tts_text": "មូលហេតុទីប្រាំពីរ ជារឿងតូចតែធ្លាក់ច្រើនណាស់៖ រូប Screenshots និងព័ត៌មានលើ Store! បើអ្នកយក Screenshot មានរបារ Android ទៅដាក់លើ Apple App Store គេ Reject ភ្លាម!",
        "subtitle": "Reason #7: ដាក់រូប Android Status Bar លើ App Store ឬរូបមិនត្រូវនឹង UI ពិត!",
    },
    {
        "id": "07b_r7_trademark",
        "chapter_idx": 7,
        "chapter_label": "08 Reason #7: Store Metadata",
        "visual": "reason7_screenshots_metadata",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_reject",
        "tts_text": "មួយទៀតគឺដាក់ឈ្មោះម៉ាកល្បីៗដូចជា ABA, Facebook ឬ TikTok ក្នុងចំណងជើង App ឬដាក់ Keyword ច្រើនជ្រុលក្នុង Description ដែលខុសច្បាប់ Trademark និង Metadata Spam!",
        "subtitle": "កុំដាក់ Trademark គេ (ABA, TikTok, FB) ឬ Spam Keywords ក្នុង Title/Description!",
    },
    {
        "id": "07c_r7_fix",
        "chapter_idx": 7,
        "chapter_label": "08 Reason #7: Store Metadata",
        "visual": "reason7_screenshots_metadata",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "វិធី Pass៖ ថត Screenshot ចេញពីអេក្រង់ពិតនៃ iOS និង Android ដាច់ដោយឡែកពីគ្នា ប្រើឈ្មោះម៉ាកផ្ទាល់ខ្លួន និងរូប Icon ច្បាស់លាស់គ្មានជាប់ស្លាកសញ្ញាអ្នកដទៃ!",
        "subtitle": "Fix: ថត Screenshots ផ្ទាល់តាម OS + ប្រើឈ្មោះ Brand & Icon ផ្ទាល់ខ្លួន 100%!",
    },

    # ───────────────────────── SCENE 10: COMPARISON — PANIC VS PRO SUBMIT ─────────────────────────
    {
        "id": "08a_cmp_panic",
        "chapter_idx": 8,
        "chapter_label": "09 Panic vs Pro Submit",
        "visual": "compare_panic_vs_pro",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "stamp_reject",
        "tts_text": "ប្រៀបធៀបមើល! Junior ដែលប្រញាប់ Upload ដោយមិនពិនិត្យមុន៖ ត្រូវ Reject ប្រាំដងជាប់គ្នា ខាតពេលបីសប្តាហ៍ ហើយប្រឈមនឹងការជាប់ពិន័យគណនី Store ទៀត!",
        "subtitle": "Panic Submit: Reject 5 ដងជាប់គ្នា • ខាត 3 សប្តាហ៍ • ប្រឈម Account Strike!",
    },
    {
        "id": "08b_cmp_pro",
        "chapter_idx": 8,
        "chapter_label": "09 Panic vs Pro Submit",
        "visual": "compare_panic_vs_pro",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "stamp_approve",
        "tts_text": "ផ្ទុយទៅវិញ Dev ដែលត្រៀមមុនតាមបញ្ជីទាំងប្រាំពីរ៖ Submit តែម្តងជាប់ភ្លាមក្នុងម្ភៃបួនទៅសែសិបប្រាំបីម៉ោង App ឡើង Store ស្អាតគ្មានស្ត្រេស!",
        "subtitle": "Pro Pre-Flight Submit: Pass លើកទី 1 ក្នុង 24–48 ម៉ោង! Zero Stress!",
    },

    # ───────────────────────── SCENE 11: PAUSE & SCREENSHOT CHECKLIST (5 SLOTS) ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 9,
        "chapter_label": "10 Pre-Submit Checklist",
        "visual": "outro_7_checklist",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "whoosh_stick",
        "tts_text": "ឈប់វីដេអូហើយ Screenshot បញ្ជីមាសមុន Upload នេះទុក! ទីមួយ៖ ភ្ជាប់គណនី Demo Login និង OTP ថេរក្នុង Review Notes!",
        "subtitle": "01. Demo Account + Fixed OTP ដាក់ក្នុង App Review Notes!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 9,
        "chapter_label": "10 Pre-Submit Checklist",
        "visual": "outro_7_checklist",
        "focus_slot": 1,
        "gap_before": 0.25,
        "sfx": "pop_bubble",
        "tts_text": "ទីពីរ៖ ដាក់លីង HTTPS Privacy Policy ត្រឹមត្រូវ ផ្ទៀង Data Safety និងមានប៊ូតុង Delete Account ពិតក្នុង Settings!",
        "subtitle": "02. HTTPS Privacy Policy + Data Safety + ប៊ូតុង Delete Account ក្នុង App!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 9,
        "chapter_label": "10 Pre-Submit Checklist",
        "visual": "outro_7_checklist",
        "focus_slot": 2,
        "gap_before": 0.25,
        "sfx": "pop_bubble",
        "tts_text": "ទីបី៖ ពន្យល់មូលហេតុសុំសិទ្ធិច្បាស់ៗ តេស្ត Release Build កុំឲ្យ Crash និងត្រៀមអ្នកតេស្តដប់ពីរនាក់ ដប់បួនថ្ងៃសម្រាប់ Google Play!",
        "subtitle": "03. Clear Permissions + Crash-Free Build + 12 Testers / 14 Days (Google Play)!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 9,
        "chapter_label": "10 Pre-Submit Checklist",
        "visual": "outro_7_checklist",
        "focus_slot": 3,
        "gap_before": 0.25,
        "sfx": "pop_bubble",
        "tts_text": "ទីបួន៖ បែងចែក KHQR សម្រាប់ទំនិញពិត និង Apple IAP ឬ Google Billing សម្រាប់ Digital VIP ហើយកុំបង្ហោះ WebView ទទេ!",
        "subtitle": "04. KHQR = Physical Only • Digital = Apple IAP / Play Billing • No Thin WebView!",
    },
    {
        "id": "09e_chk_5",
        "chapter_idx": 9,
        "chapter_label": "10 Pre-Submit Checklist",
        "visual": "outro_7_checklist",
        "focus_slot": 4,
        "gap_before": 0.25,
        "sfx": "stamp_approve",
        "tts_text": "និងទីប្រាំ៖ ប្រើ Screenshot ពិតដាច់ដោយឡែកតាម iOS និង Android ហើយកុំដាក់ឈ្មោះ Trademark គេក្នុង Title ដាច់ខាត!",
        "subtitle": "05. Clean OS-Specific Screenshots + Zero Trademark / Keyword Spam!",
    },

    # ───────────────────────── SCENE 12: OUTRO & NEXT-VIDEO VOTE ─────────────────────────
    {
        "id": "10a_cta_1",
        "chapter_idx": 10,
        "chapter_label": "11 Outro & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 0,
        "gap_before": 0.75,
        "sfx": "outro_fanfare",
        "tts_text": "អរគុណសម្រាប់ការទស្សនា! បើធ្លាប់ត្រូវ Store Reject ដោយសាររឿងណាមួយ Comment ចែករំលែកបទពិសោធន៍ផង! ហើយកុំភ្លេចបោះឆ្នោតវីដេអូក្រោយ៖ លេខ ១ ឈប់វង្វេង State Management — Bloc, Riverpod, Zustand ឬ ViewModel?",
        "subtitle": "Comment 1: ឈប់វង្វេង State Management! Bloc vs Riverpod vs Zustand vs ViewModel",
    },
    {
        "id": "10b_cta_2",
        "chapter_idx": 10,
        "chapter_label": "11 Outro & Vote",
        "visual": "outro_cta_vote",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_approve",
        "tts_text": "ឬ លេខ ២ ប្រើ AI Coding ដូច Cursor, Copilot ឬ Gemini កំពុងធ្វើឲ្យ Junior Dev ខ្សោយជាងមុនមែនទេ? វិធីប្រើឲ្យឆ្លាតជាងមុន! កុំភ្លេច Like និង Subscribe ជួបគ្នាវីដេអូក្រោយ!",
        "subtitle": "Comment 2: AI Coding (Cursor / Copilot / Gemini) ធ្វើឲ្យ Junior ខ្សោយមែនទេ?!",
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
    # Extract the crispest 14-second male speech window (14s..28s) in mono 48kHz
    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-ss", "14", "-t", "14",
        "-i", str(VOICE_SAMPLE_PATH), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
        "-af", "highpass=f=75,loudnorm=I=-18:TP=-1.5:LRA=9",
        str(REF_MONO_PATH),
    ])
    print(f"[VOICE] Prepared 4T5_Male reference -> {REF_MONO_PATH}")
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
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning '4T5_Male.wav' ({len(pending)} cues)...")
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


# ───────────────────────── UPBEAT INDIE-POP STICKMAN SONG + CARTOON SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_stickman_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Crisp animated Stickman explainer Foley SFX."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "stamp_reject":
        # Heavy rubber stamp thud + playful cartoon buzzer drop!
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        thud = 0.42 * np.sin(2 * np.pi * (145 * np.exp(-t * 14) + 48) * t) * np.exp(-t * 14)
        buzz = 0.16 * np.tanh(2.2 * np.sin(2 * np.pi * np.linspace(240, 165, n) * t)) * np.exp(-t * 9)
        return (thud + buzz) * _env(n, 0.004, 0.08, sr)
    if kind == "stamp_approve":
        # Bright uplifting double chime (C5 -> G5)!
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        s1 = 0.24 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 10.0)
        s2 = 0.30 * np.sin(2 * np.pi * 783.99 * np.maximum(0.0, t - 0.085)) * np.exp(-np.maximum(0.0, t - 0.085) * 8.0) * (t >= 0.085)
        return (s1 + s2) * _env(n, 0.004, 0.10, sr)
    if kind == "whoosh_stick":
        # Snappy animated paper/stickman slide whoosh!
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        band = uniform_filter1d(noise, size=7) - uniform_filter1d(noise, size=48)
        pitch = 0.14 * np.sin(2 * np.pi * np.linspace(320, 740, n) * t)
        return (0.34 * band + pitch) * _env(n, 0.03, 0.12, sr)
    if kind == "pop_bubble":
        # Cute cartoon speech-bubble pop!
        n = int(0.16 * sr)
        t = np.linspace(0, 0.16, n, dtype=np.float32)
        pop = 0.36 * np.sin(2 * np.pi * (280 + 520 * (t / 0.16)) * t) * np.exp(-t * 22.0)
        return pop * _env(n, 0.003, 0.04, sr)
    # outro_fanfare
    n = int(1.35 * sr)
    t = np.linspace(0, 1.35, n, dtype=np.float32)
    chord = (
        0.16 * np.sin(2 * np.pi * 261.63 * t)
        + 0.15 * np.sin(2 * np.pi * 329.63 * t)
        + 0.15 * np.sin(2 * np.pi * 392.00 * t)
        + 0.13 * np.sin(2 * np.pi * 523.25 * t)
    )
    return chord * _env(n, 0.15, 0.55, sr)


def synth_stickman_indie_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    Catchy, cheerful, clearly audible Indie-Pop Stickman Explainer Song (116 BPM, C Major):
    - Warm upbeat strummed chords (C -> G -> Am -> F) with rhythmic indie groove
    - Playful marimba / xylophone-bell 8-bar A/B melody hook
    - Bouncy electric bassline + crisp indie kick, rimshot-snare & hi-hat pattern
    - Normalized to 0.19 RMS so the background music is unmistakably audible & fun!
    """
    print(f"[BGM] Synthesizing upbeat Indie-Pop Stickman Song ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 116.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Cheerful C Major progression: Cmaj7 -> G6 -> Am7 -> Fmaj7
    chords = [
        (261.63, 329.63, 392.00, 493.88),
        (196.00, 246.94, 293.66, 329.63),
        (220.00, 261.63, 329.63, 392.00),
        (174.61, 220.00, 261.63, 329.63),
    ]
    bass_notes = [130.81, 98.00, 110.00, 87.31]
    # 8-bar cheerful marimba/synth melody (Part A bars 0-3, Part B bounce bars 4-7)
    melodies = [
        [(0.0, 523.25), (0.5, 659.25), (1.0, 783.99), (2.0, 659.25), (2.75, 587.33), (3.5, 523.25)],
        [(0.0, 587.33), (0.75, 659.25), (1.5, 587.33), (2.5, 493.88), (3.25, 392.00)],
        [(0.0, 440.00), (0.5, 523.25), (1.0, 659.25), (2.0, 523.25), (3.0, 493.88)],
        [(0.0, 523.25), (0.75, 587.33), (1.5, 659.25), (2.5, 523.25), (3.25, 440.00)],
        [(0.0, 783.99), (0.5, 880.00), (1.0, 783.99), (2.0, 659.25), (2.75, 587.33), (3.5, 659.25)],
        [(0.0, 587.33), (0.75, 783.99), (1.5, 659.25), (2.5, 587.33), (3.25, 493.88)],
        [(0.0, 523.25), (0.5, 659.25), (1.0, 783.99), (2.0, 880.00), (3.0, 783.99)],
        [(0.0, 659.25), (0.75, 587.33), (1.5, 523.25), (2.5, 587.33), (3.25, 659.25)],
    ]

    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(808)

    # Pre-synthesize crisp indie percussion one-shots
    kn = int(0.16 * sr)
    kt = np.linspace(0, 0.16, kn, dtype=np.float32)
    kick = 0.28 * np.sin(2 * np.pi * (112 * np.exp(-kt * 25) + 46) * kt) * np.exp(-kt * 16)

    sn = int(0.11 * sr)
    st = np.linspace(0, 0.11, sn, dtype=np.float32)
    snare_noise = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=20)
    snare = (0.14 * snare_noise + 0.12 * np.sin(2 * np.pi * 215 * st)) * np.exp(-st * 26)

    hn = int(0.045 * sr)
    ht = np.linspace(0, 0.045, hn, dtype=np.float32)
    hat = 0.055 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 58)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm sustained keyboard/organ pad with gentle rhythmic pump
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.035, 0.16, sr) * (0.85 + 0.15 * np.cos(2 * np.pi * t / beat))
        for j, freq in enumerate(chord):
            tone = 0.095 * np.sin(2 * np.pi * freq * t) + 0.032 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.4)
            pan = 0.36 + 0.28 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Bouncy upbeat acoustic guitar off-beat strums (beats 0, 1.5, 2.5, 3.5)
        for s_beat in (0.0, 1.0, 2.0, 2.5, 3.5):
            s0 = b0 + int(round(s_beat * beat * sr))
            sl = min(n - s0, int(0.42 * sr))
            if sl <= 0:
                continue
            ts = np.arange(sl, dtype=np.float32) / sr
            strum = np.zeros(sl, dtype=np.float32)
            for j, f in enumerate(chord):
                delay = j * 0.012
                m = np.maximum(0.0, ts - delay)
                strum += (0.048 * np.sin(2 * np.pi * f * m) + 0.022 * np.sin(2 * np.pi * f * 2.0 * m)) * np.exp(-m * 6.5) * (ts >= delay)
            bgm[s0 : s0 + sl, 0] += strum * 0.62
            bgm[s0 : s0 + sl, 1] += strum * 0.38

        # 3. Playful bouncy electric bass (beats 0, 1.5, 2.0, 3.0)
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.5), (2.0, 1.0), (3.0, 1.25)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.46 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.045 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 4.5) * _env(bl, 0.008, 0.06, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Playful marimba/bell stickman melody hook
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.55 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (
                0.105 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.2)
                + 0.040 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 18.0)
            ) * _env(ml, 0.004, 0.08, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.44
            bgm[ms0 : ms0 + ml, 1] += mel * 0.56

        # 5. Crisp indie groove drums (kick on 0 & 2.5, rim-snare on 1 & 3, 8th hi-hats)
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
                bgm[ss0 : ss0 + sl, 0] += snare[:sl] * 0.90
                bgm[ss0 : ss0 + sl, 1] += snare[:sl] * 1.10
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                gain = 0.72 if h_i % 2 == 0 else 0.42
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * gain * 1.08
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * gain * 0.92

    # Fade in & out smoothly, then normalize stem to 0.19 RMS for clearly audible BGM!
    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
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


def build_master_audio(force_tts: bool = False) -> Dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ref_path = prepare_reference_voice()
    segs = synthesize_all_cues(ref_path, force=force_tts)

    cursor = 0.0
    placed: List[Dict] = []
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

        sfx = make_stickman_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_stickman_indie_song(total_sec, TARGET_SAMPLE_RATE)
    # Smooth sidechain ducking: music stays clearly audible (~0.55x under voice, 1.0x in pauses!)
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

    # Group contiguous cues by `visual` scene with exact voice-synced `focus_timeline`
    scenes: List[Dict] = []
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
            le = round(s1 - s0, 3) if idx == len(sc["cues"]) - 1 else max(ls + 0.1, round(sc["cues"][idx + 1]["start"] - s0 - 0.04, 3))
            tl.append({"focus_slot": int(c["focus_slot"]), "local_start": ls, "local_end": le, "cue_id": c["id"]})
        sc["focus_timeline"] = tl

    report = {
        "topic": "Topic 8 — Google Play & App Store Rejected My App?! Top 7 Reasons Juniors Get Blocked",
        "voice_sample": str(VOICE_SAMPLE_PATH.relative_to(ROOT_DIR)),
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    # Export clean SRT subtitles
    srt_lines: List[str] = []
    for idx, item in enumerate(placed, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['subtitle']}\n")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    # Verify audible BGM RMS in speech vs pause windows
    m_wav, _ = sf.read(str(MASTER_AUDIO_PATH), dtype="float32")
    m_mono = m_wav.mean(axis=1)
    speech_mask = vo_env > 0.015
    pause_mask = (vo_env < 0.002) & (np.arange(len(m_mono)) > TARGET_SAMPLE_RATE * 2) & (np.arange(len(m_mono)) < len(m_mono) - TARGET_SAMPLE_RATE * 3)
    s_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[speech_mask] ** 2) + 1e-12)))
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

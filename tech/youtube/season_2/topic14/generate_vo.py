"""
YouTube Season 2 Topic #14 — 3D Paper-Cut Craft Shadowbox Edition
Push Notifications (FCM/APNs) & Deep Links (Open Exact Screen from Telegram/FB!)
- Dual-Host Khmer VO (`like_male.wav` Senior Mobile Lead + `khunneary_female.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 114 BPM F-Major Paper-Craft Marimba Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "senior": ROOT_DIR / "assets/voices/fun/like_male.wav",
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
        "id": "01a_cold_lost_click",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Lost Flash-Sale Conversion",
        "visual": "pc_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "whatsapp-notification.mp3",
        "tts_text": "បងអើយ! ក្រុមហ៊ុនយើងផ្ញើ Notification បញ្ចុះតម្លៃ 50 ភាគរយ ហើយផុស Link ក្នុង Telegram Channel! តែពេលភ្ញៀវចុចចូល វាបែរជាបើកទៅទំព័រ Home ទទេ ភ្ញៀវរកអីវ៉ាន់អត់ឃើញ បិទ App ចោលបាត់!",
        "subtitle": "ចុច Push Notification ឬ Link ពី Telegram -> បើកទៅ Home ទទេ មិនចំ Product Page?!",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Lost Flash-Sale Conversion",
        "visual": "pc_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ខាតលុយ Marketing ទទេៗដោយសារអត់បានធ្វើ Deep Linking ឲ្យត្រឹមត្រូវ! ថ្ងៃនេះយើងនឹងបើកសៀវភៅ Paper-Cut 3D បង្រៀនទាំង Push Notification FCM APNs និង Universal Links ឲ្យបើកចំ Screen 100 ភាគរយ!",
        "subtitle": "ខាតលុយ Ads ទទេ! រៀន FCM, APNs & Universal Links ឲ្យបើកចំ Screen 100%!",
    },

    # ───────────────────────── SCENE 02: PAPER-CUT TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Paper-Cut Guide: FCM, APNs & Deep Links",
        "visual": "pc_title_craft",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 14៖ Push Notifications និង Deep Links! វិធីធ្វើឲ្យការចុច Notification ឬ Link ពី Telegram និង Facebook បើកចំ Product, Order ឬ Chat ភ្លាមៗ!",
        "subtitle": "Season 2 EP 14: Push Notifications (FCM/APNs) & Deep Links (Telegram / FB)!",
    },
    {
        "id": "02b_title_stacks",
        "chapter_idx": 1,
        "chapter_label": "02 Paper-Cut Guide: FCM, APNs & Deep Links",
        "visual": "pc_title_craft",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "អនុវត្តបានពេញលេញទាំងលើ Flutter, React Native, Native iOS និង Android ជាមួយការរៀបចំ .well-known HTTPS និង Central Router កម្រិត Production!",
        "subtitle": "ពេញលេញលើ Flutter, RN, iOS & Android + HTTPS Universal Links & Central Router!",
    },

    # ───────────────────────── SCENE 03: HOW PUSH ARCHITECTURE WORKS ─────────────────────────
    {
        "id": "03a_device_token",
        "chapter_idx": 2,
        "chapter_label": "03 Under the Hood: FCM & APNs Flow",
        "visual": "pc_push_architecture",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "មើលដំណើរការ Push Notification ពីក្រោយ៖ ជំហានទីមួយ ពេល User បើក App និងចុច Allow — ទូរស័ព្ទទទួលបាន Device Token ពី Firebase FCM ឬ Apple APNs!",
        "subtitle": "Step 1 (Register Token): App សុំ Permission -> ទទួលបាន FCM / APNs Device Token!",
    },
    {
        "id": "03b_save_token",
        "chapter_idx": 2,
        "chapter_label": "03 Under the Hood: FCM & APNs Flow",
        "visual": "pc_push_architecture",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "among-us-reveal-sound.mp3",
        "tts_text": "ជំហានទីពីរ App ផ្ញើ Token នោះទៅរក្សាទុកក្នុង Database Backend ភ្ជាប់ជាមួយ `user_id` និង `platform` ព្រោះ User ម្នាក់អាច Login លើទូរស័ព្ទច្រើនគ្រឿង!",
        "subtitle": "Step 2 (Backend Store): Save Token ភ្ជាប់ user_id & platform (1 User = Multi-Device!)",
    },
    {
        "id": "03c_send_payload",
        "chapter_idx": 2,
        "chapter_label": "03 Under the Hood: FCM & APNs Flow",
        "visual": "pc_push_architecture",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ជំហានទីបី ពេលមាន Order ថ្មី Backend ហៅ FCM HTTP v1 API ដោយផ្ញើទាំង `notification` (Title & Body) និង `data` JSON (មាន route ដូចជា `/order/8841`) ជាមួយគ្នា!",
        "subtitle": "Step 3 (FCM v1 API): ផ្ញើ `notification` + `data: { route: '/order/8841' }` ជាមួយគ្នា!",
    },

    # ───────────────────────── SCENE 04: THE 3 APP STATES JUNIORS FORGET ─────────────────────────
    {
        "id": "04a_foreground",
        "chapter_idx": 3,
        "chapter_label": "04 The 3 App States Juniors Forget",
        "visual": "pc_three_app_states",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "oh-no.mp3",
        "tts_text": "ស្ថានភាពទីមួយ៖ Foreground (App កំពុងបើកលើអេក្រង់)! ទាំង iOS និង Android មិនបង្ហាញផ្ទាំង Banner ខាងលើស្វ័យប្រវត្តិទេ — ប្អូនត្រូវចាប់ `onMessage` រួចបង្ហាញតាម Local Notification!",
        "subtitle": "State 1 (Foreground): App កំពុងបើក -> ចាប់ onMessage + បង្ហាញ Local Notification!",
    },
    {
        "id": "04b_background",
        "chapter_idx": 3,
        "chapter_label": "04 The 3 App States Juniors Forget",
        "visual": "pc_three_app_states",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "ស្ថានភាពទីពីរ៖ Background (App នៅផ្ទៃខាងក្រោយ)! ពេលភ្ញៀវចុចលើ Notification, Callback `onMessageOpenedApp` នឹងដើរភ្លាម រួចយើងអាន `message.data['route']` ហើយ Navigate ទៅ Screen នោះ!",
        "subtitle": "State 2 (Background): User ចុចលើ Banner -> onMessageOpenedApp នាំទៅ Screen!",
    },
    {
        "id": "04c_terminated",
        "chapter_idx": 3,
        "chapter_label": "04 The 3 App States Juniors Forget",
        "visual": "pc_three_app_states",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "និងស្ថានភាពទីបីដែល Junior 90 ភាគរយភ្លេច៖ Terminated Cold-Start (User អូសបិទ App ចោលបាត់)! ត្រូវហៅ `getInitialMessage()` ពេលបើក App ដំបូង ទើបចុច Notification ហើយចូលចំ Screen បាន!",
        "subtitle": "State 3 (Terminated Cold-Start): ហាមភ្លេច `getInitialMessage()` ពេលបើក App ដំបូង!",
    },

    # ───────────────────────── SCENE 05: CUSTOM SCHEME VS UNIVERSAL / APP LINKS ─────────────────────────
    {
        "id": "05a_custom_scheme",
        "chapter_idx": 4,
        "chapter_label": "05 Custom Scheme vs Universal & App Links",
        "visual": "pc_deeplink_types",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.70,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ចុះសម្រាប់ Link វិញបង? ខ្ញុំសរសេរ Custom Scheme ដូចជា `myshop://product/42` តែពេលផ្ញើចូល Telegram ឬ Facebook វាមិនអាចចុចជា Link ពណ៌ខៀវបានផង!",
        "subtitle": "Custom Scheme (`myshop://...`): Telegram & FB មិនស្គាល់ជា Link + គ្មាន Fallback!",
    },
    {
        "id": "05b_universal_links",
        "chapter_idx": 4,
        "chapter_label": "05 Custom Scheme vs Universal & App Links",
        "visual": "pc_deeplink_types",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ដាច់ខាតត្រូវប្រើ HTTPS Universal Links លើ iOS និង App Links លើ Android ដូចជា `https://shop.kh/product/42`! បើភ្ញៀវមាន App វាបើកចំ App ភ្លាម តែបើអត់ App វាបើកគេហទំព័រ Web ស្អាត!",
        "subtitle": "HTTPS Universal/App Links (`https://shop.kh/p/42`): មាន App បើក App | អត់ App បើក Web!",
    },
    {
        "id": "05c_well_known",
        "chapter_idx": 4,
        "chapter_label": "05 Custom Scheme vs Universal & App Links",
        "visual": "pc_deeplink_types",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ដើម្បីឲ្យ Apple និង Google ទទួលស្គាល់ យើងគ្រាន់តែដាក់ File JSON ពីរគឺ `apple-app-site-association` និង `assetlinks.json` នៅក្នុង Folder `/.well-known/` លើ Domain HTTPS របស់យើង!",
        "subtitle": "Host HTTPS JSON: `/.well-known/apple-app-site-association` & `assetlinks.json`!",
    },

    # ───────────────────────── SCENE 06: FIXING TELEGRAM & FACEBOOK IN-APP BROWSERS ─────────────────────────
    {
        "id": "06a_tg_trap",
        "chapter_idx": 5,
        "chapter_label": "06 Fixing Telegram & Facebook WebViews",
        "visual": "pc_telegram_fb_fix",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.70,
        "sfx": "thinking-theme.mp3",
        "tts_text": "អាណិតតែ Telegram និង Facebook App នៅកម្ពុជា! ពេលខ្លះចុច Link HTTPS ក្នុង Messenger ឬ Telegram វាបើកក្នុង In-App Browser សិន មិនលោតចូល Native App ភ្លាមទេ! ធ្វើម៉េចបង?",
        "subtitle": "បញ្ហានៅកម្ពុជា: Telegram & Facebook In-App WebView ឃាត់ Link មិនឲ្យលោតចូល App!",
    },
    {
        "id": "06b_smart_landing",
        "chapter_idx": 5,
        "chapter_label": "06 Fixing Telegram & Facebook WebViews",
        "visual": "pc_telegram_fb_fix",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "ដំណោះស្រាយឆ្លាតវៃ៖ ធ្វើ Smart Web Fallback Page ត្រង់ URL នោះ! បង្ហាញរូបទំនិញជាមួយប៊ូតុងធំៗថា 'បើកក្នុង App' ដែល Redirect ទៅ `https://shop.kh/...` ឬ Play Store និង App Store!",
        "subtitle": "Smart Fallback Page: បង្ហាញ Preview + ប៊ូតុង 'បើកក្នុង App' / Download Store!",
    },
    {
        "id": "06c_deferred_link",
        "chapter_idx": 5,
        "chapter_label": "06 Fixing Telegram & Facebook WebViews",
        "visual": "pc_telegram_fb_fix",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "ហើយបើភ្ញៀវអត់ទាន់មាន App ហើយចុចដំឡើងថ្មី ប្រើ Deferred Deep Link ឬ Play Install Referrer API ដើម្បីឲ្យបើក App ដំបូងភ្លាម ចូលចំទំនិញ ឬលេខកូដណែនាំភ្លាម!",
        "subtitle": "Pro Touch: Deferred Deep Link / Install Referrer -> Install រួចបើកចំ Product ភ្លាម!",
    },

    # ───────────────────────── SCENE 07: UNIFIED ROUTER ARCHITECTURE ─────────────────────────
    {
        "id": "07a_unified_json",
        "chapter_idx": 6,
        "chapter_label": "07 Unified Deep Link & Notification Router",
        "visual": "pc_payload_router",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "ការរចនាកូដស្អាត៖ កុំសរសេរ `if/else` រញ៉េរញ៉ៃពីរកន្លែងផ្សេងគ្នា! ត្រូវឲ្យទាំង Push Notification និង Deep Link បម្លែងមកជា `route_path` តែមួយដូចជា `/product/42` ឬ `/order/8841`!",
        "subtitle": "Unified Route Contract: ទាំង FCM Payload & URL Link បម្លែងជា `/product/42` តែ 1!",
    },
    {
        "id": "07b_go_router",
        "chapter_idx": 6,
        "chapter_label": "07 Unified Deep Link & Notification Router",
        "visual": "pc_payload_router",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "among-us-reveal-sound.mp3",
        "tts_text": "រួចបញ្ជូនចូល Central Router ដូចជា GoRouter លើ Flutter, Expo Router លើ React Native ឬ Jetpack Navigation! នោះទាំង App Link និង Notification ប្រើ Code ផ្លូវតែមួយដូចគ្នា!",
        "subtitle": "Central Router (GoRouter / Expo Router / AppNavigator) — 1 Handler សម្រាប់គ្រប់ផ្លូវ!",
    },
    {
        "id": "07c_auth_guard",
        "chapter_idx": 6,
        "chapter_label": "07 Unified Deep Link & Notification Router",
        "visual": "pc_payload_router",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "សំខាន់បំផុតគឺ Auth Redirect Guard! បើភ្ញៀវចុច Link ចូលទំព័រ Order តែមិនទាន់ Login — Router រុញទៅ Login សិន រួចកត់ចាំផ្លូវដើម `/order/8841` ដើម្បីនាំទៅចំទំព័រក្រោយ Login ជោគជ័យ!",
        "subtitle": "Auth Guard Redirect: មិនទាន់ Login -> Login រួចនាំទៅ `/order/8841` វិញស្វ័យប្រវត្តិ!",
    },

    # ───────────────────────── SCENE 08: IOS & ANDROID PRODUCTION GOTCHAS ─────────────────────────
    {
        "id": "08a_android_13",
        "chapter_idx": 7,
        "chapter_label": "08 Classic iOS & Android Gotchas",
        "visual": "pc_ios_android_gotchas",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "oh-no.mp3",
        "tts_text": "អន្ទាក់ Android 13 ឡើងទៅ៖ ត្រូវសុំ Permission `POST_NOTIFICATIONS` ផ្ទាល់ភ្នែក User ហើយបង្កើត NotificationChannel ដែលមាន High Importance ទើប Notification លោត Popup និងឮសំឡេង!",
        "subtitle": "Gotcha 1 (Android 13+): សុំ `POST_NOTIFICATIONS` + High Importance Channel!",
    },
    {
        "id": "08b_ios_p8",
        "chapter_idx": 7,
        "chapter_label": "08 Classic iOS & Android Gotchas",
        "visual": "pc_ios_android_gotchas",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "អន្ទាក់ iOS៖ ពេលភ្ជាប់ APNs ជាមួយ Firebase ត្រូវប្រើ Key `.p8` ជំនួស Certificate `.p12` ព្រោះ `.p8` មិនចេះផុតកំណត់រៀងរាល់ឆ្នាំធ្វើឲ្យស្ងាត់ Notification លើ iPhone ទេ!",
        "subtitle": "Gotcha 2 (iOS APNs): ប្រើ `.p8` Auth Key (មិនផុតកំណត់រៀងរាល់ឆ្នាំដូច `.p12`!)",
    },
    {
        "id": "08c_token_refresh",
        "chapter_idx": 7,
        "chapter_label": "08 Classic iOS & Android Gotchas",
        "visual": "pc_ios_android_gotchas",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "និងទីបី៖ ស្តាប់ `onTokenRefresh` ដើម្បី Update Token ថ្មីឡើង Backend និងពេល User ចុច Logout ត្រូវហៅ `deleteToken()` ការពារកុំឲ្យគណនីចាស់នៅតែផ្ញើសារសម្ងាត់ចូលទូរស័ព្ទនោះ!",
        "subtitle": "Gotcha 3 (Privacy): Sync `onTokenRefresh` & ហៅ `deleteToken()` ពេល Logout!",
    },

    # ───────────────────────── SCENE 09: SHIP CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Push & Deep Link Ship Checklist",
        "visual": "pc_production_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "Checklist ទាំង 4 មុន Ship Notification និង Deep Link! ទីមួយ៖ គ្រប់គ្រងទាំង 3 ស្ថានភាពគឺ Foreground, Background និង Terminated `getInitialMessage()`!",
        "subtitle": "Ship #01: Handle គ្រប់ 3 States (Foreground, Background, Terminated)!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Push & Deep Link Ship Checklist",
        "visual": "pc_production_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ Host `assetlinks.json` និង `apple-app-site-association` លើ HTTPS `/.well-known/` បូក Smart Fallback Page សម្រាប់ Telegram និង Facebook!",
        "subtitle": "Ship #02: HTTPS `/.well-known/` Verified + Smart Telegram/FB Web Fallback!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Push & Deep Link Ship Checklist",
        "visual": "pc_production_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ប្រើ Unified Router តែមួយជាមួយ Auth Guard Redirect ហើយលុប FCM Token ចោលពេលភ្ញៀវ Logout!",
        "subtitle": "Ship #03: Unified Router + Auth Guard Redirect + Delete Token on Logout!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Push & Deep Link Ship Checklist",
        "visual": "pc_production_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ តេស្តពិតលើទូរស័ព្ទ iOS និង Android ពេលបិទ App ចោល ដោយផ្ញើ Link ចូល Telegram Saved Messages មកចុចសាកមើលផ្ទាល់!",
        "subtitle": "Ship #04: តេស្ត Cold-Start លើ iPhone & Android ពិតតាម Telegram Link!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #15 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Recap & Next Episode (Topic #15)",
        "visual": "pc_outro_next15",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "capture_sound.mp3",
        "tts_text": "រួចរាល់ហើយ! ចាប់ពីថ្ងៃនេះគ្រប់ Notification និង Telegram Link នឹងនាំភ្ញៀវចំទំព័រទិញទំនិញភ្លាមៗ! ចុច Like និង Subscribe Tech Time ដើម្បីរៀនបន្ត!",
        "subtitle": "100% Conversion! Notification & Link នាំភ្ញៀវចំទំព័រគោលដៅ! Subscribe Tech Time!",
    },
    {
        "id": "10b_next_topic15",
        "chapter_idx": 9,
        "chapter_label": "10 Recap & Next Episode (Topic #15)",
        "visual": "pc_outro_next15",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 15៖ Clean Architecture ឬ Feature-First Folders?! ឈប់រៀប Folder ស្មុគស្មាញហួសហេតុទៀត — មកមើលរបៀបរៀប Project ស្អាតសម្រាប់ Team ធំនៅភាគបន្ទាប់!",
        "subtitle": "ភាគបន្ទាប់ EP 15: Clean Architecture vs Feature-First Folders (3D Claymation Edition)!",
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


def synth_papercraft_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    114 BPM F-Major Warm Tactile Paper-Craft Marimba Song:
    - Cheerful Rhodes chords (FMaj7 -> Dm7 -> BbMaj7 -> C9sus4)
    - Wooden marimba eighth-note bounce + warm electric bass + crisp shaker groove
    - Normalized to 0.19 RMS for unmistakably audible, bright craft atmosphere
    """
    print(f"[BGM] Synthesizing 114 BPM F-Major Paper-Craft Marimba Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 114.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # FMaj7 -> Dm7 -> BbMaj7 -> C6
    chords = [
        (174.61, 220.00, 261.63, 329.63),
        (146.83, 174.61, 220.00, 261.63),
        (233.08, 293.66, 349.23, 440.00),
        (196.00, 261.63, 329.63, 440.00),
    ]
    bass_notes = [87.31, 73.42, 116.54, 130.81]
    marimbas = [
        [(0.0, 698.46), (0.5, 587.33), (1.0, 523.25), (2.0, 659.25), (3.0, 587.33)],
        [(0.0, 523.25), (0.75, 587.33), (1.5, 698.46), (2.5, 587.33), (3.25, 523.25)],
        [(0.0, 783.99), (0.75, 698.46), (1.5, 587.33), (2.5, 523.25)],
        [(0.0, 587.33), (1.0, 659.25), (2.0, 698.46), (3.0, 783.99)],
    ]

    rng = np.random.default_rng(14014)
    kn = int(0.16 * sr)
    kt = np.linspace(0, 0.16, kn, dtype=np.float32)
    kick = 0.24 * np.sin(2 * np.pi * (102 * np.exp(-kt * 24) + 46) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=4) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=18)
    snare = (0.11 * sn_n + 0.09 * np.sin(2 * np.pi * 245 * st)) * np.exp(-st * 28)

    hn = int(0.028 * sr)
    ht = np.linspace(0, 0.028, hn, dtype=np.float32)
    hat = 0.044 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4)) * np.exp(-ht * 74)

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
            tone = 0.088 * np.sin(2 * np.pi * freq * t) + 0.028 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.4)
            pan = 0.30 + 0.40 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Crisp marimba pulse
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.22 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            mar = (0.058 * np.sin(2 * np.pi * pf * tp) + 0.016 * np.sin(2 * np.pi * pf * 4.0 * tp) * np.exp(-tp * 22.0)) * np.exp(-tp * 12.0) * _env(pl, 0.003, 0.04, sr)
            pan_a = 0.36 if step_i % 2 == 0 else 0.64
            bgm[p0 : p0 + pl, 0] += mar * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += mar * pan_a

        # Warm bouncy bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.0), (2.5, 1.122), (3.5, 1.0)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.65 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.5) * _env(bl, 0.01, 0.10, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Lead marimba melody hook
        for step_b, mf in marimbas[b % len(marimbas)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.55 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.092 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.0) + 0.025 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 24.0)) * _env(ml, 0.004, 0.08, sr)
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
                g = 0.70 if h_i % 2 == 0 else 0.42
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

    bgm = synth_papercraft_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 14 — Push Notifications (FCM/APNs) & Deep Links (Telegram / FB)",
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

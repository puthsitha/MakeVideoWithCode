"""
YouTube Season 2 Topic #18 — 2.5D Phnom Penh Map Parallax Edition
Real-Time Tracking & Chat Under the Hood (Grab / Foodpanda / WebSockets)
- Dual-Host Khmer VO (`4T5_Male.wav` Senior Realtime Architect + `khunneary_female.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 120 BPM E-Minor / G-Major Twilight Synthwave City-Drive Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
        "id": "01a_cold_jumpy_pin",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Why Does My Map Rider Pin Jump & Drain Battery?!",
        "visual": "mp_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "បងអើយ! ខ្ញុំសាកធ្វើ App ដឹកជញ្ជូនដូច Grab និង Foodpanda តែរូបម៉ូតូលើផែនទីលោតផ្លោះអគារ ថ្មទូរស័ព្ទអ្នកដឹកហូតអស់ក្នុង 2 ម៉ោង ហើយពេលចូលជណ្តើរយន្ត Chat ដាច់បាត់អស់!",
        "subtitle": "ម៉ូតូលើផែនទីលោតឆ្លងអគារ ថ្មទូរស័ព្ទអស់ក្នុង 2 ម៉ោង & Chat បាត់សារពេលអ៊ីនធឺណិតរលត់?!",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Why Does My Map Rider Pin Jump & Drain Battery?!",
        "visual": "mp_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ដោយសារអ្នកហៅ REST Polling មួយវិនាទីម្ដង ហើយមិនបានធ្វើ Smooth GPS Interpolation! ថ្ងៃនេះ យើងនឹងបកស្រាយបច្ចេកទេស WebSockets, Live GPS និង Chat Real-Time ទាំងអស់!",
        "subtitle": "បញ្ឈប់ HTTP Polling! រៀន WebSockets, Smooth GPS, Battery Optimization & Auto-Reconnect!",
    },

    # ───────────────────────── SCENE 02: 2.5D MAP PARALLAX TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 2.5D Phnom Penh Map: Real-Time Tracking & Chat",
        "visual": "mp_title_map",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 18៖ App ដឹកជញ្ជូន និង Chat Real-Time ដើរយ៉ាងម៉េចក្រោមផ្ទាំងអេក្រង់?! សម្រាប់ Flutter, React Native, Kotlin, Swift និង Node ឬ Go Backend!",
        "subtitle": "Season 2 EP 18: Real-Time Tracking & Chat Under the Hood (Grab / Foodpanda / WebSockets)!",
    },
    {
        "id": "02b_title_pillars",
        "chapter_idx": 1,
        "chapter_label": "02 2.5D Phnom Penh Map: Real-Time Tracking & Chat",
        "visual": "mp_title_map",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "គ្របដណ្តប់ទាំង WebSockets Full-Duplex, Haversine និង Map Snapping, Foreground Location Service, Exponential Backoff និង Redis Geo Scaling!",
        "subtitle": "WebSockets • Lerp Smooth Marker • Battery Guard • Ack/Seq Chat • Redis GEO Scaling!",
    },

    # ───────────────────────── SCENE 03: HTTP POLLING VS WEBSOCKETS ─────────────────────────
    {
        "id": "03a_polling_disaster",
        "chapter_idx": 2,
        "chapter_label": "03 Transport Wars: HTTP Polling vs WebSockets vs SSE",
        "visual": "mp_polling_vs_ws",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "emotional-damage.mp3",
        "tts_text": "កំហុសលេខមួយ៖ ប្រើ Timer Call API get rider location រៀងរាល់មួយវិនាទី! បើមានអ្នកដឹកមួយពាន់នាក់ Backend ត្រូវទទួល Request មួយពាន់ដងក្នុងមួយវិនាទី ជាមួយ TLS Handshake ដ៏ធ្ងន់!",
        "subtitle": "HTTP Polling Bug: 1,000 Drivers = 1,000 REST Requests/s (`GET /rider/location`) + Heavy TLS Handshake!",
    },
    {
        "id": "03b_websockets_power",
        "chapter_idx": 2,
        "chapter_label": "03 Transport Wars: HTTP Polling vs WebSockets vs SSE",
        "visual": "mp_polling_vs_ws",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "អ៊ីចឹង WebSockets ខុសគ្នាម៉េចបង? វាបើកបំពង់ TCP តែមួយជាប់រហូត ទាំងទូរស័ព្ទ និង Server អាចបាញ់ Frame ទិន្នន័យតូចៗ 40 Bytes ទៅវិញទៅមកក្នុងពេលត្រឹម 40 Milliseconds!",
        "subtitle": "WebSockets (`wss://`): បំពង់ Full-Duplex តែ 1 — ទំហំត្រឹម 40 Bytes/Msg & Latency 40ms!",
    },
    {
        "id": "03c_sse_note",
        "chapter_idx": 2,
        "chapter_label": "03 Transport Wars: HTTP Polling vs WebSockets vs SSE",
        "visual": "mp_polling_vs_ws",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "ចំណែក Server-Sent Events ក៏ល្អសម្រាប់ខាង Customer ដែលគ្រាន់តែមើល Rider ផ្លាស់ទីមួយទិស ព្រោះ Auto-Reconnect ស្វ័យប្រវត្តិលើ HTTP ធម្មតា តែបើមាន Chat ពីរទិស WebSockets ឈ្នះដាច់!",
        "subtitle": "Pro Pick: Customer Viewer អាចប្រើ SSE ឬ WS — Chat & Driver Upstream ប្រើ WebSockets / MQTT!",
    },

    # ───────────────────────── SCENE 04: SMOOTH LIVE GPS PIN (NO JUMPING!) ─────────────────────────
    {
        "id": "04a_gps_jitter",
        "chapter_idx": 3,
        "chapter_label": "04 Why Grab Rider Icons Glide Smoothly (No Teleporting!)",
        "visual": "mp_gps_smoothing",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.65,
        "sfx": "huh.mp3",
        "tts_text": "តែបង! ពេលម៉ូតូនៅភ្នំពេញបើកក្រោមស្ពានអាកាស ឬជិតអគារខ្ពស់ Signal GPS លោតខុស 30 ម៉ែត្រ និង Update តែ 4 វិនាទីម្ដង ហេតុអ្វី Grab នៅតែរអិលម៉ូតូតាមផ្លូវបានស្អាត?",
        "subtitle": "GPS Reality: ទទួល Coordinates ថ្មីរាល់ 3-5 វិនាទី & មាន Error 10-30m ពេលជិតអគារខ្ពស់!",
    },
    {
        "id": "04b_lerp_bearing",
        "chapter_idx": 3,
        "chapter_label": "04 Why Grab Rider Icons Glide Smoothly (No Teleporting!)",
        "visual": "mp_gps_smoothing",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "អាថ៌កំបាំងគឺ Client-Side Interpolation! ពេលបានចំណុច B ថ្មី កុំប្តូរ Marker ភ្លាម — ត្រូវ Animate ផ្លាស់ទីពី A ទៅ B និងបង្វិលមុំ bearing យឺតៗតាម Polyline ផ្លូវក្នុងរយៈពេលបីវិនាទី!",
        "subtitle": "Interpolation + Bearing: ប្រើ `lerp(latA, latB, t)` & Smooth Rotate Heading រយៈពេល 3s!",
    },
    {
        "id": "04c_kalman_snap",
        "chapter_idx": 3,
        "chapter_label": "04 Why Grab Rider Icons Glide Smoothly (No Teleporting!)",
        "visual": "mp_gps_smoothing",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "បន្ថែមពីនេះ Driver App ត្រូវច្រោះ Accuracy៖ បើ accuracy ធំជាង 40 ម៉ែត្រ ឬល្បឿនលោតមិនសមហេតុផល ត្រូវទម្លាក់ចោល រួចប្រើ Map-Matching ឬ Polyline Snap ដើម្បីចាប់ម៉ូតូឲ្យជាប់លើទ្រូងផ្លូវ!",
        "subtitle": "Noise Filter + Road Snap: ចោលកញ្ចប់ `accuracy > 40m` & Snap Marker លើ Route Polyline!",
    },

    # ───────────────────────── SCENE 05: BATTERY DRAIN & BACKGROUND GPS ─────────────────────────
    {
        "id": "05a_adaptive_interval",
        "chapter_idx": 4,
        "chapter_label": "05 Battery Survival: Background GPS Without 2-Hour Drain",
        "visual": "mp_battery_survival",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ដើម្បីកុំឲ្យអស់ថ្មក្នុងពីរម៉ោង Driver App មិនបើក High-Accuracy GPS រហូតទេ៖ ពេលឈប់ស្តុប ឬរង់ចាំអីវ៉ាន់ ប្រើ distanceFilter 15 ម៉ែត្រ ដើម្បីឲ្យ GPS សម្រាកពេលម៉ូតូមិនកម្រើក!",
        "subtitle": "Battery #01: `distanceFilter = 15m` + Adaptive Frequency — ឈប់កម្រើក គឺកាត់ GPS Rate!",
    },
    {
        "id": "05b_fg_service",
        "chapter_idx": 4,
        "chapter_label": "05 Battery Survival: Background GPS Without 2-Hour Drain",
        "visual": "mp_battery_survival",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ហើយពេលអ្នកដឹកបិទអេក្រង់បើកម៉ូតូ? លើ Android ត្រូវបើក Foreground Service Notification ឯ iOS ត្រូវបើក Background Location Mode ទើប OS មិនសម្លាប់ App ចោល!",
        "subtitle": "Background Survival: Android Foreground Service + iOS `allowsBackgroundLocationUpdates`!",
    },
    {
        "id": "05c_batch_pings",
        "chapter_idx": 4,
        "chapter_label": "05 Battery Survival: Background GPS Without 2-Hour Drain",
        "visual": "mp_battery_survival",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "កុំទុក Map និង WebSocket ទាញទិន្នន័យពេល Customer បើក App ទៅ Background — ចូល AppLifecycleState paused ភ្លាម ត្រូវផ្តាច់ Location Stream ខាង Customer ដើម្បីសន្សំថ្មភ្លាម!",
        "subtitle": "Customer Lifecycle Guard: Unsubscribe Map Stream ពេល User បិទ App ទៅ Background!",
    },

    # ───────────────────────── SCENE 06: RECONNECT & HEARTBEAT LOGIC ─────────────────────────
    {
        "id": "06a_half_open_socket",
        "chapter_idx": 5,
        "chapter_label": "06 Bulletproof WebSockets: Heartbeat & Exponential Backoff",
        "visual": "mp_reconnect_heartbeat",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "ពេលអ្នកដឹកជិះចូលជណ្តើរយន្ត ឬប្តូរពី Wi-Fi ទៅ 4G Socket អាចស្លាប់ស្ងាត់ៗដោយ UI មិនដឹង! ត្រូវផ្ញើ Ping Pong Heartbeat រៀងរាល់ 15 ទៅ 25 វិនាទី ដើម្បីរកសញ្ញាដាច់ភ្លាម!",
        "subtitle": "Ping/Pong Heartbeat (15-25s): ចាប់ដឹង Half-Open Dead Socket ភ្លាមពេលប្ដូរ Wi-Fi -> 4G!",
    },
    {
        "id": "06b_backoff_jitter",
        "chapter_idx": 5,
        "chapter_label": "06 Bulletproof WebSockets: Heartbeat & Exponential Backoff",
        "visual": "mp_reconnect_heartbeat",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ហើយពេលដាច់ Server ឬអ៊ីនធឺណិត ហាមប្រើ While Loop Connect ភ្លាមៗ! ត្រូវប្រើ Exponential Backoff និង Random Jitter កុំឲ្យ Users ប្រាំម៉ឺននាក់សម្រុកវាយ Server ដួលព្រមគ្នា!",
        "subtitle": "Exponential Backoff + Jitter (1s -> 2s -> 4s..30s): ការពារ Thundering Herd បុក Server ដួល!",
    },
    {
        "id": "06c_offline_sync",
        "chapter_idx": 5,
        "chapter_label": "06 Bulletproof WebSockets: Heartbeat & Exponential Backoff",
        "visual": "mp_reconnect_heartbeat",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "រៀងរាល់ពេល Reconnect ជោគជ័យ ត្រូវបាញ់ last seen message ID ឬ Request Sync Delta ភ្លាមដើម្បីទាញសារ Chat និងស្ថានភាព Order ដែលខកខានកំឡុងពេលអត់សេវាមកវិញ 100 ភាគរយ!",
        "subtitle": "Zero Lost Messages: បាញ់ `sync?after=last_seq` ភ្លាមក្រោយ Reconnect ជោគជ័យ!",
    },

    # ───────────────────────── SCENE 07: REAL-TIME CHAT ARCHITECTURE ─────────────────────────
    {
        "id": "07a_optimistic_ui",
        "chapter_idx": 6,
        "chapter_label": "07 Real-Time Chat Architecture (Instant Send & Zero Duplicates)",
        "visual": "mp_chat_architecture",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ដើម្បីឲ្យ Chat លឿនដូច Telegram៖ ចុច Send ភ្លាម ត្រូវបង្ហាញលើអេក្រង់ភ្លាមដោយប្រើ Optimistic UI និងលេខកូដអ្នកប្រើប្រាស់ ជាមួយស្ថានភាពកំពុងផ្ញើ!",
        "subtitle": "Chat #01 (Optimistic UI): បង្ហាញសារភ្លាមក្នុង 0ms + លេខកូដអ្នកប្រើប្រាស់ (`client_uuid`) ការពារផ្ញើស្ទួន!",
    },
    {
        "id": "07b_ack_double_tick",
        "chapter_idx": 6,
        "chapter_label": "07 Real-Time Chat Architecture (Instant Send & Zero Duplicates)",
        "visual": "mp_chat_architecture",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ពេល Server រក្សាទុកក្នុង DB រួច បាញ់ ACK ត្រឡប់មកប្តូរ Status ជា Sent ធីកមួយ ហើយពេលអ្នកដឹកបើកអាន បាញ់ READ Receipt ប្ដូរជាធីកពីរពណ៌ខៀវ!",
        "subtitle": "Chat #02 (Status Pipeline): `SENDING` -> Server `ACK` (✓) -> `DELIVERED` -> `READ` (✓✓)!",
    },
    {
        "id": "07c_fcm_offline_push",
        "chapter_idx": 6,
        "chapter_label": "07 Real-Time Chat Architecture (Instant Send & Zero Duplicates)",
        "visual": "mp_chat_architecture",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ចុះបើភាគីម្ខាងទៀតបិទ App ចោលមិនមាន WebSocket Connect? ប្រព័ន្ធ Chat Server ត្រូវតែពិនិត្យ Online Registry — បើ Offline ត្រូវទម្លាក់ទៅ Firebase FCM ឬ APNs Push Notification ភ្លាម!",
        "subtitle": "Hybrid Presence Fallback: មាន WS = បាញ់ Direct Socket | Offline = លោតទៅ FCM / APNs!",
    },

    # ───────────────────────── SCENE 08: BACKEND SCALING (REDIS GEO) ─────────────────────────
    {
        "id": "08a_redis_geo",
        "chapter_idx": 7,
        "chapter_label": "08 Backend Scale: Redis GEO & Pub/Sub for 50k Drivers",
        "visual": "mp_backend_scale",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "កុំ update ទីតាំង drivers ចូល PostgreSQL រៀងរាល់បីវិនាទីសម្រាប់អ្នកដឹកប្រាំម៉ឺននាក់! ត្រូវរក្សាទុក Live Coordinates ក្នុង Redis RAM ដោយប្រើ GEOADD និង GEORADIUS រកអ្នកដឹកជិតបំផុតក្នុងមួយ Millisecond!",
        "subtitle": "Redis GEO (`GEOADD` / `GEOSEARCH`): រកអ្នកដឹកជុំវិញហាង 3km ក្នុង 1ms (កុំ Spam SQL!)",
    },
    {
        "id": "08b_redis_pubsub",
        "chapter_idx": 7,
        "chapter_label": "08 Backend Scale: Redis GEO & Pub/Sub for 50k Drivers",
        "visual": "mp_backend_scale",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "បើ Backend មាន WebSocket Servers ដប់ម៉ាស៊ីន តើ Room Order តែមួយនិយាយឆ្លងម៉ាស៊ីនយ៉ាងម៉េច? ប្រើ Redis Pub Sub ឬ NATS និង Kafka Channel ដូចជា order 8841 ដើម្បី Fan-Out ឆ្លង Nodes!",
        "subtitle": "Multi-Node Fan-Out: ប្រើ Redis Pub/Sub ឬ NATS ភ្ជាប់ WebSocket Nodes ទាំងអស់ចូលគ្នា!",
    },
    {
        "id": "08c_geohash_privacy",
        "chapter_idx": 7,
        "chapter_label": "08 Backend Scale: Redis GEO & Pub/Sub for 50k Drivers",
        "visual": "mp_backend_scale",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "និងសំខាន់បំផុតរឿង Privacy៖ Customer អាចមើលឃើញទីតាំងផ្ទាល់របស់អ្នកដឹកតែពេល Order កំពុងដំណើរការប៉ុណ្ណោះ — Order ដល់ដៃរួចភ្លាម Server ត្រូវផ្តាច់ Permission Room ចោលភ្លាម!",
        "subtitle": "Auth & Scope Guard: ទទួល Coordinates បានតែម្ចាស់ Order Active — ចប់ Delivery = Close Room!",
    },

    # ───────────────────────── SCENE 09: REALTIME PRODUCTION CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Production Real-Time Checklist",
        "visual": "mp_realtime_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "Checklist ទាំងបួនមុនបើក Live Map និង Chat! ទីមួយ៖ ប្រើ WebSockets ឬ SSE ជំនួស HTTP Polling រៀងរាល់មួយវិនាទី!",
        "subtitle": "Live #01: Replace 1s REST Polling with Full-Duplex `wss://` WebSockets (or SSE)!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Production Real-Time Checklist",
        "visual": "mp_realtime_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ប្រើ distanceFilter និង Foreground Service លើអ្នកដឹក និង Smooth lerp ជាមួយ Bearing Rotation លើផែនទីភ្ញៀវ!",
        "subtitle": "Live #02: Driver `distanceFilter` + Foreground Service & Customer Smooth Marker Lerp!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Production Real-Time Checklist",
        "visual": "mp_realtime_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ដាក់ Ping Pong Heartbeat, Exponential Backoff ជាមួយ Jitter និងលេខកូដអ្នកប្រើប្រាស់ បូក Reconnect Delta Sync!",
        "subtitle": "Live #03: Ping/Pong Heartbeat + Jitter Backoff + `client_uuid` Ack & Delta Sync!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 4-Point Production Real-Time Checklist",
        "visual": "mp_realtime_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបួន៖ រក្សា Live Location ក្នុង Redis GEO និង Pub Sub ហើយបាញ់ FCM Push ពេល Chat ភាគីម្ខាងទៀត Offline!",
        "subtitle": "Live #04: Redis GEO + Pub/Sub Fan-Out & FCM/APNs Fallback When Socket Is Offline!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #19 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 19",
        "visual": "mp_outro_next19",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ម៉ូតូរអិលស្អាតលើផែនទី សន្សំថ្មប្រាំបួនម៉ោង និង Chat មិនដែលបាត់សារ! កុំភ្លេច Save និង Share វីដេអូនេះឲ្យមិត្តភក្តិ Dev!",
        "subtitle": "Smooth Map + Long Battery + Zero Lost Chats! Save & Share Tech Time!",
    },
    {
        "id": "10b_next_topic19",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Next Episode 19",
        "visual": "mp_outro_next19",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "cash-register.mp3",
        "tts_text": "ភាគបន្ទាប់៖ ធ្វើ Freelance ឬធ្វើការក្រុមហ៊ុននៅកម្ពុជា?! មកមើលរបៀបគិតថ្លៃធ្វើ App 500 ដុល្លារ ទល់ 5,000 ដុល្លារ និងការពារកុំឲ្យភ្ញៀវបោកក្នុងកំណែ Hand-Inked Comic ជួបគ្នាភាគបន្ទាប់!",
        "subtitle": "ភាគបន្ទាប់ EP 19: Freelance vs Tech Job in Cambodia ($500 vs $5,000) — Hand-Inked Comic!",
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


def synth_map_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    120 BPM E-Minor / G-Major Twilight Synthwave City-Drive Song:
    - Atmospheric night-city synth pads (Em7 -> CMaj7 -> GMaj7 -> D6)
    - Smooth GPS-pulse synth arps + driving sub-bass + crisp nocturnal hi-hat
    - Normalized to 0.19 RMS for sleek, audible twilight Phnom Penh motion vibe
    """
    print(f"[BGM] Synthesizing 120 BPM Twilight Synthwave City-Drive Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 120.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Em7 -> CMaj7 -> GMaj7 -> D6
    chords = [
        (164.81, 196.00, 246.94, 293.66),
        (130.81, 164.81, 196.00, 246.94),
        (196.00, 246.94, 293.66, 369.99),
        (146.83, 220.00, 293.66, 369.99),
    ]
    bass_notes = [82.41, 65.41, 98.00, 73.42]
    hooks = [
        [(0.0, 659.25), (0.75, 587.33), (1.5, 493.88), (2.5, 587.33), (3.25, 659.25)],
        [(0.0, 523.25), (0.75, 659.25), (1.5, 783.99), (2.5, 659.25)],
        [(0.0, 783.99), (0.75, 739.99), (1.5, 659.25), (2.5, 587.33)],
        [(0.0, 587.33), (1.0, 659.25), (2.0, 739.99), (3.0, 880.00)],
    ]

    rng = np.random.default_rng(18018)
    kn = int(0.15 * sr)
    kt = np.linspace(0, 0.15, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (112 * np.exp(-kt * 25) + 46) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=4) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=16)
    snare = (0.10 * sn_n + 0.09 * np.sin(2 * np.pi * 240 * st)) * np.exp(-st * 28)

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
        pad_env = _env(b_len, 0.05, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.085 * np.sin(2 * np.pi * freq * t) + 0.025 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.5)
            pan = 0.28 + 0.44 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Synthwave city-drive eighth pulse
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.18 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            arp = (0.056 * np.sin(2 * np.pi * pf * tp) + 0.016 * np.sin(2 * np.pi * pf * 3.0 * tp) * np.exp(-tp * 26.0)) * np.exp(-tp * 14.0) * _env(pl, 0.002, 0.035, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += arp * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += arp * pan_a

        # Driving synthwave bassline
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (0.5, 1.0), (1.5, 1.0), (2.5, 1.122), (3.5, 1.0)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.45 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.045 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.8) * _env(bl, 0.008, 0.08, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Lead neon bell motif
        for step_b, mf in hooks[b % len(hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.50 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.084 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 5.0) + 0.022 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 24.0)) * _env(ml, 0.003, 0.07, sr)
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

    bgm = synth_map_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 18 — Real-Time Tracking & Chat Under the Hood (Grab / Foodpanda / WebSockets)",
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

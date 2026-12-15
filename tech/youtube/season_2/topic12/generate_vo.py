"""
YouTube Season 2 Topic #12 — Classic Dark-Green Chalkboard Edition
Mobile System Design (Junior -> Senior): Caching, Pagination & Offline-First
- Dual-Host Khmer VO (`king_male.wav` System Architect + `pu_nouy_male.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 104 BPM G-Minor Chalkboard Study Lo-Fi BGM (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "senior": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "junior": ROOT_DIR / "assets/voices/fun/pu_nouy_male.wav",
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
        "id": "01a_cold_spam",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: API Spam Disaster",
        "visual": "cb_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "windows-error-sound.mp3",
        "tts_text": "លោកគ្រូអើយ! ហេតុអ្វី App របស់ខ្ញុំគ្រាន់តែដូរ Tab ទៅមកបន្តិចសោះ វាហៅ API ដដែលៗឡើងសើវើរឆេះថ្លៃ Cloud ហើយពេល User ជិះតាមផ្លូវ 4G យឺតវិញ ឃើញតែរង្វង់វិលរហូត?",
        "subtitle": "ដូរ Tab ទៅមកហៅ API ដដែលៗ! សើវើរឡើងក្តៅ & លើ 4G ឃើញតែ Loading វិលរហូត!",
    },
    {
        "id": "01b_cold_hook",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: API Spam Disaster",
        "visual": "cb_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "emotional-damage.mp3",
        "tts_text": "ព្រោះប្អូនសរសេរតែ UI ទាញទិន្នន័យត្រង់ពី Network ដោយគ្មាន Mobile System Design! ថ្ងៃនេះយើងឡើងក្តារខៀនរៀនប្លង់ប្រព័ន្ធកម្រិត Senior ចាប់ពី Caching, Cursor Pagination ដល់ Offline-First!",
        "subtitle": "គ្មាន Mobile System Design! ថ្ងៃនេះឡើងក្តារខៀនរៀន Caching, Pagination & Offline-First!",
    },

    # ───────────────────────── SCENE 02: CHALKBOARD TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Season 2 EP 12: Mobile System Design",
        "visual": "cb_title_board",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 12៖ Mobile System Design សម្រាប់ Junior ទៅ Senior! របៀបរចនា App ធំៗឲ្យដើរលឿន កាត់បន្ថយ API Call 80 ភាគរយ និងប្រើបានទោះអស់អ៊ីនធឺណិត!",
        "subtitle": "Season 2 EP 12: Mobile System Design (Junior -> Senior) — លឿន & ធន់ 10X!",
    },
    {
        "id": "02b_title_stack",
        "chapter_idx": 1,
        "chapter_label": "02 Season 2 EP 12: Mobile System Design",
        "visual": "cb_title_board",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ចេះតែប្រាំមួយនាទីនេះ អាចយកទៅប្រើបានទាំង Flutter, React Native, iOS និង Android ហើយក៏ជាសំណួរធំដែលក្រុមហ៊ុន Fintech និង App ធំៗតែងសួរពេល Interview កម្រិត Mid និង Senior!",
        "subtitle": "ប្រើបានគ្រប់ Stack + ជាសំណួរ Interview សំខាន់បំផុតសម្រាប់ Mid & Senior Dev!",
    },

    # ───────────────────────── SCENE 03: THE 3-LAYER ARCHITECTURE ─────────────────────────
    {
        "id": "03a_ui_layer",
        "chapter_idx": 2,
        "chapter_label": "03 Three-Layer Architecture & SSOT",
        "visual": "cb_three_layers",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "មេរៀនទីមួយលើក្តារខៀន៖ ប្លង់បីជាន់របស់ Senior Mobile App! ជាន់ទីមួយគឺ UI Layer — អេក្រង់ត្រូវតែស្តាប់តែ State ពី ViewModel ឬ Controller ប៉ុណ្ណោះ ហាមហៅ HTTP ត្រង់ក្នុង Button onTap ដាច់ខាត!",
        "subtitle": "Layer 1 (UI + State): អេក្រង់ស្តាប់តែ State — ហាមហៅ API ត្រង់ក្នុង UI Widget!",
    },
    {
        "id": "03b_repo_ssot",
        "chapter_idx": 2,
        "chapter_label": "03 Three-Layer Architecture & SSOT",
        "visual": "cb_three_layers",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "among-us-reveal-sound.mp3",
        "tts_text": "ជាន់ទីពីរគឺ Repository ដែលជា Single Source of Truth! UI មិនត្រូវខ្វល់ថាទិន្នន័យមកពី Cache ឬ Server ទេ — Repository ជាអ្នកសម្រេចចិត្តបញ្ជូនទិន្នន័យចេញពីប្រភពតែមួយ!",
        "subtitle": "Layer 2 (Repository SSOT): ប្រភពពិតតែ 1 សម្រេចថាពេលណាប្រើ Cache ឬ API!",
    },
    {
        "id": "03c_data_layer",
        "chapter_idx": 2,
        "chapter_label": "03 Three-Layer Architecture & SSOT",
        "visual": "cb_three_layers",
        "focus_slot": 2,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ឯជាន់ទីបីគឺ Data Sources ដែលមាន Remote API និង Local Database នៅទន្ទឹមគ្នា! UI អានពី Local Database ភ្លាមៗក្នុង 5 មីលីវិនាទី ខណៈ Remote API ធ្វើបច្ចុប្បន្នភាពនៅផ្ទៃខាងក្រោយ!",
        "subtitle": "Layer 3 (Local DB + Remote API): UI អាន Local ក្នុង 5ms -> Remote Sync ពីក្រោយ!",
    },

    # ───────────────────────── SCENE 04: 4 CACHING RULES ─────────────────────────
    {
        "id": "04a_mem_cache",
        "chapter_idx": 3,
        "chapter_label": "04 Four Rules of Mobile Caching",
        "visual": "cb_caching_strategies",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "ច្បាប់ Caching ទីមួយ៖ In-Memory RAM Cache! ទិន្នន័យដូច User Profile ឬ Menu ហាង បើប្អូនដូរ Tab ចុះឡើង គួរទាញពី Memory Cache ក្នុង 0 មីលីវិនាទី ដោយមិនបាច់ហៅ API ម្តងទៀតទេ!",
        "subtitle": "Rule 1: In-Memory Cache (LRU Map) — ដូរ Tab ភ្លាមបង្ហាញភ្លាម 0ms!",
    },
    {
        "id": "04b_disk_ttl",
        "chapter_idx": 3,
        "chapter_label": "04 Four Rules of Mobile Caching",
        "visual": "cb_caching_strategies",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "ច្បាប់ទីពីរ៖ Disk Cache មានអាយុកាល ឬ TTL Time-To-Live! បិទ App បើកវិញនៅតែមានទិន្នន័យមើល តែយើងកំណត់ TTL ប្រាំនាទី ឬមួយម៉ោង ដើម្បីកុំឲ្យទិន្នន័យហួសសម័យពេក!",
        "subtitle": "Rule 2: Disk Cache + TTL (Time-To-Live 5m–1h) ការពារ Stale Data!",
    },
    {
        "id": "04c_swr",
        "chapter_idx": 3,
        "chapter_label": "04 Four Rules of Mobile Caching",
        "visual": "cb_caching_strategies",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ច្បាប់ទីបីដែល App ធំៗដូច TikTok និង Grab ប្រើ គឺ Stale-While-Revalidate! បើកភ្លាមបង្ហាញទិន្នន័យចាស់ពី Cache មុន កុំឲ្យឃើញ Skeleton ទទេ រួចទាញទិន្នន័យថ្មីពី Server មកជំនួសស្ងាត់ៗ!",
        "subtitle": "Rule 3: Stale-While-Revalidate (SWR) — បង្ហាញ Cache ភ្លាម + Refresh ស្ងាត់ៗ!",
    },
    {
        "id": "04d_img_cache",
        "chapter_idx": 3,
        "chapter_label": "04 Four Rules of Mobile Caching",
        "visual": "cb_caching_strategies",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "និងច្បាប់ទីបួន៖ Image Disk & Resolution Caching! កុំទាញរូប 4K រាល់ពេល Scroll ត្រូវកំណត់ Disk Limit និង Decode Size ឲ្យត្រូវទំហំអេក្រង់ ជួយសន្សំទាំង 4G និង RAM!",
        "subtitle": "Rule 4: Image Cache Sizing + Disk Cap — សន្សំ 4G & ការពារ Out-of-Memory!",
    },

    # ───────────────────────── SCENE 05: OFFSET VS CURSOR PAGINATION ─────────────────────────
    {
        "id": "05a_offset_bug",
        "chapter_idx": 4,
        "chapter_label": "05 Offset vs Cursor Pagination",
        "visual": "cb_pagination_battle",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ឥឡូវមើលកំហុស Pagination! Junior ភាគច្រើនប្រើ Offset Pagination ដូចជា page 1, page 2! តែពេលមាន Post ថ្មីចូល ខណៈ User កំពុង Scroll — ទិន្នន័យលោតជាន់គ្នាស្ទួន ហើយ Database ត្រូវរាប់រំលងរាប់ម៉ឺនជួរយឺតខ្លាំង!",
        "subtitle": "Offset (?page=2): មាន Post ថ្មីចូល -> លោតជាន់ Item ស្ទួន + DB យឺតខ្លាំង!",
    },
    {
        "id": "05b_cursor_win",
        "chapter_idx": 4,
        "chapter_label": "05 Offset vs Cursor Pagination",
        "visual": "cb_pagination_battle",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "Senior ប្រើ Cursor Pagination! ជំនួសឲ្យការប្រាប់ថា page ទីប្រាំ យើងបញ្ជូន ID ចុងក្រោយដូចជា after=post_890! ទោះមានទិន្នន័យថ្មីចូលរាប់ពាន់ ក៏មិនដែលជាន់គ្នា ហើយ Index Database លឿន 10 ដង!",
        "subtitle": "Cursor (?after=id_890): គ្មាន Item ស្ទួន/បាត់ + Index Query លឿន 10X!",
    },
    {
        "id": "05c_prefetch_80",
        "chapter_idx": 4,
        "chapter_label": "05 Offset vs Cursor Pagination",
        "visual": "cb_pagination_battle",
        "focus_slot": 2,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "បូកបន្ថែម 80 Percent Prefetch! កុំរង់ចាំដល់ User អូសដល់បាត List ទើប Load ទំព័របន្ទាប់ — ចាប់ផ្តើម Prefetch ពេលអូសដល់ 80 ភាគរយ ទើប Scroll រលូនគ្មាន Spinner ទេ!",
        "subtitle": "Pro Trick: Prefetch ទំព័របន្ទាប់នៅ 80% Scroll -> Infinite Scroll គ្មាន Spinner!",
    },

    # ───────────────────────── SCENE 06: OFFLINE-FIRST PATTERN ─────────────────────────
    {
        "id": "06a_write_local",
        "chapter_idx": 5,
        "chapter_label": "06 Offline-First Architecture",
        "visual": "cb_offline_first",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "metal-gear-alert-sound.mp3",
        "tts_text": "ចំណុចកម្រិត Senior បន្ទាប់៖ Offline-First Architecture! ពេលភ្ញៀវដឹកជញ្ជូន ឬបុគ្គលិកលក់ចុចបញ្ជាក់ Order ក្នុងជណ្តើរយន្តអត់សេវា App មិនត្រូវបង្ហាញ Error ក្រហមទេ — ត្រូវសរសេរចូល Local DB ជាមុនសិន!",
        "subtitle": "Step 1 (Local First): អត់សេវាក៏មិន Error — សរសេរ Order ចូល Local DB មុន!",
    },
    {
        "id": "06b_optimistic_ui",
        "chapter_idx": 5,
        "chapter_label": "06 Offline-First Architecture",
        "visual": "cb_offline_first",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "រួចប្រើ Optimistic UI បង្ហាញសញ្ញា Pending ឬជោគជ័យបណ្តោះអាសន្នភ្លាមៗក្នុង 10 មីលីវិនាទី ធ្វើឲ្យ User មានអារម្មណ៍ថា App ដើរលឿនដូចផ្លេកបន្ទោរ!",
        "subtitle": "Step 2 (Optimistic UI): បង្ហាញជោគជ័យ/Pending ភ្លាមក្នុង 10ms គ្មានការរង់ចាំ!",
    },
    {
        "id": "06c_sync_queue",
        "chapter_idx": 5,
        "chapter_label": "06 Offline-First Architecture",
        "visual": "cb_offline_first",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ពេលទូរស័ព្ទមានសេវាវិញ Sync Queue លើ Background នឹងផ្ញើ Request ជាលំដាប់ ដោយភ្ជាប់ Idempotency Key ការពារកុំឲ្យ Server បង្កើតទិន្នន័យជាន់គ្នាពីរដង!",
        "subtitle": "Step 3 (Sync Queue + Idempotency Key): មាន 4G វិញ Sync ស្វ័យប្រវត្តិមិនជាន់គ្នា!",
    },

    # ───────────────────────── SCENE 07: CHOOSING LOCAL STORAGE ─────────────────────────
    {
        "id": "07a_kv_store",
        "chapter_idx": 6,
        "chapter_label": "07 Choosing Local Storage in 2027",
        "visual": "cb_local_db_pick",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.70,
        "sfx": "thinking-theme.mp3",
        "tts_text": "តើទិន្នន័យបែបណា គួរទុកក្នុង Database ណាដែរលោកគ្រូ? ប្រភេទទីមួយ៖ Settings, Theme ឬ Flag តូចៗ គួរប្រើ MMKV, SharedPreferences ឬ UserDefaults ព្រោះលឿន និងសាមញ្ញ!",
        "subtitle": "1. Key-Value (MMKV / SharedPrefs / UserDefaults): សម្រាប់ Settings & UI Flags!",
    },
    {
        "id": "07b_relational_db",
        "chapter_idx": 6,
        "chapter_label": "07 Choosing Local Storage in 2027",
        "visual": "cb_local_db_pick",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "click.mp3",
        "tts_text": "ប្រភេទទីពីរ៖ ទិន្នន័យធំៗដូចជា List ផលិតផល, Order, Chat ឬ Invoice ត្រូវប្រើ SQLite (Drift លើ Flutter, Room លើ Android, SwiftData ឬ WatermelonDB លើ React Native) ដើម្បី Query និង Index រហ័ស!",
        "subtitle": "2. Structured Offline DB (SQLite / Drift / Room / SwiftData / WatermelonDB)!",
    },
    {
        "id": "07c_secure_vault",
        "chapter_idx": 6,
        "chapter_label": "07 Choosing Local Storage in 2027",
        "visual": "cb_local_db_pick",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "និងប្រភេទទីបី៖ JWT Token និង Key សម្ងាត់ ហាមដាក់ក្នុង SQLite ទទេដាច់ខាត! ត្រូវដាក់ក្នុង iOS Keychain និង Android Keystore តាម Flutter Secure Storage ជានិច្ច!",
        "subtitle": "3. Encrypted Vault (Keychain / Keystore): សម្រាប់ JWT Token & Secrets ដាច់ខាត!",
    },

    # ───────────────────────── SCENE 08: CAMBODIA 4G NETWORK RESILIENCE ─────────────────────────
    {
        "id": "08a_backoff",
        "chapter_idx": 7,
        "chapter_label": "08 Network Resilience for Cambodia 4G",
        "visual": "cb_network_resilience",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "oh-no.mp3",
        "tts_text": "ជំហានការពារ 4G ដាច់ៗនៅកម្ពុជា៖ ទីមួយ ប្រើ Exponential Backoff Retry! ពេល Request ដាច់ កុំ Retry 10 ដងក្នុង 1 វិនាទី នាំគាំង Server — ត្រូវរង់ចាំ 1 វិនាទី, 2 វិនាទី, 4 វិនាទី!",
        "subtitle": "1. Exponential Backoff Retry (1s -> 2s -> 4s): កុំ Spam Server ពេលដាច់សេវា!",
    },
    {
        "id": "08b_dedup",
        "chapter_idx": 7,
        "chapter_label": "08 Network Resilience for Cambodia 4G",
        "visual": "cb_network_resilience",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "awkward-silence-crickets-chirping.mp3",
        "tts_text": "ទីពីរ៖ Request Deduplication! បើ User ចុចប៊ូតុង Refresh ប្រាំដងជាប់គ្នា Repository ត្រូវផ្គុំចូល API Call តែមួយ និង Cancel Request ចាស់ៗពេល User ចាកចេញពី Screen!",
        "subtitle": "2. Request Deduplication & Cancel Token: ចុច 5 ដង -> ផ្ញើតែ 1 Request!",
    },
    {
        "id": "08c_graceful_banner",
        "chapter_idx": 7,
        "chapter_label": "08 Network Resilience for Cambodia 4G",
        "visual": "cb_network_resilience",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "និងទីបី៖ បង្ហាញ Banner ពណ៌ទឹកក្រូចតូចមួយនៅខាងលើថា 'កំពុងប្រើ Offline Cache' ដោយនៅតែអនុញ្ញាតឲ្យ User មើលទិន្នន័យចាស់បាន ជំនួសការបិទអេក្រង់ចោល!",
        "subtitle": "3. Graceful Offline Banner: បង្ហាញ Cache + ដំណឹងតូចស្អាត មិនមែន Crash ទេ!",
    },

    # ───────────────────────── SCENE 09: SENIOR SYSTEM DESIGN CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 Senior System Design Checklist",
        "visual": "cb_senior_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.70,
        "sfx": "click.mp3",
        "tts_text": "សង្ខេប Checklist ទាំង 4 របស់ Senior Mobile System Design! ទីមួយ៖ បំបែក UI ពី Network ដោយដាក់ Repository ជា Single Source of Truth!",
        "subtitle": "Law #01: Single Source of Truth Repository (UI មិនប៉ះ HTTP ត្រង់!)",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 Senior System Design Checklist",
        "visual": "cb_senior_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ប្រើ Stale-While-Revalidate បូក TTL Cache និង Image Resize Cache ដើម្បីឲ្យអេក្រង់បើកភ្លាមក្នុង 5 មីលីវិនាទី!",
        "subtitle": "Law #02: Stale-While-Revalidate + TTL + Image Cache Sizing!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 Senior System Design Checklist",
        "visual": "cb_senior_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ប្រើ Cursor Pagination ជាមួយ 80 Percent Prefetch សម្រាប់ Feed វែងៗ កុំឲ្យស្ទួន ឬគាំង List!",
        "subtitle": "Law #03: Cursor Pagination (?after=id) + 80% Scroll Prefetch!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 Senior System Design Checklist",
        "visual": "cb_senior_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងទីបួន៖ ប្រើ Offline Write Queue ជាមួយ Idempotency Key និង Exponential Backoff សម្រាប់ Action សំខាន់ៗ!",
        "subtitle": "Law #04: Offline Sync Queue + Idempotency Key + Exponential Backoff!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #13 ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Recap & Next Episode (Topic #13)",
        "visual": "cb_outro_next13",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "capture_sound.mp3",
        "tts_text": "អបអរសាទរ! ឥឡូវប្អូនមានប្លង់ Mobile System Design កម្រិត Senior រួចរាល់ហើយ! កុំភ្លេចចុច Like និង Subscribe Tech Time ដើម្បីរៀនមេរៀន Production បន្ថែម!",
        "subtitle": "ចប់ EP 12: យក System Design ទាំង 4 នេះទៅ Upgrade App អ្នកឥឡូវនេះ!",
    },
    {
        "id": "10b_next_topic13",
        "chapter_idx": 9,
        "chapter_label": "10 Recap & Next Episode (Topic #13)",
        "visual": "cb_outro_next13",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "ភាគបន្ទាប់ ភាគទី 13៖ ប្រយ័ត្នណា! Hacker អាចបើកកូដលួច API Key ក្នុង APK អ្នកត្រឹម 60 វិនាទី?! មកមើលច្បាប់សុវត្ថិភាព Mobile ទាំង 7 នៅភាគបន្ទាប់!",
        "subtitle": "ភាគបន្ទាប់ EP 13: Hacker លួច API Key ក្នុង APK ត្រឹម 60 វិនាទី?! (Mobile App Security)",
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


def synth_chalkboard_lofi_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    104 BPM G-Minor Chalkboard Study Lo-Fi Groove:
    - Warm acoustic Rhodes chords (Gm7 -> EbMaj7 -> BbMaj7 -> F6)
    - Nylon-plucked arpeggio + deep warm mellow bass + soft brushed snare & shaker
    - Normalized to 0.19 RMS for unmistakably audible classroom study atmosphere
    """
    print(f"[BGM] Synthesizing 104 BPM G-Minor Chalkboard Lo-Fi Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 104.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Gm7 -> EbMaj7 -> BbMaj7 -> F6
    chords = [
        (196.00, 233.08, 293.66, 349.23),
        (155.56, 196.00, 233.08, 293.66),
        (233.08, 293.66, 349.23, 440.00),
        (174.61, 220.00, 261.63, 293.66),
    ]
    bass_notes = [98.00, 77.78, 116.54, 87.31]
    melodies = [
        [(0.0, 587.33), (0.75, 523.25), (1.5, 466.16), (2.5, 392.00), (3.25, 466.16)],
        [(0.0, 622.25), (1.0, 587.33), (2.0, 466.16), (3.0, 392.00)],
        [(0.0, 587.33), (1.0, 698.46), (2.0, 587.33), (3.0, 523.25)],
        [(0.0, 440.00), (0.75, 523.25), (1.75, 587.33), (3.0, 440.00)],
    ]

    rng = np.random.default_rng(12012)
    kn = int(0.17 * sr)
    kt = np.linspace(0, 0.17, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (98 * np.exp(-kt * 23) + 44) * kt) * np.exp(-kt * 14)

    sn = int(0.09 * sr)
    st = np.linspace(0, 0.09, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=4) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=20)
    snare = (0.12 * sn_n + 0.09 * np.sin(2 * np.pi * 235 * st)) * np.exp(-st * 27)

    hn = int(0.032 * sr)
    ht = np.linspace(0, 0.032, hn, dtype=np.float32)
    hat = 0.044 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 70)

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
        pad_env = _env(b_len, 0.05, 0.24, sr)
        for j, freq in enumerate(chord):
            tone = 0.090 * np.sin(2 * np.pi * freq * t) + 0.032 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.3)
            pan = 0.30 + 0.40 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Warm acoustic nylon pluck eighth-notes
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.26 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)]
            pluck = (0.054 * np.sin(2 * np.pi * pf * tp) + 0.018 * np.sin(2 * np.pi * pf * 2.0 * tp)) * np.exp(-tp * 9.5) * _env(pl, 0.004, 0.05, sr)
            pan_a = 0.34 if step_i % 2 == 0 else 0.66
            bgm[p0 : p0 + pl, 0] += pluck * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += pluck * pan_a

        # Mellow study bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.85 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.3) * _env(bl, 0.012, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Warm Rhodes melody
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.65 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.088 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 4.2) + 0.022 * np.sin(2 * np.pi * mf * 2.0 * tm) * np.exp(-tm * 11.0)) * _env(ml, 0.006, 0.10, sr)
            bgm[ms0 : ms0 + ml, 0] += mw * 0.45
            bgm[ms0 : ms0 + ml, 1] += mw * 0.55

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
                g = 0.70 if h_i % 2 == 0 else 0.40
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

    bgm = synth_chalkboard_lofi_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 12 — Mobile System Design (Junior -> Senior): Caching, Pagination & Offline-First",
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

"""
YouTube Topic 5 — Cue-Exact Dual-Voice Khmer VO (mom_female_old + monk_male_old)
+ Vox Editorial BGM & Foley SFX (-16 LUFS)

CRITICAL ARCHITECTURE — 100% VOICE-SYNCED ACTIVE FOCUS:
Every visual scene is broken into explicit voice cues (`scene_key`, `focus_slot`).
Because each item is synthesized as its own exact audio cue, `timings.json` records
the exact millisecond start/end of every `focus_slot`. When the voice speaks Item 1,
the active glow, scale zoom, yellow highlighter, and pointer stay LOCKED on Item 1
until the exact millisecond the voice begins Item 2!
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

HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLES = {
    "mom": ROOT_DIR / "assets/mom_female_old.wav",
    "monk": ROOT_DIR / "assets/angry_male_old.wav",
}
REF_MONO_PATHS = {
    "mom": OUT_DIR / "ref_mom_female_old_mono.wav",
    "monk": OUT_DIR / "ref_angry_male_old_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 36 cue-exact voice lines across 14 continuous Vox Editorial scenes!
# Notice:
#   - Adjacent cues sharing the same `visual` keep the SAME scene on screen seamlessly,
#     while moving active focus strictly to `focus_slot` on the EXACT millisecond the cue starts!
#   - Voices alternate cleanly between `mom` (sharp interviewer / reviewer) and `monk` (wise senior architect).
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: HOOK — 30-SECOND REJECTION ─────────────────────────
    {
        "id": "00a_submit_ok",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_30sec_reject",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.40,
        "sfx": "paper_flip",
        "tts_text": "កូនៗធ្លាប់ឆ្ងល់ទេ? ធ្វើ Take Home Project អស់មួយសប្តាហ៍ App ដើរធម្មតា រួចផ្ញើ Link GitHub ទៅក្រុមហ៊ុនយ៉ាងមានទំនុកចិត្ត!",
        "subtitle": "ធ្វើ Take-Home Project រួចរាល់ App ដើរធម្មតា — ផ្ញើ GitHub ទៅក្រុមហ៊ុនយ៉ាងមានទំនុកចិត្ត!",
    },
    {
        "id": "00b_reject_30s",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_30sec_reject",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.30,
        "sfx": "stamp_reject",
        "tts_text": "ប៉ុន្តែ Senior បើកមើលកូដមិនទាន់បានសាមសិបវិនាទីផង ក៏បិទចោលហើយផ្ញើអ៊ីមែល Reject ភ្លាម! ហេតុអ្វី? ព្រោះ Senior មិនមើលតែអេក្រង់ស្អាតទេ គេមើលរបៀបសរសេរកូដខាងក្នុង!",
        "subtitle": "Senior បើកមើលកូដតែ 30 វិនាទីក៏ REJECT! ព្រោះគេមើលគុណភាពកូដខាងក្នុង!",
    },

    # ───────────────────────── SCENE 02: TITLE EDITORIAL COVER ─────────────────────────
    {
        "id": "00c_title_mom",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_vox",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "chime_open",
        "tts_text": "ថ្ងៃនេះ យើងមក Review កូដពិតៗជាមួយគ្នា អំពីកំហុសប្រាំយ៉ាងដែលធ្វើឲ្យ Junior Mobile Dev នៅខ្មែរធ្លាក់ Technical Interview!",
        "subtitle": "Live Code Review: កំហុស 5 យ៉ាងដែលធ្វើឲ្យ Junior Mobile Dev ធ្លាក់ Interview!",
    },
    {
        "id": "00d_title_monk",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_vox",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.30,
        "sfx": "highlight_swipe",
        "tts_text": "មិនថាអ្នកសរសេរ Flutter, React Native, iOS Swift ឬ Android Kotlin ទេ ឲ្យតែកែកំហុសទាំងប្រាំនេះបាន ឱកាសជាប់ Interview នឹងកើនឡើងភ្លាម!",
        "subtitle": "ប្រើបានទាំង Flutter, React Native, iOS SwiftUI & Android Kotlin!",
    },

    # ───────────────────────── SCENE 03: OVERVIEW MAP — 5 MISTAKES (1-TO-1 VOICE SYNC!) ─────────────────────────
    {
        "id": "00e_map_1",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_5_mistakes_map",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "highlight_swipe",
        "tts_text": "កំហុសទីមួយ៖ សរសេរ God Screen ប្រាំបីរយបន្ទាត់ញាត់ចូល File តែមួយ!",
        "subtitle": "កំហុសទី 1: God Screen 800+ បន្ទាត់ក្នុង File តែមួយ!",
    },
    {
        "id": "00f_map_2",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_5_mistakes_map",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "កំហុសទីពីរ៖ ដាក់ API Key និង Secret កប់ផ្ទាល់ក្នុងកូដ ហើយ Push ឡើង GitHub!",
        "subtitle": "កំហុសទី 2: Hardcoded API Keys & Secrets ក្នុង GitHub!",
    },
    {
        "id": "00g_map_3",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_5_mistakes_map",
        "focus_slot": 2,
        "voice": "mom",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "កំហុសទីបី៖ ធ្វើតែ Happy Path ភ្លេច Loading, Empty និង Error State ពេលដាច់អ៊ីនធឺណិត!",
        "subtitle": "កំហុសទី 3: ភ្លេច Loading, Empty & Offline Error States!",
    },
    {
        "id": "00h_map_4",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_5_mistakes_map",
        "focus_slot": 3,
        "voice": "monk",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "កំហុសទីបួន៖ មិនខ្វល់ពី App Lifecycle ភ្លេចបិទ Controller និង Stream បង្កជា Memory Leak!",
        "subtitle": "កំហុសទី 4: ភ្លេច dispose() & App Lifecycle (Memory Leaks!)",
    },
    {
        "id": "00i_map_5",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_5_mistakes_map",
        "focus_slot": 4,
        "voice": "mom",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "និងកំហុសទីប្រាំ៖ គ្មានការបំបែក Layer ទាល់តែសោះ លាយ UI និង API ពេញហ្នឹង! តោះ ចូល Review កូដទីមួយ!",
        "subtitle": "កំហុសទី 5: Zero Separation of Concerns — UI ហៅ API ផ្ទាល់!",
    },

    # ───────────────────────── SCENE 04: MISTAKE #1 — GOD SCREEN CODE DIFF ─────────────────────────
    {
        "id": "01a_god_junior",
        "chapter_idx": 1,
        "chapter_label": "02 Mistake 1: God Screen",
        "visual": "m1_god_screen_code",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.90,
        "sfx": "chime_open",
        "tts_text": "មើលកូដខាងឆ្វេងនេះ! Junior ភាគច្រើនសរសេរ Home Screen តែមួយ File ប្រាំបីរយបន្ទាត់ មានទាំងហៅ HTTP, គណនាបញ្ចុះតម្លៃ, Validate ទម្រង់ និងគូរ UI លាយគ្នាទាំងអស់! ពេលចង់កែប៊ូតុងតែមួយ ត្រូវអូសរកឡើងវិលមុខ!",
        "subtitle": "Junior ❌: 800+ បន្ទាត់ក្នុង HomeScreen តែមួយ — លាយ API, Logic & UI ពេញ!",
    },
    {
        "id": "01b_god_senior",
        "chapter_idx": 1,
        "chapter_label": "02 Mistake 1: God Screen",
        "visual": "m1_god_screen_code",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.35,
        "sfx": "stamp_hired",
        "tts_text": "ចំណែក Senior វិញ គេបំបែកអេក្រង់ធំទៅជា Component តូចៗដែលមានតួនាទីតែមួយ ក្រោមមួយរយហាសិបបន្ទាត់! Order Header មួយដុំ, Cart List មួយដុំ, ហើយ Logic ទាំងអស់ដាក់ក្នុង Controller ឬ ViewModel ដាច់ដោយឡែក!",
        "subtitle": "Senior ✅: បំបែកជា Component តូចៗ (<150 lines) + ដាក់ Logic ក្នុង Controller!",
    },

    # ───────────────────────── SCENE 05: MISTAKE #1 — FOLDER STRUCTURE ─────────────────────────
    {
        "id": "01c_tree_messy",
        "chapter_idx": 1,
        "chapter_label": "02 Mistake 1: God Screen",
        "visual": "m1_junior_vs_senior_tree",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "paper_flip",
        "tts_text": "មើលរចនាសម្ព័ន្ធ Folder ផង! បើបើក lib ឬ src មកឃើញតែ screen1, screen2, helper និង global_vars រាយប៉ាយ Senior ដឹងភ្លាមថាក្រុមការងារមិនអាចសហការគ្នាបានទេ!",
        "subtitle": "Messy Folder ❌: screen1.dart, screen2.dart, helper.dart រាយប៉ាយ!",
    },
    {
        "id": "01d_tree_clean",
        "chapter_idx": 1,
        "chapter_label": "02 Mistake 1: God Screen",
        "visual": "m1_junior_vs_senior_tree",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.32,
        "sfx": "highlight_swipe",
        "tts_text": "សូមរៀបតាម Feature First វិញ! ឧទាហរណ៍ features slash orders មាន data, state និង widgets នៅជាមួយគ្នា។ ទោះជា Take Home Project តូចក៏ដោយ រចនាសម្ព័ន្ធស្អាតបែបនេះធ្វើឲ្យអ្នកជាប់ចិត្ត Senior ភ្លាម!",
        "subtitle": "Clean Feature-First ✅: features/orders/{data, state, widgets} — ងាយអាន & Scale!",
    },

    # ───────────────────────── SCENE 06: MISTAKE #2 — HARDCODED SECRETS CODE DIFF ─────────────────────────
    {
        "id": "02a_keys_junior",
        "chapter_idx": 2,
        "chapter_label": "03 Mistake 2: API Keys",
        "visual": "m2_hardcoded_keys_code",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.90,
        "sfx": "stamp_reject",
        "tts_text": "កំហុសទីពីរនេះធ្ងន់ធ្ងរខ្លាំងណាស់! Junior ខ្លះដាក់ API Key ធនាគារ, Firebase Secret ឬ Admin Token ជាអក្សរត្រង់ក្នុង constants file រួច Push ឡើង Public GitHub តែម្តង!",
        "subtitle": "Junior ❌: Hardcode API_KEY & SECRET_KEY ត្រង់ក្នុងកូដ ហើយ Push ឡើង GitHub!",
    },
    {
        "id": "02b_keys_senior",
        "chapter_idx": 2,
        "chapter_label": "03 Mistake 2: API Keys",
        "visual": "m2_hardcoded_keys_code",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.35,
        "sfx": "stamp_hired",
        "tts_text": "វិធីត្រឹមត្រូវគឺប្រើ Environment Config ដូចជា dart define ឬ env file ដែលដាក់ក្នុង gitignore ជានិច្ច ហើយផ្តល់តែ env example ទទេសម្រាប់អ្នក Interview យកទៅ Run!",
        "subtitle": "Senior ✅: ប្រើ --dart-define / .env + .gitignore + ដាក់ .env.example ទទេ!",
    },

    # ───────────────────────── SCENE 07: MISTAKE #2 — APK DECOMPILE DANGER ─────────────────────────
    {
        "id": "02c_decompile_mom",
        "chapter_idx": 2,
        "chapter_label": "03 Mistake 2: API Keys",
        "visual": "m2_apk_decompile_danger",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "paper_flip",
        "tts_text": "តែចាំទុកណា! ទោះដាក់ Secret ក្នុង env file ក៏ដោយ ពេល Build ចេញជា APK ឬ IPA អ្នកណាក៏អាចប្រើ JADX ឬពាក្យបញ្ជា strings បំបែកយក Key ក្នុងដប់វិនាទីដែរ!",
        "subtitle": "ការពិត: ទោះដាក់ក្នុង .env ក៏ APK អាចត្រូវ Decompile ដោយ JADX ក្នុង 10 វិនាទី!",
    },
    {
        "id": "02d_proxy_monk",
        "chapter_idx": 2,
        "chapter_label": "03 Mistake 2: API Keys",
        "visual": "m2_apk_decompile_danger",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.32,
        "sfx": "highlight_swipe",
        "tts_text": "ហេតុនេះច្បាប់សុវត្ថិភាពរបស់ Senior គឺ៖ កុំទុក Private Secret លើទូរស័ព្ទ! ត្រូវទុក Secret លើ Backend Proxy ហើយឲ្យ Mobile ប្រើតែ Short Lived JWT Token ក្នុង Secure Storage ប៉ុណ្ណោះ!",
        "subtitle": "Senior Rule ✅: ទុក Private Secret លើ Backend Proxy — Mobile ប្រើតែ JWT + Secure Storage!",
    },

    # ───────────────────────── SCENE 08: MISTAKE #3 — HAPPY PATH TRAP ─────────────────────────
    {
        "id": "03a_happy_mom",
        "chapter_idx": 3,
        "chapter_label": "04 Mistake 3: UI States",
        "visual": "m3_happy_path_trap",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.90,
        "sfx": "chime_open",
        "tts_text": "កំហុសទីបី៖ Junior សាកល្បង App តែលើ Wi-Fi លឿននៅផ្ទះ ពេល API ឆ្លើយ 200 OK និងមានទិន្នន័យពេញលេញប៉ុណ្ណោះ!",
        "subtitle": "Junior ❌: Test តែ Happy Path លើ Wi-Fi លឿន (200 OK + ទិន្នន័យពេញ)!",
    },
    {
        "id": "03b_airplane_monk",
        "chapter_idx": 3,
        "chapter_label": "04 Mistake 3: UI States",
        "visual": "m3_happy_path_trap",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.35,
        "sfx": "stamp_reject",
        "tts_text": "ដល់ពេលអ្នក Interview សាកបិទអ៊ីនធឺណិត ឬបើក Slow 3G ភ្លាម App ជាប់អេក្រង់សទទេ ឬគាំង Crash ចេញ Red Screen តែម្តង! នេះជាចំណុចធ្លាក់ធំបំផុត!",
        "subtitle": "Interviewer បើក Airplane Mode → App ចេញអេក្រង់ស ឬ Crash ភ្លាម! ❌",
    },

    # ───────────────────────── SCENE 09: MISTAKE #3 — 3 REQUIRED UI STATES (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "03c_state_loading",
        "chapter_idx": 3,
        "chapter_label": "04 Mistake 3: UI States",
        "visual": "m3_3_states_phones",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "highlight_swipe",
        "tts_text": "រាល់អេក្រង់ដែលហៅ API ត្រូវតែមានស្ថានភាពទាំងបីនេះ៖ ទីមួយ Loading State — បង្ហាញ Shimmer Skeleton ឬ Spinner ស្អាត ហើយបិទប៊ូតុងកុំឲ្យភ្ញៀវចុចជាន់គ្នា!",
        "subtitle": "State 1: Loading — Shimmer Skeleton + បិទប៊ូតុងការពារចុចជាន់គ្នា!",
    },
    {
        "id": "03d_state_empty",
        "chapter_idx": 3,
        "chapter_label": "04 Mistake 3: UI States",
        "visual": "m3_3_states_phones",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.32,
        "sfx": "highlight_swipe",
        "tts_text": "ទីពីរ Empty State — ពេលទិន្នន័យទទេរ ត្រូវបង្ហាញរូបភាពស្អាត និងពាក្យណែនាំច្បាស់លាស់ កុំទុកផ្ទាំងសទទេឲ្យភ្ញៀវស្មានថា App ខូច!",
        "subtitle": "State 2: Empty — បង្ហាញរូបភាព & ប៊ូតុងណែនាំច្បាស់លាស់ (មិនទុកអេក្រង់ទទេ)!",
    },
    {
        "id": "03e_state_error",
        "chapter_idx": 3,
        "chapter_label": "04 Mistake 3: UI States",
        "visual": "m3_3_states_phones",
        "focus_slot": 2,
        "voice": "mom",
        "gap_before": 0.32,
        "sfx": "stamp_hired",
        "tts_text": "និងទីបី Error State — ពេលដាច់ 4G ឬ Server Error ត្រូវបង្ហាញសារងាយយល់ ជាមួយប៊ូតុង សាកល្បងម្តងទៀត ដើម្បីឲ្យអ្នកប្រើអាច Retry ដោយមិនបាច់បិទបើក App ថ្មី!",
        "subtitle": "State 3: Error + Offline Retry — សារងាយយល់ + ប៊ូតុង Try Again ✅!",
    },

    # ───────────────────────── SCENE 10: MISTAKE #4 — LIFECYCLE & MEMORY LEAKS ─────────────────────────
    {
        "id": "04a_leak_junior",
        "chapter_idx": 4,
        "chapter_label": "05 Mistake 4: Lifecycle",
        "visual": "m4_lifecycle_leak_code",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.90,
        "sfx": "chime_open",
        "tts_text": "កំហុសទីបួន៖ Junior បង្កើត TextEditingController, Timer ឬ Stream Listener តែមិនដែលសរសេរ dispose ឬ cleanup ទេ! ហើយពេល API ត្រឡប់មកក្រោយភ្ញៀវចុច Back វាហៅ setState លើអេក្រង់ដែលបិទបាត់ហើយ បង្កជា Crash ភ្លាម!",
        "subtitle": "Junior ❌: ភ្លេច dispose() / cleanup + setState() ក្រោយអេក្រង់បិទ → Memory Leak & Crash!",
    },
    {
        "id": "04b_leak_senior",
        "chapter_idx": 4,
        "chapter_label": "05 Mistake 4: Lifecycle",
        "visual": "m4_lifecycle_leak_code",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.35,
        "sfx": "stamp_hired",
        "tts_text": "Senior តែងតែសម្អាតគ្រប់ Controller និង Cancel Timer ក្នុង dispose ឬ useEffect return ជានិច្ច! ហើយមុននឹង Update UI ក្រោយ await ត្រូវឆែក if not mounted return និងប្រើ CancelToken ឬ AbortController!",
        "subtitle": "Senior ✅: dispose() / AbortController + ឆែក if (!mounted) return មុន Update UI!",
    },

    # ───────────────────────── SCENE 11: MISTAKE #5 — ZERO SEPARATION OF CONCERNS ─────────────────────────
    {
        "id": "05a_spaghetti_mom",
        "chapter_idx": 5,
        "chapter_label": "06 Mistake 5: Architecture",
        "visual": "m5_spaghetti_vs_clean",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.90,
        "sfx": "chime_open",
        "tts_text": "កំហុសទីប្រាំ៖ ហៅ http get និងទាញ json square bracket data ផ្ទាល់ក្នុង Widget ឬ Component! ពេល Backend ប្តូរឈ្មោះ Field តែមួយ កូដបាក់ពេញទាំងដប់អេក្រង់ ហើយសរសេរ Unit Test មិនកើតសោះ!",
        "subtitle": "Junior ❌: UI ហៅ http.get() + json['data'] ផ្ទាល់ → បាក់ពេញ App & Test មិនកើត!",
    },
    {
        "id": "05b_clean_monk",
        "chapter_idx": 5,
        "chapter_label": "06 Mistake 5: Architecture",
        "visual": "m5_spaghetti_vs_clean",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.35,
        "sfx": "stamp_hired",
        "tts_text": "មិនបាច់ធ្វើ Architecture ស្មុគស្មាញពេកទេ! គ្រាន់តែបំបែកបីស្រទាប់ស្អាតៗ៖ UI បង្ហាញតែរូប, ViewModel ឬ Bloc គ្រប់គ្រង State, និង Repository ទាក់ទង API ជាមួយ Typed Model ហើយបន្ថែម Unit Test តែពីរបីករណី គឺលេចធ្លោដាច់គេហើយ!",
        "subtitle": "Senior ✅: បំបែក 3 Layers (UI → ViewModel → Repository + Typed Model + Unit Test)!",
    },

    # ───────────────────────── SCENE 12: BONUS — 3 GITHUB INTERVIEW BOOSTERS (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "05c_bonus_readme",
        "chapter_idx": 5,
        "chapter_label": "06 Mistake 5: Architecture",
        "visual": "m5_github_boosters",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "highlight_swipe",
        "tts_text": "ថែមជូនអាថ៌កំបាំងបីទៀតដែលធ្វើឲ្យ HR និង Senior ចងចាំអ្នក៖ ទីមួយ សរសេរ README ឲ្យស្អាត មានរូប Screenshot អេក្រង់ App និងរបៀប Run Project ច្បាស់លាស់!",
        "subtitle": "Bonus #1: README.md ស្អាត + Screenshots + របៀប Run ក្នុង 2 បន្ទាត់!",
    },
    {
        "id": "05d_bonus_commits",
        "chapter_idx": 5,
        "chapter_label": "06 Mistake 5: Architecture",
        "visual": "m5_github_boosters",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.32,
        "sfx": "highlight_swipe",
        "tts_text": "ទីពីរ រក្សា Git Commit ឲ្យមានរបៀបតាមជំហាន កុំសរសេរតែមួយ Commit ធំថា final fix ឬ update code!",
        "subtitle": "Bonus #2: Clean Git Commits តាម Feature (កុំដាក់តែ 'final fix' 1 Commit!)",
    },
    {
        "id": "05e_bonus_tradeoffs",
        "chapter_idx": 5,
        "chapter_label": "06 Mistake 5: Architecture",
        "visual": "m5_github_boosters",
        "focus_slot": 2,
        "voice": "mom",
        "gap_before": 0.32,
        "sfx": "stamp_hired",
        "tts_text": "និងទីបី ពេលសម្ភាសន៍ផ្ទាល់ បើអ្នកហ៊ានពន្យល់ថា ត្រង់ណាអ្នកសុខចិត្ត Trade-off ព្រោះពេលមានកំណត់ ហើយបើមានពេលថែមអ្នកនឹងកែអ្វី នោះហើយជាផ្នត់គំនិតរបស់ Senior!",
        "subtitle": "Bonus #3: ពន្យល់ Trade-offs ដោយស្មោះត្រង់ក្នុង Live Q&A = Senior Mindset ✅!",
    },

    # ───────────────────────── SCENE 13: 5-POINT INTERVIEW CHECKLIST (1-TO-1 VOICE SYNC!) ─────────────────────────
    {
        "id": "06a_chk_1",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_5_interview_checklist",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.85,
        "sfx": "chime_open",
        "tts_text": "តោះ Pause ថតអេក្រង់ Checklist ទាំងប្រាំនេះទុកឆែកមុនផ្ញើកូដ Interview! ទីមួយ៖ បំបែក God Screen ឲ្យតូចៗក្រោមមួយរយហាសិបបន្ទាត់តាម Feature!",
        "subtitle": "01: បំបែក God Screen (<150 lines/file) + រៀប Folder តាម Feature!",
    },
    {
        "id": "06b_chk_2",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_5_interview_checklist",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "ទីពីរ៖ ហាម Hardcode API Key ក្នុង Git — ប្រើ env ដាក់ក្នុង gitignore និង Backend Proxy!",
        "subtitle": "02: Zero Hardcoded Secrets (.env + .gitignore + Backend Proxy)!",
    },
    {
        "id": "06c_chk_3",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_5_interview_checklist",
        "focus_slot": 2,
        "voice": "mom",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "ទីបី៖ ត្រូវមានគ្រប់ស្ថានភាព UI — Loading Skeleton, Empty State និង Offline Error Retry!",
        "subtitle": "03: គ្រប់ UI States — Loading, Empty, Error & Offline Retry!",
    },
    {
        "id": "06d_chk_4",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_5_interview_checklist",
        "focus_slot": 3,
        "voice": "monk",
        "gap_before": 0.28,
        "sfx": "highlight_swipe",
        "tts_text": "ទីបួន៖ គោរព App Lifecycle — ហៅ dispose, ឆែក mounted និង Cancel Request ពេលបិទអេក្រង់!",
        "subtitle": "04: Clean Lifecycle — dispose(), mounted check & Cancel HTTP!",
    },
    {
        "id": "06e_chk_5",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_5_interview_checklist",
        "focus_slot": 4,
        "voice": "mom",
        "gap_before": 0.28,
        "sfx": "stamp_hired",
        "tts_text": "និងទីប្រាំ៖ បំបែក UI, State និង Repository ឲ្យដាច់ ភ្ជាប់ Unit Test និង README ស្អាត!",
        "subtitle": "05: UI → State → Repository + Unit Tests + Clean README.md ✅!",
    },

    # ───────────────────────── SCENE 14: OUTRO CTA & VOTE (VOICE-SYNCED!) ─────────────────────────
    {
        "id": "06f_cta_1",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_cta_topic6",
        "focus_slot": 0,
        "voice": "mom",
        "gap_before": 0.45,
        "sfx": "paper_flip",
        "tts_text": "សូមជូនពរឲ្យកូនៗ និងប្អូនៗជាប់ Interview បានការងារល្អទាំងអស់គ្នា! កុំភ្លេចចុច Like, Share និង Subscribe ផង! Comment លេខមួយ បើចង់ដឹងថា អត់មាន MacBook ពីរពាន់ដុល្លារ អាចធ្វើ iOS Dev នៅខ្មែរបានទេ?",
        "subtitle": "Comment 1: អត់មាន MacBook $2,000 អាចធ្វើ iOS Native Dev នៅខ្មែរបានទេ?",
    },
    {
        "id": "06g_cta_2",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_cta_topic6",
        "focus_slot": 1,
        "voice": "monk",
        "gap_before": 0.30,
        "sfx": "outro_swell",
        "tts_text": "ឬ Comment លេខពីរ បើចង់មើលគំរូ Portfolio Project មួយដែលជួយឲ្យអ្នកឈប់ធ្វើ Todo App ហើយទាក់ទាញក្រុមហ៊ុនភ្លាម! ជួបគ្នាវីដេអូក្រោយ សូមអរគុណ!",
        "subtitle": "Comment 2: ឈប់ធ្វើ Todo App! ធ្វើ Project 1 នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!",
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
        cmd = [
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
            "-af", "highpass=f=70,loudnorm=I=-18:TP=-1.5:LRA=9",
            str(dst),
        ]
        subprocess.check_call(cmd)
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
    pad_l = int(sr * 0.04)
    pad_r = int(sr * 0.08)
    s0 = max(0, int(idx[0]) - pad_l)
    s1 = min(len(wav), int(idx[-1]) + pad_r)
    return wav[s0:s1]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-10))
    if rms < 1e-5:
        return wav
    g = min(4.0, target_rms / rms)
    return np.clip(wav * g, -0.94, 0.94)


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
        if is_apple_silicon():
            from mlx_audio.tts.utils import load_model

            local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
            print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} for dual voices (mom_female_old + angry_male_old), {len(pending)} cues...")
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
        else:
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")

    for cue in CUES:
        cid = str(cue["id"])
        wav, sr = sf.read(str(SEGMENTS_DIR / f"{cid}.wav"), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=-1)
        results[cid] = (wav, int(sr))
    return results


# ───────────────────────── VOX EDITORIAL BGM + FOLEY SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.25, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_vox_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Crisp Vox Editorial tactile paper / stamp / highlighter Foley SFX."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "highlight_swipe":
        # Tactile felt-tip highlighter brush sweep across paper
        n = int(0.24 * sr)
        t = np.linspace(0, 0.24, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        # Smooth bandpass approximation
        w = uniform_filter1d(noise, size=8) - uniform_filter1d(noise, size=48)
        tone = 0.25 * np.sin(2 * np.pi * np.linspace(620, 1180, n) * t)
        return (0.28 * w + 0.14 * tone) * _env(n, 0.02, 0.10, sr)
    if kind == "paper_flip":
        n = int(0.22 * sr)
        noise = rng.standard_normal(n).astype(np.float32)
        w = uniform_filter1d(noise, size=5) - uniform_filter1d(noise, size=32)
        return 0.34 * w * _env(n, 0.015, 0.14, sr)
    if kind == "stamp_reject":
        # Heavy editorial ink stamp thunk + low dissonant hit
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        f = 190.0 * np.exp(-t * 14.0) + 58.0
        thud = 0.48 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 12.0)
        buzz = 0.12 * np.sin(2 * np.pi * 245.0 * t) * np.exp(-t * 14.0)
        return (thud + buzz) * _env(n, 0.004, 0.08, sr)
    if kind == "stamp_hired":
        # Crisp bright editorial two-note chime (C5 -> G5)
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        s1 = 0.24 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 10.0)
        s2 = 0.28 * np.sin(2 * np.pi * 783.99 * np.maximum(0.0, t - 0.08)) * np.exp(-np.maximum(0.0, t - 0.08) * 9.0) * (t >= 0.08)
        return (s1 + s2) * _env(n, 0.005, 0.10, sr)
    if kind == "outro_swell":
        n = int(1.4 * sr)
        t = np.linspace(0, 1.4, n, dtype=np.float32)
        chord = (
            0.16 * np.sin(2 * np.pi * 261.63 * t)
            + 0.14 * np.sin(2 * np.pi * 329.63 * t)
            + 0.14 * np.sin(2 * np.pi * 392.00 * t)
            + 0.12 * np.sin(2 * np.pi * 523.25 * t)
        )
        return chord * _env(n, 0.25, 0.65, sr)
    # Default: chime_open (crisp documentary piano/bell accent)
    n = int(0.45 * sr)
    t = np.linspace(0, 0.45, n, dtype=np.float32)
    s = (0.24 * np.sin(2 * np.pi * 440.0 * t) + 0.16 * np.sin(2 * np.pi * 659.25 * t)) * np.exp(-t * 7.5)
    return s * _env(n, 0.008, 0.12, sr)


def synth_vox_editorial_bgm(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Signature Vox-style investigative editorial groove: warm upright pizzicato + Rhodes chords + soft shaker (108 BPM)."""
    print(f"[BGM] Synthesizing Vox Editorial documentary BGM ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 108.0
    beat = 60.0 / bpm

    # Subtle inquisitive documentary chord progression (Am7 -> Fmaj7 -> Cmaj7 -> G6)
    chords = [
        (220.00, 261.63, 329.63, 392.00),
        (174.61, 220.00, 261.63, 329.63),
        (261.63, 329.63, 392.00, 493.88),
        (196.00, 246.94, 293.66, 329.63),
    ]
    bass_notes = [110.00, 87.31, 130.81, 98.00]
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(505)

    for b in range(n_bars):
        t0 = b * bar_sec
        i0 = int(t0 * sr)
        if i0 >= n:
            break
        ch = chords[b % len(chords)]
        bn = bass_notes[b % len(bass_notes)]

        # Warm electric piano pad across the bar
        blen = min(n - i0, int(bar_sec * sr))
        t = np.arange(blen, dtype=np.float32) / sr
        pad = np.zeros(blen, dtype=np.float32)
        for fi, freq in enumerate(ch):
            pad += (0.042 - fi * 0.005) * np.sin(2 * np.pi * freq * t)
        pad *= _env(blen, 0.10, 0.35, sr)
        bgm[i0 : i0 + blen, 0] += pad * 0.92
        bgm[i0 : i0 + blen, 1] += pad * 1.05

        # Crisp upright pizzicato pulse on beats 0, 1.5, 2, 3
        for sub_b, mult, gain in [(0.0, 1.0, 0.14), (1.5, 1.5, 0.09), (2.0, 1.0, 0.12), (3.0, 1.25, 0.08)]:
            ps = int((t0 + sub_b * beat) * sr)
            plen = min(n - ps, int(0.32 * sr))
            if plen > 20:
                pt = np.arange(plen, dtype=np.float32) / sr
                plk = gain * (np.sin(2 * np.pi * bn * mult * pt) + 0.35 * np.sin(4 * np.pi * bn * mult * pt)) * np.exp(-pt * 11.0)
                bgm[ps : ps + plen, 0] += plk
                bgm[ps : ps + plen, 1] += plk

        # Soft brushed editorial tick on off-beats
        for sub_b in (0.5, 1.5, 2.5, 3.5):
            hs = int((t0 + sub_b * beat) * sr)
            hlen = min(n - hs, int(0.055 * sr))
            if hlen > 10:
                ht = np.arange(hlen, dtype=np.float32) / sr
                sh = rng.standard_normal(hlen).astype(np.float32)
                sh = (sh - uniform_filter1d(sh, size=4)) * 0.028 * np.exp(-ht * 55.0)
                bgm[hs : hs + hlen, 0] += sh * 0.85
                bgm[hs : hs + hlen, 1] += sh * 1.15

    # Gentle fade in / out
    fi = min(n, int(1.2 * sr))
    fo = min(n, int(2.5 * sr))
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

    # 1. Assemble full VO timeline + exact cue timestamps
    cursor = 0.0
    cue_records: List[Dict] = []
    placed_wavs: List[Tuple[int, np.ndarray]] = []
    sfx_events: List[Tuple[int, str]] = []

    for cue in CUES:
        cid = str(cue["id"])
        wav, _ = clips[cid]
        gap = float(cue["gap_before"])
        cursor += gap
        start_sec = cursor
        dur_sec = len(wav) / sr
        end_sec = start_sec + dur_sec

        placed_wavs.append((int(round(start_sec * sr)), wav))
        sfx_kind = str(cue.get("sfx", ""))
        if sfx_kind:
            sfx_t = max(0.05, start_sec - 0.14)
            sfx_events.append((int(round(sfx_t * sr)), sfx_kind))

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
    print(f"[VO] Saved dual-voice Khmer VO -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec // 60)}m {int(total_sec % 60):02d}s)")

    # 2. Group consecutive cues sharing the same `visual` into continuous Scene blocks
    #    with an explicit `focus_timeline` so every item highlights strictly on voice cue!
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

    # Extend last scene to total_sec & compute exact local-time focus_timeline per scene!
    if scene_blocks:
        scene_blocks[-1]["scene_end"] = round(total_sec, 3)

    for sb in scene_blocks:
        st = float(sb["scene_start"])
        se = float(sb["scene_end"])
        cues_in = sb["cues"]
        ft: List[Dict] = []
        for idx, c in enumerate(cues_in):
            # Cue starts slightly ahead (-0.12s) so the pointer arrives right on the first syllable!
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

    # 3. Synthesize BGM + SFX + smooth voice-ducked stereo master normalized to -16 LUFS
    bgm = synth_vox_editorial_bgm(total_sec, sr)
    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for pos, kind in sfx_events:
        sw = make_vox_sfx(kind, sr)
        end = min(total_n, pos + len(sw))
        if end > pos:
            sfx_track[pos:end, 0] += sw[: end - pos]
            sfx_track[pos:end, 1] += sw[: end - pos]

    # Auto-duck BGM cleanly whenever mom or monk is speaking
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo), size=int(0.18 * sr)), size=int(0.35 * sr))
    duck = np.clip(1.0 - (vo_env / 0.05) * 0.72, 0.24, 1.0).astype(np.float32)

    mix = np.zeros((total_n, 2), dtype=np.float32)
    mix[:, 0] = vo * 0.96 + bgm[:, 0] * 0.22 * duck + sfx_track[:, 0] * 0.42
    mix[:, 1] = vo * 0.96 + bgm[:, 1] * 0.22 * duck + sfx_track[:, 1] * 0.42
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

    # 4. Chapters list + write timings.json & subtitles.srt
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
                "title": "កំហុស ៥ យ៉ាងដែលធ្វើឲ្យ Junior Mobile Dev ធ្លាក់ Interview (Live Code Review)",
                "skill": "jaredcassoutt/vox-editorial",
                "resolution": "1920x1080",
                "fps": 30,
                "sample_rate": sr,
                "voices": ["mom_female_old.wav", "angry_male_old.wav"],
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

    srt_lines: List[str] = []
    for idx, c in enumerate(cue_records, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{c['subtitle']}\n")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[META] Wrote {TIMING_REPORT_PATH} ({len(scene_blocks)} scenes, {len(cue_records)} voice-synced cues) & {SRT_PATH}")
    print(f"\n[ALL DONE] Topic 5 dual-voice master (-16 LUFS) ready! Duration: {int(total_sec // 60)}:{int(total_sec % 60):02d}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--force-voice", type=str, default=None, help="Only re-synthesize cues for this voice key (e.g. monk)")
    args = parser.parse_args()
    refs = prepare_reference_voices()
    clips = synthesize_all_cues(refs, force=args.force, force_voice=args.force_voice)
    build_master_and_timings(clips)


if __name__ == "__main__":
    main()

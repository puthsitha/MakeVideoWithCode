"""
Personal YouTube Season 2 — Topic 17: Dual-Voice Cue-Exact Khmer VO (king_male.wav + khunneary_female.wav)
+ Original 100 BPM Warm Vault Synth-Keys & Bass Pulse + Shield Foley SFX (-16 LUFS)
Topic: មូលនិធិបម្រុង ៦ ខែ៖ ហេតុអ្វីអ្នកប្រាក់ខែ $1,000 ក៏នៅតែខ្លាចឈឺ?
Outputs (inside personal/youtube/season_2/topic17/output/):
  - vo_khmer.wav, audio_master.wav (-16 LUFS), timings.json, subtitles.srt
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLES: Dict[str, Path] = {
    "seth": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "neary": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "seth": OUT_DIR / "ref_seth_king_mono.wav",
    "neary": OUT_DIR / "ref_neary_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer emergency fund cues across 9 Slate-Teal & Gold Vault Shield scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — $1,000 SALARY, STILL SCARED OF GETTING SICK ─────────
    {
        "id": "00a_cold_salary",
        "voice": "seth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_vault",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "ប្រាក់ខែមួយពាន់ដុល្លារមួយខែ... តែដល់ពេលម៉ូតូខូច ឬអ្នកផ្ទះឈឺភ្លាមៗ បែរជាភ័យខ្លាច រត់ទៅខ្ចីលុយគេទាំងយប់!",
        "subtitle": "ប្រាក់ខែ $1,000 តែពេលឈឺភ្លាមៗ បែរជារត់ខ្ចីលុយគេ?",
    },
    {
        "id": "00b_cold_gap",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_vault",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "vault_click",
        "tts_text": "បញ្ហាមិនមែននៅលើប្រាក់ខែអ្នកតិចពេកទេ — តែមកពីអ្នកគ្មាន «ខែលមូលនិធិបម្រុង» ការពារជីវិត!",
        "subtitle": "បញ្ហាមិនមែនប្រាក់ខែតិចទេ — តែគ្មាន «ខែលបម្រុង»!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "seth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_vault",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មូលនិធិបម្រុងប្រាំមួយខែ មិនមែនដើម្បីក្លាយជាអ្នកមានភ្លាមៗទេ — តែដើម្បីឲ្យអ្នក «ដេកលក់ស្រួល» រាល់យប់!",
        "subtitle": "មូលនិធិបម្រុង 6 ខែ = «ដេកលក់ស្រួល» រាល់យប់!",
    },

    # ───────── SCENE 2: TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "neary",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់ប្រាំពីរ៖ មូលនិធិបម្រុងប្រាំមួយខែ — កសាងពីសូន្យដុល្លារនៅកម្ពុជា!",
        "subtitle": "EP 17៖ មូលនិធិបម្រុង ៦ ខែ — កសាងពី $0!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "seth",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "ថ្ងៃនេះ សេដ្ឋ និង នារី នឹងបង្ហាញពី ធុងសុវត្ថិភាពបីកម្រិត ក្រាហ្វភាពធន់ដប់ពីរខែ និងកន្លែងទុកលុយដ៏ឆ្លាតវៃ!",
        "subtitle": "៣ ឧបករណ៍៖ ធុង 6 ខែ • ក្រាហ្វភាពធន់ • គណនីបំបែក!",
    },

    # ───────── SCENE 3: 6-MONTH RUNWAY TANK WIDGET ─────────
    {
        "id": "02a_tank_1m",
        "voice": "seth",
        "chapter_idx": 2,
        "chapter_label": "03 Runway Tank",
        "visual": "yt_runway_tank",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "coin_drop",
        "tts_text": "កម្រិតទីមួយ គឺគោលដៅចាប់ផ្តើមមួយខែ! បើចំណាយចាំបាច់អ្នកប្រាំរយដុល្លារ សន្សំឲ្យបានប្រាំរយសិន ដើម្បីឈប់ភ័យពេលមានរឿងតូចតាច!",
        "subtitle": "កម្រិត 1 (1 ខែ)៖ សន្សំ $500 ដំបូង — ឈប់ភ័យរឿងតូច!",
    },
    {
        "id": "02b_tank_3m",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Runway Tank",
        "visual": "yt_runway_tank",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "កម្រិតទីពីរ គឺខែលបីខែ! មានមួយពាន់ប្រាំរយដុល្លារក្នុងដៃ ទោះបីបាត់បង់ការងារភ្លាមៗ ក៏អ្នកមានពេលរកការងារថ្មីដោយមិនបន្ទាន់!",
        "subtitle": "កម្រិត 2 (3 ខែ)៖ $1,500 — ខែលការពារការងារ!",
    },
    {
        "id": "02c_tank_6m",
        "voice": "seth",
        "chapter_idx": 2,
        "chapter_label": "03 Runway Tank",
        "visual": "yt_runway_tank",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "កម្រិតទីបី គឺបន្ទាយប្រាំមួយខែ! បីពាន់ដុល្លារក្នុងគណនីបម្រុង — គ្មាននរណាអាចបង្ខំអ្នកឲ្យទ្រាំការងារពុលបានទៀតទេ!",
        "subtitle": "កម្រិត 3 (6 ខែ)៖ $3,000 — បន្ទាយសេរីភាពពិត!",
    },

    # ───────── SCENE 4: 3 MISTAKES WITH EMERGENCY FUNDS ─────────
    {
        "id": "03a_err_mix",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 3 Mistakes",
        "visual": "yt_three_fund_mistakes",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "vault_click",
        "tts_text": "កំហុសទីមួយ គឺទុកលុយបម្រុងលាយជាមួយកាតចាយប្រចាំថ្ងៃ! ពេលឃើញលេខធំក្នុងអែប អ្នកនឹងច្រឡំចាយទិញរបស់លេងអស់!",
        "subtitle": "១. ទុកលាយជាមួយកាតចាយប្រចាំថ្ងៃ — ច្រឡំចាយអស់!",
    },
    {
        "id": "03b_err_lock",
        "voice": "seth",
        "chapter_idx": 3,
        "chapter_label": "04 3 Mistakes",
        "visual": "yt_three_fund_mistakes",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "កំហុសទីពីរ គឺយកលុយបម្រុងទៅកប់ក្នុងដី ឬភាគហ៊ុនប្រថុយប្រថាន! ពេលត្រូវការលុយម៉ោងពីរយប់ ដកមកប្រើមិនបានទេ!",
        "subtitle": "២. កប់ក្នុងដី ឬ ភាគហ៊ុន — ដកប្រើបន្ទាន់មិនបាន!",
    },
    {
        "id": "03c_err_sale",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 3 Mistakes",
        "visual": "yt_three_fund_mistakes",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "កំហុសទីបី គឺយល់ច្រឡំថា «ប្រូម៉ូសិនបញ្ចុះតម្លៃ» ជារឿងបន្ទាន់! មូលនិធិបម្រុងគឺសម្រាប់តែសុខភាព ផ្ទះ & ការងារប៉ុណ្ណោះ!",
        "subtitle": "៣. ទិញប្រូម៉ូសិន ≠ រឿងបន្ទាន់!",
    },

    # ───────── SCENE 5: 12-MONTH RESILIENCE CURVE ─────────
    {
        "id": "04a_cur_zero",
        "voice": "seth",
        "chapter_idx": 4,
        "chapter_label": "05 Stress Curve",
        "visual": "yt_resilience_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់ពីរខែនេះ៖ បើគ្មានលុយបម្រុង ពេលមានរឿងបន្ទាន់កើតឡើង កម្រិតស្ត្រេស និងបំណុលការប្រាក់ខ្ពស់ឡើងដូចរលកយក្ស!",
        "subtitle": "គ្មានលុយបម្រុង → ស្ត្រេស & បំណុលឡើងខ្ពស់!",
    },
    {
        "id": "04b_cur_six",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 Stress Curve",
        "visual": "yt_resilience_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ផ្ទុយទៅវិញ បើមានមូលនិធិបម្រុងប្រាំមួយខែ ជីវិតអ្នកនៅតែស្ងប់ស្ងាត់ ដោះស្រាយបញ្ហាបានដោយខួរក្បាលត្រជាក់!",
        "subtitle": "មានបម្រុង 6 ខែ → ចិត្តស្ងប់ & ដោះស្រាយដោយឆ្លាត!",
    },
    {
        "id": "04c_cur_peace",
        "voice": "seth",
        "chapter_idx": 4,
        "chapter_label": "05 Stress Curve",
        "visual": "yt_resilience_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "លុយបម្រុងមិនមែនដើម្បីបង្អួតអ្នកណាទេ — តែជាការទិញ «សន្តិភាពផ្លូវចិត្ត» សម្រាប់ខ្លួនឯង និងគ្រួសារ!",
        "subtitle": "លុយបម្រុង = សន្តិភាពផ្លូវចិត្តសម្រាប់គ្រួសារ!",
    },

    # ───────── SCENE 6: HOW TO START FROM $0 ─────────
    {
        "id": "05a_start_calc",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Start From $0",
        "visual": "yt_start_from_zero",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "coin_drop",
        "tts_text": "របៀបគណនាងាយៗ៖ បូកតែចំណាយចាំបាច់បំផុត (ថ្លៃផ្ទះ បាយ ភ្លើង ទឹក ធ្វើដំណើរ) មិនមែនបូកកាហ្វេ ឬដើរលេងទេ!",
        "subtitle": "១. គណនាតែចំណាយចាំបាច់ (ផ្ទះ • បាយ • ទឹកភ្លើង)!",
    },
    {
        "id": "05b_start_auto",
        "voice": "seth",
        "chapter_idx": 5,
        "chapter_label": "06 Start From $0",
        "visual": "yt_start_from_zero",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "vault_click",
        "tts_text": "បន្ទាប់មក ដាក់ស្វ័យប្រវត្តិកាត់ដប់ភាគរយ ឬហាសិបដុល្លារភ្លាមៗនៅថ្ងៃបើកប្រាក់ខែ — ចាំសល់ទើបសន្សំ មិនដែលសល់ទេ!",
        "subtitle": "២. កាត់ស្វ័យប្រវត្តិថ្ងៃបើកប្រាក់ខែ (Auto-Save)!",
    },
    {
        "id": "05c_start_time",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Start From $0",
        "visual": "yt_start_from_zero",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ចាប់ផ្តើមពីតូចក៏បាន — ឲ្យតែធ្វើជាប់លាប់ មួយឆ្នាំក្រោយអ្នកនឹងភ្ញាក់ផ្អើលនឹងលេខក្នុងគណនីបម្រុងរបស់អ្នក!",
        "subtitle": "ចាប់ផ្តើមតូច + ជាប់លាប់ = ផ្លាស់ប្តូរជីវិតក្នុង 1 ឆ្នាំ!",
    },

    # ───────── SCENE 7: 3-BUCKET VAULT MATRIX ─────────
    {
        "id": "06a_mat_1",
        "voice": "seth",
        "chapter_idx": 6,
        "chapter_label": "07 Vault Buckets",
        "visual": "yt_vault_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "កញ្ចប់ទីមួយ៖ គណនីសន្សំធម្មតាផ្សេងពីកាតចាយ សម្រាប់ទុកលុយចំណាយបន្ទាន់មួយខែដំបូង — ដកប្រើបានម្ភៃបួនម៉ោង!",
        "subtitle": "កញ្ចប់ 1 (1 ខែ)៖ គណនីបំបែកដាច់ ដកបាន 24/7!",
    },
    {
        "id": "06b_mat_2",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Vault Buckets",
        "visual": "yt_vault_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "កញ្ចប់ទីពីរ៖ បញ្ញើមានកាលកំណត់ខ្លី ឬគណនីការប្រាក់ខ្ពស់ សម្រាប់ទុកខែទីពីរ និងទីបី — កុំឲ្យលុយដេកស្ងៀម!",
        "subtitle": "កញ្ចប់ 2 (3 ខែ)៖ គណនីការប្រាក់ខ្ពស់ / ខ្លី!",
    },
    {
        "id": "06c_mat_3",
        "voice": "seth",
        "chapter_idx": 6,
        "chapter_label": "07 Vault Buckets",
        "visual": "yt_vault_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "កញ្ចប់ទីបី៖ បន្ទាយសុវត្ថិភាពដល់ប្រាំមួយខែ! ពេលបំពេញពេញហើយ ទើបអ្នកចាប់ផ្តើមវិនិយោគលុយធំដោយគ្មានភាពភ័យខ្លាច!",
        "subtitle": "កញ្ចប់ 3 (6 ខែ)៖ បន្ទាយពេញ → ទើបវិនិយោគធំ!",
    },

    # ───────── SCENE 8: WHEN TO USE IT (REAL VS FAKE) ─────────
    {
        "id": "07a_use_yes",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Real vs Fake",
        "visual": "yt_real_vs_fake_emergency",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "shield_lock",
        "tts_text": "អាចដកប្រើបាន៖ ឈឺថ្កាត់បន្ទាន់ គ្រួសារជួបអាសន្ន បាត់បង់ការងារ ឬជួសជុលម៉ូតូ/ផ្ទះដែលប៉ះពាល់ការរស់នៅ!",
        "subtitle": "ដកប្រើបាន៖ ឈឺថ្កាត់ • អាសន្ន • បាត់ការងារ • ជួសជុល!",
    },
    {
        "id": "07b_use_no",
        "voice": "seth",
        "chapter_idx": 7,
        "chapter_label": "08 Real vs Fake",
        "visual": "yt_real_vs_fake_emergency",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "vault_click",
        "tts_text": "ហាមដកប្រើ៖ ទិញទូរស័ព្ទម៉ូដថ្មី ដើរលេងវិស្សមកាល ឬប្រូម៉ូសិនចុងឆ្នាំ — រឿងទាំងនេះត្រូវសន្សំកញ្ចប់ផ្សេង!",
        "subtitle": "ហាមដកប្រើ៖ ទូរស័ព្ទថ្មី • ដើរលេង • ប្រូម៉ូសិន!",
    },
    {
        "id": "07c_use_refill",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Real vs Fake",
        "visual": "yt_real_vs_fake_emergency",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ហើយពេលណាដកប្រើរួច សូមផ្តោតបំពេញវាឡើងវិញជាអាទិភាពដំបូង — ដើម្បីឲ្យខែលអ្នកនៅតែរឹងមាំជានិច្ច!",
        "subtitle": "ដកប្រើរួច → បំពេញឡើងវិញជាអាទិភាពទី 1!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "seth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_vault_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សង្ខេបច្បាប់មាសប្រាំចំណុច៖ ទីមួយ គណនាចំណាយចាំបាច់! ទីពីរ បំពេញមួយខែដំបូង! ទីបី បំបែកគណនីដាច់ដោយឡែក!",
        "subtitle": "១. គណនាចំណាយ • ២. 1 ខែដំបូង • ៣. បំបែកគណនី!",
    },
    {
        "id": "08b_rules_45",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_vault_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "ទីបួន កាត់ស្វ័យប្រវត្តិថ្ងៃបើកប្រាក់ខែ! និងទីប្រាំ ដកប្រើតែរឿងបន្ទាន់ពិត ហើយបំពេញឡើងវិញភ្លាម!",
        "subtitle": "៤. Auto-Save • ៥. ប្រើតែអាសន្នពិត & បំពេញវិញ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "seth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_vault_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់ប្រាំបី៖ ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 18 បន្ទាប់៖ ចេះនិយាយពាក្យ «ទេ» ដោយគ្មានអារម្មណ៍ខុស!",
    },
]


def prepare_reference_voices() -> Dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, Path] = {}
    for key, src in VOICE_SAMPLES.items():
        dst = REF_MONO_PATHS[key]
        if not dst.exists() or dst.stat().st_size == 0:
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "20", str(dst),
            ])
        out[key] = dst
    return out


def resample_linear(wav: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    if orig_sr == target_sr or len(wav) == 0:
        return wav.astype(np.float32)
    n_out = max(1, int(round(len(wav) * target_sr / orig_sr)))
    x_old = np.linspace(0.0, 1.0, len(wav), dtype=np.float64)
    x_new = np.linspace(0.0, 1.0, n_out, dtype=np.float64)
    return np.interp(x_new, x_old, wav.astype(np.float64)).astype(np.float32)


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.008) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(0.05 * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    todo = []
    for cue in CUES:
        p = SEGMENTS_DIR / f"{cue['id']}.wav"
        if not force and p.exists() and p.stat().st_size > 2000:
            w, sr = sf.read(str(p), dtype="float32")
            if w.ndim > 1:
                w = np.mean(w, axis=1)
            results[str(cue["id"])] = (trim_silence(resample_linear(w, sr, TARGET_SAMPLE_RATE), TARGET_SAMPLE_RATE), TARGET_SAMPLE_RATE)
        else:
            todo.append(cue)

    if not todo:
        print(f"[TTS] Reusing all {len(CUES)} cached Khmer voice segments.")
        return results

    assert platform.machine() == "arm64", "Expected Apple Silicon arm64 for VoxCPM2 MLX"
    print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} to synthesize {len(todo)}/{len(CUES)} Khmer cues...")
    from mlx_audio.tts.utils import load_model

    model = load_model(HF_MLX_REPO_ID)
    for cue in todo:
        cid = str(cue["id"])
        voice_key = str(cue["voice"])
        ref_path = str(ref_paths[voice_key])
        text = str(cue["tts_text"])
        print(f"  [TTS:{voice_key.upper()}] {cid}...")
        chunks = []
        sr_out = 24000
        for res in model.generate(text=text, ref_audio=ref_path, cfg_value=2.0, inference_timesteps=10):
            audio = np.asarray(res.audio, dtype=np.float32).squeeze()
            if audio.size:
                chunks.append(audio)
            if getattr(res, "sample_rate", None):
                sr_out = int(res.sample_rate)
        wav = np.concatenate(chunks) if chunks else np.zeros(int(0.5 * sr_out), dtype=np.float32)
        wav = trim_silence(wav, sr_out)
        peak = float(np.max(np.abs(wav)) + 1e-8)
        wav = (wav / peak) * 0.88
        seg_path = SEGMENTS_DIR / f"{cid}.wav"
        sf.write(str(seg_path), wav, sr_out)
        wav48 = resample_linear(wav, sr_out, TARGET_SAMPLE_RATE)
        results[cid] = (wav48, TARGET_SAMPLE_RATE)
        print(f"    -> {len(wav48) / TARGET_SAMPLE_RATE:.2f}s")
    return results


def make_vault_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1701)
        env = np.sin(np.pi * t / 0.32) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.28
    if name == "vault_click":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 36.0)
        return (0.28 * np.sin(2 * np.pi * 240.0 * t) + 0.14 * np.sin(2 * np.pi * 960.0 * t)) * env
    if name == "coin_drop":
        n = int(0.34 * sr)
        t = np.linspace(0.0, 0.34, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 14.0) * (1.0 - np.exp(-t * 160.0))
        return (0.18 * np.sin(2 * np.pi * 1568.0 * t) + 0.12 * np.sin(2 * np.pi * 2349.3 * t)) * env
    if name == "shield_lock":
        n = int(0.26 * sr)
        t = np.linspace(0.0, 0.26, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 20.0)
        return (0.30 * np.sin(2 * np.pi * 165.0 * t) + 0.12 * np.sin(2 * np.pi * 495.0 * t)) * env
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.16 * np.sin(2 * np.pi * 659.25 * t) + 0.10 * np.sin(2 * np.pi * 987.77 * t)) * env
    # warm_chord (Dm9)
    n = int(1.00 * sr)
    t = np.linspace(0.0, 1.00, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 55.0))
    freqs = [146.83, 174.61, 220.00, 261.63, 329.63]
    sig = sum(0.062 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_vault_pulse_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 100 BPM Warm Vault Synth-Keys & Plucked Bass Pulse (Dm9 -> Bbmaj7 -> Fmaj9 -> C6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 100.0
    bar = 4.0 * beat
    chords = [
        [146.83, 174.61, 220.00, 261.63],  # Dm7
        [116.54, 146.83, 174.61, 220.00],  # Bbmaj7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [130.81, 164.81, 196.00, 220.00],  # C6
    ]
    basses = [73.42, 58.27, 87.31, 65.41]
    n_bars = int(math.ceil(duration_sec / bar))

    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        env = np.maximum(0.0, np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0))) ** 0.55
        pl = np.zeros_like(lt)
        pr = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.042 * np.sin(2 * np.pi * f * lt) + 0.012 * np.sin(2 * np.pi * f * 2.0 * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.72
            else:
                pr += tone
                pl += tone * 0.72
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        for bh in (0.0, 2.0):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.4 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = (0.12 * np.sin(2 * np.pi * bass_f * bt) + 0.04 * np.sin(2 * np.pi * bass_f * 2.0 * bt)) * np.exp(-bt * 2.8) * (1.0 - np.exp(-bt * 90.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        for hi, hpos in enumerate((0.0, 1.0, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(0.8 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.048 * np.sin(2 * np.pi * f * pt) + 0.016 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 6.8) * (1.0 - np.exp(-pt * 200.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.85 if hi % 2 == 0 else 0.55)
            bgm[s0 : s0 + ln, 1] += pluck * (0.55 if hi % 2 == 0 else 0.85)

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.16 / rms)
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
    ref_paths = prepare_reference_voices()
    segs = synthesize_all_cues(ref_paths, force=force_tts)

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
            "voice": str(cue["voice"]),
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

    total_sec = cursor + 2.8
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_vault_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_vault_pulse_groove(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.22 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.50 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)

    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo_track * 0.96 + bgm[:n_total, 0] * 0.35 * duck + sfx_track[:, 0]
    master[:, 1] = vo_track * 0.96 + bgm[:n_total, 1] * 0.35 * duck + sfx_track[:, 1]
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
            tl.append({"focus_slot": int(c["focus_slot"]), "local_start": ls, "local_end": le, "cue_id": c["id"], "voice": c["voice"]})
        sc["focus_timeline"] = tl

    report = {
        "topic": "Personal YouTube Season 2 Topic 17 — មូលនិធិបម្រុង ៦ ខែ",
        "voice_samples": {k: str(v.relative_to(ROOT_DIR)) for k, v in VOICE_SAMPLES.items()},
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines: List[str] = []
    for idx, item in enumerate(placed, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['subtitle']}\n")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"[DONE] Master audio: {MASTER_AUDIO_PATH} ({total_sec:.2f}s / {int(total_sec // 60)}:{int(total_sec % 60):02d})")
    print(f"[DONE] Timings: {TIMING_REPORT_PATH} ({len(scenes)} scenes, {len(placed)} cues) | SRT: {SRT_PATH}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_master_audio(force_tts=args.force_tts)


if __name__ == "__main__":
    main()

"""
Personal YouTube Season 1 — Topic 9: Dual-Voice Cue-Exact Khmer VO (king_male.wav + aba_male.wav)
+ Original 104 BPM Bright Lo-Fi Marimba & Warm Rhodes Groove + Habit Foley SFX (-16 LUFS)
Topic: ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ?
Outputs (inside personal/youtube/season_1/topic9/output/):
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
    "vichea": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "dara": ROOT_DIR / "assets/voices/stories/aba_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "vichea": OUT_DIR / "ref_vichea_king_mono.wav",
    "dara": OUT_DIR / "ref_dara_aba_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer habit & compounding cues across 9 editorial scenes (~3.7 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — DAY 1 HYPED, DAY 7 QUIT ─────────
    {
        "id": "00a_cold_hype",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_motivation",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "spark_up",
        "tts_text": "ថ្ងៃទីមួយ ភ្លើងឡើងពេញខ្លួន! ស្បថថានឹងក្រោកម៉ោងប្រាំ រត់ប្រាំគីឡូ អានសៀវភៅមួយម៉ោង និងឈប់ចាយផ្តេសផ្តាស!",
        "subtitle": "ថ្ងៃទី 1 ភ្លើងពេញខ្លួន៖ ក្រោកម៉ោង 5 រត់ 5km អាន 1 ម៉ោង!",
    },
    {
        "id": "00b_cold_crash",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_motivation",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "page_flip",
        "tts_text": "តែមិនដល់មួយសប្តាហ៍ផង រាងកាយហត់ អារម្មណ៍ធ្លាក់... ហើយចុងក្រោយ ត្រឡប់ទៅរស់នៅដូចដើមវិញទាំងអស់!",
        "subtitle": "ដល់ថ្ងៃទី 7៖ ហត់ បោះបង់ ហើយត្រឡប់ទៅទម្លាប់ចាស់វិញទាំងអស់!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "vichea",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_motivation",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិត អ្នកមិនមែនខ្ជិលទេ! អ្នកគ្រាន់តែចាប់ផ្តើមធំពេក រហូតខួរក្បាលភ័យ — ទម្លាប់តូចមួយភាគរយរាល់ថ្ងៃ ទើបឈ្នះ!",
        "subtitle": "អ្នកមិនខ្ជិលទេ — គ្រាន់តែចាប់ផ្តើមធំពេក! 1% រាល់ថ្ងៃ ទើបឈ្នះ!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "vichea",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "soft_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីប្រាំបួន! ការផ្លាស់ប្តូរមួយភាគរយជារៀងរាល់ថ្ងៃ — ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ?",
        "subtitle": "ភាគទី 9៖ ការផ្លាស់ប្តូរ 1% ជារៀងរាល់ថ្ងៃ — ទម្លាប់តូចៗឈ្នះផែនការធំ!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "compound_rise",
        "tts_text": "ថ្ងៃនេះ យើងនឹងមើលគណិតវិទ្យាសាមសិបប្រាំពីរដងក្នុងមួយឆ្នាំ អត្តសញ្ញាណថ្មី និងក្បួនពីរនាទីដែលធ្វើឲ្យអ្នកចាប់ផ្តើមភ្លាម!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ 1.01^365 = 37.8× • អត្តសញ្ញាណថ្មី • ក្បួន 2 នាទី!",
    },

    # ───────── SCENE 3: CH 1 — BIG GOAL CRASH VS 1% SYSTEM ─────────
    {
        "id": "02a_crash_hype",
        "voice": "dara",
        "chapter_idx": 1,
        "chapter_label": "02 Big Goal vs System",
        "visual": "yt_daily_vs_crash",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "ការប្តេជ្ញាចិត្តធំ ពឹងផ្អែកលើអារម្មណ៍រំភើបមួយភ្លែត! ពេលថ្ងៃណាអ្នករវល់ ឬ ហត់ ប្រព័ន្ធនោះនឹងដួលរលំភ្លាម!",
        "subtitle": "ផែនការធំ (Motivation)៖ ពឹងលើអារម្មណ៍ — ហត់ភ្លាម ដួលភ្លាម!",
    },
    {
        "id": "02b_crash_system",
        "voice": "vichea",
        "chapter_idx": 1,
        "chapter_label": "02 Big Goal vs System",
        "visual": "yt_daily_vs_crash",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tick_step",
        "tts_text": "តែប្រព័ន្ធមួយភាគរយ ផ្តោតលើសកម្មភាពតូចៗ ដែលងាយស្រួលបំផុត រហូតអ្នកអាចធ្វើបាន សូម្បីតែថ្ងៃដែលអ្នកហត់បំផុត!",
        "subtitle": "ប្រព័ន្ធ 1% (System)៖ តូច ងាយធ្វើ សូម្បីថ្ងៃហត់ក៏ធ្វើបាន!",
    },
    {
        "id": "02c_crash_win",
        "voice": "vichea",
        "chapter_idx": 1,
        "chapter_label": "02 Big Goal vs System",
        "visual": "yt_daily_vs_crash",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ភាពទៀងទាត់ ឈ្នះភាពខ្លាំងក្លាមួយឆាវ! ធ្វើតិចតែរាល់ថ្ងៃ នឹងនាំអ្នកទៅឆ្ងាយជាង ធ្វើច្រើនតែមួយសប្តាហ៍!",
        "subtitle": "ភាពទៀងទាត់ > ភាពខ្លាំងក្លាមួយឆាវ!",
    },

    # ───────── SCENE 4: CH 2 — 3 TRAPS THAT KILL NEW HABITS ─────────
    {
        "id": "03a_trap_size",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 3 Habit Traps",
        "visual": "yt_three_habit_traps",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "អន្ទាក់ទីមួយ៖ ចង់ផ្លាស់ប្តូរអ្វីៗទាំងអស់ក្នុងពេលតែមួយ! ខួរក្បាលនឹងប្រឆាំង ព្រោះវាត្រូវការថាមពលច្រើនពេក!",
        "subtitle": "អន្ទាក់ #1៖ ផ្លាស់ប្តូរច្រើនរឿងពេកក្នុងពេលតែមួយ → អស់ថាមពល!",
    },
    {
        "id": "03b_trap_zero",
        "voice": "vichea",
        "chapter_idx": 2,
        "chapter_label": "03 3 Habit Traps",
        "visual": "yt_three_habit_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tick_step",
        "tts_text": "ទីពីរ៖ ផ្នត់គំនិត «សូន្យ ឬ មួយរយ»! បើខកខានតែមួយថ្ងៃ ក៏គិតថាបរាជ័យ ហើយបោះបង់ចោលទាំងអស់!",
        "subtitle": "អន្ទាក់ #2៖ គិតថា «ធ្វើ 100% ឬ 0%» → ខក 1 ថ្ងៃ បោះបង់ទាំងអស់!",
    },
    {
        "id": "03c_trap_result",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 3 Habit Traps",
        "visual": "yt_three_habit_traps",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "soft_chime",
        "tts_text": "និងទីបី៖ រំពឹងឃើញលទ្ធផលធំក្នុងមួយសប្តាហ៍! ពេលមិនទាន់ឃើញសាច់ដុំ ឬ លុយសល់ ក៏អស់កម្លាំងចិត្តឈប់ធ្វើ!",
        "subtitle": "អន្ទាក់ #3៖ រំពឹងលទ្ធផលលឿនពេក → អត់ឃើញលទ្ធផលភ្លាម ក៏ឈប់!",
    },

    # ───────── SCENE 5: CH 3 — THE 1.01^365 COMPOUND CURVE ─────────
    {
        "id": "04a_math_down",
        "voice": "vichea",
        "chapter_idx": 3,
        "chapter_label": "04 1% Compound Math",
        "visual": "yt_compound_chart",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "សូមមើលគណិតវិទ្យាដ៏គួរឲ្យភ្ញាក់ផ្អើលនេះ! បើអ្នកអន់ជាងម្សិលមិញតែមួយភាគរយរាល់ថ្ងៃ មួយឆ្នាំក្រោយ អ្នកធ្លាក់ចុះស្ទើរដល់សូន្យ!",
        "subtitle": "0.99 ^ 365 = 0.03 — អន់ជាងម្សិលមិញ 1% រាល់ថ្ងៃ ធ្លាក់ស្ទើរដល់ 0!",
    },
    {
        "id": "04b_math_up",
        "voice": "dara",
        "chapter_idx": 3,
        "chapter_label": "04 1% Compound Math",
        "visual": "yt_compound_chart",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "compound_rise",
        "tts_text": "ប៉ុន្តែបើអ្នកល្អជាងម្សិលមិញតែមួយភាគរយរាល់ថ្ងៃ ក្រោយបីរយហុកសិបប្រាំថ្ងៃ អ្នកនឹងរីកចម្រើនដល់សាមសិបប្រាំពីរក្បៀសប្រាំបីដង!",
        "subtitle": "1.01 ^ 365 = 37.8× — ល្អជាង 1% រាល់ថ្ងៃ រីកដល់ 37.8 ដង!",
    },
    {
        "id": "04c_math_valley",
        "voice": "vichea",
        "chapter_idx": 3,
        "chapter_label": "04 1% Compound Math",
        "visual": "yt_compound_chart",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ដំបូងខ្សែកោងហាក់ដូចជាស្ងាត់ តែពេលដល់ចំណុចផ្ទុះ លទ្ធផលនឹងកើនឡើងគួរឲ្យភ្ញាក់ផ្អើល — កុំឈប់មុនថ្ងៃផ្ទុះ!",
        "subtitle": "កុំឈប់នៅថ្ងៃដំបូងៗ — ទ្រាំរហូតដល់ចំណុចផ្ទុះនៃការប្រាក់សមាស!",
    },

    # ───────── SCENE 6: CH 4 — BUILD IDENTITY, NOT JUST GOALS ─────────
    {
        "id": "05a_id_goal",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 Identity Shift",
        "visual": "yt_identity_shift",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "tick_step",
        "tts_text": "កុំផ្តោតត្រឹមតែគោលដៅ «ខ្ញុំចង់អានសៀវភៅដប់ក្បាល» — តែចូរផ្តោតលើអត្តសញ្ញាណថា «ខ្ញុំជាមនុស្សចូលចិត្តអាន»!",
        "subtitle": "គោលដៅ៖ «ចង់អាន 10 ក្បាល» → អត្តសញ្ញាណ៖ «ខ្ញុំជាអ្នកអាន»!",
    },
    {
        "id": "05b_id_vote",
        "voice": "vichea",
        "chapter_idx": 4,
        "chapter_label": "05 Identity Shift",
        "visual": "yt_identity_shift",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "spark_up",
        "tts_text": "រាល់ពេលអ្នកអានបានពីរទំព័រ ឬ សន្សំបានប្រាំពាន់រៀល គឺអ្នកកំពុងបោះឆ្នោតជ្រើសរើសមនុស្សថ្មីដែលអ្នកចង់ក្លាយជា!",
        "subtitle": "រាល់សកម្មភាពតូច 1 = បោះឆ្នោត 1 សន្លឹកឲ្យ «ខ្លួនអ្នកថ្មី»!",
    },
    {
        "id": "05c_id_pride",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 Identity Shift",
        "visual": "yt_identity_shift",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ពេលទម្លាប់ក្លាយជាផ្នែកមួយនៃអត្តសញ្ញាណ អ្នកលែងត្រូវការបង្ខំខ្លួនឯងទៀតហើយ — អ្នកធ្វើវាដោយធម្មជាតិ!",
        "subtitle": "ទម្លាប់ក្លាយជាអត្តសញ្ញាណ = ធ្វើដោយធម្មជាតិ មិនចាំបាច់បង្ខំ!",
    },

    # ───────── SCENE 7: CH 5 — THE 2-MINUTE RULE MATRIX ─────────
    {
        "id": "06a_2m_read",
        "voice": "vichea",
        "chapter_idx": 5,
        "chapter_label": "06 2-Minute Rule",
        "visual": "yt_two_minute_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "tick_step",
        "tts_text": "ប្រើក្បួនពីរនាទីដើម្បីចាប់ផ្តើម! ជំនួសឲ្យ «អានមួយក្បាល» ចាប់ផ្តើមត្រឹម «អានពីរទំព័រ» រៀងរាល់យប់!",
        "subtitle": "ជំហាន #1៖ «អាន 1 ក្បាល» → ចាប់ផ្តើមត្រឹម «អាន 2 ទំព័រ»!",
    },
    {
        "id": "06b_2m_run",
        "voice": "dara",
        "chapter_idx": 5,
        "chapter_label": "06 2-Minute Rule",
        "visual": "yt_two_minute_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ជំនួសឲ្យ «រត់ប្រាំគីឡូ» ចាប់ផ្តើមត្រឹម «ពាក់ស្បែកជើងកីឡា ហើយដើរប្រាំនាទី» — អ្វីដែលលំបាកបំផុត គឺការចាប់ផ្តើម!",
        "subtitle": "ជំហាន #2៖ «រត់ 5km» → ចាប់ផ្តើមត្រឹម «ពាក់ស្បែកជើង & ដើរ 5 នាទី»!",
    },
    {
        "id": "06c_2m_twice",
        "voice": "vichea",
        "chapter_idx": 5,
        "chapter_label": "06 2-Minute Rule",
        "visual": "yt_two_minute_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "compound_rise",
        "tts_text": "និងច្បាប់មាស៖ «កុំខកខានពីរដងជាប់គ្នា»! បើថ្ងៃនេះរវល់ខកមួយថ្ងៃ មិនអីទេ — តែស្អែកត្រូវតែធ្វើវិញភ្លាម!",
        "subtitle": "ជំហាន #3៖ កុំខក 2 ដងជាប់គ្នា (Never Miss Twice)!",
    },

    # ───────── SCENE 8: CH 6 — DESIGN YOUR ENVIRONMENT ─────────
    {
        "id": "07a_env_easy",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Environment Design",
        "visual": "yt_environment_design",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "spark_up",
        "tts_text": "កុំពឹងតែលើកម្លាំងចិត្ត! ចូររៀបចំបរិយាកាសឲ្យទម្លាប់ល្អងាយស្រួលបំផុត — ដាក់សៀវភៅលើខ្នើយ ដាក់ដបទឹកលើតុ!",
        "subtitle": "ធ្វើឲ្យទម្លាប់ល្អងាយធ្វើ៖ ដាក់សៀវភៅលើខ្នើយ ដបទឹកលើតុ!",
    },
    {
        "id": "07b_env_hard",
        "voice": "vichea",
        "chapter_idx": 6,
        "chapter_label": "07 Environment Design",
        "visual": "yt_environment_design",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_flip",
        "tts_text": "ហើយធ្វើឲ្យទម្លាប់អាក្រក់ពិបាកធ្វើ — ដាក់ទូរស័ព្ទនៅឆ្ងាយពីគ្រែ លុបអេបដែលលួចពេលវេលាអ្នក!",
        "subtitle": "ធ្វើឲ្យទម្លាប់អាក្រក់ពិបាកធ្វើ៖ ទូរស័ព្ទឆ្ងាយគ្រែ លុប App រំខាន!",
    },
    {
        "id": "07c_env_auto",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Environment Design",
        "visual": "yt_environment_design",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "មនុស្សជោគជ័យមិនមែនមានវិន័យខ្ពស់ជាងអ្នកទេ — តែគេរៀបចំកន្លែងរស់នៅ ឲ្យទម្លាប់ល្អកើតឡើងដោយស្វ័យប្រវត្តិ!",
        "subtitle": "បរិយាកាសល្អ > កម្លាំងចិត្ត! រៀបចំម្ដង រីកចម្រើនរាល់ថ្ងៃ!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "vichea",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_habit_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ចាប់ផ្តើមតូចមួយភាគរយ។ ទីពីរ៖ បង្កើតប្រព័ន្ធ មិនមែនពឹងតែអារម្មណ៍។ ទីបី៖ ប្រើក្បួនពីរនាទី!",
        "subtitle": "1. ចាប់ផ្តើម 1% • 2. ប្រព័ន្ធ > អារម្មណ៍ • 3. ក្បួន 2 នាទី!",
    },
    {
        "id": "08b_rules_45",
        "voice": "dara",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_habit_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "compound_rise",
        "tts_text": "ទីបួន៖ កុំខកខានពីរដងជាប់គ្នា។ ហើយទីប្រាំ៖ រៀបចំបរិយាកាសឲ្យទម្លាប់ល្អងាយស្រួលបំផុត!",
        "subtitle": "4. កុំខក 2 ដងជាប់គ្នា • 5. រៀបចំបរិយាកាសឲ្យងាយធ្វើ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "vichea",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_habit_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "តើទម្លាប់តូចមួយណាដែលអ្នកនឹងចាប់ផ្តើមថ្ងៃនេះ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគបញ្ចប់ ភាគទីដប់៖ ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!",
        "subtitle": "ទម្លាប់ 1% ណាដែលអ្នកចាប់ផ្តើមថ្ងៃនេះ? Comment & Subscribe ភាគទី 10 (Finale)!",
    },
]


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def ensure_voxcpm2_local(repo_id: str) -> Path:
    from huggingface_hub import snapshot_download
    from huggingface_hub.utils import LocalEntryNotFoundError

    try:
        return Path(snapshot_download(repo_id=repo_id, local_files_only=True))
    except LocalEntryNotFoundError:
        return Path(snapshot_download(repo_id=repo_id, local_files_only=False))


def prepare_reference_voices() -> Dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    refs: Dict[str, Path] = {}
    for role, src in VOICE_SAMPLES.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample: {src}")
        dst = REF_MONO_PATHS[role]
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(src), "-t", "14.0", "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
            str(dst),
        ])
        refs[role] = dst
    return refs


def normalize_segment_rms(wav: np.ndarray, target_dbfs: float = -16.5) -> np.ndarray:
    if wav.size == 0:
        return wav
    active = wav[np.abs(wav) > 0.01]
    rms = float(np.sqrt(np.mean(active * active))) if active.size > 100 else float(np.sqrt(np.mean(wav * wav)))
    if rms < 1e-6:
        return wav
    gain = float(np.clip((10 ** (target_dbfs / 20.0)) / rms, 0.25, 4.0))
    out = wav * gain
    peak = float(np.max(np.abs(out)))
    if peak > 0.89:
        out = out * (0.89 / peak)
    return out.astype(np.float32)


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    segs: Dict[str, Tuple[np.ndarray, int]] = {}

    missing = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]
    model = None
    sr = TARGET_SAMPLE_RATE

    if missing:
        from mlx_audio.tts.utils import load_model

        model_path = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} to synthesize {len(missing)}/{len(CUES)} Khmer cues...")
        model = load_model(str(model_path))
        sr = int(getattr(model, "sample_rate", TARGET_SAMPLE_RATE))

    for cue in CUES:
        cid = str(cue["id"])
        seg_path = SEGMENTS_DIR / f"{cid}.wav"
        if seg_path.exists() and not force:
            wav, file_sr = sf.read(str(seg_path), dtype="float32")
            segs[cid] = (wav.flatten(), file_sr)
            continue

        role = str(cue["voice"])
        text = str(cue["tts_text"])
        print(f"  [TTS:{role.upper()}] {cid}...")
        assert model is not None
        chunks = [
            np.asarray(res.audio, dtype=np.float32).flatten()
            for res in model.generate(text=text, ref_audio=str(ref_paths[role]), cfg_value=2.0, inference_timesteps=10)
        ]
        wav = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
        nz = np.where(np.abs(wav) > 0.008)[0]
        if len(nz) > 0:
            wav = wav[max(0, int(nz[0]) - int(0.04 * sr)) : min(len(wav), int(nz[-1]) + int(0.12 * sr))]
        wav = normalize_segment_rms(wav)
        fade_n = min(int(0.02 * sr), len(wav) // 4)
        if fade_n > 0:
            ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            wav[:fade_n] *= ramp
            wav[-fade_n:] *= ramp[::-1]
        sf.write(str(seg_path), wav, samplerate=sr, subtype="PCM_16")
        segs[cid] = (wav, sr)
        print(f"    -> {len(wav) / sr:.2f}s")

    return segs


def _env(n: int, atk_s: float, rel_s: float, sr: int) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n // 2, int(atk_s * sr))
    r = min(n // 2, int(rel_s * sr))
    if a > 0:
        e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    if r > 0:
        e[-r:] = np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_habit_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "tick_step":
        n = int(0.16 * sr)
        t = np.linspace(0, 0.16, n, dtype=np.float32)
        tick = 0.28 * np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t * 22.0)
        return (tick * _env(n, 0.002, 0.04, sr)).astype(np.float32)
    if kind == "spark_up":
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        f = 523.25 + 392.0 * (t / 0.30)
        sp = 0.24 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 8.0)
        return (sp * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "compound_rise":
        n = int(0.50 * sr)
        t = np.linspace(0, 0.50, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 349.23 * t) * np.exp(-t * 5.0)
        t2 = np.maximum(0.0, t - 0.10)
        c2 = 0.22 * np.sin(2 * np.pi * 440.00 * t2) * np.exp(-t2 * 4.5) * (t >= 0.10)
        t3 = np.maximum(0.0, t - 0.20)
        c3 = 0.26 * np.sin(2 * np.pi * 523.25 * t3) * np.exp(-t3 * 4.0) * (t >= 0.20)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.09, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.58 * sr)
        t = np.linspace(0, 0.58, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 349.23 * t)
            + 0.15 * np.sin(2 * np.pi * 440.00 * t)
            + 0.15 * np.sin(2 * np.pi * 523.25 * t)
            + 0.14 * np.sin(2 * np.pi * 659.25 * t)
        ) * np.exp(-t * 3.8)
        return (chord * _env(n, 0.010, 0.12, sr)).astype(np.float32)
    if kind == "soft_chime":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        tone = 0.26 * np.sin(2 * np.pi * 880.0 * t) * np.exp(-t * 9.0)
        return (tone * _env(n, 0.004, 0.07, sr)).astype(np.float32)
    # Default: crisp paper page_flip
    n = int(0.28 * sr)
    t = np.linspace(0, 0.28, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.28)) ** 1.5).astype(np.float32)


def synth_bright_marimba_rhodes(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 104 BPM Bright Lo-Fi Marimba & Warm Rhodes Groove (Fmaj7 -> Dm7 -> Bbmaj7 -> C6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 104.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [349.23, 440.00, 523.25, 659.25],  # Fmaj7
        [293.66, 349.23, 440.00, 523.25],  # Dm7
        [233.08, 293.66, 349.23, 440.00],  # Bbmaj7
        [261.63, 329.63, 392.00, 440.00],  # C6
    ]
    bass_notes = [174.61, 146.83, 116.54, 130.81]
    marimba = [
        [(0.0, 523.25), (0.5, 659.25), (1.0, 587.33), (2.0, 698.46), (3.0, 523.25)],
        [(0.0, 440.00), (0.5, 523.25), (1.5, 659.25), (2.5, 523.25), (3.5, 440.00)],
        [(0.0, 466.16), (1.0, 587.33), (1.5, 698.46), (2.5, 587.33), (3.5, 466.16)],
        [(0.0, 523.25), (1.0, 659.25), (2.0, 783.99), (3.0, 659.25)],
    ]

    rng = np.random.default_rng(9091)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    soft_kick = 0.16 * np.sin(2 * np.pi * (78 * np.exp(-kt * 24) + 44) * kt) * np.exp(-kt * 16)

    sn = int(0.032 * sr)
    st = np.linspace(0, 0.032, sn, dtype=np.float32)
    shaker = 0.022 * uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=7) * np.exp(-st * 75)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm Rhodes pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.08, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.068 * np.sin(2 * np.pi * freq * t) + 0.014 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.5)
            pan = 0.36 + 0.28 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Bright woody marimba steps
        for step_b, mf in marimba[b % len(marimba)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.45 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            hit = (0.062 * np.sin(2 * np.pi * mf * tm) + 0.018 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 18.0)) * np.exp(-tm * 7.5)
            hit *= _env(ml, 0.003, 0.05, sr)
            pan = 0.42 + 0.16 * math.sin(step_b * 1.4)
            bgm[ms0 : ms0 + ml, 0] += hit * (1.0 - pan)
            bgm[ms0 : ms0 + ml, 1] += hit * pan

        # 3. Bouncy warm bass root
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.0, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.75 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.13 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 3.0) * _env(bl, 0.012, 0.10, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Crisp forward momentum pulse
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += soft_kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += soft_kick[:kl]
        for s_i in range(4):
            ss0 = b0 + int(round((s_i + 0.5) * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += shaker[:sl] * 0.85
                bgm[ss0 : ss0 + sl, 1] += shaker[:sl] * 1.15

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.17 / rms)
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

    total_sec = cursor + 2.6
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_habit_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_bright_marimba_rhodes(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.22 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.50 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)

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
        "topic": "Personal YouTube Topic 9 — ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! (The Compound Power of 1% Daily Habits)",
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

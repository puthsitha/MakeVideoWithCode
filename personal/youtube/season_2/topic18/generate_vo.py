"""
Personal YouTube Season 2 — Topic 18: Dual-Voice Cue-Exact Khmer VO (khunneary_female.wav + aba_male.wav)
+ Original 94 BPM Clean Sand-Paper Guitar & Rhodes Groove + Boundary Foley SFX (-16 LUFS)
Topic: ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!
Outputs (inside personal/youtube/season_2/topic18/output/):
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
    "neary": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
    "ravy": ROOT_DIR / "assets/voices/stories/aba_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "neary": OUT_DIR / "ref_neary_khunneary_mono.wav",
    "ravy": OUT_DIR / "ref_ravy_aba_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer boundaries & saying-no cues across 9 Clean Sand-Paper & Deep Indigo scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — SAYING "YES" TO EVERYONE ─────────
    {
        "id": "00a_cold_yes",
        "voice": "ravy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_say_no",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "មិត្តបបួលដើរលេង «បាទ/ចាស»! មេដាក់ការងារបន្ថែមម៉ោងប្រាំមួយល្ងាច «បាទ/ចាស»! គេពឹងរឿងអត់សំខាន់ ក៏ឆ្លើយថា «បាន» ទាំងហត់!",
        "subtitle": "មិត្តបបួល «បាន!» • មេថែមការងារ «បាន!» — ហត់ស្ទើរដួល?",
    },
    {
        "id": "00b_cold_cost",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_say_no",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "អ្នកគិតថាការនិយាយ «បាទ/ចាស» ធ្វើឲ្យមនុស្សគ្រប់គ្នាស្រឡាញ់ — តែការពិត អ្នកកំពុងនិយាយ «ទេ» ចំពោះសុខភាព និងក្តីសុបិនខ្លួនឯង!",
        "subtitle": "«បាទ/ចាស» គ្រប់រឿង = និយាយ «ទេ» ចំពោះខ្លួនឯង!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "ravy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_say_no",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពាក្យ «ទេ» ដោយសុភាព មិនមែនជាការអាត្មានិយមទេ — តែជាការគោរពពេលវេលា និងកម្លាំងចិត្តរបស់អ្នក!",
        "subtitle": "ពាក្យ «ទេ» ដោយសុភាព = គោរពពេលវេលា & ខ្លួនឯង!",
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
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់ប្រាំបី៖ ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!",
        "subtitle": "EP 18៖ ចេះនិយាយពាក្យ «ទេ» ដោយគ្មានអារម្មណ៍ខុស!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "ravy",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ នារី និង រ៉ាវី នឹងបង្ហាញពី ជញ្ជីងថ្លៃដើមពាក្យ «បាទ/ចាស» ក្រាហ្វថាមពលសាមសិបថ្ងៃ និងប្រយោគបដិសេធដោយទន់ភ្លន់!",
        "subtitle": "៣ ឧបករណ៍៖ ជញ្ជីងតម្លៃ • ក្រាហ្វ 30 ថ្ងៃ • ប្រយោគបដិសេធ!",
    },

    # ───────── SCENE 3: YES COST BALANCE WIDGET ─────────
    {
        "id": "02a_bal_yes",
        "voice": "ravy",
        "chapter_idx": 2,
        "chapter_label": "03 Yes Cost Balance",
        "visual": "yt_yes_cost_balance",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "stamp_soft",
        "tts_text": "រាល់ពេលអ្នកទទួលរឿងថ្មីមួយដែលអ្នកមិនចង់ធ្វើ អ្នកត្រូវបង់ថ្លៃដោយ ពេលគេង ពេលគ្រួសារ និងភាពស្ងប់ចិត្តរបស់អ្នក!",
        "subtitle": "ទទួលរឿងមិនចង់ = បង់ថ្លៃដោយពេលគេង & ក្តីស្ងប់!",
    },
    {
        "id": "02b_bal_fake",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Yes Cost Balance",
        "visual": "yt_yes_cost_balance",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ហើយអាក្រក់បំផុត គឺអ្នកចាប់ផ្តើមអាក់អន់ចិត្តនឹងមនុស្សជុំវិញខ្លួន ដោយស្ងាត់ៗ — ទាំងដែលអ្នកជាអ្នកឆ្លើយ «បាន» ដោយខ្លួនឯង!",
        "subtitle": "ឆ្លើយ «បាន» ទាំងបង្ខំ → កើតភាពអាក់អន់ចិត្តស្ងាត់ៗ!",
    },
    {
        "id": "02c_bal_no",
        "voice": "ravy",
        "chapter_idx": 2,
        "chapter_label": "03 Yes Cost Balance",
        "visual": "yt_yes_cost_balance",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ផ្ទុយទៅវិញ ពេលអ្នករៀននិយាយ «ទេ» ចំពោះរឿងតូចៗ អ្នកនឹងមានកម្លាំងពេញលេញដើម្បីនិយាយ «បាន» ចំពោះរឿងសំខាន់បំផុត!",
        "subtitle": "និយាយ «ទេ» រឿងតូច → និយាយ «បាន» រឿងសំខាន់!",
    },

    # ───────── SCENE 4: 3 REASONS WE CAN'T SAY NO ─────────
    {
        "id": "03a_why_liked",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 Why It's Hard",
        "visual": "yt_three_pleaser_traps",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "មូលហេតុទីមួយ គឺខ្លាចគេលែងស្រឡាញ់ ឬគិតថាយើងអាក្រក់! តែមិត្តពិត មិនដែលវាស់ក្តីស្រឡាញ់ដោយការបង្ខំអ្នកទេ!",
        "subtitle": "១. ខ្លាចគេលែងចូលចិត្ត — តែមិត្តពិតគោរពព្រំដែន!",
    },
    {
        "id": "03b_why_guilt",
        "voice": "ravy",
        "chapter_idx": 3,
        "chapter_label": "04 Why It's Hard",
        "visual": "yt_three_pleaser_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីពីរ គឺយល់ច្រឡំថា «ពាក្យទេ» ស្មើនឹង «អត់សុជីវធម៌»! ការពិត បដិសេធដោយញញឹម និងត្រង់ៗ គឺជាសុជីវធម៌ខ្ពស់បំផុត!",
        "subtitle": "២. គិតថា «ទេ» អត់សុជីវធម៌ — ការពិតវាត្រង់ & ច្បាស់!",
    },
    {
        "id": "03c_why_habit",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 Why It's Hard",
        "visual": "yt_three_pleaser_traps",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី គឺទម្លាប់ឆ្លើយ «បាន» ភ្លាមៗដោយមិនទាន់គិត! សាកឈប់បីវិនាទីមុនឆ្លើយ — ជីវិតអ្នកនឹងផ្លាស់ប្តូរភ្លាម!",
        "subtitle": "៣. ទម្លាប់ឆ្លើយ «បាន» ភ្លាម — សាកឈប់ 3 វិនាទី!",
    },

    # ───────── SCENE 5: 30-DAY ENERGY CURVE ─────────
    {
        "id": "04a_cur_please",
        "voice": "ravy",
        "chapter_idx": 4,
        "chapter_label": "05 30-Day Curve",
        "visual": "yt_boundary_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វសាមសិបថ្ងៃនេះ៖ អ្នកដែលយល់ព្រមគ្រប់រឿង កម្លាំង និងសុខភាពផ្លូវចិត្តធ្លាក់ចុះជាប់រហូតដល់អស់ថ្ម!",
        "subtitle": "យល់ព្រមគ្រប់រឿង → ថាមពលធ្លាក់ចុះជាប់ 30 ថ្ងៃ!",
    },
    {
        "id": "04b_cur_bound",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 30-Day Curve",
        "visual": "yt_boundary_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ចំណែកអ្នកដែលមានព្រំដែនច្បាស់លាស់ អាទិត្យដំបូងអាចពិបាកបន្តិច តែដល់ថ្ងៃទីសាមសិប ថាមពល និងការគោរពពីគេឡើងខ្ពស់!",
        "subtitle": "មានព្រំដែនច្បាស់ → ថាមពល & ការគោរពឡើងខ្ពស់!",
    },
    {
        "id": "04c_cur_win",
        "voice": "ravy",
        "chapter_idx": 4,
        "chapter_label": "05 30-Day Curve",
        "visual": "yt_boundary_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មនុស្សដែលចេះនិយាយ «ទេ» ដោយសុភាព គឺជាមនុស្សដែលគេគោរពជាងគេនៅកន្លែងធ្វើការ!",
        "subtitle": "ចេះនិយាយ «ទេ» ដោយសុភាព = គេកាន់តែគោរព!",
    },

    # ───────── SCENE 6: KIND VS NICE ─────────
    {
        "id": "05a_kind_nice",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Kind vs Nice",
        "visual": "yt_kind_vs_nice",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "អ្នក «ផ្គាប់ចិត្ត» ឆ្លើយ «បាន» ដើម្បីកុំឲ្យគេខឹង — ទោះបីក្នុងចិត្តមិនពេញចិត្ត និងធ្វើឲ្យខ្លួនឯងឈឺចាប់!",
        "subtitle": "ផ្គាប់ចិត្ត៖ ឆ្លើយ «បាន» ទាំងបង្ខំ — ធ្វើឲ្យខ្លួនឯងឈឺ!",
    },
    {
        "id": "05b_kind_true",
        "voice": "ravy",
        "chapter_idx": 5,
        "chapter_label": "06 Kind vs Nice",
        "visual": "yt_kind_vs_nice",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ចំណែកអ្នក «មានទឹកចិត្តពិត» និយាយត្រង់ដោយសុភាព! បើធ្វើមិនកើត គាត់ប្រាប់ភ្លាម ដើម្បីកុំឲ្យគេរង់ចាំអត់ប្រយោជន៍!",
        "subtitle": "ទឹកចិត្តពិត៖ និយាយត្រង់ មិនឲ្យគេរង់ចាំខកចិត្ត!",
    },
    {
        "id": "05c_kind_clear",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Kind vs Nice",
        "visual": "yt_kind_vs_nice",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ភាពច្បាស់លាស់ គឺជាក្តីមេត្តា! ប្រាប់ «ទេ» ថ្ងៃនេះ ល្អជាងសន្យាខ្យល់ហើយធ្វើឲ្យគេខកចិត្តថ្ងៃស្អែក!",
        "subtitle": "ភាពច្បាស់លាស់ = ក្តីមេត្តាពិតប្រាកដ!",
    },

    # ───────── SCENE 7: 3-ROW POLITE "NO" MATRIX ─────────
    {
        "id": "06a_mat_pause",
        "voice": "ravy",
        "chapter_idx": 6,
        "chapter_label": "07 Polite Scripts",
        "visual": "yt_polite_no_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ក្បួនទីមួយ៖ ផ្អាកសិន! ឆ្លើយថា «សុំខ្ញុំមើលកាលវិភាគសិនណា ចាំឆ្លើយប្រាប់ល្ងាចនេះ!» វាជួយឲ្យអ្នកមានពេលគិត!",
        "subtitle": "១. «សុំខ្ញុំមើលកាលវិភាគសិនណា ចាំប្រាប់ល្ងាចនេះ!»",
    },
    {
        "id": "06b_mat_short",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Polite Scripts",
        "visual": "yt_polite_no_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីពីរ៖ បដិសេធខ្លី មិនបាច់រៀបរាប់លេសវែង! «អរគុណដែលនឹកឃើញ តែល្ងាចនេះខ្ញុំអត់ទំនេរពិតមែន សូមអភ័យទោស!»",
        "subtitle": "២. «អរគុណដែលនឹកឃើញ តែល្ងាចនេះខ្ញុំអត់ទំនេរ!»",
    },
    {
        "id": "06c_mat_option",
        "voice": "ravy",
        "chapter_idx": 6,
        "chapter_label": "07 Polite Scripts",
        "visual": "yt_polite_no_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីបី៖ នៅកន្លែងធ្វើការ ឲ្យជម្រើសជំនួស! «សប្តាហ៍នេះខ្ញុំពេញការងារហើយ — តើទុកថ្ងៃអង្គារសប្តាហ៍ក្រោយបានអត់?»",
        "subtitle": "៣. «សប្តាហ៍នេះពេញហើយ — ទុកសប្តាហ៍ក្រោយបានអត់?»",
    },

    # ───────── SCENE 8: STOP OVER-EXPLAINING ─────────
    {
        "id": "07a_exp_short",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Keep It Short",
        "visual": "yt_keep_it_short",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "ចងចាំ៖ ពេលអ្នកនិយាយលេសកាន់តែវែង អ្នកដទៃកាន់តែគិតថា គេអាចបញ្ចុះបញ្ចូលអ្នកបាន! និយាយខ្លី ទន់ភ្លន់ តែរឹងមាំ!",
        "subtitle": "១. និយាយខ្លី ទន់ភ្លន់ — កុំរៀបរាប់លេសវែង!",
    },
    {
        "id": "07b_exp_test",
        "voice": "ravy",
        "chapter_idx": 7,
        "chapter_label": "08 Keep It Short",
        "visual": "yt_keep_it_short",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ហើយអ្នកដែលខឹងពេលអ្នកការពារពេលវេលាខ្លួនឯង គឺជាអ្នកដែលធ្លាប់ទទួលផលប្រយោជន៍ពីភាពមិនចេះបដិសេធរបស់អ្នក!",
        "subtitle": "២. អ្នកខឹងពេលអ្នកដាក់ព្រំដែន = ធ្លាប់កេងចំណេញ!",
    },
    {
        "id": "07c_exp_peace",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Keep It Short",
        "visual": "yt_keep_it_short",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពេលអ្នកចាប់ផ្តើមគោរពព្រំដែនខ្លួនឯង មនុស្សជុំវិញខ្លួនក៏នឹងចាប់ផ្តើមគោរពអ្នកដូចគ្នា!",
        "subtitle": "គោរពព្រំដែនខ្លួនឯង → គេនឹងគោរពអ្នក!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "ravy",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_no_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សង្ខេបច្បាប់មាសប្រាំចំណុច៖ ទីមួយ ផ្អាកបីវិនាទីមុនឆ្លើយ! ទីពីរ ឈប់រៀបរាប់លេសវែង! ទីបី ភាពច្បាស់លាស់ជាក្តីមេត្តា!",
        "subtitle": "១. ផ្អាក 3 វិនាទី • ២. ខ្លី & ទន់ភ្លន់ • ៣. ច្បាស់លាស់!",
    },
    {
        "id": "08b_rules_45",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_no_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីបួន ឲ្យជម្រើសជំនួសនៅកន្លែងធ្វើការ! និងទីប្រាំ និយាយ «ទេ» រឿងតូច ដើម្បីនិយាយ «បាន» រឿងសំខាន់!",
        "subtitle": "៤. ឲ្យជម្រើសជំនួស • ៥. «ទេ» តូច → «បាន» ធំ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "ravy",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_no_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់ប្រាំបួន៖ ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 19 បន្ទាប់៖ ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យដួល!",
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


def make_sand_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1801)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.26
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1802)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * 0.20 + 0.10 * np.sin(2 * np.pi * 520.0 * t)) * env
    if name == "stamp_soft":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 26.0)
        return (0.30 * np.sin(2 * np.pi * 156.0 * t) + 0.10 * np.sin(2 * np.pi * 312.0 * t)) * env
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.16 * np.sin(2 * np.pi * 659.25 * t) + 0.10 * np.sin(2 * np.pi * 987.77 * t)) * env
    # warm_chord (Amaj9)
    n = int(1.00 * sr)
    t = np.linspace(0.0, 1.00, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 55.0))
    freqs = [110.00, 164.81, 207.65, 246.94, 277.18]
    sig = sum(0.062 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_sand_indigo_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 94 BPM Clean Sand-Paper Guitar & Rhodes Groove (Amaj7 -> F#m7 -> Dmaj7 -> E6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 94.0
    bar = 4.0 * beat
    chords = [
        [220.00, 277.18, 329.63, 415.30],  # Amaj7
        [185.00, 220.00, 277.18, 329.63],  # F#m7
        [146.83, 185.00, 220.00, 277.18],  # Dmaj7
        [164.81, 207.65, 246.94, 277.18],  # E6
    ]
    basses = [55.00, 46.25, 73.42, 82.41]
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
            tone = 0.040 * np.sin(2 * np.pi * f * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.74
            else:
                pr += tone
                pl += tone * 0.74
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        for bh in (0.0, 2.5):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.3 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.6) * (1.0 - np.exp(-bt * 80.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        for hi, hpos in enumerate((0.0, 1.0, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.0 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.046 * np.sin(2 * np.pi * f * pt) + 0.015 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 6.0) * (1.0 - np.exp(-pt * 190.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.85 if hi % 2 == 0 else 0.55)
            bgm[s0 : s0 + ln, 1] += pluck * (0.55 if hi % 2 == 0 else 0.85)

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.15 / rms)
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

        sfx = make_sand_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_sand_indigo_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 18 — ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!",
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

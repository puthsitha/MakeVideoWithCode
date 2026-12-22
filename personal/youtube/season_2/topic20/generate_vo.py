"""
Personal YouTube Season 2 — Topic 20 (FINALE): Dual-Voice Cue-Exact Khmer VO (king_male.wav + khunneary_female.wav)
+ Original 90 BPM Golden-Hour Documentary Piano & Warm Strings Groove + Foley SFX (-16 LUFS)
Topic: អាយុ ២០–៣០ ឆ្នាំ៖ រឿង ៥ យ៉ាងដែលមនុស្សស្ដាយក្រោយបំផុត!
Outputs (inside personal/youtube/season_2/topic20/output/):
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
    "visal": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "neary": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "visal": OUT_DIR / "ref_visal_king_mono.wav",
    "neary": OUT_DIR / "ref_neary_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer cues across 9 Golden-Hour Editorial Documentary Studio scenes (Season 2 Finale)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — AGE 22 VS 32 ─────────
    {
        "id": "00a_cold_drift",
        "voice": "visal",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_20s",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "ពេលអាយុម្ភៃឆ្នាំ យើងគិតថាពេលវេលានៅសល់ច្រើនណាស់! តែដឹងខ្លួនឡើងអាយុសាមសិប ទើបសួរខ្លួនឯងថា ដប់ឆ្នាំមុនខ្ញុំរវល់ធ្វើអ្វី?",
        "subtitle": "អាយុ 20 គិតថាពេលវែង — ដឹងខ្លួនអាយុ 30 ស្តាយ?",
    },
    {
        "id": "00b_cold_choice",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_20s",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "ជីវិតនៅអាយុសាមសិបឆ្នាំ មិនមែនកើតឡើងដោយចៃដន្យទេ — វាជាផលបូកនៃការសម្រេចចិត្តតូចៗ ដែលអ្នកធ្វើរាល់ថ្ងៃក្នុងវ័យម្ភៃ!",
        "subtitle": "អាយុ 30 = ផលបូកនៃការសម្រេចចិត្តក្នុងវ័យ 20!",
    },
    {
        "id": "00c_cold_finale",
        "voice": "visal",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_20s",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មិនថានៅថ្ងៃនេះអ្នកអាយុម្ភៃ ឬម្ភៃប្រាំបីទេ — វាមិនទាន់យឺតពេលក្នុងការកែប្រែទិសដៅជីវិតឡើយ!",
        "subtitle": "ថ្ងៃនេះមិនទាន់យឺតពេលកែប្រែទិសដៅជីវិតឡើយ!",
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
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគបញ្ចប់ Season ពីរ ភាគទីម្ភៃ៖ អាយុម្ភៃទៅសាមសិបឆ្នាំ រឿងប្រាំយ៉ាងដែលមនុស្សស្តាយក្រោយបំផុត!",
        "subtitle": "EP 20 (Finale)៖ រឿង ៥ យ៉ាងវ័យ ២០–៣០ ឆ្នាំ!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "visal",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ វិសាល និងនារី នឹងបង្ហាញពី ខ្សែពេលវេលាដប់ឆ្នាំ ក្រាហ្វការរីកចម្រើន និងការសម្រេចចិត្តប្រាំយ៉ាងដែលប្តូរអនាគតអ្នក!",
        "subtitle": "៣ ឧបករណ៍៖ ខ្សែពេលវេលា 10 ឆ្នាំ • ក្រាហ្វ • ៥ ចំណុច!",
    },

    # ───────── SCENE 3: DECADE COMPOUND TIMELINE WIDGET ─────────
    {
        "id": "02a_time_22",
        "voice": "visal",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Timeline",
        "visual": "yt_decade_timeline",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "stamp_soft",
        "tts_text": "អាយុម្ភៃពីរ ដល់ម្ភៃប្រាំ៖ នេះជាពេលដាំគ្រាប់ពូជ! រៀនជំនាញស្នូល ឲ្យច្បាស់លាស់ និងសាកល្បងអ្វីថ្មីៗដោយកុំខ្លាចខុស!",
        "subtitle": "អាយុ 22–25៖ ដាំគ្រាប់ពូជជំនាញ & បទពិសោធន៍!",
    },
    {
        "id": "02b_time_28",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Timeline",
        "visual": "yt_decade_timeline",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "អាយុម្ភៃប្រាំ ដល់សាមសិប៖ នេះជាពេលកសាងគ្រឹះ! បង្កើនចំណូល សន្សំមូលនិធិបម្រុង និងរក្សាមនុស្សល្អៗជុំវិញខ្លួន!",
        "subtitle": "អាយុ 25–30៖ កសាងគ្រឹះលុយ & ទំនាក់ទំនង!",
    },
    {
        "id": "02c_time_35",
        "voice": "visal",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Timeline",
        "visual": "yt_decade_timeline",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ដល់អាយុសាមសិបប្រាំ ផ្លែផ្កានឹងរីកធំធាត់! អ្នកមានសេរីភាព ជម្រើស និងភាពស្ងប់ចិត្ត ខុសគ្នាដាច់ពីអ្នករស់តាមយថាកម្ម!",
        "subtitle": "អាយុ 30–35៖ ប្រមូលផ្លែផ្កា & សេរីភាពជីវិត!",
    },

    # ───────── SCENE 4: REGRETS #1, #2, #3 ─────────
    {
        "id": "03a_reg_skill",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 Regrets 1 to 3",
        "visual": "yt_regrets_one_three",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ការស្តាយទីមួយ គឺមិនបានវិនិយោគលើជំនាញខ្លួនឯង! ទិញទូរស័ព្ទថ្មីគ្រប់ឆ្នាំ តែមិនហ៊ានចំណាយរៀនជំនាញដែលបង្កើនប្រាក់ខែ!",
        "subtitle": "១. ទិញរបស់ប្រើ តែមិនបានរៀនជំនាញបង្កើនតម្លៃ!",
    },
    {
        "id": "03b_reg_money",
        "voice": "visal",
        "chapter_idx": 3,
        "chapter_label": "04 Regrets 1 to 3",
        "visual": "yt_regrets_one_three",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីពីរ គឺមិនបានសន្សំលុយឲ្យបានឆាប់! បើកប្រាក់ខែចាយអស់ ដល់ពេលមានឱកាសធំ ឬបញ្ហាបន្ទាន់ គ្មានលុយទប់ទល់សោះ!",
        "subtitle": "២. ចាយអស់ពីដៃ — គ្មានមូលនិធិពេលមានឱកាស!",
    },
    {
        "id": "03c_reg_health",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 Regrets 1 to 3",
        "visual": "yt_regrets_one_three",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី គឺបំផ្លាញសុខភាពដើម្បីលុយ! គេងយប់ជ្រៅ មិនហាត់ប្រាណ — ដល់អាយុសាមសិបប្រាំ យកលុយទាំងអស់ទៅជួសជុលសុខភាពវិញ!",
        "subtitle": "៣. បំផ្លាញសុខភាពដើម្បីលុយ — ថ្លៃជាងគេ!",
    },

    # ───────── SCENE 5: 10-YEAR COMPOUNDING CURVE ─────────
    {
        "id": "04a_cur_auto",
        "voice": "visal",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_compound_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់ឆ្នាំនេះ៖ អ្នកដែលរស់តាមអារម្មណ៍ មិនរៀន មិនសន្សំ ដល់អាយុសាមសិប ជីវិតនៅដដែល ឬថយក្រោយ!",
        "subtitle": "រស់តាមយថាកម្ម → អាយុ 30 ជីវិតនៅដដែល!",
    },
    {
        "id": "04b_cur_comp",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_compound_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ចំណែកអ្នកដែលអនុវត្តទម្លាប់ល្អមួយភាគរយរាល់ថ្ងៃ ពីរឆ្នាំដំបូងដូចមិនឃើញផល តែក្រោយប្រាំឆ្នាំ លទ្ធផលឡើងកោងខ្ពស់!",
        "subtitle": "ទម្លាប់ល្អ 1% រាល់ថ្ងៃ → ក្រោយ 5 ឆ្នាំកើនខ្លាំង!",
    },
    {
        "id": "04c_cur_gap",
        "voice": "visal",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_compound_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "គម្លាតរវាងមនុស្សពីរនាក់ មិនមែនកើតក្នុងមួយយប់ទេ — តែកើតពីជម្រើសតូចៗរាល់ថ្ងៃរយៈពេលដប់ឆ្នាំ!",
        "subtitle": "គម្លាតជីវិតកើតពីជម្រើសតូចៗរយៈពេល 10 ឆ្នាំ!",
    },

    # ───────── SCENE 6: REGRETS #4 & #5 ─────────
    {
        "id": "05a_reg_circle",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Regrets 4 & 5",
        "visual": "yt_regrets_four_five",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ការស្តាយទីបួន គឺចំណាយពេលជាមួយមនុស្សខុស! មនុស្សដែលនាំអ្នកដើរចាយលុយ និយាយដើមគេ និងមិនដែលលើកទឹកចិត្តអនាគតអ្នក!",
        "subtitle": "៤. ចំណាយពេលយូរពេកជាមួយមនុស្សខុស!",
    },
    {
        "id": "05b_reg_compare",
        "voice": "visal",
        "chapter_idx": 5,
        "chapter_label": "06 Regrets 4 & 5",
        "visual": "yt_regrets_four_five",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីប្រាំ គឺខ្លាចគេគិតមិនល្អ រហូតមិនហ៊ានចាប់ផ្តើម! ដល់អាយុសាមសិប ទើបដឹងថា គ្មានអ្នកណាចាំកំហុសតូចៗយើងយូរទេ!",
        "subtitle": "៥. ខ្លាចគេនិយាយដើម រហូតមិនហ៊ានចាប់ផ្តើម!",
    },
    {
        "id": "05c_reg_bold",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Regrets 4 & 5",
        "visual": "yt_regrets_four_five",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មនុស្សតែងតែស្តាយក្រោយរឿងដែលខ្លួនមិនហ៊ានធ្វើ ច្រើនជាងរឿងដែលខ្លួនបានសាកល្បងហើយបរាជ័យ!",
        "subtitle": "ស្តាយរឿងមិនហ៊ានធ្វើ ច្រើនជាងរឿងសាកហើយខុស!",
    },

    # ───────── SCENE 7: FIVE DECISIONS SWAP MATRIX ─────────
    {
        "id": "06a_mat_skill",
        "voice": "visal",
        "chapter_idx": 6,
        "chapter_label": "07 Shift Matrix",
        "visual": "yt_decisions_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ប្តូរទីមួយ៖ កាត់បន្ថយការទិញសម្បកក្រៅ ហើយយកលុយនោះមកវិនិយោគលើជំនាញ និងសៀវភៅ ដែលរកចំណូលជូនអ្នកពេញមួយជីវិត!",
        "subtitle": "១. ទិញសម្បកក្រៅ → វិនិយោគលើជំនាញ!",
    },
    {
        "id": "06b_mat_health",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Shift Matrix",
        "visual": "yt_decisions_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ប្តូរទីពីរ៖ ឈប់គេងយប់ជ្រៅអត់ប្រយោជន៍! ហាត់ប្រាណសាមសិបនាទីរាល់ថ្ងៃ ដើម្បីឲ្យខួរក្បាលភ្លឺស្វាង និងមានកម្លាំងយូរ!",
        "subtitle": "២. គេងយប់ជ្រៅ → ហាត់ប្រាណ 30 នាទី/ថ្ងៃ!",
    },
    {
        "id": "06c_mat_circle",
        "voice": "visal",
        "chapter_idx": 6,
        "chapter_label": "07 Shift Matrix",
        "visual": "yt_decisions_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ប្តូរទីបី៖ នៅជិតមនុស្សប្រាំនាក់ដែលនិយាយពីគម្រោង ការរៀនសូត្រ និងការជួយគ្នារីកចម្រើន — អនាគតអ្នកនឹងភ្លឺតាម!",
        "subtitle": "៣. មនុស្សនាំចាយ → មិត្តពិតនាំរីកចម្រើន!",
    },

    # ───────── SCENE 8: LETTER TO YOUR 30-YEAR-OLD SELF ─────────
    {
        "id": "07a_letter_thank",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Note to Future Self",
        "visual": "yt_letter_to_30s",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "សាកស្រមៃមើល ប្រាំឆ្នាំទៀត ខ្លួនអ្នកនៅអាយុសាមសិបនឹងអរគុណអ្នកថ្ងៃនេះ ដោយសារអ្នកហ៊ានចាប់ផ្តើមសន្សំ និងរៀនសូត្រ!",
        "subtitle": "៥ ឆ្នាំទៀត ខ្លួនអ្នកនឹងអរគុណអ្នកថ្ងៃនេះ!",
    },
    {
        "id": "07b_letter_parents",
        "voice": "visal",
        "chapter_idx": 7,
        "chapter_label": "08 Note to Future Self",
        "visual": "yt_letter_to_30s",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ហើយម៉ែប៉ា ព្រមទាំងមនុស្សដែលអ្នកស្រឡាញ់ ក៏នឹងមានមោទនភាពពេលឃើញអ្នកឈរយ៉ាងរឹងមាំលើជើងខ្លួនឯង!",
        "subtitle": "រឹងមាំលើជើងខ្លួនឯង = ក្តីមោទនភាពគ្រួសារ!",
    },
    {
        "id": "07c_letter_start",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Note to Future Self",
        "visual": "yt_letter_to_30s",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពេលវេលាល្អបំផុតដើម្បីចាប់ផ្តើម គឺប្រាំឆ្នាំមុន — ឯពេលវេលាល្អទីពីរ គឺថ្ងៃនេះភ្លាម!",
        "subtitle": "ពេលវេលាល្អបំផុតទី ២ គឺថ្ងៃនេះភ្លាម!",
    },

    # ───────── SCENE 9: SEASON 2 FINALE SUMMARY & THANK YOU ─────────
    {
        "id": "08a_fin_123",
        "voice": "visal",
        "chapter_idx": 8,
        "chapter_label": "09 Finale & Outro",
        "visual": "yt_season2_finale_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "សង្ខេបរឿងប្រាំយ៉ាង៖ មួយ វិនិយោគលើជំនាញ។ ពីរ សន្សំ និងកសាងមូលនិធិបម្រុង។ បី ថែសុខភាពឲ្យល្អរាល់ថ្ងៃ!",
        "subtitle": "១–៣៖ ជំនាញ • សន្សំបម្រុង • ថែសុខភាព!",
    },
    {
        "id": "08b_fin_45",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Finale & Outro",
        "visual": "yt_season2_finale_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "បួន ជ្រើសរើសមនុស្សល្អៗជុំវិញខ្លួន។ ប្រាំ ហ៊ានចាប់ផ្តើម ដោយកុំខ្លាចពាក្យគេនិយាយដើម!",
        "subtitle": "៤–៥៖ មិត្តពិត • ហ៊ានចាប់ផ្តើមថ្ងៃនេះ!",
    },
    {
        "id": "08c_fin_bye",
        "voice": "visal",
        "chapter_idx": 8,
        "chapter_label": "09 Finale & Outro",
        "visual": "yt_season2_finale_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "អរគុណដែលបានតាមដាន Season ពីរ ទាំងដប់ភាគ! Comment ប្រាប់ថាចំណុចណាអ្នកចង់ចាប់ផ្តើមមុនគេ — ជួបគ្នានៅរដូវកាលក្រោយ!",
        "subtitle": "អរគុណ Season 2 ទាំង 10 ភាគ! ជួបគ្នារដូវកាលក្រោយ!",
    },
]


def prepare_reference_voices() -> Dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, Path] = {}
    for key, src in VOICE_SAMPLES.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample: {src}")
        dst = REF_MONO_PATHS[key]
        if not dst.exists() or dst.stat().st_size < 1000:
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(dst),
            ])
        out[key] = dst
    return out


def resample_linear(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or wav.size == 0:
        return wav.astype(np.float32)
    n_out = max(1, int(round(len(wav) * float(dst_sr) / float(src_sr))))
    x_old = np.linspace(0.0, 1.0, len(wav), dtype=np.float64)
    x_new = np.linspace(0.0, 1.0, n_out, dtype=np.float64)
    return np.interp(x_new, x_old, wav).astype(np.float32)


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012, pad_sec: float = 0.06) -> np.ndarray:
    if wav.size == 0:
        return wav
    env = maximum_filter1d(np.abs(wav), size=max(1, int(0.02 * sr)))
    idx = np.where(env > thresh)[0]
    if idx.size == 0:
        return wav
    pad = int(pad_sec * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    todo: List[Dict[str, object]] = []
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


def make_golden_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2001)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.25
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2002)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=11) * 0.19 + 0.09 * np.sin(2 * np.pi * 493.88 * t)) * env
    if name == "stamp_soft":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 25.0)
        return (0.28 * np.sin(2 * np.pi * 146.83 * t) + 0.10 * np.sin(2 * np.pi * 293.66 * t)) * env
    if name == "soft_chime":
        n = int(0.60 * sr)
        t = np.linspace(0.0, 0.60, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 5.8) * (1.0 - np.exp(-t * 80.0))
        return (0.15 * np.sin(2 * np.pi * 587.33 * t) + 0.10 * np.sin(2 * np.pi * 880.00 * t) + 0.06 * np.sin(2 * np.pi * 1174.66 * t)) * env
    # warm_chord (Dmaj9 finale chord)
    n = int(1.15 * sr)
    t = np.linspace(0.0, 1.15, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 2.9) * (1.0 - np.exp(-t * 48.0))
    freqs = [146.83, 220.00, 277.18, 329.63, 369.99]
    sig = sum(0.058 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_golden_hour_score(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 90 BPM Golden-Hour Documentary Piano & Warm Strings (Dmaj7 -> Bm7 -> Gmaj7 -> A6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 90.0
    bar = 4.0 * beat
    chords = [
        [146.83, 185.00, 220.00, 277.18],  # Dmaj7
        [123.47, 146.83, 185.00, 220.00],  # Bm7
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [220.00, 277.18, 329.63, 369.99],  # A6
    ]
    basses = [73.42, 61.74, 49.00, 55.00]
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
            tone = 0.042 * np.sin(2 * np.pi * f * lt) + 0.010 * np.sin(2 * np.pi * f * 2.0 * lt)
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
            ln = min(n - s0, int(1.6 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.2) * (1.0 - np.exp(-bt * 70.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        # Documentary piano arpeggio
        for hi, hpos in enumerate((0.0, 1.0, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.3 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            note = (0.046 * np.sin(2 * np.pi * f * pt) + 0.014 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 4.8) * (1.0 - np.exp(-pt * 210.0))
            bgm[s0 : s0 + ln, 0] += note * (0.88 if hi % 2 == 0 else 0.50)
            bgm[s0 : s0 + ln, 1] += note * (0.50 if hi % 2 == 0 else 0.88)

    fade_in = min(n, int(1.2 * sr))
    fade_out = min(n, int(3.0 * sr))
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

    total_sec = cursor + 3.0
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_golden_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_golden_hour_score(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 20 (Finale) — អាយុ ២០–៣០ ឆ្នាំ៖ រឿង ៥ យ៉ាងដែលមនុស្សស្ដាយក្រោយបំផុត!",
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

"""
Personal YouTube Season 2 — Topic 16: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + khunneary_female.wav)
+ Original 92 BPM Warm Apricot Acoustic Piano Groove + Editorial Foley SFX (-16 LUFS)
Topic: ជ្រើសរើសដៃគូជីវិត៖ សញ្ញា ៥ យ៉ាងដែលត្រូវមើលមុនរៀបការ!
Outputs (inside personal/youtube/season_2/topic16/output/):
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
    "piseth": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "neary": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "piseth": OUT_DIR / "ref_piseth_chavchet_mono.wav",
    "neary": OUT_DIR / "ref_neary_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer pre-marriage & relationship cues across 9 Warm Apricot-Ivory & Burgundy scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — "LOVE ISN'T ENOUGH AFTER WEDDING" ─────────
    {
        "id": "00a_cold_spark",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_marriage",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "មុនរៀបការ មនុស្សជាច្រើនមើលតែរឿងផ្អែមល្ហែម ភាពរ៉ូមែនទិក និងរូបភាពស្អាតៗពេលដើរលេង...",
        "subtitle": "មុនរៀបការ៖ មើលតែភាពផ្អែមល្ហែម & ភាពរ៉ូមែនទិក?",
    },
    {
        "id": "00b_cold_real",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_marriage",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "តែក្រោយរៀបការ ជីវិតពិតមិនមែនជាការញ៉ាំកាហ្វេជុំគ្នាទេ — តែជាការដោះស្រាយរឿងលុយ កូន គ្រួសារ និងភាពតានតឹងរាល់ថ្ងៃ!",
        "subtitle": "ក្រោយរៀបការ៖ រឿងលុយ • ជម្លោះ • គ្រួសារ • សម្ពាធ!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_marriage",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "អាពាហ៍ពិពាហ៍ដែលរឹងមាំ មិនមែនកើតពីមនុស្សដែលមិនដែលឈ្លោះគ្នាទេ — តែកើតពីសញ្ញាបៃតងប្រាំយ៉ាងដែលអ្នកត្រូវមើលមុនរៀបការ!",
        "subtitle": "អាពាហ៍ពិពាហ៍រឹងមាំ កើតពី «សញ្ញាបៃតង 5 យ៉ាង»!",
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
        "sfx": "heart_bell",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់ប្រាំមួយ៖ ជ្រើសរើសដៃគូជីវិត សញ្ញាប្រាំយ៉ាងដែលត្រូវមើលមុនរៀបការ!",
        "subtitle": "EP 16៖ សញ្ញាបៃតង ៥ យ៉ាងដែលត្រូវមើលមុនរៀបការ!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "piseth",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ពិសិដ្ឋ និង នារី នឹងបង្ហាញពី រ៉ាដាភាពស៊ីសង្វាក់ប្រាំសសរ ក្រាហ្វស្នេហាដប់ឆ្នាំ និងសំណួរបីដែលត្រូវសួរមុនភ្ជាប់ពាក្យ!",
        "subtitle": "៣ ឧបករណ៍៖ រ៉ាដា 5 សសរ • ក្រាហ្វ 10 ឆ្នាំ • សំណួរមុនភ្ជាប់ពាក្យ!",
    },

    # ───────── SCENE 3: 5-PILLAR COMPATIBILITY RADAR ─────────
    {
        "id": "02a_rad_money",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 5-Pillar Radar",
        "visual": "yt_compat_radar",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សសរទីមួយ និងទីពីរ៖ ភាពស្មោះត្រង់រឿងលុយកាក់ និងរបៀបដោះស្រាយពេលឈ្លោះគ្នា! គាត់អត់លាក់បំណុល និងមិនជេរប្រមាថពេលខឹង!",
        "subtitle": "សសរ 1–2៖ ស្មោះត្រង់រឿងលុយ • ឈ្លោះដោយគោរព!",
    },
    {
        "id": "02b_rad_account",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 5-Pillar Radar",
        "visual": "yt_compat_radar",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "សសរទីបី និងទីបួន៖ ចេះទទួលខុសត្រូវពេលធ្វើខុស ហ៊ាននិយាយសុំទោស និងមានព្រំដែនល្អជាមួយគ្រួសារទាំងសងខាង!",
        "subtitle": "សសរ 3–4៖ ហ៊ានទទួលខុស • ព្រំដែនគ្រួសារទាំងសងខាង!",
    },
    {
        "id": "02c_rad_goals",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 5-Pillar Radar",
        "visual": "yt_compat_radar",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "និងសសរទីប្រាំ៖ គោលដៅជីវិតស្របគ្នា! ពេលសសរទាំងប្រាំរឹងមាំ អាពាហ៍ពិពាហ៍នឹងមានគ្រឹះរឹងមាំឆ្លងកាត់គ្រប់ព្យុះ!",
        "subtitle": "សសរ 5៖ គោលដៅជីវិតស្របគ្នា = គ្រឹះរឹងមាំ!",
    },

    # ───────── SCENE 4: 3 STRESS TESTS BEFORE MARRIAGE ─────────
    {
        "id": "03a_test_angry",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 3 Stress Tests",
        "visual": "yt_three_stress_tests",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "កុំមើលគាត់ពេលគាត់សប្បាយចិត្ត! ទីមួយ មើលរបៀបគាត់ប្រតិកម្មពេលខឹងខ្លាំង៖ តើគាត់បោករបស់ ស្ងាត់ឈឹង ឬអង្គុយនិយាយរកដំណោះស្រាយ?",
        "subtitle": "១. មើលរបៀបគាត់ប្រតិកម្ម «ពេលខឹងខ្លាំង»!",
    },
    {
        "id": "03b_test_money",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 3 Stress Tests",
        "visual": "yt_three_stress_tests",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "ទីពីរ មើលពេលគាត់ជួបវិបត្តិលុយកាក់៖ តើគាត់ទទួលខុសត្រូវរួមគ្នា ឬរកលេសបន្ទោសអ្នក?",
        "subtitle": "២. មើលពេលជួប «វិបត្តិលុយ» — សហការ ឬបន្ទោស?",
    },
    {
        "id": "03c_test_service",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 3 Stress Tests",
        "visual": "yt_three_stress_tests",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី មើលរបៀបគាត់ប្រព្រឹត្តចំពោះមនុស្សក្រោមបង្គាប់ អ្នករត់តុ និងឪពុកម្តាយ — នោះជាធម្មជាតិពិតរបស់គាត់ក្រោយពេលរៀបការ!",
        "subtitle": "៣. មើលរបៀបគាត់គោរព «អ្នកដទៃ & មាតាបិតា»!",
    },

    # ───────── SCENE 5: 10-YEAR RELATIONSHIP CURVE ─────────
    {
        "id": "04a_cur_chem",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_marriage_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់ឆ្នាំនេះ៖ ស្នេហាដែលពឹងតែលើភាពផ្អែមល្ហែម ឆ្នាំដំបូងឡើងខ្ពស់ តែក្រោយឆ្នាំទីបី ពេលជួបសម្ពាធ ក្តីស្រឡាញ់ចុះថយយ៉ាងលឿន!",
        "subtitle": "ផ្អែមល្ហែមតែម្យ៉ាង៖ ឆ្នាំ 1 ខ្ពស់ → ឆ្នាំ 3+ ធ្លាក់ចុះ!",
    },
    {
        "id": "04b_cur_green",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_marriage_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_bell",
        "tts_text": "ផ្ទុយទៅវិញ គូស្នេហ៍ដែលមានសញ្ញាបៃតងទាំងប្រាំ កាន់តែរស់នៅជាមួយគ្នាយូរ ទំនុកចិត្ត និងក្តីសុខកាន់តែកើនឡើងរឹងមាំ!",
        "subtitle": "សញ្ញាបៃតង 5 យ៉ាង៖ 10 ឆ្នាំក្រោយ កាន់តែរឹងមាំ!",
    },
    {
        "id": "04c_cur_gap",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_marriage_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ស្នេហាពិតនាំមកនូវ «ក្តីស្ងប់ចិត្ត» — មិនមែននាំមកនូវភាពភ័យខ្លាចរាល់ថ្ងៃទេ!",
        "subtitle": "ស្នេហាពិត = ក្តីស្ងប់ចិត្ត មិនមែនភាពភ័យខ្លាច!",
    },

    # ───────── SCENE 6: GREEN FLAG VS RED FLAG ─────────
    {
        "id": "05a_flag_green",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Green vs Red",
        "visual": "yt_green_vs_red",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សញ្ញាបៃតងធំបំផុត៖ អ្នកអាចធ្វើជាខ្លួនឯងបានពេញលេញ ហ៊ាននិយាយរឿងលុយត្រង់ៗ ហើយគាត់ស្តាប់អ្នកដោយគ្មានការវាយតម្លៃ!",
        "subtitle": "សញ្ញាបៃតង៖ ធ្វើជាខ្លួនឯង • និយាយត្រង់ • គោរពគ្នា!",
    },
    {
        "id": "05b_flag_red",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Green vs Red",
        "visual": "yt_green_vs_red",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "សញ្ញាក្រហមដែលហាមព្រងើយ៖ លាក់បំណុល គ្រប់គ្រងមិត្តភក្តិអ្នក មិនដែលទទួលកំហុស ឬគំរាមបែកគ្នារាល់ពេលឈ្លោះ!",
        "subtitle": "សញ្ញាក្រហម៖ លាក់បំណុល • គ្រប់គ្រង • មិនទទួលខុស!",
    },
    {
        "id": "05c_flag_wait",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Green vs Red",
        "visual": "yt_green_vs_red",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "រៀបការយឺតបន្តិចមិនអីទេ — តែកុំរៀបការខុសមនុស្ស ព្រោះការរស់នៅជាមួយមនុស្សខុស ឯកាជាងនៅម្នាក់ឯងទៅទៀត!",
        "subtitle": "រៀបការយឺតមិនអីទេ — កុំរៀបការខុសមនុស្ស!",
    },

    # ───────── SCENE 7: 3-ROW PRE-MARRIAGE MATRIX ─────────
    {
        "id": "06a_mat_money",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Action Matrix",
        "visual": "yt_green_flag_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មុនភ្ជាប់ពាក្យ ទីមួយ និយាយរឿងលុយឲ្យច្បាស់៖ តើអ្នកទាំងពីរមានបំណុលអត់? ជួយគ្រួសារមួយខែប៉ុន្មាន? សន្សំរួមយ៉ាងម៉េច?",
        "subtitle": "១. និយាយរឿងលុយ • បំណុល • ផែនការសន្សំរួម!",
    },
    {
        "id": "06b_mat_repair",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 Action Matrix",
        "visual": "yt_green_flag_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីពីរ រៀន «ជួសជុលក្រោយឈ្លោះ»៖ កុំគេងទាំងខឹង កុំជីកកកាយរឿងចាស់ — តែបង្ហាញការស្តាប់ និងសុំទោសដោយស្មោះ!",
        "subtitle": "២. ជួសជុលក្រោយឈ្លោះ — ស្តាប់ & សុំទោសដោយស្មោះ!",
    },
    {
        "id": "06c_mat_team",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Action Matrix",
        "visual": "yt_green_flag_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_bell",
        "tts_text": "ទីបី កសាងគំនិត «ក្រុមតែមួយ»៖ បញ្ហាគ្រួសារ ឬកូនចៅ ដោះស្រាយរួមគ្នា មិនមែនទុកឲ្យដៃគូប្រយុទ្ធតែម្នាក់ឯងទេ!",
        "subtitle": "៣. ក្រុមតែមួយ — ដោះស្រាយបញ្ហារួមគ្នា!",
    },

    # ───────── SCENE 8: 3 QUESTIONS BEFORE SAYING YES ─────────
    {
        "id": "07a_ask_safe",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 3 Questions",
        "visual": "yt_three_questions",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សំណួរទីមួយសួរខ្លួនឯង៖ តើខ្ញុំមានអារម្មណ៍សុវត្ថិភាព និងអាចបញ្ចេញទុក្ខលំបាកនៅចំពោះមុខគាត់បានអត់?",
        "subtitle": "សំណួរ 1៖ តើខ្ញុំមានអារម្មណ៍សុវត្ថិភាពនៅក្បែរគាត់អត់?",
    },
    {
        "id": "07b_ask_grow",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 3 Questions",
        "visual": "yt_three_questions",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "សំណួរទីពីរ៖ តើការនៅជាមួយគាត់ ធ្វើឲ្យខ្ញុំក្លាយជាមនុស្សល្អជាងមុន មានភាពរីកចម្រើនជាងមុនមែនអត់?",
        "subtitle": "សំណួរ 2៖ តើខ្ញុំរីកចម្រើនជាងមុនពេលនៅជាមួយគាត់?",
    },
    {
        "id": "07c_ask_parent",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 3 Questions",
        "visual": "yt_three_questions",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "សំណួរទីបី៖ ប្រសិនបើកូនខ្ញុំថ្ងៃអនាគត មានចរិតដូចគាត់បេះបិទ តើខ្ញុំនឹងមានមោទនភាពអត់?",
        "subtitle": "សំណួរ 3៖ បើកូនយើងមានចរិតដូចគាត់ តើមានមោទនភាពអត់?",
    },

    # ───────── SCENE 9: 5 GREEN FLAGS & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_marriage_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "heart_bell",
        "tts_text": "សង្ខេបសញ្ញាបៃតងប្រាំយ៉ាងមុនរៀបការ៖ ទីមួយ ស្មោះត្រង់រឿងលុយ! ទីពីរ ឈ្លោះដោយគោរព! ទីបី ហ៊ានទទួលខុស!",
        "subtitle": "១. ស្មោះត្រង់លុយ • ២. ឈ្លោះដោយគោរព • ៣. ទទួលខុស!",
    },
    {
        "id": "08b_rules_45",
        "voice": "piseth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_marriage_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីបួន មានព្រំដែនល្អជាមួយគ្រួសារទាំងសងខាង! និងទីប្រាំ មានគោលដៅជីវិតស្របគ្នា!",
        "subtitle": "៤. ព្រំដែនគ្រួសារ • ៥. គោលដៅជីវិតស្របគ្នា!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_marriage_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់ប្រាំពីរ៖ មូលនិធិបម្រុងប្រាំមួយខែ — ហេតុអ្វីអ្នកប្រាក់ខែមួយពាន់ដុល្លារក៏នៅតែខ្លាចឈឺ! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 17 បន្ទាប់៖ មូលនិធិបម្រុង ៦ ខែ ($0 → Fortress)!",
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


def make_editorial_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1601)
        env = np.sin(np.pi * t / 0.32) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=28) * env * 0.26
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1602)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * 0.20 + 0.10 * np.sin(2 * np.pi * 494.0 * t)) * env
    if name == "stamp_warm":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 25.0)
        return (0.30 * np.sin(2 * np.pi * 148.0 * t) + 0.10 * np.sin(2 * np.pi * 296.0 * t)) * env
    if name == "heart_bell":
        n = int(0.65 * sr)
        t = np.linspace(0.0, 0.65, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 5.2) * (1.0 - np.exp(-t * 100.0))
        return (0.16 * np.sin(2 * np.pi * 587.33 * t) + 0.11 * np.sin(2 * np.pi * 880.0 * t)) * env
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.16 * np.sin(2 * np.pi * 783.99 * t) + 0.10 * np.sin(2 * np.pi * 1174.66 * t)) * env
    # warm_chord (Gmaj9)
    n = int(1.00 * sr)
    t = np.linspace(0.0, 1.00, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 55.0))
    freqs = [196.00, 246.94, 293.66, 369.99, 440.00]
    sig = sum(0.062 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_apricot_piano_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 92 BPM Warm Apricot Acoustic Piano Groove (Gmaj7 -> Em7 -> Cmaj7 -> D9)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 92.0
    bar = 4.0 * beat
    chords = [
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [130.81, 164.81, 196.00, 246.94],  # Cmaj7
        [146.83, 185.00, 261.63, 329.63],  # D9
    ]
    basses = [98.00, 82.41, 65.41, 73.42]
    n_bars = int(math.ceil(duration_sec / bar))

    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        env = np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0)) ** 0.58
        pl = np.zeros_like(lt)
        pr = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.042 * np.sin(2 * np.pi * f * lt) + 0.010 * np.sin(2 * np.pi * f * 2.0 * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.75
            else:
                pr += tone
                pl += tone * 0.75
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        for bh in (0.0, 2.0):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.4 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.4) * (1.0 - np.exp(-bt * 80.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        for hi, hpos in enumerate((0.0, 1.0, 2.5, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.2 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.048 * np.sin(2 * np.pi * f * pt) + 0.015 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 5.2) * (1.0 - np.exp(-pt * 180.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.85 if hi % 2 == 0 else 0.55)
            bgm[s0 : s0 + ln, 1] += pluck * (0.55 if hi % 2 == 0 else 0.85)

    fade_in = min(n, int(1.1 * sr))
    fade_out = min(n, int(2.8 * sr))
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

        sfx = make_editorial_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_apricot_piano_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 16 — ជ្រើសរើសដៃគូជីវិត៖ សញ្ញា ៥ យ៉ាងមុនរៀបការ!",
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

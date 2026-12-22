"""
Personal YouTube Season 2 — Topic 14: Dual-Voice Cue-Exact Khmer VO (king_male.wav + aba_male.wav)
+ Original 104 BPM Architectural Piano & Warm Bass Blueprint Groove + Drafting Foley SFX (-16 LUFS)
Topic: ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិត ១០ ឆ្នាំនៅកម្ពុជា!
Outputs (inside personal/youtube/season_2/topic14/output/):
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
    "ravy": ROOT_DIR / "assets/voices/stories/aba_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "seth": OUT_DIR / "ref_seth_king_mono.wav",
    "ravy": OUT_DIR / "ref_ravy_aba_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer real-estate math cues across 9 Architectural Cream & Forest-Green Blueprint scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — "RENTING IS THROWING MONEY AWAY?" ─────────
    {
        "id": "00a_cold_myth",
        "voice": "ravy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_house",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "មនុស្សជាច្រើនតែងតែនិយាយថា ជួលផ្ទះគឺបោះលុយចោល! ល្អជាងបង់រំលស់បុរីមួយខែប្រាំបីរយដុល្លារ ទិញជារបស់ខ្លួនឯង!",
        "subtitle": "«ជួលផ្ទះគឺបោះលុយចោល»? ឬការពិតមិនមែនអញ្ចឹងទេ?",
    },
    {
        "id": "00b_cold_shock",
        "voice": "seth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_house",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "calc_tick",
        "tts_text": "តែឈប់គិតសិន! បើទិញផ្ទះមួយសែនដុល្លារ ការប្រាក់ធនាគារប្រាំបីភាគរយ ដប់ឆ្នាំដំបូង អ្នកបង់ការប្រាក់ស្ទើរតែស្មើថ្លៃជួលផ្ទះទៅហើយ!",
        "subtitle": "ទិញ $100K ការប្រាក់ 8%៖ បង់ការប្រាក់ធនាគារស្ទើរស្មើថ្លៃជួល!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "ravy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_house",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការជួលមិនមែនបោះលុយចោលទេ — តែជាការ «ទិញភាពបត់បែន»! ថ្ងៃនេះយើងមកគណនាលេខពិតដប់ឆ្នាំនៅកម្ពុជា!",
        "subtitle": "ជួល = ទិញភាពបត់បែន • មកគណនាលេខពិត 10 ឆ្នាំ!",
    },

    # ───────── SCENE 2: TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "seth",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "key_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់បួន៖ ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិតដប់ឆ្នាំនៅកម្ពុជា!",
        "subtitle": "EP 14៖ ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន?",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "ravy",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "blueprint_roll",
        "tts_text": "ថ្ងៃនេះ សេដ្ឋ និង រ៉ាវី នឹងបើកតារាងគណនាផ្ទះមួយសែនដុល្លារ ក្រាហ្វទ្រព្យសកម្មដប់ឆ្នាំ និងច្បាប់មុនទិញផ្ទះ!",
        "subtitle": "៣ ឧបករណ៍៖ តារាងលេខ $100K • ក្រាហ្វ 10 ឆ្នាំ • ច្បាប់មុនទិញ!",
    },

    # ───────── SCENE 3: RENT VS BUY REAL 10-YEAR MATH ─────────
    {
        "id": "02a_math_buy",
        "voice": "seth",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Math",
        "visual": "yt_rent_vs_buy_math",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "calc_tick",
        "tts_text": "ករណីទីមួយ ទិញបុរីមួយសែនដុល្លារ! កក់មុនម្ភៃភាគរយ គឺពីរម៉ឺនដុល្លារ ខ្ចីប៉ែតសិបពាន់ បង់មួយខែប្រាំពីររយសែសិបដុល្លារ រយៈពេលម្ភៃឆ្នាំ!",
        "subtitle": "ទិញ $100K៖ កក់ $20K • បង់ ~$740/ខែ (ការប្រាក់ ~8%)!",
    },
    {
        "id": "02b_math_hidden",
        "voice": "ravy",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Math",
        "visual": "yt_rent_vs_buy_math",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_ok",
        "tts_text": "បូកចំណាយលាក់ខ្លួន៖ ថ្លៃជួសជុល ថ្លៃគ្រប់គ្រងបុរី និងការប្រាក់ដំបូង សរុបដប់ឆ្នាំអ្នកចំណាយអស់ជិតមួយសែនពីរម៉ឺនដុល្លារ!",
        "subtitle": "បូកជួសជុល + សេវាបុរី + ការប្រាក់ ≈ $120K ក្នុង 10 ឆ្នាំ!",
    },
    {
        "id": "02c_math_rent",
        "voice": "seth",
        "chapter_idx": 2,
        "chapter_label": "03 10-Year Math",
        "visual": "yt_rent_vs_buy_math",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ករណីទីពីរ ជួលផ្ទះបីរយហាសិបដុល្លារ ហើយយកលុយពីរម៉ឺនដុល្លារ + លុយសល់បួនរយដុល្លាររាល់ខែ ទៅសន្សំឬវិនិយោគ!",
        "subtitle": "ជួល $350/ខែ + វិនិយោគ $20K & $400/ខែ សល់ចំណេញ!",
    },

    # ───────── SCENE 4: 3 HIDDEN COSTS OF BUYING TOO EARLY ─────────
    {
        "id": "03a_trap_interest",
        "voice": "ravy",
        "chapter_idx": 3,
        "chapter_label": "04 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "calc_tick",
        "tts_text": "ចំណាយលាក់ខ្លួនទីមួយ គឺការប្រាក់ធនាគារដំបូង។ ប្រាំឆ្នាំដំបូង លុយបង់ប្រចាំខែជិតប្រាំពីរភាគដប់ កាត់តែការប្រាក់ មិនទាន់កាត់ដើមទេ!",
        "subtitle": "១. ៥ ឆ្នាំដំបូង លុយភាគច្រើនកាត់តែ «ការប្រាក់»!",
    },
    {
        "id": "03b_trap_repair",
        "voice": "seth",
        "chapter_idx": 3,
        "chapter_label": "04 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "blueprint_roll",
        "tts_text": "ទីពីរ ថ្លៃដេគ័រ ជួសជុល និងសេវាបុរី! ទិញផ្ទះថ្មីមិនចប់ត្រឹមថ្លៃផ្ទះទេ — ត្រូវថែមម៉ាស៊ីនត្រជាក់ គ្រឿងសង្ហារឹម និងពន្ធផ្ទេរ!",
        "subtitle": "២. ដេគ័រ + ជួសជុល + សេវាបុរី + ពន្ធផ្ទេរ!",
    },
    {
        "id": "03c_trap_locked",
        "voice": "ravy",
        "chapter_idx": 3,
        "chapter_label": "04 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_ok",
        "tts_text": "ទីបី លុយកប់ពិបាកដក! បើអ្នកត្រូវការលុយបន្ទាន់ ឬផ្លាស់ការងារទៅកន្លែងផ្សេង លក់ផ្ទះបន្ទាន់តែងតែខាតថ្លៃ!",
        "subtitle": "៣. លុយកប់ក្នុងផ្ទះ — លក់បន្ទាន់ពិបាក & ខាតថ្លៃ!",
    },

    # ───────── SCENE 5: 10-YEAR NET WORTH CURVE ─────────
    {
        "id": "04a_cur_buy",
        "voice": "seth",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_ten_year_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់ឆ្នាំនេះ៖ ទិញផ្ទះបីឆ្នាំដំបូង ទ្រព្យសកម្មកើនយឺតណាស់ តែក្រោយឆ្នាំទីប្រាំ តម្លៃផ្ទះ និងដើមចាប់ផ្តើមឡើងរឹងមាំ!",
        "subtitle": "ទិញផ្ទះ៖ 3 ឆ្នាំដំបូងយឺត → ក្រោយឆ្នាំទី 5 កើនរឹងមាំ!",
    },
    {
        "id": "04b_cur_rent",
        "voice": "ravy",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_ten_year_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "key_chime",
        "tts_text": "ចំណែកអ្នកជួលផ្ទះ ហើយវិនិយោគលុយដែលសល់រាល់ខែ ដប់ឆ្នាំក្រោយ ក៏អាចមានលុយសុទ្ធជិតមួយសែនដុល្លារក្នុងដៃដែរ!",
        "subtitle": "ជួល + វិនិយោគ៖ 10 ឆ្នាំក៏អាចសល់ ~$95K+ សាច់ប្រាក់!",
    },
    {
        "id": "04c_cur_win",
        "voice": "seth",
        "chapter_idx": 4,
        "chapter_label": "05 10-Year Curve",
        "visual": "yt_ten_year_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ដូច្នេះ អ្នកជួលផ្ទះនឹងឈ្នះ បើគាត់ «យកលុយសល់ទៅវិនិយោគ» — តែបើជួលហើយចាយអស់ អ្នកទិញផ្ទះនៅតែឈ្នះ!",
        "subtitle": "ជួលឈ្នះ លុះត្រាតែ «វិនិយោគលុយសល់» — កុំចាយអស់!",
    },

    # ───────── SCENE 6: WHEN TO RENT VS WHEN TO BUY ─────────
    {
        "id": "05a_when_rent",
        "voice": "ravy",
        "chapter_idx": 5,
        "chapter_label": "06 Which Fits You",
        "visual": "yt_when_rent_vs_buy",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "blueprint_roll",
        "tts_text": "គួរ «ជួលផ្ទះសិន» បើអ្នកមិនទាន់ប្រាកដថារស់នៅកន្លែងនេះលើសប្រាំឆ្នាំ មិនទាន់មានលុយកក់ម្ភៃភាគរយ ឬចំណូលមិនទាន់នឹងនរ!",
        "subtitle": "ជួលសិន៖ នៅតិចជាង 5 ឆ្នាំ • លុយកក់តិច • ការងារមិនទាន់នឹងនរ!",
    },
    {
        "id": "05b_when_buy",
        "voice": "seth",
        "chapter_idx": 5,
        "chapter_label": "06 Which Fits You",
        "visual": "yt_when_rent_vs_buy",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "key_chime",
        "tts_text": "គួរ «ទិញផ្ទះ» បើអ្នកមានគម្រោងរស់នៅយូរលើសប្រាំពីរឆ្នាំ មានលុយកក់ & លុយបម្រុងគ្រប់ ហើយការបង់មិនលើសសាមសិបភាគរយនៃចំណូល!",
        "subtitle": "ទិញបាន៖ នៅ 7+ ឆ្នាំ • កក់ 20% • បង់ <= 30% ចំណូល!",
    },
    {
        "id": "05c_when_peace",
        "voice": "ravy",
        "chapter_idx": 5,
        "chapter_label": "06 Which Fits You",
        "visual": "yt_when_rent_vs_buy",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ផ្ទះគឺជាកន្លែងរស់នៅប្រកបដោយសុភមង្គល — មិនមែនជាគុកបំណុលដែលធ្វើឲ្យអ្នកដេកមិនលក់រាល់យប់ទេ!",
        "subtitle": "ផ្ទះ = សុភមង្គល — មិនមែនគុកបំណុលទេ!",
    },

    # ───────── SCENE 7: 3-STEP READINESS MATRIX ─────────
    {
        "id": "06a_mat_down",
        "voice": "seth",
        "chapter_idx": 6,
        "chapter_label": "07 Readiness Check",
        "visual": "yt_readiness_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ទីមួយ ត្រូវមានលុយកក់យ៉ាងតិចម្ភៃភាគរយ បូកលុយបម្រុងប្រាំមួយខែដាច់ដោយឡែក! កុំចាក់លុយទាំងអស់ចូលកក់ផ្ទះ!",
        "subtitle": "១. សន្សំកក់ 20% + លុយបម្រុង 6 ខែដាច់ដោយឡែក!",
    },
    {
        "id": "06b_mat_stay",
        "voice": "ravy",
        "chapter_idx": 6,
        "chapter_label": "07 Readiness Check",
        "visual": "yt_readiness_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "blueprint_roll",
        "tts_text": "ទីពីរ សួរខ្លួនឯងថា តើទីតាំងនេះនៅជិតការងារ សាលាកូន ហើយខ្ញុំនឹងរស់នៅយ៉ាងតិចប្រាំឆ្នាំឡើងទៅមែនអត់?",
        "subtitle": "២. រស់នៅទីតាំងនេះយ៉ាងតិច 5–7 ឆ្នាំ!",
    },
    {
        "id": "06c_mat_30",
        "voice": "seth",
        "chapter_idx": 6,
        "chapter_label": "07 Readiness Check",
        "visual": "yt_readiness_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_ok",
        "tts_text": "ទីបី អនុវត្តច្បាប់សាមសិបភាគរយ៖ លុយបង់រំលស់ផ្ទះប្រចាំខែ មិនគួរលើសសាមសិបភាគរយនៃប្រាក់ចំណូលសរុបគ្រួសារទេ!",
        "subtitle": "៣. បង់រំលស់ប្រចាំខែ <= 30% នៃចំណូលគ្រួសារ!",
    },

    # ───────── SCENE 8: THE 20/30/5 SMART FORMULA ─────────
    {
        "id": "07a_for_safe",
        "voice": "ravy",
        "chapter_idx": 7,
        "chapter_label": "08 Smart Formula",
        "visual": "yt_smart_formula",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "calc_tick",
        "tts_text": "ប្រើឧទាហរណ៍ងាយៗ៖ បើគ្រួសារអ្នករកចំណូលបានពីរពាន់ដុល្លារក្នុងមួយខែ លុយបង់ផ្ទះអតិបរមាគួរតែត្រឹមប្រាំមួយរយដុល្លារប៉ុណ្ណោះ!",
        "subtitle": "ចំណូល $2,000/ខែ → បង់ផ្ទះអតិបរមា $600/ខែ!",
    },
    {
        "id": "07b_for_compare",
        "voice": "seth",
        "chapter_idx": 7,
        "chapter_label": "08 Smart Formula",
        "visual": "yt_smart_formula",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "key_chime",
        "tts_text": "មុនចុះកុងត្រា សូមសួរធនាគារពីអត្រាការប្រាក់ថេរ ការពិន័យបង់ផ្តាច់មុនកំណត់ និងប្រៀបធៀបយ៉ាងតិចបីធនាគារ!",
        "subtitle": "ប្រៀបធៀបយ៉ាងតិច 3 ធនាគារ មុនចុះកុងត្រា!",
    },
    {
        "id": "07c_for_choice",
        "voice": "ravy",
        "chapter_idx": 7,
        "chapter_label": "08 Smart Formula",
        "visual": "yt_smart_formula",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មិនថាសម្រេចចិត្តទិញ ឬ ជួលទេ — ជម្រើសដ៏ល្អបំផុត គឺជម្រើសដែលធ្វើឲ្យអ្នកសល់លុយសន្សំ និងរស់នៅមានក្តីសុខ!",
        "subtitle": "ជម្រើសល្អ = សល់លុយសន្សំ + រស់នៅមានក្តីសុខ!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "seth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_home_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "key_chime",
        "tts_text": "សង្ខេបច្បាប់មាសប្រាំចំណុច៖ ទីមួយ ជួលមិនមែនបោះលុយចោលទេ! ទីពីរ កក់ម្ភៃភាគរយ + បម្រុងប្រាំមួយខែ! ទីបី បង់កុំលើសសាមសិបភាគរយ!",
        "subtitle": "១. ជួល = បត់បែន • ២. កក់ 20% • ៣. បង់ <= 30%!",
    },
    {
        "id": "08b_rules_45",
        "voice": "ravy",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_home_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "blueprint_roll",
        "tts_text": "ទីបួន ទិញផ្ទះពេលច្បាស់ថានៅលើសប្រាំឆ្នាំ! និងទីប្រាំ បើជួលសិន ត្រូវយកលុយដែលសល់ទៅវិនិយោគ!",
        "subtitle": "៤. នៅ 5+ ឆ្នាំ • ៥. បើជួល ត្រូវវិនិយោគលុយសល់!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "seth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_home_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់ប្រាំ៖ អស់កម្លាំងផ្លូវចិត្ត Burnout — មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 15 បន្ទាប់៖ អស់កម្លាំងផ្លូវចិត្ត (Burnout)!",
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


def make_arch_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1401)
        env = np.sin(np.pi * t / 0.32) ** 1.4
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=24) * env * 0.28
    if name == "blueprint_roll":
        n = int(0.24 * sr)
        t = np.linspace(0.0, 0.24, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1402)
        env = np.exp(-t * 18.0) * (1.0 - np.exp(-t * 120.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14) * 0.24 + 0.08 * np.sin(2 * np.pi * 440.0 * t)) * env
    if name == "calc_tick":
        n = int(0.14 * sr)
        t = np.linspace(0.0, 0.14, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 42.0)
        return (0.24 * np.sin(2 * np.pi * 1120.0 * t) + 0.10 * np.sin(2 * np.pi * 1680.0 * t)) * env
    if name == "stamp_ok":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 25.0)
        return (0.34 * np.sin(2 * np.pi * 150.0 * t) + 0.10 * np.sin(2 * np.pi * 300.0 * t)) * env
    if name == "key_chime":
        n = int(0.50 * sr)
        t = np.linspace(0.0, 0.50, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 7.2) * (1.0 - np.exp(-t * 90.0))
        return (0.16 * np.sin(2 * np.pi * 523.25 * t) + 0.12 * np.sin(2 * np.pi * 783.99 * t) + 0.08 * np.sin(2 * np.pi * 1046.5 * t)) * env
    # warm_chord (Cmaj9)
    n = int(0.92 * sr)
    t = np.linspace(0.0, 0.92, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.6) * (1.0 - np.exp(-t * 60.0))
    freqs = [130.81, 164.81, 196.00, 246.94, 293.66]
    sig = sum(0.065 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_arch_piano_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 104 BPM Architectural Piano & Warm Bass Blueprint Groove (Cmaj7 -> Am7 -> Fmaj7 -> G6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 104.0
    bar = 4.0 * beat
    chords = [
        [130.81, 164.81, 196.00, 246.94],  # Cmaj7
        [110.00, 130.81, 164.81, 196.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    basses = [65.41, 55.00, 87.31, 98.00]
    n_bars = int(math.ceil(duration_sec / bar))

    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        # Warm Rhodes-style chord bed
        env = np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0)) ** 0.55
        pl = np.zeros_like(lt)
        pr = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.042 * np.sin(2 * np.pi * f * lt) + 0.011 * np.sin(2 * np.pi * f * 2.0 * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.72
            else:
                pr += tone
                pl += tone * 0.72
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        # Clean bass notes on beats 0 & 2
        for bh in (0.0, 2.0):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.4 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_env = np.exp(-bt * 2.8) * (1.0 - np.exp(-bt * 90.0))
            b_sig = (0.12 * np.sin(2 * np.pi * bass_f * bt) + 0.035 * np.sin(2 * np.pi * bass_f * 2.0 * bt)) * b_env
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        # Crisp piano arpeggio plucks on 0, 1, 2, 3
        for hi in range(4):
            s0 = b0 + int(hi * beat * sr)
            ln = min(n - s0, int(0.85 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            p_env = np.exp(-pt * 6.5) * (1.0 - np.exp(-pt * 220.0))
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.052 * np.sin(2 * np.pi * f * pt) + 0.018 * np.sin(2 * np.pi * f * 2.0 * pt)) * p_env
            bgm[s0 : s0 + ln, 0] += pluck * (0.85 if hi % 2 == 0 else 0.55)
            bgm[s0 : s0 + ln, 1] += pluck * (0.55 if hi % 2 == 0 else 0.85)

    # Subtle brushed pulse
    rng = np.random.default_rng(14104)
    n_b = int(math.ceil(duration_sec / beat))
    for bi in range(n_b):
        s0 = int(bi * beat * sr)
        ln = min(n - s0, int(0.05 * sr))
        if ln <= 0:
            continue
        st = np.arange(ln, dtype=np.float32) / float(sr)
        sh = uniform_filter1d(rng.standard_normal(ln).astype(np.float32), size=8) * np.exp(-st * 60.0) * (0.014 if bi % 2 == 0 else 0.008)
        bgm[s0 : s0 + ln, 0] += sh
        bgm[s0 : s0 + ln, 1] += sh * 0.9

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

        sfx = make_arch_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_arch_piano_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 14 — ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន?",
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

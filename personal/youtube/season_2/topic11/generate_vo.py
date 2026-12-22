"""
Personal YouTube Season 2 — Topic 11 (SEASON 2 PREMIERE): Dual-Voice Cue-Exact Khmer VO (aba_male.wav + khunneary_female.wav)
+ Original 108 BPM Sleek Dark-Synth Audit & Lo-Fi Rhodes Pulse + Audit Foley SFX (-16 LUFS)
Topic: បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបកុំឲ្យបាត់បង់លុយចុងខែ
Outputs (inside personal/youtube/season_2/topic11/output/):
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
    "rith": ROOT_DIR / "assets/voices/stories/aba_male.wav",
    "nita": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "rith": OUT_DIR / "ref_rith_aba_mono.wav",
    "nita": OUT_DIR / "ref_nita_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer financial-audit cues across 9 Midnight-Cobalt Receipt Audit scenes (~3.6 min)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — "ONLY $30/MO AT 0%!" ─────────
    {
        "id": "00a_cold_deal",
        "voice": "rith",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bnpl",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "card_swipe",
        "tts_text": "មើលទៅឡូយណាស់! ទូរស័ព្ទសេរីថ្មី បង់រំលស់សូន្យភាគរយ មួយខែតែកៅសិបដុល្លារ នាឡិកាមួយខែសាមសិបដុល្លារ មានអារម្មណ៍ដូចទិញហ្វ្រីអ៊ីចឹង!",
        "subtitle": "«បង់រំលស់ 0% មួយខែតែ $30–$90!» មើលទៅធូរណាស់... ដូចទិញ Free!",
    },
    {
        "id": "00b_cold_shock",
        "voice": "rith",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bnpl",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "receipt_print",
        "tts_text": "តែដល់ថ្ងៃបើកប្រាក់ខែម្ដងៗ បូកវិក្កយបត្រប្រាំមុខចូលគ្នា... ស្រាប់តែបាត់អស់បួនរយហាសិបដុល្លារ មុនបានទិញបាយហូបផង!",
        "subtitle": "បូក 5 មុខចូលគ្នា = បាត់អស់ $450/ខែ មុនបានទិញបាយហូបផង!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "nita",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bnpl",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិត ការប្រាក់សូន្យភាគរយ មិនមែនគ្មានតម្លៃទេ! វាកំពុងខ្ចីប្រាក់ខែអនាគតរបស់អ្នក មកចាយសប្បាយថ្ងៃនេះ!",
        "subtitle": "0% មិនមែន Free ទេ — វាខ្ចីប្រាក់ខែអនាគតមកចាយថ្ងៃនេះ!",
    },

    # ───────── SCENE 2: SEASON 2 PREMIERE TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "nita",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "soft_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់រដូវកាលទីពីរ ភាគទីដប់មួយ! បង់រំលស់សូន្យភាគរយ ពិតជាចំណេញមែនឬ? អន្ទាក់លាក់ខ្លួនដែលមនុស្សជាច្រើនមិនដឹង!",
        "subtitle": "Season 2 • ភាគទី 11៖ បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "rith",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "ក្នុងភាគនេះ យើងនឹងបើកមើលវិក្កយបត្រប្រាំមុខដែលស៊ីលុយជិតពាក់កណ្តាលប្រាក់ខែ ថ្លៃសេវាលាក់ខ្លួនបីយ៉ាង និងច្បាប់សុវត្ថិភាពបីជំហាន!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ វិក្កយបត្រ 45% • ថ្លៃលាក់ 3 យ៉ាង • ច្បាប់សុវត្ថិភាព 3!",
    },

    # ───────── SCENE 3: CH 1 — 5 "SMALL" 0% PLANS = 45% OF SALARY ─────────
    {
        "id": "02a_stack_small",
        "voice": "rith",
        "chapter_idx": 1,
        "chapter_label": "02 Cashflow Bleed",
        "visual": "yt_cashflow_bleed",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "card_swipe",
        "tts_text": "សូមមើលឧទាហរណ៍អ្នកប្រាក់ខែមួយពាន់ដុល្លារ! ម៉ូតូមួយរយហាសិប ទូរស័ព្ទកៅសិប ម៉ាស៊ីនត្រជាក់ចិតសិប... មើលដាច់ដោយឡែកដូចតិចតួចណាស់!",
        "subtitle": "ប្រាក់ខែ $1,000៖ ម៉ូតូ $150 • ទូរស័ព្ទ $90 • ម៉ាស៊ីនត្រជាក់ $70",
    },
    {
        "id": "02b_stack_more",
        "voice": "nita",
        "chapter_idx": 1,
        "chapter_label": "02 Cashflow Bleed",
        "visual": "yt_cashflow_bleed",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "receipt_print",
        "tts_text": "បន្ថែមកុំព្យូទ័រយួរដៃហាសិបដុល្លារ នាឡិកា និងទិញទំនិញអនឡាញកៅសិបដុល្លារទៀត — សរុបប្រាំមុខឡើងដល់បួនរយហាសិបដុល្លារ!",
        "subtitle": "+ Laptop $50 + នាឡិកា/BNPL $90 = សរុប $450/ខែ!",
    },
    {
        "id": "02c_stack_trap",
        "voice": "nita",
        "chapter_idx": 1,
        "chapter_label": "02 Cashflow Bleed",
        "visual": "yt_cashflow_bleed",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "alert_ping",
        "tts_text": "នោះគឺសែសិបប្រាំភាគរយនៃប្រាក់ខែត្រូវជាប់គាំងរៀងរាល់ខែ — ពេលមានអាសន្ន ឬ បាត់ការងារភ្លាម ជីវិតនឹងតានតឹងខ្លាំង!",
        "subtitle": "45% នៃប្រាក់ខែជាប់គាំងរាល់ខែ — គ្មានសល់ការពារពេលអាសន្ន!",
    },

    # ───────── SCENE 4: CH 2 — 3 HIDDEN COSTS BEHIND "0%" ─────────
    {
        "id": "03a_fee_admin",
        "voice": "rith",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "receipt_print",
        "tts_text": "អន្ទាក់ទីមួយ៖ ថ្លៃសេវារដ្ឋបាល ឬ ថ្លៃបើកឯកសារ! ការប្រាក់សូន្យភាគរយមែន តែគេកាត់ពីរ ទៅ បីភាគរយលើតម្លៃដើមតាំងពីថ្ងៃដំបូង!",
        "subtitle": "ថ្លៃលាក់ #1៖ ថ្លៃសេវារដ្ឋបាល 2–3% កាត់តាំងពីថ្ងៃដំបូង!",
    },
    {
        "id": "03b_fee_price",
        "voice": "nita",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "card_swipe",
        "tts_text": "ទីពីរ៖ តម្លៃទំនិញឡើងថ្លៃជាងទិញលុយសុទ្ធ! ហាងខ្លះលក់លុយសុទ្ធថោកជាងហាសិបដុល្លារ តែបើបង់រំលស់សូន្យភាគរយ គឺលក់ពេញថ្លៃ!",
        "subtitle": "ថ្លៃលាក់ #2៖ បាត់បញ្ចុះតម្លៃលុយសុទ្ធ ($50–$100+ ថ្លៃជាង)!",
    },
    {
        "id": "03c_fee_late",
        "voice": "rith",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_three_hidden_costs",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "alert_ping",
        "tts_text": "និងទីបី៖ ពិន័យយឺតយ៉ាវ! គ្រាន់តែភ្លេចបង់យឺតមួយថ្ងៃ ឬ ពីរថ្ងៃ ការពិន័យ និងការប្រាក់លាក់ខ្លួនអាចឡើងខ្ពស់គួរឲ្យភ្ញាក់ផ្អើល!",
        "subtitle": "ថ្លៃលាក់ #3៖ បង់យឺតតែ 1–2 ថ្ងៃ = ពិន័យ & ការប្រាក់ខ្ពស់!",
    },

    # ───────── SCENE 5: CH 3 — 12-MONTH CASHFLOW CURVE ─────────
    {
        "id": "04a_curve_bnpl",
        "voice": "nita",
        "chapter_idx": 3,
        "chapter_label": "04 12-Month Cashflow",
        "visual": "yt_12mo_curve",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "alert_ping",
        "tts_text": "សូមមើលក្រាហ្វដប់ពីរខែនេះ! បើអ្នកទម្លាប់ចុចបង់រំលស់សូន្យភាគរយរាល់ពីរបីខែ លុយសល់ប្រចាំខែនឹងធ្លាក់ចុះជាប់រហូតដល់បាត!",
        "subtitle": "បង់រំលស់តគ្នា 12 ខែ៖ លុយសល់ប្រចាំខែធ្លាក់ចុះជាប់!",
    },
    {
        "id": "04b_curve_cash",
        "voice": "rith",
        "chapter_idx": 3,
        "chapter_label": "04 12-Month Cashflow",
        "visual": "yt_12mo_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "ផ្ទុយទៅវិញ បើសន្សំទិញលុយសុទ្ធ អ្នកឈឺតែម្ដងដំបូង តែខែបន្ទាប់ លុយសល់ប្រចាំខែរបស់អ្នកនៅពេញមួយរយភាគរយ!",
        "subtitle": "សន្សំទិញលុយសុទ្ធ៖ ឈឺតែ 1 ដង → ខែក្រោយសល់លុយពេញ!",
    },
    {
        "id": "04c_curve_peace",
        "voice": "nita",
        "chapter_idx": 3,
        "chapter_label": "04 12-Month Cashflow",
        "visual": "yt_12mo_curve",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "សេរីភាពពិត គឺពេលប្រាក់ខែចូលកុង ហើយលុយនោះជារបស់អ្នកពិតប្រាកដ — មិនមែនជារបស់ម្ចាស់បំណុលទេ!",
        "subtitle": "សេរីភាពពិត = ប្រាក់ខែចូលកុង ជារបស់អ្នក 100%!",
    },

    # ───────── SCENE 6: CH 4 — DOPAMINE TODAY, PAIN LATER ─────────
    {
        "id": "05a_brain_joy",
        "voice": "rith",
        "chapter_idx": 4,
        "chapter_label": "05 Brain Illusion",
        "visual": "yt_dopamine_split",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "card_swipe",
        "tts_text": "ហេតុអ្វីយើងងាយធ្លាក់អន្ទាក់? ព្រោះពេលបង់រំលស់ ខួរក្បាលទទួលបានក្តីសប្បាយថ្ងៃនេះ តែលាក់ការឈឺចាប់នៃការចំណាយទុកខែក្រោយ!",
        "subtitle": "អារម្មណ៍សប្បាយថ្ងៃនេះ — បំបែកការឈឺចាប់ទុកខែក្រោយ!",
    },
    {
        "id": "05b_brain_spend",
        "voice": "nita",
        "chapter_idx": 4,
        "chapter_label": "05 Brain Illusion",
        "visual": "yt_dopamine_split",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "receipt_print",
        "tts_text": "លទ្ធផលគឺ មនុស្សភាគច្រើនហ៊ានទិញរបស់ថ្លៃជាងសមត្ថភាពពិត ដល់ទៅសាមសិប ទៅ ហាសិបភាគរយ!",
        "subtitle": "ទិញថ្លៃជាងសមត្ថភាពពិតដល់ 30–50% ព្រោះមើលតែលេខប្រចាំខែ!",
    },
    {
        "id": "05c_brain_ask",
        "voice": "rith",
        "chapter_idx": 4,
        "chapter_label": "05 Brain Illusion",
        "visual": "yt_dopamine_split",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "soft_chime",
        "tts_text": "សំណួរដាស់សតិមុនចុចទិញ៖ «បើត្រូវបង់លុយសុទ្ធទាំងដុំថ្ងៃនេះ តើខ្ញុំនៅតែព្រមទិញវាឬទេ?»!",
        "subtitle": "សួរខ្លួនឯង៖ «បើបង់លុយសុទ្ធទាំងដុំថ្ងៃនេះ តើខ្ញុំនៅទិញទេ?»",
    },

    # ───────── SCENE 7: CH 5 — 3-RULE SAFETY MATRIX ─────────
    {
        "id": "06a_rule_10",
        "voice": "nita",
        "chapter_idx": 5,
        "chapter_label": "06 3 Safety Rules",
        "visual": "yt_safe_bnpl_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "shield_lock",
        "tts_text": "នេះជាតារាងច្បាប់សុវត្ថិភាពបីជំហាន! ទីមួយ៖ កុំឲ្យបំណុលបង់រំលស់សរុប លើសដប់ភាគរយនៃប្រាក់ខែប្រចាំខែ!",
        "subtitle": "ជំហាន #1៖ កម្រិតបង់រំលស់សរុប ≤ 10% នៃប្រាក់ខែ!",
    },
    {
        "id": "06b_rule_72h",
        "voice": "rith",
        "chapter_idx": 5,
        "chapter_label": "06 3 Safety Rules",
        "visual": "yt_safe_bnpl_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីពីរ៖ ក្បួនរង់ចាំចិតសិបពីរម៉ោង! ចង់ទិញអ្វីតាមអនឡាញ សូមទុកចោលបីថ្ងៃសិន — បើនៅត្រូវការចាំទិញ!",
        "subtitle": "ជំហាន #2៖ រង់ចាំ 72 ម៉ោង (3 ថ្ងៃ) មុនសម្រេចចិត្តទិញ!",
    },
    {
        "id": "06c_rule_read",
        "voice": "nita",
        "chapter_idx": 5,
        "chapter_label": "06 3 Safety Rules",
        "visual": "yt_safe_bnpl_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "receipt_print",
        "tts_text": "និងទីបី៖ ពិនិត្យតម្លៃសរុប ថ្លៃសេវារដ្ឋបាល និងប្រៀបធៀបជាមួយតម្លៃលុយសុទ្ធ មុនចុះហត្ថលេខា!",
        "subtitle": "ជំហាន #3៖ ពិនិត្យថ្លៃសរុប + ថ្លៃសេវា vs តម្លៃលុយសុទ្ធ!",
    },

    # ───────── SCENE 8: CH 6 — SMART 0% VS TOXIC 0% ─────────
    {
        "id": "07a_smart_yes",
        "voice": "rith",
        "chapter_idx": 6,
        "chapter_label": "07 Smart vs Toxic",
        "visual": "yt_good_vs_bad_0pct",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "shield_lock",
        "tts_text": "តើបង់រំលស់សូន្យភាគរយសុទ្ធតែអាក្រក់ឬ? ទេ! វាឆ្លាត ពេលអ្នកប្រើទិញឧបករណ៍បង្កើតចំណូល ដូចជាកុំព្យូទ័រធ្វើការ ហើយមានលុយសុទ្ធគ្រប់ក្នុងកុងរួចហើយ!",
        "subtitle": "0% ឆ្លាត៖ ឧបករណ៍បង្កើតចំណូល + មានលុយសុទ្ធក្នុងកុងរួច!",
    },
    {
        "id": "07b_smart_no",
        "voice": "nita",
        "chapter_idx": 6,
        "chapter_label": "07 Smart vs Toxic",
        "visual": "yt_good_vs_bad_0pct",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "alert_ping",
        "tts_text": "តែវាគ្រោះថ្នាក់បំផុត ពេលអ្នកប្រើដើម្បីទិញរបស់ហ៊ឺហា ធ្លាក់តម្លៃ ទាំងដែលមិនទាន់មានមូលនិធិបម្រុងបន្ទាន់!",
        "subtitle": "0% ពុល៖ របស់ហ៊ឺហាធ្លាក់តម្លៃ & គ្មានមូលនិធិបម្រុង!",
    },
    {
        "id": "07c_smart_rule",
        "voice": "rith",
        "chapter_idx": 6,
        "chapter_label": "07 Smart vs Toxic",
        "visual": "yt_good_vs_bad_0pct",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ចងចាំ៖ «បើគ្មានលុយសុទ្ធទិញវាទេ អ្នកមិនទាន់មានសមត្ថភាពទិញវាបង់រំលស់ដែរ!»!",
        "subtitle": "«បើគ្មានលុយសុទ្ធទិញទេ ក៏មិនទាន់អាចបង់រំលស់ដែរ!»",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "nita",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_bnpl_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ពិនិត្យថ្លៃសរុប មិនមែនលេខប្រចាំខែ។ ទីពីរ៖ កំណត់បង់រំលស់មិនលើសដប់ភាគរយ។ ទីបី៖ រង់ចាំចិតសិបពីរម៉ោង!",
        "subtitle": "1. មើលថ្លៃសរុប • 2. កម្រិត ≤ 10% ប្រាក់ខែ • 3. រង់ចាំ 72 ម៉ោង!",
    },
    {
        "id": "08b_rules_45",
        "voice": "rith",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_bnpl_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "shield_lock",
        "tts_text": "ទីបួន៖ កុំបង់រំលស់របស់ហ៊ឺហាធ្លាក់តម្លៃ។ ហើយទីប្រាំ៖ បង់រំលស់តែពេលអ្នកមានលុយសុទ្ធគ្រប់ក្នុងកុងរួចហើយ!",
        "subtitle": "4. កុំបង់រំលស់របស់ហ៊ឺហា • 5. មានលុយសុទ្ធរួចទើបប្រើ 0%!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "nita",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_bnpl_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "តើអ្នកធ្លាប់បង់រំលស់របស់អ្វីដែលក្រោយមកស្តាយក្រោយទេ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីដប់ពីរ៖ ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ!",
        "subtitle": "ធ្លាប់បង់រំលស់អ្វីដែលស្តាយក្រោយ? Comment & Subscribe ភាគទី 12!",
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


def make_audit_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "card_swipe":
        n = int(0.22 * sr)
        t = np.linspace(0, 0.22, n, dtype=np.float32)
        sw = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * np.sin(np.pi * t / 0.22)
        beep = 0.20 * np.sin(2 * np.pi * 1318.5 * np.maximum(0.0, t - 0.08)) * (t >= 0.08) * np.exp(-np.maximum(0.0, t - 0.08) * 18.0)
        return ((sw * 0.20 + beep) * _env(n, 0.004, 0.05, sr)).astype(np.float32)
    if kind == "receipt_print":
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        clicks = (np.sin(2 * np.pi * 24.0 * t) > 0.3).astype(np.float32)
        nz = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=6)
        return (nz * clicks * 0.24 * _env(n, 0.006, 0.07, sr)).astype(np.float32)
    if kind == "alert_ping":
        n = int(0.34 * sr)
        t = np.linspace(0, 0.34, n, dtype=np.float32)
        f = 740.0 - 220.0 * (t / 0.34)
        ping = 0.26 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 9.0)
        return (ping * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "shield_lock":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        c1 = 0.22 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.5)
        t2 = np.maximum(0.0, t - 0.10)
        c2 = 0.26 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 5.2) * (t >= 0.10)
        return ((c1 + c2) * _env(n, 0.005, 0.08, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.56 * sr)
        t = np.linspace(0, 0.56, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 329.63 * t)
            + 0.15 * np.sin(2 * np.pi * 392.00 * t)
            + 0.15 * np.sin(2 * np.pi * 493.88 * t)
            + 0.13 * np.sin(2 * np.pi * 587.33 * t)
        ) * np.exp(-t * 3.8)
        return (chord * _env(n, 0.010, 0.12, sr)).astype(np.float32)
    if kind == "soft_chime":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        tone = 0.25 * np.sin(2 * np.pi * 987.77 * t) * np.exp(-t * 8.5)
        return (tone * _env(n, 0.004, 0.07, sr)).astype(np.float32)
    n = int(0.28 * sr)
    t = np.linspace(0, 0.28, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.28)) ** 1.5).astype(np.float32)


def synth_cobalt_audit_groove(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 108 BPM Sleek Dark-Synth Audit & Lo-Fi Rhodes Pulse (Em9 -> Cmaj7 -> Am9 -> B7)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 108.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [164.81, 196.00, 246.94, 293.66, 369.99],  # Em9
        [130.81, 164.81, 196.00, 246.94],          # Cmaj7
        [220.00, 261.63, 329.63, 392.00],          # Am7
        [185.00, 246.94, 311.13, 369.99],          # B7
    ]
    bass_notes = [82.41, 65.41, 110.00, 92.50]
    arps = [
        [(0.0, 493.88), (0.5, 392.00), (1.0, 369.99), (2.0, 493.88), (3.0, 392.00)],
        [(0.0, 392.00), (0.5, 329.63), (1.5, 493.88), (2.5, 392.00), (3.5, 329.63)],
        [(0.0, 392.00), (1.0, 329.63), (2.0, 440.00), (3.0, 392.00)],
        [(0.0, 369.99), (1.0, 311.13), (2.0, 493.88), (3.0, 369.99)],
    ]

    rng = np.random.default_rng(11112)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    tight_kick = 0.17 * np.sin(2 * np.pi * (82 * np.exp(-kt * 26) + 46) * kt) * np.exp(-kt * 16)

    sn = int(0.028 * sr)
    st = np.linspace(0, 0.028, sn, dtype=np.float32)
    hat = 0.024 * uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=5) * np.exp(-st * 85)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Sleek electric-piano pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.08, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.068 * np.sin(2 * np.pi * freq * t) + 0.015 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.6)
            pan = 0.35 + 0.30 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Crisp audit synth pluck
        for step_b, af in arps[b % len(arps)]:
            as0 = b0 + int(round(step_b * beat * sr))
            al = min(n - as0, int(0.42 * sr))
            if al <= 0:
                continue
            ta = np.arange(al, dtype=np.float32) / sr
            pluck = (0.056 * np.sin(2 * np.pi * af * ta) + 0.022 * np.sin(2 * np.pi * af * 2.0 * ta) * np.exp(-ta * 10.0)) * np.exp(-ta * 6.5)
            pluck *= _env(al, 0.003, 0.05, sr)
            pan = 0.42 + 0.16 * math.cos(step_b * 1.5)
            bgm[as0 : as0 + al, 0] += pluck * (1.0 - pan)
            bgm[as0 : as0 + al, 1] += pluck * pan

        # 3. Deep sub-bass pulse
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.0), (3.0, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.75 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.8) * _env(bl, 0.012, 0.09, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Sleek modern beat
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += tight_kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += tight_kick[:kl]
        for s_i in range(4):
            ss0 = b0 + int(round((s_i + 0.5) * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += hat[:sl] * 0.85
                bgm[ss0 : ss0 + sl, 1] += hat[:sl] * 1.15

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

    total_sec = cursor + 2.8
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_audit_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_cobalt_audit_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 11 — បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! (The 0% Installment & BNPL Trap)",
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

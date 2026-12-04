"""
Personal YouTube Season 1 — Topic 4: Dual-Voice Cue-Exact Khmer VO (king_male.wav + khunneary_female.wav)
+ Original 104 BPM Upbeat Acoustic Bossa-Nova / Coffee-Shop Pluck Groove + Micro-Leak Foley SFX (-16 LUFS)
Topic: លុយតូចៗដែលស៊ីលុយធំ! របៀបបិទរន្ធលេចធ្លាយលុយ & សល់ជាង $2,000 ក្នុង ១ ឆ្នាំ
Outputs (inside personal/youtube/season_1/topic4/output/):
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
    "rith": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "sreyneang": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "rith": OUT_DIR / "ref_rith_king_mono.wav",
    "sreyneang": OUT_DIR / "ref_sreyneang_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer personal finance micro-leaks cues across 9 editorial scenes (~4.8 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — THE MYSTERY OF VANISHING MONEY ─────────
    {
        "id": "00a_cold_coffee",
        "voice": "rith",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_receipt",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "water_drip",
        "tts_text": "ធ្លាប់ឆ្ងល់អត់? អត់បានទិញទូរស័ព្ទថ្មី អត់បានទិញកាបូបថ្លៃ តែបើកមើលកុងធនាគារចុងខែ ស្រាប់តែបាត់លុយមួយរយហាសិប ទៅពីររយដុល្លារបាត់ស្រមោល!",
        "subtitle": "អត់បានទិញអីធំដុំសោះ តែចុងខែបាត់ $150–$200 ទៅណាអស់?",
    },
    {
        "id": "00b_cold_receipt",
        "voice": "sreyneang",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_receipt",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "receipt_zip",
        "tts_text": "ដល់ពេលឆែកប្រវត្តិស្កេនមើល ទើបភ្ញាក់ផ្អើល! កាហ្វេពីរដុល្លារកន្លះ ថ្លៃដឹកជញ្ជូនមួយដុល្លារ នំហូបលេងពីរដុល្លារ — សុទ្ធតែលុយតូចៗ ដែលមើលទៅដូចគ្មានតម្លៃអីសោះ!",
        "subtitle": "ឆែកប្រវត្តិស្កេន៖ កាហ្វេ $2.50 + ថ្លៃដឹក $1 + នំ $2 — សុទ្ធតែលុយតូចៗ!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "sreyneang",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_receipt",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "ការពិតគឺ នាវាមិនដែលលិចដោយសាររលកធំតែមួយមុខទេ — តែវាលិចដោយសារប្រហោងលេចទឹកតូចៗ ដែលយើងមើលរំលងជារៀងរាល់ថ្ងៃ!",
        "subtitle": "នាវាមិនលិចដោយសាររលកធំទេ — តែលិចដោយសាររន្ធលេចទឹកតូចៗរាល់ថ្ងៃ!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_main",
        "voice": "rith",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "page_flip",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីបួន! លុយតូចៗដែលស៊ីលុយធំ — របៀបបិទរន្ធលេចធ្លាយលុយ ដើម្បីសល់ជាងពីរពាន់ដុល្លារក្នុងមួយឆ្នាំ ដោយមិនបាច់រស់វេទនា!",
        "subtitle": "ភាគទី 4៖ លុយតូចៗដែលស៊ីលុយធំ — របៀបបិទរន្ធលេចធ្លាយសល់ $2,000+/ឆ្នាំ!",
    },
    {
        "id": "01b_title_promise",
        "voice": "sreyneang",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "cash_chime",
        "tts_text": "ក្នុងវីដេអូនេះ យើងនឹងបើកមុខប្រហោងលេចលុយទាំងប្រាំ វិធីដោះដូរឆ្លាតវៃបីយ៉ាង វិធីត្រួតពិនិត្យបីថ្ងៃ និងកញ្ចប់ចាយដោយគ្មានកំហុស!",
        "subtitle": "មើលចប់ដឹងភ្លាម៖ រន្ធលេចលុយ 5 កន្លែង • វិធីប្តូរឆ្លាតវៃ 3 យ៉ាង • ត្រួតពិនិត្យ 3 ថ្ងៃ!",
    },

    # ───────── SCENE 3: CH 1 — THE LEAKY SALARY BUCKET ─────────
    {
        "id": "02a_bucket_pour",
        "voice": "rith",
        "chapter_idx": 1,
        "chapter_label": "02 Leaky Bucket",
        "visual": "yt_leaky_bucket",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "water_drip",
        "tts_text": "ស្រមៃថាប្រាក់ខែរបស់អ្នកដូចជាធុងទឹកមួយ។ រាល់ខែអ្នកខំដាក់ទឹកចូលយ៉ាងហត់នឿយ ប៉ុន្តែនៅបាតធុងមានប្រហោងតូចៗកំពុងស្រក់ទឹកចេញរាល់ម៉ោង!",
        "subtitle": "ប្រាក់ខែដូចធុងទឹក៖ ខំដងដាក់ចូលពីលើ តែរន្ធតូចៗស្រក់ចេញពីបាតធុង!",
    },
    {
        "id": "02b_bucket_pour_more",
        "voice": "sreyneang",
        "chapter_idx": 1,
        "chapter_label": "02 Leaky Bucket",
        "visual": "yt_leaky_bucket",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "receipt_zip",
        "tts_text": "មនុស្សភាគច្រើនគិតថា ដំណោះស្រាយគឺរកប្រាក់ខែថែមទៀត។ តែបើធុងនៅតែធ្លុះ ទោះដាក់ទឹកចូលច្រើនប៉ុណ្ណា ក៏លុយហូរចេញអស់ដដែល!",
        "subtitle": "បើធុងនៅតែធ្លុះ → ទោះប្រាក់ខែឡើងពី $500 ដល់ $1,000 ក៏ហូរចេញអស់ដដែល!",
    },
    {
        "id": "02c_bucket_seal",
        "voice": "sreyneang",
        "chapter_idx": 1,
        "chapter_label": "02 Leaky Bucket",
        "visual": "yt_leaky_bucket",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "plug_seal",
        "tts_text": "ផ្ទុយទៅវិញ គ្រាន់តែបិទប្រហោងតូចៗទាំងនោះឲ្យជិត កម្រិតលុយសល់ក្នុងធុងនឹងកើនឡើងភ្លាម ដោយមិនចាំបាច់ធ្វើការថែមម៉ោងទេ!",
        "subtitle": "បិទរន្ធលេចធ្លាយឲ្យជិត → លុយសល់កើនឡើងភ្លាម ដោយមិនបាច់ធ្វើការថែមម៉ោង!",
    },

    # ───────── SCENE 4: CH 2 — THE 5 MICRO-LEAKS IN CAMBODIA ─────────
    {
        "id": "03a_leak_drinks",
        "voice": "rith",
        "chapter_idx": 2,
        "chapter_label": "03 5 Micro-Leaks",
        "visual": "yt_five_micro_leaks",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "water_drip",
        "tts_text": "រន្ធលេចលុយទីមួយគឺ ភេសជ្ជៈប្រចាំថ្ងៃពីរកែវក្នុងមួយថ្ងៃ។ កាហ្វេព្រឹក និងតែគុជរសៀល សរុបប្រាំមួយដុល្លារ — មួយខែស្មើមួយរយប៉ែតសិបដុល្លារ!",
        "subtitle": "1. កាហ្វេ + តែគុជ ២ កែវ/ថ្ងៃ ($6/ថ្ងៃ) = បាត់ $180/ខែ!",
    },
    {
        "id": "03b_leak_delivery",
        "voice": "sreyneang",
        "chapter_idx": 2,
        "chapter_label": "03 5 Micro-Leaks",
        "visual": "yt_five_micro_leaks",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "receipt_zip",
        "tts_text": "ទីពីរគឺ ថ្លៃដឹកជញ្ជូនអាហារ និងអីវ៉ាន់។ ម្តងតែមួយដុល្លារកន្លះទេ តែកម្ម៉ង់ម្ភៃដងក្នុងមួយខែ បូកនឹងអាហារថែមទៀត អស់សាមសិបទៅហាសិបដុល្លារដោយអត់ដឹងខ្លួន!",
        "subtitle": "2. ថ្លៃដឹកជញ្ជូន + ទិញបន្ថែមឲ្យគ្រប់ Free Delivery = $30–$50/ខែ!",
    },
    {
        "id": "03c_leak_subs",
        "voice": "rith",
        "chapter_idx": 2,
        "chapter_label": "03 5 Micro-Leaks",
        "visual": "yt_five_micro_leaks",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "coin_drop",
        "tts_text": "ទីបីគឺ សេវាកម្មប្រចាំខែដែលកាត់លុយស្វ័យប្រវត្តិ។ អែបមើលកុន អែបកែរូប ឬហ្គេមដែលឈប់ប្រើហើយ តែភ្លេចបិទបង់លុយរាល់ខែ!",
        "subtitle": "3. Subscription កាត់កុងស្វ័យប្រវត្តិ (App កែរូប / ភាពយន្ត / ហ្គេមឈប់ប្រើ)!",
    },
    {
        "id": "03d_leak_mart",
        "voice": "sreyneang",
        "chapter_idx": 2,
        "chapter_label": "03 5 Micro-Leaks",
        "visual": "yt_five_micro_leaks",
        "focus_slot": 3,
        "gap_before": 0.26,
        "sfx": "receipt_zip",
        "tts_text": "ទីបួនគឺ ចូលម៉ាតទិញតែទឹកសុទ្ធមួយដប តែចេញមកវិញកាន់ថង់នំពីរដៃ អស់ប្រាំដុល្លារ! ហើយទីប្រាំគឺ ទិញអីវ៉ាន់អនឡាញតូចៗពេលយប់ដោយសារឃើញបញ្ចុះតម្លៃ!",
        "subtitle": "4–5. ដើរម៉ាតទិញនំតាមចិត្ត & Flash Sale អនឡាញពេលយប់ ($5–$10/លើក)!",
    },

    # ───────── SCENE 5: CH 3 — THE SCARY COMPOUND MATH ($6 -> $10,800) ─────────
    {
        "id": "04a_math_day_month",
        "voice": "sreyneang",
        "chapter_idx": 3,
        "chapter_label": "04 Compound Math",
        "visual": "yt_compound_math",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "coin_drop",
        "tts_text": "សូមមើលតួលេខគុណឡើងដ៏គួរឲ្យភ្ញាក់ផ្អើល! ប្រាំមួយដុល្លារក្នុងមួយថ្ងៃ មើលទៅតូចណាស់ តែដល់ចុងខែ វាក្លាយជាមួយរយប៉ែតសិបដុល្លារ!",
        "subtitle": "$6/ថ្ងៃ → ចុងខែ ១ ឡើងដល់ $180/ខែ!",
    },
    {
        "id": "04b_math_year",
        "voice": "rith",
        "chapter_idx": 3,
        "chapter_label": "04 Compound Math",
        "visual": "yt_compound_math",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "receipt_zip",
        "tts_text": "ហើយគុណនឹងដប់ពីរខែ ស្មើនឹងពីរពាន់មួយរយហុកសិបដុល្លារក្នុងមួយឆ្នាំ! លុយប៉ុណ្ណេះស្មើនឹងម៉ូតូថ្មីមួយគ្រឿង ឬទុនរកស៊ីតូចមួយហើយ!",
        "subtitle": "$180 × 12 ខែ = $2,160 ក្នុង ១ ឆ្នាំ! (ស្មើម៉ូតូថ្មី ឬ ទុនរកស៊ី ១!)",
    },
    {
        "id": "04c_math_5yr",
        "voice": "sreyneang",
        "chapter_idx": 3,
        "chapter_label": "04 Compound Math",
        "visual": "yt_compound_math",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "cash_chime",
        "tts_text": "បើទុកបែបនេះប្រាំឆ្នាំ លុយតូចៗដែលអ្នកមិនចាប់អារម្មណ៍ស៊ីបាត់ដល់ទៅដប់ពាន់ប្រាំបីរយដុល្លារ! លុយធំមិនមែនបាត់ដោយសាររឿងធំទេ តែបាត់ពីទម្លាប់រាល់ថ្ងៃ!",
        "subtitle": "ក្នុង 5 ឆ្នាំ = បាត់ដល់ទៅ $10,800! លុយធំបាត់ពីទម្លាប់តូចរាល់ថ្ងៃ!",
    },

    # ───────── SCENE 6: CH 4 — 3 SMART SWAPS (NOT MISERABLE CUTTING) ─────────
    {
        "id": "05a_swap_coffee",
        "voice": "sreyneang",
        "chapter_idx": 4,
        "chapter_label": "05 3 Smart Swaps",
        "visual": "yt_smart_swaps",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "plug_seal",
        "tts_text": "តែយើងមិនបាច់ឈប់ផឹកកាហ្វេរហូតវេទនាចិត្តទេ! ប្រើវិធីដោះដូរឆ្លាតវៃទាំងបី។ ទីមួយ៖ ឆុងកាហ្វេនៅផ្ទះថ្ងៃចន្ទដល់សុក្រ ទុកផឹកកាហ្វេប្រ៊េនតែចុងសប្តាហ៍ — សល់ចិតសិបដុល្លារក្នុងមួយខែ!",
        "subtitle": "ប្តូរ 1៖ ឆុងនៅផ្ទះថ្ងៃធ្វើការ • ផឹកប្រ៊េនចុងសប្តាហ៍ → សល់ $70/ខែ!",
    },
    {
        "id": "05b_swap_food",
        "voice": "rith",
        "chapter_idx": 4,
        "chapter_label": "05 3 Smart Swaps",
        "visual": "yt_smart_swaps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_drop",
        "tts_text": "ទីពីរ៖ កម្ម៉ង់អាហារជុំគ្នាជាមួយមិត្តរួមការងារដើម្បីបំបែកថ្លៃដឹក ឬដើរទិញជិតកន្លែងធ្វើការ — សល់សាមសិបដុល្លារទៀត!",
        "subtitle": "ប្តូរ 2៖ កម្ម៉ង់រួមគ្នា ឬដើរទិញក្បែរកន្លែងធ្វើការ → សល់ $30/ខែ!",
    },
    {
        "id": "05c_swap_48h",
        "voice": "sreyneang",
        "chapter_idx": 4,
        "chapter_label": "05 3 Smart Swaps",
        "visual": "yt_smart_swaps",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "cash_chime",
        "tts_text": "ហើយទីបី៖ អនុវត្តច្បាប់រង់ចាំសែសិបប្រាំបីម៉ោងមុនទិញរបស់អនឡាញ។ បើពីរថ្ងៃក្រោយលែងសូវចង់បានហើយ គឺអ្នកសល់ហាសិបដុល្លារភ្លាម!",
        "subtitle": "ប្តូរ 3៖ ច្បាប់រង់ចាំ 48 ម៉ោងមុនទិញអនឡាញ → សល់ $50+/ខែ! (សរុប $150+/ខែ)",
    },

    # ───────── SCENE 7: CH 5 — THE 3-DAY ZERO-JUDGMENT LEAK AUDIT ─────────
    {
        "id": "06a_audit_note",
        "voice": "rith",
        "chapter_idx": 5,
        "chapter_label": "06 3-Day Leak Audit",
        "visual": "yt_three_day_audit",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "ចង់ដឹងថារន្ធលេចលុយរបស់អ្នកនៅត្រង់ណាពិតប្រាកដ សូមធ្វើការត្រួតពិនិត្យត្រឹមបីថ្ងៃ! ចាប់ពីថ្ងៃស្អែក រាល់ពេលចាយក្រោមដប់ដុល្លារ កត់ទុកក្នុងទូរស័ព្ទភ្លាមៗ។",
        "subtitle": "ជំហាន 1៖ កត់ទុករាល់ការចាយក្រោម $10 ចំនួន 3 ថ្ងៃជាប់គ្នា (កុំទាន់កាត់បន្ថយ!)",
    },
    {
        "id": "06b_audit_circle",
        "voice": "sreyneang",
        "chapter_idx": 5,
        "chapter_label": "06 3-Day Leak Audit",
        "visual": "yt_three_day_audit",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "plug_seal",
        "tts_text": "យប់ថ្ងៃទីបី យកបញ្ជីនោះមកគូសរង្វង់ក្រហមលើការចាយណាដែលអ្នកចំណាយហើយ មិនបានផ្តល់សុភមង្គលពិតប្រាកដ — បិទត្រឹមតែពីរចំណុចធំបំផុតសិន!",
        "subtitle": "ជំហាន 2៖ គូសរង្វង់ការចាយ «ចាយហើយអត់សូវមានន័យ» រួចបិទតែ 2 ចំណុច!",
    },
    {
        "id": "06c_audit_auto",
        "voice": "rith",
        "chapter_idx": 5,
        "chapter_label": "06 3-Day Leak Audit",
        "visual": "yt_three_day_audit",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "cash_chime",
        "tts_text": "ហើយបើកគណនីធនាគារមើលកន្លែងកាត់លុយស្វ័យប្រវត្តិ លុបអែបណាដែលឈប់ប្រើចោលភ្លាម! គ្រាន់តែដប់នាទី អាចជួយសង្គ្រោះលុយអ្នករាប់រយដុល្លារក្នុងមួយឆ្នាំ!",
        "subtitle": "ជំហាន 3៖ ឆែក App កាត់កុងស្វ័យប្រវត្តិ & Cancel ភ្លាមៗ (10 នាទីសល់រាប់រយដុល្លារ!)",
    },

    # ───────── SCENE 8: CH 6 — THE GUILT-FREE FUN BUDGET ─────────
    {
        "id": "07a_guilt_pocket",
        "voice": "sreyneang",
        "chapter_idx": 6,
        "chapter_label": "07 Guilt-Free Fun",
        "visual": "yt_guilt_free_treat",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "coin_drop",
        "tts_text": "មូលហេតុដែលមនុស្សភាគច្រើនបរាជ័យពេលសន្សំ គឺពួកគេតឹងតែងជាមួយខ្លួនឯងពេក! សូមកំណត់កញ្ចប់លុយរីករាយប្រចាំសប្តាហ៍ ម្ភៃទៅម្ភៃប្រាំដុល្លារសម្រាប់ចាយដោយឥតស្តាយក្រោយ!",
        "subtitle": "កំណត់ «កញ្ចប់រីករាយ» $20–$25/សប្តាហ៍ — ចាយសប្បាយដោយគ្មានអារម្មណ៍ខុស!",
    },
    {
        "id": "07b_guilt_sweep",
        "voice": "rith",
        "chapter_idx": 6,
        "chapter_label": "07 Guilt-Free Fun",
        "visual": "yt_guilt_free_treat",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "cash_chime",
        "tts_text": "ហើយរាល់ល្ងាចថ្ងៃសុក្រ បើមានលុយតូចៗសល់ក្នុងកាបូប ឬកុងស្កេន សូមបាញ់វាចូលកុងសន្សំភ្លាម! អ្នកនឹងឃើញលុយធំកើតចេញពីលុយតូចៗទាំងនេះឯង!",
        "subtitle": "ល្ងាចថ្ងៃសុក្រ៖ បាញ់លុយសល់ពីកុងស្កេន ចូលកុងសន្សំភ្លាមៗ!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN LEAK-PLUGGING RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "sreyneang",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_leak_rules",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ធ្វើការត្រួតពិនិត្យលុយតូចៗបីថ្ងៃជាប់គ្នា។ ទីពីរ៖ លុបសេវាកម្មប្រចាំខែដែលឈប់ប្រើ។ ទីបី៖ រង់ចាំសែសិបប្រាំបីម៉ោងមុនទិញអនឡាញ។",
        "subtitle": "1. ត្រួតពិនិត្យ 3 ថ្ងៃ • 2. Cancel App ឈប់ប្រើ • 3. ច្បាប់រង់ចាំ 48 ម៉ោង",
    },
    {
        "id": "08b_rules_45",
        "voice": "rith",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_leak_rules",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "plug_seal",
        "tts_text": "ទីបួន៖ ប្រើវិធីដោះដូរឆ្លាតវៃ កុំកាត់បន្ថយរហូតវេទនា។ ហើយទីប្រាំ៖ ទុកកញ្ចប់ចាយសប្បាយច្បាស់លាស់ ហើយបាញ់លុយសល់ចូលកុងសន្សំរៀងរាល់សប្តាហ៍!",
        "subtitle": "4. ដោះដូរឆ្លាតវៃ (មិនបាច់រឹតត្បិតពេក) • 5. បាញ់លុយសល់ចូលកុងសន្សំរាល់សុក្រ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "rith",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_leak_rules",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "cash_chime",
        "tts_text": "ចុះអ្នកវិញ រាល់ថ្ងៃលុយតូចមួយណាដែលស៊ីលុយអ្នកច្រើនជាងគេ? ខំមិនខាងក្រោម ហើយកុំភ្លេចចុច Like និង Subscribe ដើម្បីតាមដានភាគទីប្រាំអំពីក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ជួបគ្នានៅវីដេអូក្រោយ!",
        "subtitle": "រាល់ថ្ងៃលុយតូចណាស៊ីអ្នកច្រើនជាងគេ? Comment & Subscribe តាមដានភាគ 5!",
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


def make_leak_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "water_drip":
        # Resonant water droplet bloop
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, dtype=np.float32)
        f = 580.0 + 1100.0 * (t / 0.28)
        drip = 0.40 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 14.0)
        return (drip * _env(n, 0.004, 0.05, sr)).astype(np.float32)
    if kind == "receipt_zip":
        # Crisp thermal receipt tear / scan print
        n = int(0.26 * sr)
        t = np.linspace(0, 0.26, n, dtype=np.float32)
        buzz = 0.28 * np.sin(2 * np.pi * 1680 * t) * np.exp(-t * 18.0)
        zip_noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=8) * 0.22 * np.maximum(0.0, np.sin(np.pi * t / 0.26))
        return ((buzz + zip_noise) * _env(n, 0.003, 0.04, sr)).astype(np.float32)
    if kind == "coin_drop":
        # Crisp double coin clink
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        c1 = 0.36 * np.sin(2 * np.pi * 2489.0 * t) * np.exp(-t * 16.0)
        t2 = np.maximum(0.0, t - 0.09)
        c2 = 0.30 * np.sin(2 * np.pi * 3136.0 * t2) * np.exp(-t2 * 16.0) * (t >= 0.09)
        return ((c1 + c2) * _env(n, 0.003, 0.05, sr)).astype(np.float32)
    if kind == "plug_seal":
        # Solid cork/seal thump + bright pop
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        pop = 0.38 * np.sin(2 * np.pi * (380 * np.exp(-t * 18) + 120) * t) * np.exp(-t * 12.0)
        t2 = np.maximum(0.0, t - 0.06)
        ding = 0.26 * np.sin(2 * np.pi * 987.77 * t2) * np.exp(-t2 * 9.0) * (t >= 0.06)
        return ((pop + ding) * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "cash_chime":
        # Bright Dmaj7 vault chime
        n = int(0.58 * sr)
        t = np.linspace(0, 0.58, n, dtype=np.float32)
        c1 = 0.28 * np.sin(2 * np.pi * 587.33 * t) * np.exp(-t * 5.2)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.26 * np.sin(2 * np.pi * 739.99 * t2) * np.exp(-t2 * 5.0) * (t >= 0.08)
        t3 = np.maximum(0.0, t - 0.16)
        c3 = 0.30 * np.sin(2 * np.pi * 880.00 * t3) * np.exp(-t3 * 4.5) * (t >= 0.16)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.10, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.30 * sr)
    t = np.linspace(0, 0.30, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.30 * np.maximum(0.0, np.sin(np.pi * t / 0.30)) ** 1.5).astype(np.float32)


def synth_coffee_shop_bossa(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 104 BPM Upbeat Acoustic Bossa-Nova & Coffee-Shop Pluck Groove (Dmaj7 -> Bm7 -> Em7 -> A7)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 104.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Breezy upbeat Dmaj7 -> Bm7 -> Em7 -> A7 coffee-shop progression
    chords = [
        [293.66, 369.99, 440.00, 554.37],  # Dmaj7
        [246.94, 293.66, 369.99, 440.00],  # Bm7
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [220.00, 277.18, 329.63, 392.00],  # A7
    ]
    bass_notes = [146.83, 123.47, 82.41, 110.00]
    melodies = [
        [(0.0, 739.99), (1.5, 659.25), (3.0, 587.33)],
        [(0.0, 587.33), (1.5, 554.37), (2.5, 493.88)],
        [(0.0, 493.88), (1.5, 587.33), (3.0, 659.25)],
        [(0.0, 659.25), (1.5, 554.37), (2.5, 587.33)],
    ]

    rng = np.random.default_rng(4041)
    kn = int(0.13 * sr)
    kt = np.linspace(0, 0.13, kn, dtype=np.float32)
    kick = 0.21 * np.sin(2 * np.pi * (88 * np.exp(-kt * 25) + 45) * kt) * np.exp(-kt * 19)

    wn = int(0.055 * sr)
    wt = np.linspace(0, 0.055, wn, dtype=np.float32)
    wood = (0.11 * np.sin(2 * np.pi * 780 * wt) + 0.04 * rng.standard_normal(wn).astype(np.float32)) * np.exp(-wt * 52)

    sn = int(0.028 * sr)
    st = np.linspace(0, 0.028, sn, dtype=np.float32)
    shaker = 0.032 * rng.standard_normal(sn).astype(np.float32) * np.exp(-st * 75)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm acoustic electric-piano bossa pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.04, 0.18, sr)
        for j, freq in enumerate(chord):
            tone = 0.082 * np.sin(2 * np.pi * freq * t) + 0.022 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.4)
            pan = 0.34 + 0.32 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Nylon-string bossa guitar chord syncopations (0.0, 1.5, 2.5, 3.5)
        for beat_off in (0.0, 1.5, 2.5, 3.5):
            p0 = b0 + int(round(beat_off * beat * sr))
            pl = min(n - p0, int(0.38 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            guitar = np.zeros(pl, dtype=np.float32)
            for freq in chord[:3]:
                guitar += (0.030 * np.sin(2 * np.pi * freq * tp) + 0.010 * np.sin(2 * np.pi * freq * 2.0 * tp)) * np.exp(-tp * 8.5)
            guitar *= _env(pl, 0.004, 0.06, sr)
            bgm[p0 : p0 + pl, 0] += guitar * 0.56
            bgm[p0 : p0 + pl, 1] += guitar * 0.44

        # 3. Playful warm walking bossa bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.498), (2.0, 1.0), (3.5, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.65 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.8) * _env(bl, 0.010, 0.10, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Kalimba / vibraphone top motif
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.65 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = 0.072 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 3.8) * _env(ml, 0.004, 0.09, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.44
            bgm[ms0 : ms0 + ml, 1] += mel * 0.56

        # 5. Bossa clave woodblock + soft kick + shaker
        for k_b in (0.0, 1.5, 2.0, 3.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                g = 0.9 if k_b in (0.0, 2.0) else 0.55
                bgm[ks0 : ks0 + kl, 0] += kick[:kl] * g
                bgm[ks0 : ks0 + kl, 1] += kick[:kl] * g
        for w_b in (0.0, 0.75, 1.5, 2.5, 3.25):
            ws0 = b0 + int(round(w_b * beat * sr))
            wl = min(n - ws0, wn)
            if wl > 0:
                bgm[ws0 : ws0 + wl, 0] += wood[:wl] * 0.85
                bgm[ws0 : ws0 + wl, 1] += wood[:wl] * 1.15
        for s_i in range(8):
            ss0 = b0 + int(round((s_i * 0.5) * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += shaker[:sl] * (0.65 if s_i % 2 == 0 else 0.35)
                bgm[ss0 : ss0 + sl, 1] += shaker[:sl] * (0.65 if s_i % 2 == 0 else 0.35)

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.18 / rms)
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

    total_sec = cursor + 2.5
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_leak_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_coffee_shop_bossa(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.20 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.48 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.52, 1.0).astype(np.float32)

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
        "topic": "Personal YouTube Topic 4 — លុយតូចៗដែលស៊ីលុយធំ (Plugging Hidden Micro-Leaks)",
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

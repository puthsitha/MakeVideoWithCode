"""
Personal YouTube Season 1 — Topic 6: Dual-Voice Cue-Exact Khmer VO (aba_male.wav + king_male.wav)
+ Original 100 BPM Smooth Jazzy Lo-Fi Rhodes & Upright Bass Groove + Stealth-Wealth Foley SFX (-16 LUFS)
Topic: សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន?
Outputs (inside personal/youtube/season_1/topic6/output/):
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
    "dara": ROOT_DIR / "assets/voices/stories/aba_male.wav",
    "sokha": ROOT_DIR / "assets/voices/stories/king_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "dara": OUT_DIR / "ref_dara_aba_mono.wav",
    "sokha": OUT_DIR / "ref_sokha_king_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer stealth-wealth & net-worth cues across 9 editorial scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — LOOKING RICH VS BEING RICH ILLUSION ─────────
    {
        "id": "00a_cold_flashy",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_illusion",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "cash_register",
        "tts_text": "ឃើញអ្នកខ្លះកាន់ទូរស័ព្ទសេរីចុងក្រោយ ពាក់នាឡិកាប្រ៊េនថ្លៃ និងជិះឡានទំនើប តើអ្នកធ្លាប់គិតថាគាត់ជាអ្នកមានពិតប្រាកដមែនទេ?",
        "subtitle": "កាន់ទូរស័ព្ទថ្មី នាឡិកាប្រ៊េន ជិះឡានទំនើប — តើពិតជាអ្នកមានមែនឬ?",
    },
    {
        "id": "00b_cold_stress",
        "voice": "sokha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_illusion",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "debt_thud",
        "tts_text": "ការពិតក្រោយឆាក មនុស្សជាច្រើនដែលមើលទៅឡូយឆាយខាងក្រៅ កំពុងគេងមិនលក់ដោយសារបំណុលបង់រំលស់ប្រចាំខែពេញខ្លួន!",
        "subtitle": "ក្រោយឆាក៖ មើលទៅឡូយឆាយខាងក្រៅ តែគេងមិនលក់ព្រោះបំណុលបង់រំលស់រាល់ខែ!",
    },
    {
        "id": "00c_cold_contrast",
        "voice": "sokha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_illusion",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "vault_unlock",
        "tts_text": "ផ្ទុយទៅវិញ អ្នកមានពិតប្រាកដភាគច្រើន រស់នៅសាមញ្ញបំផុត — ថ្ងៃនេះពួកយើងនឹងបកអាក្រាតភាពខុសគ្នារវាងសម្បកក្រៅ និងទ្រព្យពិត!",
        "subtitle": "អ្នកមានពិតរស់នៅសាមញ្ញបំផុត — មកមើលភាពខុសគ្នារវាងសម្បកក្រៅ & ទ្រព្យពិត!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "sokha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "chime_gold",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីប្រាំមួយ! សម្បកក្រៅអ្នកមាន ប៉ះអ្នកមានពិតប្រាកដ — ហេតុអ្វីបានជាអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន?",
        "subtitle": "ភាគទី 6៖ សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ — ហេតុអ្វីរបស់ប្រ៊េននាំឲ្យជាប់បំណុល?",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_flip",
        "tts_text": "ក្នុងមេរៀននេះ អ្នកនឹងយល់ពីភ្នំទឹកកកនៃទ្រព្យសម្បត្តិ អន្ទាក់សម្បកក្រៅទាំងបី និងរបៀបបង្កើតទ្រព្យស្ងាត់ៗរាប់ម៉ឺនដុល្លារ!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ ភ្នំទឹកកកទ្រព្យ • អន្ទាក់អួតទាំង 3 • ផែនការកសាងទ្រព្យពិត!",
    },

    # ───────── SCENE 3: CH 1 — THE NET WORTH ICEBERG ─────────
    {
        "id": "02a_iceberg_surface",
        "voice": "dara",
        "chapter_idx": 1,
        "chapter_label": "02 Net Worth Iceberg",
        "visual": "yt_iceberg_networth",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "cash_register",
        "tts_text": "លុយកាក់ប្រៀបដូចជាភ្នំទឹកកកអ៊ីចឹង! ផ្នែកខាងលើទឹកដែលភ្នែកមនុស្សគ្រប់គ្នាមើលឃើញ គឺទូរស័ព្ទថ្មី សម្លៀកបំពាក់ប្រ៊េន និងឡានស្អាត។",
        "subtitle": "លើផ្ទៃទឹក (ភ្នែកគេឃើញ)៖ ទូរស័ព្ទសេរីថ្មី របស់ប្រ៊េន និងឡានទំនើប!",
    },
    {
        "id": "02b_iceberg_debt",
        "voice": "sokha",
        "chapter_idx": 1,
        "chapter_label": "02 Net Worth Iceberg",
        "visual": "yt_iceberg_networth",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "debt_thud",
        "tts_text": "ប៉ុន្តែអ្វីដែលកំណត់ភាពមានបានពិត គឺនៅខាងក្រោមទឹក! អ្នកសម្បកក្រៅមានបំណុលកាតឥណទាន និងកម្ចីដប់ប្រាំពាន់ដុល្លារលាក់នៅខាងក្រោម!",
        "subtitle": "ក្រោមផ្ទៃទឹក (សម្បកក្រៅ)៖ លាក់បំណុលបង់រំលស់ & កម្ចី -$15,000+!",
    },
    {
        "id": "02c_iceberg_real",
        "voice": "sokha",
        "chapter_idx": 1,
        "chapter_label": "02 Net Worth Iceberg",
        "visual": "yt_iceberg_networth",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "vault_unlock",
        "tts_text": "ចំណែកអ្នកមានពិតប្រាកដ ទោះខាងលើមើលទៅសាមញ្ញ តែខាងក្រោមទឹកពោរពេញដោយប្រាក់សន្សំ ដីធ្លី ភាគហ៊ុន និងចំណូលអកម្មដ៏រឹងមាំ!",
        "subtitle": "ក្រោមផ្ទៃទឹក (អ្នកមានពិត)៖ ប្រាក់បម្រុង ទ្រព្យបង្កើតចំណូល និងសន្តិភាពផ្លូវចិត្ត!",
    },

    # ───────── SCENE 4: CH 2 — 3 STATUS SPENDING TRAPS IN CAMBODIA ─────────
    {
        "id": "03a_trap_installment",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 3 Status Traps",
        "visual": "yt_three_status_traps",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "debt_thud",
        "tts_text": "ហេតុអ្វីមនុស្សជាប់អន្ទាក់សម្បកក្រៅ? អន្ទាក់ទីមួយ៖ ទិញទូរស័ព្ទ ឬ ឡានតាមការបង់រំលស់ការប្រាក់ខ្ពស់ ដើម្បីឲ្យមើលទៅទំនើបដូចគេ!",
        "subtitle": "អន្ទាក់ #1៖ បង់រំលស់របស់ធ្លាក់ថ្លៃការប្រាក់ខ្ពស់ ដើម្បីមើលទៅឡូយដូចគេ!",
    },
    {
        "id": "03b_trap_inflation",
        "voice": "sokha",
        "chapter_idx": 2,
        "chapter_label": "03 3 Status Traps",
        "visual": "yt_three_status_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_flip",
        "tts_text": "អន្ទាក់ទីពីរ៖ ពេលឡើងប្រាក់ខែម្ដងៗ ដំឡើងរបៀបចាយភ្លាម! ប្ដូរផ្ទះជួលថ្លៃជាងមុន ប្ដូរហាងកាហ្វេថ្លៃជាងមុន ចុងក្រោយសល់សូន្យដដែល!",
        "subtitle": "អន្ទាក់ #2៖ ឡើងប្រាក់ខែភ្លាម ដំឡើងការចាយតាមភ្លាម → ចុងខែនៅសល់ $0 ដដែល!",
    },
    {
        "id": "03c_trap_strangers",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 3 Status Traps",
        "visual": "yt_three_status_traps",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "chime_gold",
        "tts_text": "និងអន្ទាក់ទីបី៖ ចំណាយលុយដែលរកបានដោយលំបាក ដើម្បីបង្អួតមនុស្សមិនស្គាល់មុខ — ដែលគេចាប់អារម្មណ៍តែប្រាំនាទី រួចភ្លេចបាត់!",
        "subtitle": "អន្ទាក់ #3៖ ចាយលុយញើសឈាមបង្អួតអ្នកដទៃ ដែលគេមើលតែ 5 នាទីរួចភ្លេចបាត់!",
    },

    # ───────── SCENE 5: CH 3 — THE 10-YEAR NET WORTH DIVERGENCE ─────────
    {
        "id": "04a_div_same_salary",
        "voice": "sokha",
        "chapter_idx": 3,
        "chapter_label": "04 10-Year Math",
        "visual": "yt_ten_year_divergence",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "សាកមើលគណិតវិទ្យាពិត! សន្មត់មនុស្សពីរនាក់រកបានប្រាក់ខែមួយពាន់ដុល្លារដូចគ្នា តែដើរផ្លូវផ្ទុយគ្នារយៈពេលដប់ឆ្នាំ!",
        "subtitle": "មនុស្ស 2 នាក់ប្រាក់ខែ $1,000/ខែ ដូចគ្នា តែដើរផ្លូវផ្ទុយគ្នារយៈពេល 10 ឆ្នាំ!",
    },
    {
        "id": "04b_div_flashy_path",
        "voice": "dara",
        "chapter_idx": 3,
        "chapter_label": "04 10-Year Math",
        "visual": "yt_ten_year_divergence",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "debt_thud",
        "tts_text": "អ្នកទីមួយចាយបង្អួត និងបង់រំលស់គ្រប់សព្វ — ដប់ឆ្នាំក្រោយ គាត់មានតែរបស់ចាស់ហួសសម័យ និងបំណុលជាប់ខ្លួន!",
        "subtitle": "អ្នកទី 1 (អួត & បង់រំលស់)៖ 10 ឆ្នាំក្រោយ សល់តែរបស់ហួសសម័យ & បំណុល!",
    },
    {
        "id": "04c_div_quiet_path",
        "voice": "sokha",
        "chapter_idx": 3,
        "chapter_label": "04 10-Year Math",
        "visual": "yt_ten_year_divergence",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "chart_rise",
        "tts_text": "ឯអ្នកទីពីររស់នៅសាមញ្ញ សន្សំ និងវិនិយោគបីរយហាសិបដុល្លាររាល់ខែ — ដប់ឆ្នាំក្រោយ គាត់មានទ្រព្យជាងហុកសិបពាន់ដុល្លារ!",
        "subtitle": "អ្នកទី 2 (រស់សាមញ្ញ + សន្សំ $350/ខែ)៖ 10 ឆ្នាំក្រោយ មានទ្រព្យជាង $60,000+!",
    },

    # ───────── SCENE 6: CH 4 — 4 QUIET TRAITS OF TRULY RICH PEOPLE ─────────
    {
        "id": "05a_trait_assets",
        "voice": "sokha",
        "chapter_idx": 4,
        "chapter_label": "05 Stealth Wealth Habits",
        "visual": "yt_stealth_wealth_habits",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "vault_unlock",
        "tts_text": "តើអ្នកមានពិតប្រាកដមានទម្លាប់ស្ងាត់ៗអ្វីខ្លះ? ទីមួយ៖ ទិញទ្រព្យសកម្មដែលផលិតលុយមុន មុននឹងទិញរបស់ប្រើប្រាស់បង្អួតគេ! ទីពីរ៖ ទិញគុណភាព និងភាពធន់ មិនមែនទិញឡូហ្គោធំៗទេ!",
        "subtitle": "លក្ខណៈ #1–2៖ ទិញទ្រព្យបង្កើតចំណូលមុនសម្ភារៈ • រើសគុណភាព មិនមែនឡូហ្គោ!",
    },
    {
        "id": "05b_trait_cushion",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 Stealth Wealth Habits",
        "visual": "yt_stealth_wealth_habits",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "chime_gold",
        "tts_text": "ទីបី៖ ពួកគាត់តែងតែមានប្រាក់បម្រុងបន្ទាន់គ្រប់ប្រាំមួយខែជានិច្ច ដូច្នេះទោះសេដ្ឋកិច្ចប្រែប្រួល ក៏គ្រួសារមិនភ័យស្លន់ស្លោដែរ!",
        "subtitle": "លក្ខណៈ #3៖ មានមូលនិធិបម្រុងបន្ទាន់ 6 ខែ → ជួបវិបត្តិក៏នៅស្ងប់ចិត្ត!",
    },
    {
        "id": "05c_trait_peace",
        "voice": "sokha",
        "chapter_idx": 4,
        "chapter_label": "05 Stealth Wealth Habits",
        "visual": "yt_stealth_wealth_habits",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "vault_unlock",
        "tts_text": "និងទីបួន៖ អ្នកមានពិតឲ្យតម្លៃលើពេលវេលា សុខភាព និងសន្តិភាពផ្លូវចិត្ត ជាងសំឡេងទះដៃសរសើរលើបណ្តាញសង្គម!",
        "subtitle": "លក្ខណៈ #4៖ ឲ្យតម្លៃពេលវេលា & សន្តិភាពផ្លូវចិត្ត ជាងពាក្យសរសើរអនឡាញ!",
    },

    # ───────── SCENE 7: CH 5 — 3 SWAPS FROM LOOKING RICH TO BEING RICH ─────────
    {
        "id": "06a_swap_cash",
        "voice": "dara",
        "chapter_idx": 5,
        "chapter_label": "06 3 Wealth Swaps",
        "visual": "yt_asset_swap_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "cash_register",
        "tts_text": "របៀបប្តូរខ្លួនពីសម្បកក្រៅទៅជាអ្នកមានពិត មានបីជំហានងាយៗ! ទីមួយ៖ របស់ហ៊ឺហាបើទិញអត់បានដោយលុយសុទ្ធទេ កុំបង់រំលស់!",
        "subtitle": "ជំហាន #1៖ ច្បាប់លុយសុទ្ធ — បើគ្មានលុយសុទ្ធទិញរបស់ហ៊ឺហា កុំបង់រំលស់!",
    },
    {
        "id": "06b_swap_payself",
        "voice": "sokha",
        "chapter_idx": 5,
        "chapter_label": "06 3 Wealth Swaps",
        "visual": "yt_asset_swap_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "vault_unlock",
        "tts_text": "ទីពីរ៖ ពេលបើកប្រាក់ខែភ្លាម បាញ់លុយសន្សំចូលកុងអនាគតមុនគេ — ទុកឲ្យខ្លួនឯងមានសល់ មុននឹងចាយឲ្យម្ចាស់ហាង!",
        "subtitle": "ជំហាន #2៖ Pay Yourself First — កាត់លុយសន្សំទុកមុននឹងចាយ!",
    },
    {
        "id": "06c_swap_assets",
        "voice": "dara",
        "chapter_idx": 5,
        "chapter_label": "06 3 Wealth Swaps",
        "visual": "yt_asset_swap_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "chart_rise",
        "tts_text": "និងទីបី៖ បង្វែរលុយដែលសន្សំបាន ទៅសាងមូលនិធិបម្រុងបន្ទាន់ និងទ្រព្យបង្កើតចំណូល ឲ្យលុយធ្វើការជំនួសអ្នក!",
        "subtitle": "ជំហាន #3៖ កសាងមូលនិធិបម្រុង + ទ្រព្យបង្កើតចំណូលឲ្យលុយធ្វើការ!",
    },

    # ───────── SCENE 8: CH 6 — THE REAL FREEDOM TEST ─────────
    {
        "id": "07a_test_question",
        "voice": "sokha",
        "chapter_idx": 6,
        "chapter_label": "07 Freedom Test",
        "visual": "yt_true_freedom_test",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "chime_gold",
        "tts_text": "សំណួរវាស់ភាពមានបានពិតប្រាកដ មិនមែនសួរថា «ថ្ងៃនេះអ្នកអាចចាយបង្អួតបានប៉ុន្មានទេ?» — តែគឺ «បើស្អែកឈប់ធ្វើការ តើអ្នករស់បានប៉ុន្មានខែ?»",
        "subtitle": "សំណួរវាស់ទ្រព្យពិត៖ បើស្អែកឈប់ធ្វើការ តើអ្នករស់ដោយស្ងប់ចិត្តបានប៉ុន្មានខែ?",
    },
    {
        "id": "07b_test_flexibility",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Freedom Test",
        "visual": "yt_true_freedom_test",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "vault_unlock",
        "tts_text": "ភាពមានបានពិតប្រាកដ គឺសេរីភាពក្នុងការជ្រើសរើស! សេរីភាពដើរចេញពីការងារពុលអារម្មណ៍ និងសេរីភាពមើលថែឪពុកម្ដាយពេលឈឺ!",
        "subtitle": "ទ្រព្យពិត = សេរីភាពជ្រើសរើស និងកម្លាំងការពារគ្រួសារពេលចាំបាច់!",
    },
    {
        "id": "07c_test_quiet",
        "voice": "sokha",
        "chapter_idx": 6,
        "chapter_label": "07 Freedom Test",
        "visual": "yt_true_freedom_test",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "chart_rise",
        "tts_text": "ទ្រព្យសម្បត្តិដែលពិតជាជួយអ្នកបាន គឺលុយដែលអ្នកមិនបានចាយចោលដើម្បីអួតគេ — តែជាលុយដែលកំពុងស្ងាត់ៗការពារអនាគតអ្នក!",
        "subtitle": "ទ្រព្យពិត = លុយដែលអ្នកមិនចាយអួតគេ តែកំពុងការពារអនាគតអ្នកស្ងាត់ៗ!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "sokha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Wealth Rules",
        "visual": "yt_five_wealth_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ កុំបង់រំលស់របស់ហ៊ឺហាដើម្បីមុខមាត់។ ទីពីរ៖ ពេលឡើងប្រាក់ខែ រក្សាការចាយឲ្យសាមញ្ញ។ ទីបី៖ បាញ់លុយសន្សំចូលកុងមុនពេលចាយ!",
        "subtitle": "1. កុំបង់រំលស់របស់ហ៊ឺហា • 2. ឡើងប្រាក់ខែ កុំដំឡើងចាយ • 3. សន្សំមុនចាយ",
    },
    {
        "id": "08b_rules_45",
        "voice": "dara",
        "chapter_idx": 7,
        "chapter_label": "08 5 Wealth Rules",
        "visual": "yt_five_wealth_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "vault_unlock",
        "tts_text": "ទីបួន៖ កសាងមូលនិធិបម្រុងប្រាំមួយខែ និងទ្រព្យបង្កើតចំណូល។ ហើយទីប្រាំ៖ វាស់ភាពជោគជ័យដោយសេរីភាពផ្លូវចិត្ត មិនមែនឡូហ្គោលើអាវទេ!",
        "subtitle": "4. មូលនិធិបម្រុង 6 ខែ + ទ្រព្យចំណូល • 5. វាស់ភាពជោគជ័យដោយសេរីភាព!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "sokha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Wealth Rules",
        "visual": "yt_five_wealth_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "chime_gold",
        "tts_text": "តើអ្នកជ្រើសរើសមើលទៅមានតែមួយភ្លែត ឬ មានពិតប្រាកដពេញមួយជីវិត? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីប្រាំពីរ៖ កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ!",
        "subtitle": "មើលទៅមាន ឬ មានពិតប្រាកដ? Comment & Subscribe តាមដានភាគទី 7!",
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


def make_wealth_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "cash_register":
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        c1 = 0.28 * np.sin(2 * np.pi * 1567.98 * t) * np.exp(-t * 15.0)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.30 * np.sin(2 * np.pi * 2093.00 * t2) * np.exp(-t2 * 14.0) * (t >= 0.08)
        return ((c1 + c2) * _env(n, 0.003, 0.05, sr)).astype(np.float32)
    if kind == "debt_thud":
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        thud = 0.40 * np.sin(2 * np.pi * (140 * np.exp(-t * 16) + 52) * t) * np.exp(-t * 12.0)
        return (thud * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "vault_unlock":
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        bolt = 0.28 * np.sin(2 * np.pi * 440.0 * t) * np.exp(-t * 18.0)
        t2 = np.maximum(0.0, t - 0.10)
        bell = 0.30 * np.sin(2 * np.pi * 1046.50 * t2) * np.exp(-t2 * 8.0) * (t >= 0.10)
        return ((bolt + bell) * _env(n, 0.004, 0.07, sr)).astype(np.float32)
    if kind == "chart_rise":
        n = int(0.46 * sr)
        t = np.linspace(0, 0.46, n, dtype=np.float32)
        f = 392.0 + 420.0 * (t / 0.46)
        swoosh = 0.28 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 4.5)
        return (swoosh * _env(n, 0.006, 0.08, sr)).astype(np.float32)
    if kind == "chime_gold":
        n = int(0.56 * sr)
        t = np.linspace(0, 0.56, n, dtype=np.float32)
        c1 = 0.24 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 5.2)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.24 * np.sin(2 * np.pi * 622.25 * t2) * np.exp(-t2 * 5.0) * (t >= 0.08)
        t3 = np.maximum(0.0, t - 0.16)
        c3 = 0.28 * np.sin(2 * np.pi * 783.99 * t3) * np.exp(-t3 * 4.4) * (t >= 0.16)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.10, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.30 * sr)
    t = np.linspace(0, 0.30, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.30)) ** 1.5).astype(np.float32)


def synth_lofi_rhodes_jazz(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 100 BPM Smooth Jazzy Lo-Fi Rhodes & Upright Bass Groove (Cm9 -> Abmaj7 -> Fm9 -> G7alt)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 100.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [261.63, 311.13, 392.00, 466.16, 587.33],  # Cm9
        [207.65, 261.63, 311.13, 392.00],          # Abmaj7
        [174.61, 207.65, 261.63, 311.13, 392.00],  # Fm9
        [196.00, 246.94, 349.23, 415.30],          # G7b9
    ]
    bass_notes = [130.81, 103.83, 87.31, 98.00]
    rhodes_licks = [
        [(0.0, 587.33), (1.5, 466.16), (3.0, 392.00)],
        [(0.0, 392.00), (1.5, 349.23), (2.5, 311.13)],
        [(0.0, 311.13), (1.5, 392.00), (3.0, 466.16)],
        [(0.0, 415.30), (1.5, 392.00), (2.5, 349.23)],
    ]

    rng = np.random.default_rng(6061)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    kick = 0.20 * np.sin(2 * np.pi * (82 * np.exp(-kt * 24) + 44) * kt) * np.exp(-kt * 18)

    sn = int(0.06 * sr)
    st = np.linspace(0, 0.06, sn, dtype=np.float32)
    rim = (0.08 * np.sin(2 * np.pi * 640 * st) + 0.04 * rng.standard_normal(sn).astype(np.float32)) * np.exp(-st * 55)

    hn = int(0.025 * sr)
    ht = np.linspace(0, 0.025, hn, dtype=np.float32)
    hat = 0.024 * rng.standard_normal(hn).astype(np.float32) * np.exp(-ht * 85)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Smooth Rhodes Electric Piano chord pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.05, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.072 * np.sin(2 * np.pi * freq * t) + 0.020 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.6)
            pan = 0.35 + 0.30 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Upright walking bass groove
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.0, 1.0), (2.0, 1.498), (3.0, 1.189)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.60 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 3.0) * _env(bl, 0.012, 0.10, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 3. Rhodes jazz top-line motif
        for step_b, mf in rhodes_licks[b % len(rhodes_licks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.70 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (0.068 * np.sin(2 * np.pi * mf * tm) + 0.018 * np.sin(2 * np.pi * mf * 3.0 * tm) * np.exp(-tm * 9.0)) * np.exp(-tm * 3.6) * _env(ml, 0.005, 0.09, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.42
            bgm[ms0 : ms0 + ml, 1] += mel * 0.58

        # 4. Lo-Fi crisp kick, cross-stick rimshot & swung hat
        for k_b in (0.0, 1.75, 2.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for r_b in (1.0, 3.0):
            rs0 = b0 + int(round(r_b * beat * sr))
            rl = min(n - rs0, sn)
            if rl > 0:
                bgm[rs0 : rs0 + rl, 0] += rim[:rl] * 0.90
                bgm[rs0 : rs0 + rl, 1] += rim[:rl] * 1.10
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5 + (0.06 if h_i % 2 == 1 else 0.0)) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * (0.75 if h_i % 2 == 0 else 0.45)
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * (0.75 if h_i % 2 == 0 else 0.45)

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

        sfx = make_wealth_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_lofi_rhodes_jazz(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 6 — សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! (Looking Rich vs. Being Rich)",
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

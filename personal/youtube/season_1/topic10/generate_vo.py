"""
Personal YouTube Season 1 — Topic 10 (FINALE): Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + mom_female_old.wav)
+ Original 78 BPM Nostalgic Felt Piano & Soft Cello Ballad + Home-Light Foley SFX (-16 LUFS)
Topic: ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ (Season 1 Finale)
Outputs (inside personal/youtube/season_1/topic10/output/):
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
    "son": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "mom": ROOT_DIR / "assets/voices/stories/mom_female_old.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "son": OUT_DIR / "ref_son_chavchet_mono.wav",
    "mom": OUT_DIR / "ref_mom_female_old_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 deeply heartfelt Khmer cues across 9 editorial scenes (Season 1 Finale)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — "I'M FINE, MOM" ─────────
    {
        "id": "00a_cold_call",
        "voice": "mom",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_call",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "phone_tone",
        "tts_text": "អាឡូកូន! ហូបបាយហើយឬនៅកូន? នៅទីក្រុងធ្វើការហត់ទេ? បើអត់ស្រួលខ្លួន កុំភ្លេចលេបថ្នាំណាកូន...",
        "subtitle": "ម៉ែ៖ «អាឡូកូន! ហូបបាយហើយឬនៅ? ធ្វើការហត់ទេកូន?»",
    },
    {
        "id": "00b_cold_mask",
        "voice": "son",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_call",
        "focus_slot": 1,
        "gap_before": 0.32,
        "sfx": "soft_breath",
        "tts_text": "កូនសុខសប្បាយទេម៉ែ! ហូបបាយឆ្អែតហើយ! តែដាក់ទូរស័ព្ទចុះភ្លាម សម្លឹងមើលចានមីកញ្ចប់ត្រជាក់ក្នុងបន្ទប់ជួលស្ងាត់ៗ!",
        "subtitle": "កូន៖ «កូនសុខសប្បាយទេម៉ែ!» — ដាក់ទូរស័ព្ទចុះ សម្លឹងមីកញ្ចប់ស្ងាត់ៗ...",
    },
    {
        "id": "00c_cold_truth",
        "voice": "son",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_call",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "មនុស្សជាច្រើនធ្វើការឆ្ងាយផ្ទះ សុខចិត្តលាក់ទុក្ខលំបាកទាំងអស់ កុំឲ្យអ្នកផ្ទះបារម្ភ — នេះជាទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!",
        "subtitle": "លាក់ទុក្ខលំបាកទាំងអស់ កុំឲ្យអ្នកផ្ទះបារម្ភ = ទម្ងន់ស្ងាត់ៗ!",
    },

    # ───────── SCENE 2: SEASON 1 FINALE TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "son",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "gentle_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគបញ្ចប់រដូវកាលទីមួយ ភាគទីដប់! ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ — រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ!",
        "subtitle": "ភាគទី 10 (Season 1 Finale)៖ ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "mom",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "heart_swell",
        "tts_text": "វីដេអូនេះផ្ញើជូនកូនៗគ្រប់រូបដែលខំប្រឹងតស៊ូឆ្ងាយផ្ទះ និងឪពុកម្ដាយគ្រប់រូបដែលតែងតែរង់ចាំនៅឯស្រុកកំណើត!",
        "subtitle": "ផ្ញើជូនកូនៗអ្នកតស៊ូឆ្ងាយផ្ទះ & អ្នកផ្ទះដែលតែងរង់ចាំដោយក្តីស្រឡាញ់!",
    },

    # ───────── SCENE 3: CH 1 — ON THE PHONE VS REAL LIFE ─────────
    {
        "id": "02a_mask_phone",
        "voice": "son",
        "chapter_idx": 1,
        "chapter_label": "02 Phone vs Reality",
        "visual": "yt_phone_vs_truth",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "phone_tone",
        "tts_text": "នៅលើទូរស័ព្ទ យើងតែងតែប្រើពាក្យខ្លីៗថា «កូនមិនអីទេ កូនមានលុយចាយគ្រប់គ្រាន់ ការងារស្រួលទេម៉ែ»!",
        "subtitle": "លើទូរស័ព្ទ៖ «កូនមិនអីទេ! កូនមានលុយគ្រប់គ្រាន់ ការងារស្រួលទេ!»",
    },
    {
        "id": "02b_mask_real",
        "voice": "son",
        "chapter_idx": 1,
        "chapter_label": "02 Phone vs Reality",
        "visual": "yt_phone_vs_truth",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_breath",
        "tts_text": "តែការពិតក្រោយទូរស័ព្ទ គឺការធ្វើការថែមម៉ោងដល់យប់ជ្រៅ ការឈឺថ្កាត់តែម្នាក់ឯង និងការសន្សំគ្រប់រៀលដើម្បីផ្ញើទៅផ្ទះ!",
        "subtitle": "ការពិតក្រោយអេក្រង់៖ ធ្វើការយប់ជ្រៅ • ឈឺតែម្នាក់ឯង • សន្សំផ្ញើផ្ទះ!",
    },
    {
        "id": "02c_mask_love",
        "voice": "mom",
        "chapter_idx": 1,
        "chapter_label": "02 Phone vs Reality",
        "visual": "yt_phone_vs_truth",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ប៉ុន្តែកូនដឹងទេ... ការកុហកដោយក្តីស្រឡាញ់នេះ ម៉ែស្ដាប់សំឡេងកូនក៏ម៉ែអាចដឹងដែរ ថាកូនកំពុងហត់!",
        "subtitle": "ម៉ែ៖ «គ្រាន់តែស្ដាប់សំឡេងកូន ក៏ម៉ែដឹងដែរ ថាកូនកំពុងហត់!»",
    },

    # ───────── SCENE 4: CH 2 — 3 SILENT WEIGHTS FAR FROM HOME ─────────
    {
        "id": "03a_wt_lonely",
        "voice": "son",
        "chapter_idx": 2,
        "chapter_label": "03 3 Silent Weights",
        "visual": "yt_three_silent_weights",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "ទម្ងន់ទីមួយគឺ ភាពឯកាពេលឈឺ! គ្រុនក្តៅម្នាក់ឯងក្នុងបន្ទប់ជួល គ្មានអ្នកណាចម្អិនបបរក្តៅៗ ឬ ដាក់កន្សែងលើថ្ងាសទេ!",
        "subtitle": "ទម្ងន់ #1៖ ឈឺតែម្នាក់ឯង គ្មានអ្នកមើលថែដូចនៅផ្ទះ!",
    },
    {
        "id": "03b_wt_duty",
        "voice": "son",
        "chapter_idx": 2,
        "chapter_label": "03 3 Silent Weights",
        "visual": "yt_three_silent_weights",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_breath",
        "tts_text": "ទីពីរ៖ សម្ពាធរ៉ាប់រងគ្រួសារ! ប្រាក់ខែចេញភ្លាម ត្រូវបែងចែកផ្ញើផ្ទះ ថ្លៃរៀនប្អូន មុននឹងហ៊ានទិញអ្វីឲ្យខ្លួនឯង!",
        "subtitle": "ទម្ងន់ #2៖ រ៉ាប់រងគ្រួសារមុន ទើបហ៊ានគិតពីខ្លួនឯងក្រោយ!",
    },
    {
        "id": "03c_wt_miss",
        "voice": "son",
        "chapter_idx": 2,
        "chapter_label": "03 3 Silent Weights",
        "visual": "yt_three_silent_weights",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "gentle_chime",
        "tts_text": "និងទីបី៖ អារម្មណ៍ស្តាយក្រោយដែលមិនបាននៅក្បែរឪពុកម្ដាយគ្រប់ពេល ព្រោះរវល់រកប្រាក់ដើម្បីឲ្យអ្នកផ្ទះបានស្រួល!",
        "subtitle": "ទម្ងន់ #3៖ ខំរកប្រាក់ដើម្បីផ្ទះ តែបាត់ឱកាសនៅក្បែរម៉ែប៉ា!",
    },

    # ───────── SCENE 5: CH 3 — WHERE THE PAYCHECK ACTUALLY GOES ─────────
    {
        "id": "04a_pay_home",
        "voice": "son",
        "chapter_idx": 3,
        "chapter_label": "04 Heartfelt Budget",
        "visual": "yt_paycheck_split",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "ពេលប្រាក់ខែចូល ចំណែកធំបំផុត ត្រូវបានវេរផ្ញើទៅផ្ទះភ្លាមៗ — ព្រោះស្នាមញញឹមម៉ែប៉ា គឺជាកម្លាំងចិត្តធំបំផុត!",
        "subtitle": "ផ្ញើទៅផ្ទះ (40%)៖ ស្នាមញញឹមអ្នកផ្ទះ = កម្លាំងចិត្តធំបំផុត!",
    },
    {
        "id": "04b_pay_survive",
        "voice": "son",
        "chapter_idx": 3,
        "chapter_label": "04 Heartfelt Budget",
        "visual": "yt_paycheck_split",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_breath",
        "tts_text": "សល់ប៉ុន្មាន គឺបង់ថ្លៃបន្ទប់ជួល ទឹកភ្លើង ហូបចុកសាមញ្ញ... ពេលខ្លះដល់ចុងខែ សល់សម្រាប់ខ្លួនឯងតិចបំផុត!",
        "subtitle": "ថ្លៃបន្ទប់ & រស់នៅ (45%) • សល់សម្រាប់ខ្លួនឯងតិចបំផុត (15%)!",
    },
    {
        "id": "04c_pay_self",
        "voice": "mom",
        "chapter_idx": 3,
        "chapter_label": "04 Heartfelt Budget",
        "visual": "yt_paycheck_split",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "កូនអើយ! ម៉ែចង់ឲ្យកូនទុកលុយមើលថែសុខភាព និងអនាគតខ្លួនឯងផង! កូនហូបឲ្យឆ្អែត គេងឲ្យលក់ ទើបម៉ែសប្បាយចិត្ត!",
        "subtitle": "ម៉ែ៖ «កូនហូបឲ្យឆ្អែត មើលថែសុខភាពផង ទើបម៉ែសប្បាយចិត្ត!»",
    },

    # ───────── SCENE 6: CH 4 — WHAT MOM REALLY WAITS FOR ─────────
    {
        "id": "05a_mom_wait",
        "voice": "mom",
        "chapter_idx": 4,
        "chapter_label": "05 What Home Wants",
        "visual": "yt_mothers_waiting",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "gentle_chime",
        "tts_text": "ម៉ែមិនដែលរង់ចាំទ្រព្យសម្បត្តិធំដុំពីកូនទេ! អ្វីដែលម៉ែរង់ចាំរាល់សប្តាហ៍ គឺសំឡេងទូរស័ព្ទកូនតេមកលេងតែប្រាំនាទីប៉ុណ្ណោះ!",
        "subtitle": "ម៉ែមិនរង់ចាំទ្រព្យធំទេ — រង់ចាំតែសំឡេងកូនតេមក 5 នាទី!",
    },
    {
        "id": "05b_mom_health",
        "voice": "mom",
        "chapter_idx": 4,
        "chapter_label": "05 What Home Wants",
        "visual": "yt_mothers_waiting",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_swell",
        "tts_text": "បើកូនជួបរឿងតានតឹង បរាជ័យ ឬ ហត់នឿយ កុំលាក់ម្នាក់ឯង... ផ្ទះនេះតែងតែបើកទ្វារចាំកូនត្រឡប់មកសម្រាកជានិច្ច!",
        "subtitle": "ផ្ទះនេះតែងបើកទ្វារចាំកូនត្រឡប់មកសម្រាកជានិច្ច!",
    },
    {
        "id": "05c_mom_hug",
        "voice": "son",
        "chapter_idx": 4,
        "chapter_label": "05 What Home Wants",
        "visual": "yt_mothers_waiting",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ពេលខ្លះ ការតេទៅផ្ទះដោយមិនចាំបាច់មានលុយច្រើន គឺជាកាដូដ៏មានតម្លៃបំផុតដែលយើងអាចជូនអ្នកផ្ទះបាន!",
        "subtitle": "ការតេទៅផ្ទះដោយក្តីនឹក = កាដូដ៏មានតម្លៃបំផុត!",
    },

    # ───────── SCENE 7: CH 5 — 3-STEP BALANCE MATRIX ─────────
    {
        "id": "06a_bal_call",
        "voice": "son",
        "chapter_idx": 5,
        "chapter_label": "06 3 Balance Habits",
        "visual": "yt_care_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "phone_tone",
        "tts_text": "ដើម្បីឲ្យទម្ងន់ស្រាលជាងមុន សាកអនុវត្តបីយ៉ាង! ទីមួយ៖ កុំផ្ញើតែលុយ — ចំណាយពេលតេនិយាយលេងប្រាំនាទីរាល់សប្តាហ៍!",
        "subtitle": "ជំហាន #1៖ កុំផ្ញើតែលុយ → តេនិយាយលេង 5 នាទីរាល់សប្តាហ៍!",
    },
    {
        "id": "06b_bal_open",
        "voice": "mom",
        "chapter_idx": 5,
        "chapter_label": "06 3 Balance Habits",
        "visual": "yt_care_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "gentle_chime",
        "tts_text": "ទីពីរ៖ កុំលាក់ទុក្ខលំបាកគ្រប់យ៉ាង! ចែករំលែកតាមសម្រួល ដើម្បីឲ្យបេះដូងទាំងសងខាងបានជិតគ្នា!",
        "subtitle": "ជំហាន #2៖ កុំលាក់ទុក្ខគ្រប់យ៉ាង → ចែករំលែកដោយបើកចិត្ត!",
    },
    {
        "id": "06c_bal_self",
        "voice": "son",
        "chapter_idx": 5,
        "chapter_label": "06 3 Balance Habits",
        "visual": "yt_care_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "heart_swell",
        "tts_text": "និងទីបី៖ មើលថែខ្លួនឯងផង! ទាល់តែកូនរឹងមាំ មានសុខភាពល្អ និងមានលុយបម្រុង ទើបកូនមើលថែគ្រួសារបានយូរអង្វែង!",
        "subtitle": "ជំហាន #3៖ មើលថែខ្លួនឯងផង → ទើបមើលថែផ្ទះបានយូរ!",
    },

    # ───────── SCENE 8: CH 6 — PROUD OF YOUR JOURNEY ─────────
    {
        "id": "07a_grat_proud",
        "voice": "son",
        "chapter_idx": 6,
        "chapter_label": "07 You Are Strong",
        "visual": "yt_seasons_of_gratitude",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "warm_chord",
        "tts_text": "បើអ្នកកំពុងមើលវីដេអូនេះពីបន្ទប់ជួលតូចមួយ សូមដឹងថាអ្នកកំពុងធ្វើបានល្អណាស់ហើយ — ក្តីក្លាហានរបស់អ្នកមិនអត់ប្រយោជន៍ទេ!",
        "subtitle": "អ្នកកំពុងធ្វើបានល្អណាស់ហើយ — ក្តីក្លាហានអ្នកមិនអត់ប្រយោជន៍ទេ!",
    },
    {
        "id": "07b_grat_time",
        "voice": "mom",
        "chapter_idx": 6,
        "chapter_label": "07 You Are Strong",
        "visual": "yt_seasons_of_gratitude",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "gentle_chime",
        "tts_text": "មិនយូរទេ ញើសឈាមកូននឹងប្រែជាផ្លែផ្កា... ម៉ែតែងតែមានមោទនភាពចំពោះកូនគ្រប់ដង្ហើម!",
        "subtitle": "ម៉ែ៖ «ម៉ែតែងតែមានមោទនភាពចំពោះកូនគ្រប់ដង្ហើម!»",
    },
    {
        "id": "07c_grat_home",
        "voice": "son",
        "chapter_idx": 6,
        "chapter_label": "07 You Are Strong",
        "visual": "yt_seasons_of_gratitude",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "heart_swell",
        "tts_text": "យប់នេះ កុំភ្លេចផ្ញើសារ ឬ តេទៅប្រាប់ម៉ែប៉ាថា «កូនស្រឡាញ់ម៉ែប៉ា និងនឹកអ្នកផ្ទះណាស់»!",
        "subtitle": "យប់នេះ តេប្រាប់អ្នកផ្ទះថា៖ «កូនស្រឡាញ់ម៉ែប៉ា & នឹកផ្ទះណាស់!»",
    },

    # ───────── SCENE 9: SEASON 1 FINALE — 5 PROMISES & SEASON 2 TEASER ─────────
    {
        "id": "08a_fin_123",
        "voice": "son",
        "chapter_idx": 7,
        "chapter_label": "08 Season 1 Finale",
        "visual": "yt_five_promises_finale",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ពាក្យសន្យាទាំងប្រាំនេះទុក! ទីមួយ៖ តេទៅផ្ទះរាល់សប្តាហ៍។ ទីពីរ៖ មើលថែសុខភាពខ្លួនឯង។ ទីបី៖ សន្សំប្រាក់បម្រុងឲ្យបាន!",
        "subtitle": "1. តេផ្ទះរាល់សប្តាហ៍ • 2. មើលថែសុខភាព • 3. សន្សំប្រាក់បម្រុង!",
    },
    {
        "id": "08b_fin_45",
        "voice": "mom",
        "chapter_idx": 7,
        "chapter_label": "08 Season 1 Finale",
        "visual": "yt_five_promises_finale",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_swell",
        "tts_text": "ទីបួន៖ កុំខ្លាចប្រាប់អ្នកផ្ទះពេលកូនហត់។ ហើយទីប្រាំ៖ កុំភ្លេចត្រឡប់មកឱបម៉ែប៉ាពេលមានឱកាសណាកូន!",
        "subtitle": "4. កុំលាក់ទុក្ខពេលហត់ • 5. ត្រឡប់មកឱបម៉ែប៉ាពេលមានឱកាស!",
    },
    {
        "id": "08c_fin_cta",
        "voice": "son",
        "chapter_idx": 7,
        "chapter_label": "08 Season 1 Finale",
        "visual": "yt_five_promises_finale",
        "focus_slot": 2,
        "gap_before": 0.35,
        "sfx": "warm_chord",
        "tts_text": "អរគុណខ្លាំងណាស់ដែលបានរួមដំណើរជាមួយគ្នាពេញមួយរដូវកាលទីមួយ ទាំងដប់ភាគ! សូមខំមិនផ្ញើសារមួយឃ្លាជូនអ្នកផ្ទះខាងក្រោម ហើយចុច Subscribe រង់ចាំជួបគ្នាក្នុងរដូវកាលទីពីរ!",
        "subtitle": "អរគុណសម្រាប់ Season 1 ទាំង 10 ភាគ! Comment & Subscribe រង់ចាំ Season 2!",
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


def make_home_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "phone_tone":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        p1 = 0.16 * np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 9.0) * (t < 0.22)
        t2 = np.maximum(0.0, t - 0.14)
        p2 = 0.18 * np.sin(2 * np.pi * 783.99 * t2) * np.exp(-t2 * 8.0) * (t >= 0.14)
        return ((p1 + p2) * _env(n, 0.005, 0.08, sr)).astype(np.float32)
    if kind == "soft_breath":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        n_s = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=28)
        return (n_s * 0.22 * np.maximum(0.0, np.sin(np.pi * t / 0.36)) ** 1.4).astype(np.float32)
    if kind == "heart_swell":
        n = int(0.58 * sr)
        t = np.linspace(0, 0.58, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 261.63 * t) * np.exp(-t * 3.8)
        t2 = np.maximum(0.0, t - 0.12)
        c2 = 0.20 * np.sin(2 * np.pi * 329.63 * t2) * np.exp(-t2 * 3.5) * (t >= 0.12)
        t3 = np.maximum(0.0, t - 0.24)
        c3 = 0.24 * np.sin(2 * np.pi * 392.00 * t3) * np.exp(-t3 * 3.2) * (t >= 0.24)
        return ((c1 + c2 + c3) * _env(n, 0.012, 0.14, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.68 * sr)
        t = np.linspace(0, 0.68, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 261.63 * t)
            + 0.15 * np.sin(2 * np.pi * 329.63 * t)
            + 0.15 * np.sin(2 * np.pi * 392.00 * t)
            + 0.14 * np.sin(2 * np.pi * 493.88 * t)
        ) * np.exp(-t * 3.2)
        return (chord * _env(n, 0.015, 0.16, sr)).astype(np.float32)
    if kind == "gentle_chime":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        tone = 0.24 * np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 6.5)
        return (tone * _env(n, 0.006, 0.10, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.28 * sr)
    t = np.linspace(0, 0.28, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.26 * np.maximum(0.0, np.sin(np.pi * t / 0.28)) ** 1.5).astype(np.float32)


def synth_felt_piano_cello(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 78 BPM Nostalgic Felt Piano & Soft Cello Ballad (Cmaj7 -> Am7 -> Fmaj7 -> G6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 78.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    cello_roots = [130.81, 110.00, 87.31, 98.00]
    piano_notes = [
        [(0.0, 392.00), (1.0, 493.88), (2.0, 523.25), (3.0, 392.00)],
        [(0.0, 329.63), (1.0, 440.00), (2.0, 493.88), (3.0, 392.00)],
        [(0.0, 261.63), (1.0, 329.63), (2.0, 440.00), (3.0, 329.63)],
        [(0.0, 293.66), (1.0, 392.00), (2.0, 440.00), (3.0, 329.63)],
    ]

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Soft warm felt-piano pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.20, 0.38, sr)
        for j, freq in enumerate(chord):
            tone = 0.068 * np.sin(2 * np.pi * freq * t) + 0.012 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.6)
            pan = 0.36 + 0.28 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Tender solo piano notes
        for step_b, pf in piano_notes[b % len(piano_notes)]:
            ps0 = b0 + int(round(step_b * beat * sr))
            pl = min(n - ps0, int(1.35 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            note = (0.068 * np.sin(2 * np.pi * pf * tp) + 0.016 * np.sin(2 * np.pi * pf * 2.0 * tp) * np.exp(-tp * 3.0)) * np.exp(-tp * 2.0)
            note *= _env(pl, 0.008, 0.14, sr)
            pan = 0.45 + 0.12 * math.sin(step_b)
            bgm[ps0 : ps0 + pl, 0] += note * (1.0 - pan)
            bgm[ps0 : ps0 + pl, 1] += note * pan

        # 3. Sustained warm cello drone root
        cf = cello_roots[b % len(cello_roots)]
        cello_env = _env(b_len, 0.35, 0.45, sr)
        vib = 1.0 + 0.003 * np.sin(2 * np.pi * 4.5 * t)
        cello = (0.115 * np.sin(2 * np.pi * cf * vib * t) + 0.025 * np.sin(2 * np.pi * cf * 2.0 * t)) * cello_env
        bgm[b0 : b0 + b_len, 0] += cello * 0.95
        bgm[b0 : b0 + b_len, 1] += cello * 1.05

    fade_in = min(n, int(1.6 * sr))
    fade_out = min(n, int(3.2 * sr))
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

    total_sec = cursor + 3.0
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_home_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_felt_piano_cello(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.24 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.50 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)

    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo_track * 0.96 + bgm[:n_total, 0] * 0.38 * duck + sfx_track[:, 0]
    master[:, 1] = vo_track * 0.96 + bgm[:n_total, 1] * 0.38 * duck + sfx_track[:, 1]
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
        "topic": "Personal YouTube Topic 10 (Season 1 Finale) — ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!",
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

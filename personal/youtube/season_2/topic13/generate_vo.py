"""
Personal YouTube Season 2 — Topic 13: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + khunneary_female.wav)
+ Original 96 BPM Acoustic Warmth & Nylon Bossa Dialogue Groove + Table Foley SFX (-16 LUFS)
Topic: មិត្តភក្តិខ្ចីលុយ៖ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!
Outputs (inside personal/youtube/season_2/topic13/output/):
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

# 26 cue-exact Khmer social & money boundary cues across 9 Olive-Parchment Dialogue Table scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — THE 11 PM MESSAGE ─────────
    {
        "id": "00a_cold_msg",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_borrow",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "ម៉ោងដប់មួយយប់ ស្រាប់តែមិត្តជិតស្និទ្ធផ្ញើសារមកថា... អាចឲ្យខ្ចីលុយបីរយដុល្លារសិនបានអត់ ខែក្រោយសងវិញភ្លាម!",
        "subtitle": "ម៉ោង ១១ យប់៖ «ឲ្យខ្ចី $300 សិនបានអត់ ខែក្រោយសងវិញ!»",
    },
    {
        "id": "00b_cold_dilemma",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_borrow",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "ឲ្យខ្ចីក៏ពិបាកចិត្តព្រោះលុយខ្លួនឯងក៏ត្រូវប្រើ... មិនឲ្យខ្ចីក៏ខ្លាចមិត្តអន់ចិត្ត ហើយបាត់មិត្តភាពច្រើនឆ្នាំ!",
        "subtitle": "ឲ្យខ្ចីក៏ពិបាក មិនឲ្យខ្ចីក៏ខ្លាចបាត់មិត្តភាព...",
    },
    {
        "id": "00c_cold_truth",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_borrow",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិត អ្នកមិនបាច់បាត់លុយ ហើយក៏មិនបាច់បាត់មិត្តដែរ — ប្រសិនបើអ្នកចេះ «ក្បួនព្រំដែនបីជំហាន» មុនឆ្លើយតប!",
        "subtitle": "មិនបាច់បាត់លុយ ហើយមិនបាច់បាត់មិត្ត — ត្រូវមាន «ព្រំដែនច្បាស់លាស់»!",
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
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់បី៖ មិត្តភក្តិខ្ចីលុយ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!",
        "subtitle": "EP 13៖ មិត្តភក្តិខ្ចីលុយ — រក្សាទាំងលុយ & ទំនុកចិត្ត!",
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
        "tts_text": "ថ្ងៃនេះ ពិសិដ្ឋ និង នារី នឹងបង្ហាញពី ដើមឈើសម្រេចចិត្តបីជំហាន ក្រាហ្វទំនុកចិត្តដប់ពីរខែ និងប្រយោគបដិសេធដោយទន់ភ្លន់!",
        "subtitle": "៣ ឧបករណ៍៖ ដើមឈើសម្រេចចិត្ត • ក្រាហ្វទំនុកចិត្ត • ប្រយោគបដិសេធ!",
    },

    # ───────── SCENE 3: 3-STEP BOUNDARY DECISION TREE ─────────
    {
        "id": "02a_tree_gift",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Decision Tree",
        "visual": "yt_decision_tree",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ជំហានទីមួយ សួរខ្លួនឯងថា បើមិត្តមិនសងវិញ តើខ្ញុំអាចចាត់ទុកវាជា «អំណោយ» ដោយមិនស្អប់មិត្តបានអត់?",
        "subtitle": "ជំហានទី ១៖ បើគេមិនសងវិញ តើអាចទទួលយកបានអត់?",
    },
    {
        "id": "02b_tree_terms",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 Decision Tree",
        "visual": "yt_decision_tree",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "ជំហានទីពីរ បើសម្រេចចិត្តឲ្យខ្ចី ត្រូវសរសេរច្បាស់លាស់ពី ចំនួនទឹកប្រាក់ និងថ្ងៃសងវិញ — ដើម្បីកុំឲ្យយល់ច្រឡំគ្នា!",
        "subtitle": "ជំហានទី ២៖ បើឲ្យខ្ចី ត្រូវសរសេរចំនួន & ថ្ងៃសងច្បាស់!",
    },
    {
        "id": "02c_tree_no",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Decision Tree",
        "visual": "yt_decision_tree",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ជំហានទីបី បើចម្លើយទីមួយថា «មិនបានទេ» ត្រូវហ៊ានឆ្លើយថា «អត់ទាន់មាន» ដោយទន់ភ្លន់ តែច្បាស់លាស់តាំងពីថ្ងៃដំបូង!",
        "subtitle": "ជំហានទី ៣៖ ហ៊ានបដិសេធដោយទន់ភ្លន់ តាំងពីថ្ងៃដំបូង!",
    },

    # ───────── SCENE 4: 3 TRAPS THAT RUIN FRIENDSHIPS ─────────
    {
        "id": "03a_trap_shame",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 Lending Traps",
        "visual": "yt_three_lending_traps",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "អន្ទាក់ទីមួយ គឺខ្ចីព្រោះ «ក្រែងចិត្ត»។ អ្នកខ្លាចមិត្តអន់ចិត្តមួយថ្ងៃ តែបែរជាត្រូវតានតឹងចិត្តរាប់ខែពេលទារលុយវិញ!",
        "subtitle": "អន្ទាក់ទី ១៖ ឲ្យខ្ចីព្រោះ «ក្រែងចិត្ត» — តានតឹងរាប់ខែ!",
    },
    {
        "id": "03b_trap_vague",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 Lending Traps",
        "visual": "yt_three_lending_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_cup",
        "tts_text": "អន្ទាក់ទីពីរ គឺ «ពេលណាមានចាំសង»។ ពាក្យនេះធ្វើឲ្យអ្នកសងមិនដែលយកបំណុលអ្នកជាអាទិភាពដំបូងឡើយ!",
        "subtitle": "អន្ទាក់ទី ២៖ ពាក្យ «ពេលណាមានចាំសង» គ្មានថ្ងៃបញ្ចប់!",
    },
    {
        "id": "03c_trap_emergency",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 Lending Traps",
        "visual": "yt_three_lending_traps",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "អន្ទាក់ទីបី គឺយក «លុយបម្រុងបន្ទាន់» ខ្លួនឯងទៅឲ្យគេខ្ចី។ ពេលគ្រួសារអ្នកមានរឿង អ្នកគ្មានខែលការពារទេ!",
        "subtitle": "អន្ទាក់ទី ៣៖ យក «លុយបម្រុងបន្ទាន់» ទៅឲ្យគេខ្ចី!",
    },

    # ───────── SCENE 5: 12-MONTH TRUST CURVE ─────────
    {
        "id": "04a_cur_blur",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 Trust Curve",
        "visual": "yt_trust_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់ពីរខែនេះ៖ ពេលឲ្យខ្ចីដោយគ្មានព្រំដែន ខែទីមួយហាក់ស្និទ្ធគ្នា តែដល់ខែទីបី ការទុកចិត្តចាប់ផ្តើមធ្លាក់ចុះយ៉ាងលឿន!",
        "subtitle": "គ្មានព្រំដែន៖ ខែទី ១ ស្និទ្ធ → ខែទី ៣ ទំនុកចិត្តធ្លាក់!",
    },
    {
        "id": "04b_cur_clear",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 Trust Curve",
        "visual": "yt_trust_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ផ្ទុយទៅវិញ បើអ្នកបដិសេធដោយទន់ភ្លន់ ឬមានកិច្ចព្រមព្រៀងច្បាស់ អាទិត្យដំបូងអាចខ្មាសបន្តិច តែដប់ពីរខែក្រោយ មិត្តភាពនៅតែរឹងមាំ!",
        "subtitle": "មានព្រំដែនច្បាស់៖ ខ្មាស ១ អាទិត្យ → រក្សាមិត្ត ១២ ខែ!",
    },
    {
        "id": "04c_cur_gap",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 Trust Curve",
        "visual": "yt_trust_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ស៊ូពិបាកចិត្តប្រាំនាទីដើម្បីនិយាយត្រង់ ប្រសើរជាងស៊ូស្អប់គ្នាអស់មួយជីវិត!",
        "subtitle": "ស៊ូពិបាកចិត្ត ៥ នាទី ប្រសើរជាងបាត់មិត្តអស់មួយជីវិត!",
    },

    # ───────── SCENE 6: GIFT VS LOAN GOLDEN RULE ─────────
    {
        "id": "05a_rule_half",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Gift vs Loan",
        "visual": "yt_gift_vs_loan_rule",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "បើមិត្តសុំខ្ចីបីរយដុល្លារ តែអ្នកមានអារម្មណ៍តានតឹង... សាកជួយត្រឹមហាសិប ឬ មួយរយដុល្លារ ដែលអ្នកអាចឲ្យដាច់បាន!",
        "subtitle": "ជួយចំនួនតូចដែល «ឲ្យដាច់បាន» ជាជាងខ្ចីចំនួនធំ!",
    },
    {
        "id": "05b_rule_noncash",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Gift vs Loan",
        "visual": "yt_gift_vs_loan_rule",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_cup",
        "tts_text": "ជំនួយពិតប្រាកដមិនមែនមានតែលុយទេ! អ្នកអាចជួយណែនាំការងារ ជួយគិតដំណោះស្រាយ ឬចំណាយពេលស្តាប់គេបាន!",
        "subtitle": "ជំនួយក្រៅពីលុយ៖ ណែនាំការងារ • គំនិត • កម្លាំងចិត្ត!",
    },
    {
        "id": "05c_rule_peace",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Gift vs Loan",
        "visual": "yt_gift_vs_loan_rule",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "មិត្តល្អពិតប្រាកដ នឹងយល់ពីដែនកំណត់របស់អ្នក — ចំណែកអ្នកដែលខឹងព្រោះអ្នកមិនឲ្យខ្ចី គឺគាត់គ្រាន់តែត្រូវការលុយប៉ុណ្ណោះ!",
        "subtitle": "មិត្តល្អយល់ពីដែនកំណត់ — មិនបង្ខំឲ្យអ្នកលំបាកទេ!",
    },

    # ───────── SCENE 7: GRACEFUL REPLY MATRIX ─────────
    {
        "id": "06a_mat_honest",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Reply Matrix",
        "visual": "yt_script_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ទីមួយ ប្រសិនបើមិនអាចឲ្យខ្ចីបាន និយាយត្រង់ថា «លុយខ្ញុំកំពុងទុកសម្រាប់គម្រោងគ្រួសារ សូមអភ័យទោសពិតមែន!»",
        "subtitle": "ប្រយោគទី ១៖ «លុយកំពុងទុកសម្រាប់គ្រួសារ សូមអភ័យទោស!»",
    },
    {
        "id": "06b_mat_small",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 Reply Matrix",
        "visual": "yt_script_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីពីរ ប្រើវិធី «ជួយមួយចំណែក»៖ «បីរយខ្ញុំអត់មានទេ តែខ្ញុំជួយបានហាសិបដុល្លារ កុំបាច់សងវិញក៏បាន!»",
        "subtitle": "ប្រយោគទី ២៖ «$300 អត់មានទេ តែជួយបាន $50!»",
    },
    {
        "id": "06c_mat_contract",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 Reply Matrix",
        "visual": "yt_script_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "stamp_warm",
        "tts_text": "ទីបី បើច្បាស់ថាឲ្យខ្ចី សូមបញ្ជាក់ថ្ងៃសងជាសារ៖ «ខ្ញុំវេរបីរយជូនហើយ ថ្ងៃទីម្ភៃប្រាំខែក្រោយសងវិញណា អរគុណ!»",
        "subtitle": "ប្រយោគទី ៣៖ វេរ + បញ្ជាក់ថ្ងៃសងច្បាស់ជាសារ!",
    },

    # ───────── SCENE 8: HOW TO FOLLOW UP POLITELY ─────────
    {
        "id": "07a_col_soft",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 Polite Follow-Up",
        "visual": "yt_how_to_collect",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "tea_cup",
        "tts_text": "ចុះបើឲ្យគេខ្ចីរួចហើយ ដល់ថ្ងៃគេស្ងាត់ឈឹង? ផ្ញើសាររំលឹកស្រាលៗមុន៖ «សួស្តី! អាទិត្យនេះខ្ញុំត្រូវបង់ថ្លៃផ្ទះ តើលុយដែលខ្ចីរួចរាល់អត់?»",
        "subtitle": "រំលឹកស្រាលៗ៖ ភ្ជាប់ជាមួយ «តម្រូវការជាក់ស្តែង»!",
    },
    {
        "id": "07b_col_split",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Polite Follow-Up",
        "visual": "yt_how_to_collect",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "បើគេពិតជាលំបាក សុំបែងចែកសងជាដំណាក់កាល! ឧទាហរណ៍ សងមួយខែហាសិបដុល្លារ — ងាយស្រួលជាងសងដុំធំ!",
        "subtitle": "បើគេលំបាក៖ សុំបែងចែកសងជាខែ ($50/ខែ)!",
    },
    {
        "id": "07c_col_lesson",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 Polite Follow-Up",
        "visual": "yt_how_to_collect",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ហើយប្រសិនបើគេនៅតែគេចវេះ នោះជាមេរៀនដ៏មានតម្លៃបំផុត ដើម្បីឲ្យអ្នកដឹងថា នរណាគួររាប់អានជិតស្និទ្ធបន្ត!",
        "subtitle": "តម្លៃនៃមេរៀន៖ ស្គាល់មិត្តពិតក្នុងគ្រាលំបាក!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_trust_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សង្ខេបច្បាប់មាសប្រាំចំណុច៖ ទីមួយ ឲ្យខ្ចីតែចំនួនដែលអាចឲ្យដាច់បាន! ទីពីរ កុំឲ្យខ្ចីព្រោះក្រែងចិត្ត! ទីបី កុំប៉ះពាល់លុយបម្រុងបន្ទាន់!",
        "subtitle": "១. ឲ្យតែអ្វីឲ្យដាច់បាន • ២. កុំក្រែងចិត្ត • ៣. ការពារលុយបម្រុង!",
    },
    {
        "id": "08b_rules_45",
        "voice": "piseth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_trust_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីបួន ឲ្យខ្ចីត្រូវមានថ្ងៃសងជាក់លាក់! និងទីប្រាំ ប្រសិនបើមិនស្រួលចិត្ត សូមបដិសេធដោយទន់ភ្លន់ តែច្បាស់លាស់!",
        "subtitle": "៤. សរសេរថ្ងៃសងច្បាស់ • ៥. បដិសេធដោយទន់ភ្លន់!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_trust_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់បួន៖ ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិតដប់ឆ្នាំនៅកម្ពុជា! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 14 បន្ទាប់៖ ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន?",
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


def make_table_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1301)
        noise = rng.standard_normal(n).astype(np.float32)
        env = np.sin(np.pi * t / 0.32) ** 1.4
        return uniform_filter1d(noise, size=26) * env * 0.28
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1302)
        noise = rng.standard_normal(n).astype(np.float32)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(noise, size=10) * 0.22 + 0.10 * np.sin(2 * np.pi * 520.0 * t)) * env
    if name == "tea_cup":
        n = int(0.28 * sr)
        t = np.linspace(0.0, 0.28, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 16.0)
        return (0.20 * np.sin(2 * np.pi * 1480.0 * t) + 0.12 * np.sin(2 * np.pi * 2320.0 * t)) * env
    if name == "stamp_warm":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 26.0)
        return (0.34 * np.sin(2 * np.pi * 140.0 * t) + 0.12 * np.sin(2 * np.pi * 280.0 * t)) * env
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.16 * np.sin(2 * np.pi * 698.46 * t) + 0.12 * np.sin(2 * np.pi * 1046.5 * t)) * env
    # warm_chord (Fmaj9)
    n = int(0.90 * sr)
    t = np.linspace(0.0, 0.90, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.8) * (1.0 - np.exp(-t * 60.0))
    freqs = [174.61, 220.00, 261.63, 329.63, 392.00]
    sig = sum(0.065 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_acoustic_bossa_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 96 BPM Acoustic Warmth & Nylon Bossa Dialogue Groove (Fmaj7 -> Dm7 -> Gm7 -> C9)."""
    n = int(math.ceil(duration_sec * sr))
    t = np.arange(n, dtype=np.float32) / float(sr)
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 96.0
    bar = 4.0 * beat
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 174.61, 220.00, 261.63],  # Dm7
        [196.00, 233.08, 293.66, 349.23],  # Gm7
        [130.81, 164.81, 233.08, 293.66],  # C9
    ]
    basses = [87.31, 73.42, 98.00, 65.41]

    # Warm upright pad + nylon bossa pluck pattern
    n_bars = int(math.ceil(duration_sec / bar))
    bossa_hits = [0.0, 0.75, 1.5, 2.5, 3.0]
    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        # Warm electric pad bed
        pad_env = np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0)) ** 0.55
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.040 * np.sin(2 * np.pi * f * lt) + 0.012 * np.sin(2 * np.pi * (f * 2.0) * lt)
            if fi % 2 == 0:
                pad_l += tone
                pad_r += tone * 0.72
            else:
                pad_r += tone
                pad_l += tone * 0.72
        bgm[b0:b1, 0] += pad_l * pad_env
        bgm[b0:b1, 1] += pad_r * pad_env

        # Gentle upright bass on beats 0 and 2.5
        for bh in (0.0, 2.5):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.3 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_env = np.exp(-bt * 3.1) * (1.0 - np.exp(-bt * 90.0))
            b_sig = (0.12 * np.sin(2 * np.pi * bass_f * bt) + 0.04 * np.sin(2 * np.pi * bass_f * 2.0 * bt)) * b_env
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        # Syncopated nylon guitar plucks
        for hi, hpos in enumerate(bossa_hits):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(0.85 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            p_env = np.exp(-pt * 7.8) * (1.0 - np.exp(-pt * 220.0))
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.055 * np.sin(2 * np.pi * f * pt) + 0.020 * np.sin(2 * np.pi * f * 2.0 * pt)) * p_env
            pan = 0.35 if hi % 2 == 0 else 0.65
            bgm[s0 : s0 + ln, 0] += pluck * (1.0 - pan * 0.45)
            bgm[s0 : s0 + ln, 1] += pluck * (0.55 + pan * 0.45)

    # Soft brushed shaker eighth-notes
    rng = np.random.default_rng(1396)
    eighth = 0.5 * beat
    n_e = int(math.ceil(duration_sec / eighth))
    for ei in range(n_e):
        s0 = int(ei * eighth * sr)
        ln = min(n - s0, int(0.055 * sr))
        if ln <= 0:
            continue
        st = np.arange(ln, dtype=np.float32) / float(sr)
        sh_env = np.exp(-st * 55.0)
        sh = uniform_filter1d(rng.standard_normal(ln).astype(np.float32), size=6) * sh_env * (0.014 if ei % 2 == 0 else 0.008)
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

        sfx = make_table_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_acoustic_bossa_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 13 — មិត្តភក្តិខ្ចីលុយ៖ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!",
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

"""
Personal YouTube Season 2 — Topic 19: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + mom_female_old.wav)
+ Original 88 BPM Warm Hearth Acoustic Guitar & Felt Piano Groove + Family Ledger Foley SFX (-16 LUFS)
Topic: ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?
Outputs (inside personal/youtube/season_2/topic19/output/):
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
    "dara": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "mom": ROOT_DIR / "assets/voices/stories/mom_female_old.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "dara": OUT_DIR / "ref_dara_chavchet_mono.wav",
    "mom": OUT_DIR / "ref_mom_old_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer family-duty & sustainable-support cues across 9 Warm Hearth Amber & Sage scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — LOVING FAMILY VS GOING BROKE ─────────
    {
        "id": "00a_cold_send",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_family",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "បើកប្រាក់ខែភ្លាម ផ្ញើទៅផ្ទះពាក់កណ្តាល! សល់តែមីកញ្ចប់ ហើយឈឺក៏អត់ហ៊ានទៅពេទ្យ — តែនៅតែខ្លាចអ្នកផ្ទះខកចិត្ត!",
        "subtitle": "ផ្ញើលុយពាក់កណ្តាលប្រាក់ខែ — ខ្លួនឯងហូបមីកញ្ចប់?",
    },
    {
        "id": "00b_cold_mom",
        "voice": "mom",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_family",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "កូនអើយ ម៉ែអរគុណណាស់ដែលកូននឹកឃើញផ្ទះ — តែបើកូនហត់ និងខ្វះខាតខ្លួនឯង ម៉ែក៏មិនសប្បាយចិត្តដែរ!",
        "subtitle": "«បើកូនដួល ម៉ែក៏មិនសប្បាយចិត្តដែរ!»",
    },
    {
        "id": "00c_cold_truth",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_family",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "កតញ្ញូពិត មិនមែនលះបង់រហូតដល់ខ្លួនឯងដួលទេ — តែជួយតាមលទ្ធភាព និងរឹងមាំបានយូរអង្វែង!",
        "subtitle": "កតញ្ញូពិត = ជួយគ្រួសារដោយមិនឲ្យខ្លួនឯងដួល!",
    },

    # ───────── SCENE 2: TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "dara",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់ប្រាំបួន៖ ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?",
        "subtitle": "EP 19៖ ផ្ញើលុយជួយគ្រួសារ កុំឲ្យខ្លួនឯងដួល!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "mom",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ដារ៉ា និងអ្នកម្តាយ នឹងចែករំលែក ក្បួនម៉ាស់អុកស៊ីសែន ក្រាហ្វស្ថិរភាពម្ភៃបួនខែ និងវិធីនិយាយត្រង់ជាមួយគ្រួសារ!",
        "subtitle": "៣ ឧបករណ៍៖ ម៉ាស់អុកស៊ីសែន • ក្រាហ្វ 24 ខែ • តារាងគ្រួសារ!",
    },

    # ───────── SCENE 3: OXYGEN MASK ALLOCATION WIDGET ─────────
    {
        "id": "02a_oxy_floor",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 Oxygen Mask Rule",
        "visual": "yt_oxygen_mask",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "stamp_soft",
        "tts_text": "ដូចនៅលើយន្តហោះអ៊ីចឹង! ត្រូវពាក់ម៉ាស់អុកស៊ីសែនឲ្យខ្លួនឯងមុន៖ ទុកហាសិបភាគរយសម្រាប់ថ្លៃផ្ទះ ម្ហូប និងការធ្វើដំណើរ!",
        "subtitle": "១. ទុក 50% សម្រាប់ការរស់នៅខ្លួនឯងមុន!",
    },
    {
        "id": "02b_oxy_shield",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 Oxygen Mask Rule",
        "visual": "yt_oxygen_mask",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "បន្ទាប់មក ទុកម្ភៃភាគរយសម្រាប់មូលនិធិបម្រុង និងសន្សំ! ព្រោះបើថ្ងៃណាមួយអ្នកឈឺ ឬបាត់ការងារ អ្នកនៅមានខែលការពារ!",
        "subtitle": "២. ទុក 20% ជាមូលនិធិបម្រុង & សន្សំ!",
    },
    {
        "id": "02c_oxy_parent",
        "voice": "mom",
        "chapter_idx": 2,
        "chapter_label": "03 Oxygen Mask Rule",
        "visual": "yt_oxygen_mask",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ចំណែកដប់ប្រាំ ទៅម្ភៃភាគរយ ទើបផ្ញើជូនម៉ែប៉ាជារៀងរាល់ខែដោយក្តីស្ងប់ចិត្ត — ទោះតិច តែបានទៀងទាត់!",
        "subtitle": "៣. ផ្ញើជួយគ្រួសារ 15–20% ទៀងទាត់រាល់ខែ!",
    },

    # ───────── SCENE 4: 3 GUILT TRAPS ─────────
    {
        "id": "03a_trap_compare",
        "voice": "dara",
        "chapter_idx": 3,
        "chapter_label": "04 Three Guilt Traps",
        "visual": "yt_three_guilt_traps",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "អន្ទាក់ទីមួយ គឺប្រៀបធៀបនឹងកូនអ្នកដទៃ! គេអាចប្រាក់ខែពីរពាន់ដុល្លារ ចំណែកយើងទើបចាប់ផ្តើម — ជួយតាមលទ្ធភាពខ្លួនឯង!",
        "subtitle": "១. ឈប់ប្រៀបធៀបនឹងកូនគេ — ជួយតាមកម្លាំងខ្លួន!",
    },
    {
        "id": "03b_trap_hide",
        "voice": "dara",
        "chapter_idx": 3,
        "chapter_label": "04 Three Guilt Traps",
        "visual": "yt_three_guilt_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីពីរ គឺលាក់ការលំបាកពីអ្នកផ្ទះ! ម៉ែប៉ាមិនដឹងថាយើងចំណាយប៉ុន្មានទេ បើយើងមិនប្រាប់ដោយត្រង់!",
        "subtitle": "២. ឈប់លាក់ការលំបាក — ប្រាប់ស្ថានភាពពិត!",
    },
    {
        "id": "03c_trap_debt",
        "voice": "mom",
        "chapter_idx": 3,
        "chapter_label": "04 Three Guilt Traps",
        "visual": "yt_three_guilt_traps",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី គឺខ្ចីលុយគេដើម្បីផ្ញើទៅផ្ទះ! កុំធ្វើអ៊ីចឹងឲ្យសោះកូន — បំណុលនឹងស៊ីអនាគតទាំងកូន ទាំងគ្រួសារ!",
        "subtitle": "៣. ហាមខ្ចីលុយគេដើម្បីផ្ញើទៅផ្ទះដាច់ខាត!",
    },

    # ───────── SCENE 5: 24-MONTH STABILITY CURVE ─────────
    {
        "id": "04a_cur_over",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 24-Month Curve",
        "visual": "yt_stability_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វម្ភៃបួនខែនេះ៖ បើផ្ញើលើសលទ្ធភាពតាមអារម្មណ៍ ដំបូងមើលទៅល្អ តែដល់ខែទីដប់ពីរ អ្នកចាប់ផ្តើមជំពាក់បំណុល!",
        "subtitle": "ផ្ញើលើសលទ្ធភាព → ដល់ខែទី 12 ចាប់ផ្តើមដួល!",
    },
    {
        "id": "04b_cur_steady",
        "voice": "mom",
        "chapter_idx": 4,
        "chapter_label": "05 24-Month Curve",
        "visual": "yt_stability_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ផ្ទុយទៅវិញ បើកូនផ្ញើចំនួនថេរតាមលទ្ធភាព អ្នកផ្ទះក៏ស្រួលរៀបចំចំណាយ ហើយកូនក៏រឹងមាំបានរហូត!",
        "subtitle": "ផ្ញើថេរតាមលទ្ធភាព → រឹងមាំ & ទៀងទាត់!",
    },
    {
        "id": "04c_cur_grow",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 24-Month Curve",
        "visual": "yt_stability_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពេលប្រាក់ខែអ្នកឡើង ចំនួនលុយជួយគ្រួសារក៏ឡើងតាមដោយស្វ័យប្រវត្តិ — មិនបាច់បង្ខំខ្លួនឯងទេ!",
        "subtitle": "ប្រាក់ខែឡើង → ជួយគ្រួសារបានច្រើនជាងមុន!",
    },

    # ───────── SCENE 6: WHAT PARENTS REALLY WISH ─────────
    {
        "id": "05a_mom_fear",
        "voice": "mom",
        "chapter_idx": 5,
        "chapter_label": "06 Mom's Real Wish",
        "visual": "yt_mom_real_wish",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ការពិត ម៉ែប៉ាមិនចង់បានលុយច្រើនដល់ថ្នាក់កូនអត់បាយទេ! អ្វីដែលម៉ែភ័យបំផុត គឺកូនហត់ឈឺនៅឆ្ងាយផ្ទះ!",
        "subtitle": "ម៉ែប៉ាមិនចង់ឲ្យកូនលំបាកអត់បាយទេ!",
    },
    {
        "id": "05b_mom_safe",
        "voice": "dara",
        "chapter_idx": 5,
        "chapter_label": "06 Mom's Real Wish",
        "visual": "yt_mom_real_wish",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "អំណោយធំបំផុតសម្រាប់ឪពុកម្តាយ គឺឃើញកូនមានសុខភាពល្អ មានការងាររឹងមាំ និងរស់នៅដោយក្តីសុខ!",
        "subtitle": "ក្តីសុខម៉ែប៉ា = ឃើញកូនរឹងមាំ & មានសុខភាពល្អ!",
    },
    {
        "id": "05c_mom_call",
        "voice": "mom",
        "chapter_idx": 5,
        "chapter_label": "06 Mom's Real Wish",
        "visual": "yt_mom_real_wish",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ជួនកាល ការទូរស័ព្ទសួរសុខទុក្ខម៉ែមួយអាទិត្យម្តង មានតម្លៃជាងលុយបន្ថែមរាប់រយដុល្លារទៀត!",
        "subtitle": "ទូរស័ព្ទសួរសុខទុក្ខ មានតម្លៃជាងលុយ!",
    },

    # ───────── SCENE 7: FAMILY LEDGER SWAP MATRIX ─────────
    {
        "id": "06a_mat_date",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Family Matrix",
        "visual": "yt_family_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ទីមួយ៖ ប្តូរពីផ្ញើពេលគេទារ ទៅជាកំណត់ថ្ងៃ និងចំនួនថេរជារៀងរាល់ខែ — ដើម្បីងាយស្រួលទាំងសងខាង!",
        "subtitle": "១. កំណត់ថ្ងៃ & ចំនួនថេរប្រចាំខែ!",
    },
    {
        "id": "06b_mat_honest",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Family Matrix",
        "visual": "yt_family_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីពីរ៖ ប្តូរពីលាក់ថ្លៃចំណាយ ទៅជាប្រាប់ស្ថានភាពពិតដោយទន់ភ្លន់ — ម៉ែប៉ានឹងយល់ចិត្តអ្នកភ្លាម!",
        "subtitle": "២. ប្រាប់ស្ថានភាពពិតដោយទន់ភ្លន់!",
    },
    {
        "id": "06c_mat_health",
        "voice": "mom",
        "chapter_idx": 6,
        "chapter_label": "07 Family Matrix",
        "visual": "yt_family_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ទីបី៖ ទុកមូលនិធិសុខភាពបន្តិចសម្រាប់ម៉ែប៉ា — ពេលឈឺថ្កាត់ មិនបាច់ខ្វល់ខ្ចីគេបន្ទាន់ទេ!",
        "subtitle": "៣. រៀបចំមូលនិធិសុខភាពឲ្យម៉ែប៉ា!",
    },

    # ───────── SCENE 8: HOW TO TALK TO PARENTS ─────────
    {
        "id": "07a_talk_warm",
        "voice": "dara",
        "chapter_idx": 7,
        "chapter_label": "08 Talk With Love",
        "visual": "yt_how_to_talk_parents",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ពេលនិយាយជាមួយម៉ែប៉ា កុំប្រើពាក្យ «កូនអត់លុយទេ»! សាកនិយាយថា «ម៉ែ ខែនេះកូនរៀបចំផ្ញើជូនប៉ុណ្ណេះទៀងទាត់»!",
        "subtitle": "ប្រើពាក្យកក់ក្តៅ៖ «កូនផ្ញើជូនទៀងទាត់ប៉ុណ្ណេះ»!",
    },
    {
        "id": "07b_talk_plan",
        "voice": "mom",
        "chapter_idx": 7,
        "chapter_label": "08 Talk With Love",
        "visual": "yt_how_to_talk_parents",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ហើយប្រាប់ម៉ែផង ថាកូនកំពុងសន្សំទុកពេលអនាគត — ម៉ែនឹងសប្បាយចិត្ត ហើយជួយលើកទឹកចិត្តកូនវិញ!",
        "subtitle": "ប្រាប់ម៉ែពីគម្រោងសន្សំ & អនាគតរបស់អ្នក!",
    },
    {
        "id": "07c_talk_peace",
        "voice": "dara",
        "chapter_idx": 7,
        "chapter_label": "08 Talk With Love",
        "visual": "yt_how_to_talk_parents",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការកសាងមូលដ្ឋានរឹងមាំឲ្យខ្លួនឯង គឺជាកាដូដ៏ល្អបំផុតដែលអ្នកអាចផ្តល់ជូនគ្រួសារអ្នក!",
        "subtitle": "អ្នករឹងមាំ = គ្រួសារទាំងមូលរឹងមាំ!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "dara",
        "chapter_idx": 8,
        "chapter_label": "09 Five Rules & Outro",
        "visual": "yt_five_duty_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ច្បាប់មាសប្រាំចំណុច៖ មួយ ទុកថ្លៃរស់នៅខ្លួនឯងមុន។ ពីរ សន្សំមូលនិធិបម្រុងម្ភៃភាគរយ។ បី ផ្ញើជូនម៉ែប៉ាថេរតាមលទ្ធភាព!",
        "subtitle": "ច្បាប់ ១–៣៖ ខ្លួនឯង • បម្រុង 20% • ផ្ញើថេរ!",
    },
    {
        "id": "08b_rules_45",
        "voice": "mom",
        "chapter_idx": 8,
        "chapter_label": "09 Five Rules & Outro",
        "visual": "yt_five_duty_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "បួន ហាមខ្ចីលុយគេផ្ញើទៅផ្ទះ។ ប្រាំ ទូរស័ព្ទសួរសុខទុក្ខដោយក្តីស្រឡាញ់ ទៀងទាត់!",
        "subtitle": "ច្បាប់ ៤–៥៖ កុំខ្ចីផ្ញើ • សួរសុខទុក្ខទៀងទាត់!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "dara",
        "chapter_idx": 8,
        "chapter_label": "09 Five Rules & Outro",
        "visual": "yt_five_duty_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "Comment ប្រាប់ថាអ្នកផ្ញើលុយជួយផ្ទះប៉ុន្មានភាគរយ? ហើយកុំភ្លេច Subscribe តាមដានភាគបញ្ចប់ Season ពីរ ភាគទីម្ភៃ!",
        "subtitle": "ភាគបន្ទាប់ EP 20 (Finale)៖ រឿង ៥ យ៉ាងអាយុ ២០–៣០!",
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


def make_hearth_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1901)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=28) * env * 0.24
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1902)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=12) * 0.18 + 0.09 * np.sin(2 * np.pi * 440.0 * t)) * env
    if name == "stamp_soft":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 25.0)
        return (0.28 * np.sin(2 * np.pi * 146.8 * t) + 0.10 * np.sin(2 * np.pi * 293.6 * t)) * env
    if name == "soft_chime":
        n = int(0.58 * sr)
        t = np.linspace(0.0, 0.58, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.0) * (1.0 - np.exp(-t * 80.0))
        return (0.15 * np.sin(2 * np.pi * 587.33 * t) + 0.10 * np.sin(2 * np.pi * 880.00 * t)) * env
    # warm_chord (Gmaj9)
    n = int(1.05 * sr)
    t = np.linspace(0.0, 1.05, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.2) * (1.0 - np.exp(-t * 50.0))
    freqs = [98.00, 146.83, 185.00, 220.00, 246.94]
    sig = sum(0.060 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_hearth_family_groove(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 88 BPM Warm Hearth Acoustic Guitar & Soft Felt Piano (Gmaj7 -> Em7 -> Cmaj7 -> D6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 88.0
    bar = 4.0 * beat
    chords = [
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [130.81, 164.81, 196.00, 246.94],  # Cmaj7
        [146.83, 185.00, 220.00, 246.94],  # D6
    ]
    basses = [49.00, 41.20, 65.41, 73.42]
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
            tone = 0.038 * np.sin(2 * np.pi * f * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.72
            else:
                pr += tone
                pl += tone * 0.72
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        for bh in (0.0, 2.5):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.4 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.5) * (1.0 - np.exp(-bt * 75.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        # Gentle acoustic fingerpicking pattern
        for hi, hpos in enumerate((0.0, 0.75, 1.5, 2.25, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.1 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.042 * np.sin(2 * np.pi * f * pt) + 0.012 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 5.8) * (1.0 - np.exp(-pt * 180.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.86 if hi % 2 == 0 else 0.52)
            bgm[s0 : s0 + ln, 1] += pluck * (0.52 if hi % 2 == 0 else 0.86)

    fade_in = min(n, int(1.2 * sr))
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

        sfx = make_hearth_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_hearth_family_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 19 — ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?",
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

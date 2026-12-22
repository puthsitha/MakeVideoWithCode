"""
Personal YouTube Season 2 — Topic 12: Dual-Voice Cue-Exact Khmer VO (king_male.wav + chavchet_male.wav)
+ Original 110 BPM Warm Lo-Fi Jazz-Fusion & Rhodes Blueprint Groove + Career Foley SFX (-16 LUFS)
Topic: ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ? ក្បួនបង្កើនតម្លៃខ្លួន & ប្រាក់ខែ ២–៣ ដង
Outputs (inside personal/youtube/season_2/topic12/output/):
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
    "piseth": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "seth": OUT_DIR / "ref_seth_king_mono.wav",
    "piseth": OUT_DIR / "ref_piseth_chavchet_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer career & leverage cues across 9 Warm Walnut Blueprint scenes (~3.5 min)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — BUSY EVERY DAY, $0 RAISE ─────────
    {
        "id": "00a_cold_hard",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_busy",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "មកធ្វើការមុនគេ ចេញក្រោយគេ ថែមម៉ោងស្ទើររាល់ថ្ងៃ... មិនដែលរអ៊ូ មិនដែលឈប់សម្រាក!",
        "subtitle": "មកមុនគេ ចេញក្រោយគេ ថែមម៉ោងស្ទើររាល់ថ្ងៃ មិនដែលរអ៊ូ...",
    },
    {
        "id": "00b_cold_shock",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_busy",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "stamp_ok",
        "tts_text": "តែដល់ចុងឆ្នាំ ប្រាក់ខែនៅដដែល! ឯអ្នកដែលមកធ្វើការទើបបានមួយឆ្នាំ បែរជាឡើងប្រាក់ខែ និងឡើងតំណែងមុនយើង!",
        "subtitle": "ចុងឆ្នាំប្រាក់ខែនៅដដែល — ឯអ្នកថ្មីឡើងតំណែងមុនយើង?",
    },
    {
        "id": "00c_cold_truth",
        "voice": "seth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_busy",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិត ក្រុមហ៊ុនមិនបានបង់ប្រាក់ខែឲ្យអ្នក តាមចំនួនម៉ោងដែលអ្នកហត់ទេ — តែបង់តាម «តម្លៃ & លទ្ធផល» ដែលអ្នកបង្កើតបាន!",
        "subtitle": "ក្រុមហ៊ុនបង់តាម «តម្លៃ & លទ្ធផល» — មិនមែនតាមម៉ោងដែលអ្នកហត់ទេ!",
    },

    # ───────── SCENE 2: TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "seth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "soft_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីដប់ពីរ! ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ? ក្បួនបង្កើនតម្លៃខ្លួនពីរ ទៅ បីដង!",
        "subtitle": "Season 2 • ភាគទី 12៖ ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ?",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "step_up",
        "tts_text": "ថ្ងៃនេះ យើងនឹងមើលជណ្តើរតម្លៃបួនកាំ អន្ទាក់បីយ៉ាងដែលរាំងខ្ទប់ប្រាក់ខែ និងវិធីស្នើសុំឡើងប្រាក់ខែឲ្យមានប្រសិទ្ធភាព!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ ជណ្តើរតម្លៃ 4 កាំ • អន្ទាក់ 3 យ៉ាង • វិធីស្នើឡើងប្រាក់ខែ!",
    },

    # ───────── SCENE 3: CH 1 — 4-RUNG LEVERAGE LADDER ─────────
    {
        "id": "02a_lad_low",
        "voice": "piseth",
        "chapter_idx": 1,
        "chapter_label": "02 Leverage Ladder",
        "visual": "yt_leverage_ladder",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "whoosh_page",
        "tts_text": "មើលជណ្តើរបួនកាំនេះ! កាំក្រោមបំផុតគឺ «លក់តែម៉ោង & ធ្វើតាមបញ្ជា» — ងាយរកអ្នកជំនួស ប្រាក់ខែនៅត្រឹមបួនរយដុល្លារ!",
        "subtitle": "កាំទី 1 ($400)៖ លក់តែម៉ោង & ធ្វើតាមបញ្ជា = ងាយជំនួស!",
    },
    {
        "id": "02b_lad_mid",
        "voice": "seth",
        "chapter_idx": 1,
        "chapter_label": "02 Leverage Ladder",
        "visual": "yt_leverage_ladder",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "step_up",
        "tts_text": "កាំទីពីរ និងទីបី គឺមាន «ជំនាញកម្រ» និង «បង្ហាញភស្តុតាងលទ្ធផល» — ប្រាក់ខែអាចឡើងដល់ប្រាំបីរយ ទៅ មួយពាន់ពីររយដុល្លារ!",
        "subtitle": "កាំទី 2–3 ($800–$1,200)៖ ជំនាញកម្រ + បង្ហាញលទ្ធផលច្បាស់!",
    },
    {
        "id": "02c_lad_top",
        "voice": "seth",
        "chapter_idx": 1,
        "chapter_label": "02 Leverage Ladder",
        "visual": "yt_leverage_ladder",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "coin_raise",
        "tts_text": "ឯកាំកំពូលគឺ «បង្កើតចំណូល ឬ សន្សំចំណាយឲ្យក្រុមហ៊ុន» — តម្លៃខ្លួនអ្នកនឹងឡើងដល់ពីរពាន់ដុល្លារឡើងទៅ!",
        "subtitle": "កាំទី 4 ($2,000+)៖ បង្កើតចំណូល & ដោះស្រាយបញ្ហាធំ!",
    },

    # ───────── SCENE 4: CH 2 — 3 SALARY TRAPS ─────────
    {
        "id": "03a_trap_quiet",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 3 Salary Traps",
        "visual": "yt_three_salary_traps",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "whoosh_page",
        "tts_text": "អន្ទាក់ទីមួយ៖ ធ្វើការល្អតែស្ងាត់ៗ! គិតថាមេនឹងមើលឃើញដោយខ្លួនឯង... តែការពិត មេរវល់ខ្លាំង រហូតមិនដឹងថាអ្នកជួយដោះស្រាយអ្វីខ្លះ!",
        "subtitle": "អន្ទាក់ #1៖ ធ្វើការល្អស្ងាត់ៗ → មេមិនដឹងពីតម្លៃអ្នក!",
    },
    {
        "id": "03b_trap_busy",
        "voice": "seth",
        "chapter_idx": 2,
        "chapter_label": "03 3 Salary Traps",
        "visual": "yt_three_salary_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "stamp_ok",
        "tts_text": "ទីពីរ៖ ច្រឡំភាព «រវល់» ថាជាភាព «មានតម្លៃ»! ធ្វើកិច្ចការតូចតាចរាប់សិបមុខ តែគ្មានមួយណាជួយក្រុមហ៊ុនរកចំណូលបន្ថែមទេ!",
        "subtitle": "អន្ទាក់ #2៖ ច្រឡំភាពរវល់ = មានតម្លៃ (តែមិនប៉ះចំណូលក្រុមហ៊ុន)!",
    },
    {
        "id": "03c_trap_comfort",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 3 Salary Traps",
        "visual": "yt_three_salary_traps",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "soft_chime",
        "tts_text": "និងទីបី៖ មិនរៀនជំនាញថ្មីបីឆ្នាំជាប់គ្នា! ធ្វើកិច្ចការដដែលៗរាល់ថ្ងៃ គឺបទពិសោធន៍មួយឆ្នាំធ្វើឡើងវិញបីដងប៉ុណ្ណោះ!",
        "subtitle": "អន្ទាក់ #3៖ ធ្វើការ 3 ឆ្នាំ តែមិនរៀនជំនាញថ្មី = បទពិសោធន៍ 1 ឆ្នាំ × 3!",
    },

    # ───────── SCENE 5: CH 3 — 5-YEAR SALARY CURVE ─────────
    {
        "id": "04a_cur_flat",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 5-Year Curve",
        "visual": "yt_salary_curve",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វប្រាំឆ្នាំនេះ! អ្នកដែលខំថែមម៉ោងតែមិនអភិវឌ្ឍជំនាញកម្រ ប្រាក់ខែនឹងឡើងយឺត ហើយជាប់គាំងនៅជុំវិញប្រាំមួយរយដុល្លារ!",
        "subtitle": "ខំថែមម៉ោងតែម្យ៉ាង៖ 5 ឆ្នាំក្រោយ ជាប់គាំងជុំវិញ $600!",
    },
    {
        "id": "04b_cur_up",
        "voice": "seth",
        "chapter_idx": 3,
        "chapter_label": "04 5-Year Curve",
        "visual": "yt_salary_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_raise",
        "tts_text": "តែអ្នកដែលបង្កើនជំនាញកម្រ ដោះស្រាយបញ្ហាធំ និងបង្ហាញលទ្ធផលច្បាស់ ប្រាក់ខែអាចឡើងពីរ ទៅ បីដង ដល់ពីរពាន់ដុល្លារឡើង!",
        "subtitle": "បង្កើនតម្លៃ & Impact៖ 5 ឆ្នាំក្រោយ អាចឡើង $2,000+!",
    },
    {
        "id": "04c_cur_gap",
        "voice": "seth",
        "chapter_idx": 3,
        "chapter_label": "04 5-Year Curve",
        "visual": "yt_salary_curve",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "គម្លាតរវាងមនុស្សពីរនាក់ មិនមែននៅលើភាពឧស្សាហ៍ទេ — តែនៅលើយុទ្ធសាស្ត្រក្នុងការបង្កើតតម្លៃ!",
        "subtitle": "គម្លាតប្រាក់ខែ = យុទ្ធសាស្ត្របង្កើតតម្លៃ មិនមែនត្រឹមភាពឧស្សាហ៍!",
    },

    # ───────── SCENE 6: CH 4 — VISIBILITY & PROOF ─────────
    {
        "id": "05a_vis_doc",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 Visibility Rule",
        "visual": "yt_visibility_rule",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "stamp_ok",
        "tts_text": "កត់សមិទ្ធផលរបស់អ្នករាល់ខែ! តើអ្នកជួយសន្សំពេលប៉ុន្មានម៉ោង? ជួយបង្កើនការលក់ប៉ុន្មានភាគរយ? ឬ ដោះស្រាយបញ្ហាអ្វីបាន?",
        "subtitle": "កត់សមិទ្ធផលរាល់ខែ៖ តួលេខ • ពេលវេលាសន្សំ • បញ្ហាដោះស្រាយ!",
    },
    {
        "id": "05b_vis_share",
        "voice": "seth",
        "chapter_idx": 4,
        "chapter_label": "05 Visibility Rule",
        "visual": "yt_visibility_rule",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ផ្ញើរបាយការណ៍ខ្លីៗជូនមេរៀងរាល់ខែ — នេះមិនមែនជាការអួតទេ តែជាការបង្ហាញភស្តុតាងប្រកបដោយវិជ្ជាជីវៈ!",
        "subtitle": "បង្ហាញរបាយការណ៍ខ្លីៗ ≠ អួត • គឺបង្ហាញភស្តុតាងវិជ្ជាជីវៈ!",
    },
    {
        "id": "05c_vis_trust",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 Visibility Rule",
        "visual": "yt_visibility_rule",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ពេលដល់រដូវពិនិត្យប្រាក់ខែ អ្នកមានទិន្នន័យច្បាស់លាស់នៅក្នុងដៃ ធ្វើឲ្យមេងាយស្រួលសម្រេចចិត្តអនុម័ត!",
        "subtitle": "មានទិន្នន័យច្បាស់ = មេងាយស្រួលអនុម័តឡើងប្រាក់ខែ!",
    },

    # ───────── SCENE 7: CH 5 — 3-STEP RAISE PREP MATRIX ─────────
    {
        "id": "06a_mat_proof",
        "voice": "seth",
        "chapter_idx": 5,
        "chapter_label": "06 3 Raise Steps",
        "visual": "yt_raise_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "step_up",
        "tts_text": "នេះជាតារាងផ្លាស់ប្តូរបីជំហាន! ទីមួយ៖ ប្តូរពីអង្គុយចាំដោយស្ងាត់ៗ មកជាការកត់ត្រា និងបង្ហាញលទ្ធផលប្រចាំខែ!",
        "subtitle": "ជំហាន #1៖ ប្តូរចាំស្ងាត់ៗ → កត់ & បង្ហាញភស្តុតាងប្រចាំខែ!",
    },
    {
        "id": "06b_mat_skill",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 3 Raise Steps",
        "visual": "yt_raise_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីពីរ៖ ប្តូរពីការងារងាយជំនួស មកជាការរៀនជំនាញកម្រដែលទីផ្សារកំពុងត្រូវការខ្លាំង ដូចជាបច្ចេកវិទ្យា ឬ ការលក់!",
        "subtitle": "ជំហាន #2៖ ប្តូរការងារងាយជំនួស → រៀនជំនាញកម្រទីផ្សារ!",
    },
    {
        "id": "06c_mat_ask",
        "voice": "seth",
        "chapter_idx": 5,
        "chapter_label": "06 3 Raise Steps",
        "visual": "yt_raise_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "coin_raise",
        "tts_text": "និងទីបី៖ ពេលសុំឡើងប្រាក់ខែ កុំនិយាយថា «ខ្ញុំត្រូវការលុយ» — តែបង្ហាញថា «ខ្ញុំនឹងជួយក្រុមហ៊ុនរីកចម្រើនបែបណា»!",
        "subtitle": "ជំហាន #3៖ កុំសុំព្រោះ «ត្រូវការលុយ» → សុំដោយបង្ហាញ ROI!",
    },

    # ───────── SCENE 8: CH 6 — EXACT SCRIPT TO ASK OR MOVE ─────────
    {
        "id": "07a_scr_ask",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 Ask Smartly",
        "visual": "yt_how_to_ask_raise",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "stamp_ok",
        "tts_text": "ប្រយោគស្នើសុំដ៏ឆ្លាត៖ «ប្រាំមួយខែមុន ខ្ញុំបានជួយដោះស្រាយបញ្ហាទាំងនេះ — តើខ្ញុំគួរធ្វើអ្វីបន្ថែម ដើម្បីឈានដល់កម្រិតប្រាក់ខែថ្មី?»!",
        "subtitle": "«6 ខែមុនខ្ញុំជួយបាន X — តើត្រូវធ្វើអ្វីបន្ថែមដើម្បីឡើងប្រាក់ខែ?»",
    },
    {
        "id": "07b_scr_move",
        "voice": "seth",
        "chapter_idx": 6,
        "chapter_label": "07 Ask Smartly",
        "visual": "yt_how_to_ask_raise",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "whoosh_page",
        "tts_text": "បើអ្នកព្យាយាមអស់ពីសមត្ថភាព ហើយក្រុមហ៊ុននៅតែមិនឲ្យតម្លៃ កុំខ្លាចស្វែងរកឱកាសថ្មីដែលស័ក្តិសមនឹងតម្លៃអ្នក!",
        "subtitle": "បើក្រុមហ៊ុនមិនឲ្យតម្លៃ = កុំខ្លាចផ្លាស់ទៅឱកាសថ្មីដែលស័ក្តិសម!",
    },
    {
        "id": "07c_scr_worth",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 Ask Smartly",
        "visual": "yt_how_to_ask_raise",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ចងចាំថា ដបទឹកសុទ្ធមួយដប លក់នៅផ្សារតែប្រាំរយរៀល តែនៅអាកាសយានដ្ឋានលក់បានដល់ពីរដុល្លារ — កន្លែងដែលអ្នកឈរកំណត់តម្លៃអ្នក!",
        "subtitle": "កន្លែងដែលអ្នកឈរ + ជំនាញអ្នក = កំណត់តម្លៃប្រាក់ខែអ្នក!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "seth",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_career_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "whoosh_page",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ បង្កើតតម្លៃ មិនមែនលក់តែម៉ោង។ ទីពីរ៖ រៀនជំនាញកម្ររាល់ឆ្នាំ។ ទីបី៖ កត់ត្រាសមិទ្ធផលរាល់ខែ!",
        "subtitle": "1. តម្លៃ > ម៉ោង • 2. រៀនជំនាញកម្រ • 3. កត់សមិទ្ធផលរាល់ខែ!",
    },
    {
        "id": "08b_rules_45",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_career_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "coin_raise",
        "tts_text": "ទីបួន៖ ស្នើឡើងប្រាក់ខែដោយបង្ហាញភស្តុតាង ROI។ ហើយទីប្រាំ៖ ហ៊ានផ្លាស់ទៅកន្លែងដែលឲ្យតម្លៃអ្នកពិតប្រាកដ!",
        "subtitle": "4. ស្នើដោយទិន្នន័យ ROI • 5. ឈរនៅកន្លែងឲ្យតម្លៃអ្នក!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "seth",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_career_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "តើជំនាញអ្វីដែលអ្នកកំពុងរៀនដើម្បីឡើងប្រាក់ខែឆ្នាំនេះ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីដប់បី៖ មិត្តភក្តិខ្ចីលុយ!",
        "subtitle": "ជំនាញអ្វីដែលអ្នកកំពុងរៀន? Comment & Subscribe ភាគទី 13!",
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


def make_career_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "coin_raise":
        n = int(0.46 * sr)
        t = np.linspace(0, 0.46, n, dtype=np.float32)
        c1 = 0.22 * np.sin(2 * np.pi * 880.0 * t) * np.exp(-t * 7.5)
        t2 = np.maximum(0.0, t - 0.10)
        c2 = 0.26 * np.sin(2 * np.pi * 1318.5 * t2) * np.exp(-t2 * 5.8) * (t >= 0.10)
        return ((c1 + c2) * _env(n, 0.004, 0.08, sr)).astype(np.float32)
    if kind == "step_up":
        n = int(0.44 * sr)
        t = np.linspace(0, 0.44, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 392.0 * t) * np.exp(-t * 6.5)
        t2 = np.maximum(0.0, t - 0.10)
        c2 = 0.22 * np.sin(2 * np.pi * 493.88 * t2) * np.exp(-t2 * 5.8) * (t >= 0.10)
        t3 = np.maximum(0.0, t - 0.20)
        c3 = 0.24 * np.sin(2 * np.pi * 587.33 * t3) * np.exp(-t3 * 5.0) * (t >= 0.20)
        return ((c1 + c2 + c3) * _env(n, 0.004, 0.08, sr)).astype(np.float32)
    if kind == "stamp_ok":
        n = int(0.20 * sr)
        t = np.linspace(0, 0.20, n, dtype=np.float32)
        th = 0.30 * np.sin(2 * np.pi * (140 * np.exp(-t * 24) + 55) * t) * np.exp(-t * 20)
        return (th * _env(n, 0.002, 0.04, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.56 * sr)
        t = np.linspace(0, 0.56, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 349.23 * t)
            + 0.15 * np.sin(2 * np.pi * 440.00 * t)
            + 0.15 * np.sin(2 * np.pi * 523.25 * t)
            + 0.13 * np.sin(2 * np.pi * 659.25 * t)
        ) * np.exp(-t * 3.8)
        return (chord * _env(n, 0.010, 0.12, sr)).astype(np.float32)
    if kind == "soft_chime":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        tone = 0.25 * np.sin(2 * np.pi * 783.99 * t) * np.exp(-t * 8.5)
        return (tone * _env(n, 0.004, 0.07, sr)).astype(np.float32)
    n = int(0.26 * sr)
    t = np.linspace(0, 0.26, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.26)) ** 1.5).astype(np.float32)


def synth_walnut_jazz_groove(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 110 BPM Warm Lo-Fi Jazz-Fusion & Rhodes Blueprint Groove (Gm9 -> C13 -> Fmaj9 -> Dm9)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 110.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [196.00, 233.08, 293.66, 349.23, 440.00],  # Gm9
        [130.81, 164.81, 233.08, 293.66, 440.00],  # C13
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [146.83, 174.61, 220.00, 261.63, 329.63],  # Dm9
    ]
    bass_notes = [98.00, 130.81, 87.31, 146.83]
    leads = [
        [(0.0, 440.00), (0.75, 523.25), (1.5, 440.00), (2.5, 392.00), (3.25, 349.23)],
        [(0.0, 440.00), (1.0, 392.00), (2.0, 329.63), (3.0, 349.23)],
        [(0.0, 392.00), (0.75, 440.00), (1.5, 523.25), (2.75, 440.00)],
        [(0.0, 329.63), (1.0, 349.23), (2.0, 440.00), (3.0, 392.00)],
    ]

    rng = np.random.default_rng(12122)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    kick = 0.17 * np.sin(2 * np.pi * (80 * np.exp(-kt * 24) + 46) * kt) * np.exp(-kt * 16)

    sn = int(0.032 * sr)
    st = np.linspace(0, 0.032, sn, dtype=np.float32)
    hat = 0.022 * uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=6) * np.exp(-st * 80)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.08, 0.22, sr)
        for j, freq in enumerate(chord):
            tone = 0.064 * np.sin(2 * np.pi * freq * t) + 0.014 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.6)
            pan = 0.35 + 0.30 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        for step_b, lf in leads[b % len(leads)]:
            ls0 = b0 + int(round(step_b * beat * sr))
            ll = min(n - ls0, int(0.46 * sr))
            if ll <= 0:
                continue
            tl = np.arange(ll, dtype=np.float32) / sr
            pluck = (0.056 * np.sin(2 * np.pi * lf * tl) + 0.018 * np.sin(2 * np.pi * lf * 2.0 * tl) * np.exp(-tl * 8.0)) * np.exp(-tl * 5.8)
            pluck *= _env(ll, 0.004, 0.06, sr)
            pan = 0.44 + 0.14 * math.sin(step_b * 1.4)
            bgm[ls0 : ls0 + ll, 0] += pluck * (1.0 - pan)
            bgm[ls0 : ls0 + ll, 1] += pluck * pan

        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (1.5, 1.0), (2.75, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.75 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.8) * _env(bl, 0.012, 0.09, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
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

        sfx = make_career_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_walnut_jazz_groove(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 2 Topic 12 — ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ?",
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

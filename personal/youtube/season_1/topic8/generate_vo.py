"""
Personal YouTube Season 1 — Topic 8: Dual-Voice Cue-Exact Khmer VO (khunneary_female.wav + chavchet_male.wav)
+ Original 92 BPM Warm Acoustic Guitar & Soft Rhodes Duet + Harmony Foley SFX (-16 LUFS)
Topic: ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» ដើម្បីរក្សាស្នេហាឲ្យរឹងមាំ
Outputs (inside personal/youtube/season_1/topic8/output/):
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
    "srey": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
    "ratana": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "srey": OUT_DIR / "ref_srey_khunneary_mono.wav",
    "ratana": OUT_DIR / "ref_ratana_chavchet_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer relationship & conflict-resolution cues across 9 editorial scenes (~4.0 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — SMALL FIGHT, BIG HURT ─────────
    {
        "id": "00a_cold_spark",
        "voice": "srey",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_fight",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "page_flip",
        "tts_text": "គ្រាន់តែរឿងតូចតាចដូចជា រឿងចាក់សោផ្ទះ ឬ តបសារយឺតប្រាំនាទី តែឈ្លោះគ្នារហូតនិយាយពាក្យដាក់គ្នាឈឺចាប់!",
        "subtitle": "រឿងតូចតាច 5 នាទីសោះ... តែឈ្លោះគ្នារហូតនិយាយពាក្យឈឺចាប់!",
    },
    {
        "id": "00b_cold_ego",
        "voice": "ratana",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_fight",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "soft_ping",
        "tts_text": "ពេលខឹង ម្នាក់ៗចង់តែឈ្នះ ដើម្បីបង្ហាញថាខ្លួនឯងត្រូវ... តែភ្លេចគិតថា បើឈ្នះសម្ដី ហើយបាត់បង់បេះដូងដៃគូ តើចំណេញអ្វី?",
        "subtitle": "ចង់ឈ្នះសម្ដី តែបាត់បង់បេះដូងដៃគូ — តើអ្នកណាជាអ្នកឈ្នះពិតប្រាកដ?",
    },
    {
        "id": "00c_cold_truth",
        "voice": "srey",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_fight",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិត គូស្នេហ៍រឹងមាំមិនមែនជាគូដែលមិនដែលឈ្លោះគ្នាទេ — តែជាគូដែលចេះឈ្លោះគ្នា ដោយមិនបំផ្លាញគ្នា!",
        "subtitle": "គូស្នេហ៍រឹងមាំ = មិនមែនមិនដែលឈ្លោះ តែចេះឈ្លោះដោយមិនបំផ្លាញគ្នា!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "ratana",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "heart_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីប្រាំបី! ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់ — គោលការណ៍ «យើងពីរនាក់ ទល់នឹងបញ្ហា»!",
        "subtitle": "ភាគទី 8៖ ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់ — Team vs. Problem!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "srey",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bridge_rise",
        "tts_text": "ថ្ងៃនេះ យើងនឹងរៀនពីអន្ទាក់បីយ៉ាងពេលឈ្លោះ ក្បួនសម្រាកចិត្តម្ភៃនាទី និងរបៀបនិយាយឲ្យដៃគូស្ដាប់ដោយបើកចិត្ត!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ អន្ទាក់ 3 យ៉ាង • ក្បួនសម្រាក 20 នាទី • I-Statement & Repair!",
    },

    # ───────── SCENE 3: CH 1 — YOU VS ME ≠ US VS PROBLEM ─────────
    {
        "id": "02a_team_war",
        "voice": "ratana",
        "chapter_idx": 1,
        "chapter_label": "02 Team vs Problem",
        "visual": "yt_you_vs_team",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "ពេលមានរឿងមិនចុះសម្រុង គូស្នេហ៍ភាគច្រើនដាក់ខ្លួនឯងនៅម្ខាង ហើយដាក់ដៃគូជាសត្រូវនៅម្ខាងទៀត — នោះជាសង្គ្រាមអត្តា!",
        "subtitle": "របៀបខុស៖ ខ្ញុំ vs អ្នក = សង្គ្រាមអត្តា (គ្មានអ្នកណាចង់ចាញ់)",
    },
    {
        "id": "02b_team_shield",
        "voice": "srey",
        "chapter_idx": 1,
        "chapter_label": "02 Team vs Problem",
        "visual": "yt_you_vs_team",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_chime",
        "tts_text": "តែគូស្នេហ៍ដែលមានសុភមង្គល បង្វែរមកឈរនៅម្ខាងជាមួយគ្នា ហើយមើលទៅ «បញ្ហា» ជាសត្រូវរួម!",
        "subtitle": "របៀបត្រូវ៖ យើង 2 នាក់ (Team) vs បញ្ហា!",
    },
    {
        "id": "02c_team_win",
        "voice": "ratana",
        "chapter_idx": 1,
        "chapter_label": "02 Team vs Problem",
        "visual": "yt_you_vs_team",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ចងចាំថា បើបញ្ហាត្រូវដោះស្រាយបាន យើងទាំងពីរនាក់សុទ្ធតែឈ្នះ — តែបើឈ្នះដៃគូ ទំនាក់ទំនងយើងទាំងពីរអ្នកជាអ្នកចាញ់!",
        "subtitle": "ដោះស្រាយបញ្ហា = ឈ្នះទាំង 2 • ឈ្នះដៃគូ = ចាញ់ទាំង 2!",
    },

    # ───────── SCENE 4: CH 2 — 3 TOXIC FIGHT TRAPS ─────────
    {
        "id": "03a_trap_past",
        "voice": "srey",
        "chapter_idx": 2,
        "chapter_label": "03 3 Toxic Traps",
        "visual": "yt_three_fight_traps",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "soft_ping",
        "tts_text": "អន្ទាក់ទីមួយដែលបំផ្លាញស្នេហាគឺ ការគាស់កកាយរឿងចាស់! ឈ្លោះរឿងថ្ងៃនេះ តែយកកំហុសកាលពីប្រាំមួយខែមុនមកវាយប្រហារគ្នា!",
        "subtitle": "អន្ទាក់ #1៖ គាស់កកាយរឿងចាស់ យកកំហុសអតីតកាលមកវាយគ្នា!",
    },
    {
        "id": "03b_trap_silent",
        "voice": "ratana",
        "chapter_idx": 2,
        "chapter_label": "03 3 Toxic Traps",
        "visual": "yt_three_fight_traps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_flip",
        "tts_text": "ទីពីរ៖ ការដាក់ទោសដោយភាពស្ងាត់ស្ងៀម ឬ Silent Treatment! មិននិយាយរកគ្នាច្រើនថ្ងៃ រហូតបញ្ហាតូចក្លាយជាជញ្ជាំងទឹកកក!",
        "subtitle": "អន្ទាក់ #2៖ ស្ងាត់មិននិយាយរកគ្នា (Silent Treatment) បង្កជញ្ជាំងទឹកកក!",
    },
    {
        "id": "03c_trap_words",
        "voice": "srey",
        "chapter_idx": 2,
        "chapter_label": "03 3 Toxic Traps",
        "visual": "yt_three_fight_traps",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bell_pause",
        "tts_text": "និងទីបី៖ និយាយពាក្យប៉ះពាល់តម្លៃគ្នា ឬ ហ៊ានពាក្យថា «បែកគ្នា» ពេលកំពុងខឹង! កំហឹងរលាយក្នុងមួយម៉ោង តែស្នាមរបួសចាំពេញមួយឆ្នាំ!",
        "subtitle": "អន្ទាក់ #3៖ និយាយពាក្យដាក់គ្នា & ពាក្យ «បែក» ពេលកំពុងខឹង!",
    },

    # ───────── SCENE 5: CH 3 — THE 20-MINUTE COOL-DOWN RULE ─────────
    {
        "id": "04a_cool_spike",
        "voice": "ratana",
        "chapter_idx": 3,
        "chapter_label": "04 20-Min Pause Rule",
        "visual": "yt_cooldown_curve",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "soft_ping",
        "tts_text": "ពេលកំហឹងឡើងដល់កំពូល ខួរក្បាលផ្នែកហេតុផលរបស់យើងស្ទើរតែបិទ! បើបន្តឈ្លោះទៀត មានតែសម្ដីឈឺចាប់ប៉ុណ្ណោះដែលចេញមក!",
        "subtitle": "កំហឹងឡើងកំពូល = ខួរក្បាលហេតុផលបិទ (និយាយទៅមានតែឈឺចាប់)",
    },
    {
        "id": "04b_cool_pause",
        "voice": "srey",
        "chapter_idx": 3,
        "chapter_label": "04 20-Min Pause Rule",
        "visual": "yt_cooldown_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_pause",
        "tts_text": "ដូច្នេះចូរប្រើក្បួនសម្រាកម្ភៃនាទី! និយាយថា «អូនសុំសម្រាកម្ភៃនាទីឲ្យចិត្តត្រជាក់សិន រួចយើងមកនិយាយគ្នាបន្ត»!",
        "subtitle": "ក្បួនសម្រាក 20 នាទី៖ ប្រាប់ដៃគូច្បាស់ៗ ហើយត្រឡប់មកនិយាយគ្នា!",
    },
    {
        "id": "04c_cool_calm",
        "voice": "ratana",
        "chapter_idx": 3,
        "chapter_label": "04 20-Min Pause Rule",
        "visual": "yt_cooldown_curve",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bridge_rise",
        "tts_text": "ការសុំសម្រាកម្ភៃនាទី មិនមែនជាការរត់គេចទេ — តែជាការការពារកុំឲ្យយើងនិយាយពាក្យដែលស្តាយក្រោយពេញមួយជីវិត!",
        "subtitle": "សម្រាក 20 នាទី ≠ រត់គេច • គឺការពារកុំឲ្យនិយាយពាក្យស្តាយក្រោយ!",
    },

    # ───────── SCENE 6: CH 4 — "YOU ALWAYS..." VS "I FEEL..." ─────────
    {
        "id": "05a_stmt_blame",
        "voice": "srey",
        "chapter_idx": 4,
        "chapter_label": "05 I-Statements",
        "visual": "yt_i_statements",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "ពាក្យចាប់ផ្ដើមមួយម៉ាត់ អាចប្តូរទិសដៅការឈ្លោះគ្នាទាំងមូល! បើអ្នកផ្ដើមដោយ «អ្នកឯងតែងតែ...» ដៃគូនឹងការពារខ្លួនភ្លាម!",
        "subtitle": "ចៀសវាង៖ «អ្នកឯងតែងតែ...» (បង្កឲ្យដៃគូការពារខ្លួនភ្លាម)",
    },
    {
        "id": "05b_stmt_feel",
        "voice": "ratana",
        "chapter_idx": 4,
        "chapter_label": "05 I-Statements",
        "visual": "yt_i_statements",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_chime",
        "tts_text": "សាកប្តូរមកនិយាយថា «បងមានអារម្មណ៍តូចចិត្ត ពេលអូនមិនបានប្រាប់បងជាមុន» — នេះជារបៀបប្រាប់អារម្មណ៍ មិនមែនចោទប្រកាន់!",
        "subtitle": "ប្តូរមក៖ «ខ្ញុំមានអារម្មណ៍... ពេល...» (បើកចិត្តស្ដាប់ មិនចោទប្រកាន់)",
    },
    {
        "id": "05c_stmt_listen",
        "voice": "srey",
        "chapter_idx": 4,
        "chapter_label": "05 I-Statements",
        "visual": "yt_i_statements",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ហើយពេលដៃគូនិយាយ សូមស្ដាប់ដើម្បីយល់ពីរបួសក្នុងចិត្តគាត់ — មិនមែនស្ដាប់ដើម្បីរកពាក្យតបតវិញទេ!",
        "subtitle": "ស្ដាប់ដើម្បីយល់អារម្មណ៍ដៃគូ — មិនមែនស្ដាប់ដើម្បីតបត!",
    },

    # ───────── SCENE 7: CH 5 — 3-STEP HEALTHY REPAIR MATRIX ─────────
    {
        "id": "06a_rep_blame",
        "voice": "ratana",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Repair",
        "visual": "yt_repair_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "soft_ping",
        "tts_text": "សូមអនុវត្តតារាងផ្លាស់ប្តូរបីជំហាននេះ! ទីមួយ៖ ប្តូរពីពាក្យចោទ «អ្នកតែងតែ» មកជាប្រយោគ «ខ្ញុំមានអារម្មណ៍»!",
        "subtitle": "ជំហាន #1៖ ប្តូរ «អ្នកតែងតែ...» → «ខ្ញុំមានអារម្មណ៍...»",
    },
    {
        "id": "06b_rep_silent",
        "voice": "srey",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Repair",
        "visual": "yt_repair_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_pause",
        "tts_text": "ទីពីរ៖ ប្តូរពីការស្ងាត់មិននិយាយរកគ្នាច្រើនថ្ងៃ មកជាការសុំសម្រាកម្ភៃនាទី ហើយត្រឡប់មកដោះស្រាយ!",
        "subtitle": "ជំហាន #2៖ ប្តូរ Silent Treatment → សម្រាក 20 នាទី & ត្រឡប់មក!",
    },
    {
        "id": "06c_rep_win",
        "voice": "ratana",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Repair",
        "visual": "yt_repair_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bridge_rise",
        "tts_text": "និងទីបី៖ ប្តូរពីគោលដៅ «ចង់ឈ្នះសម្ដី» មកជា «ចង់ការពារក្តីស្រឡាញ់របស់យើងទាំងពីរ»!",
        "subtitle": "ជំហាន #3៖ ប្តូរ «ចង់ឈ្នះសម្ដី» → «ការពារក្តីស្រឡាញ់»!",
    },

    # ───────── SCENE 8: CH 6 — REBUILDING TRUST AFTER A FIGHT ─────────
    {
        "id": "07a_after_sorry",
        "voice": "srey",
        "chapter_idx": 6,
        "chapter_label": "07 Rebuild Trust",
        "visual": "yt_after_fight_trust",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "heart_chime",
        "tts_text": "ក្រោយឈ្លោះគ្នារួច អ្នកដែលនិយាយ «សុំទោស» មុន មិនមែនជាអ្នកចាញ់ទេ — តែជាអ្នកដែលឲ្យតម្លៃទំនាក់ទំនងជាងអត្តា!",
        "subtitle": "និយាយ «សុំទោស» មុន ≠ ចាញ់ • គឺឲ្យតម្លៃស្នេហាជាងអត្តា!",
    },
    {
        "id": "07b_after_hug",
        "voice": "ratana",
        "chapter_idx": 6,
        "chapter_label": "07 Rebuild Trust",
        "visual": "yt_after_fight_trust",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "សាកអោបគ្នាមួយភ្លែត ហើយនិយាយថា «អរគុណដែលនៅស្ដាប់គ្នា» — កំហឹងនឹងរលាយលឿនជាងការពន្យល់មួយរយពាក្យ!",
        "subtitle": "អោបគ្នា + «អរគុណដែលស្ដាប់គ្នា» = រំលាយកំហឹងលឿនជាង 100 ពាក្យ!",
    },
    {
        "id": "07c_after_close",
        "voice": "srey",
        "chapter_idx": 6,
        "chapter_label": "07 Rebuild Trust",
        "visual": "yt_after_fight_trust",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bridge_rise",
        "tts_text": "បញ្ហាមួយដែលដោះស្រាយបានដោយការយល់ចិត្ត នឹងក្លាយជាស្ពានធ្វើឲ្យស្នេហាអ្នកទាំងពីរកាន់តែយល់ចិត្តគ្នាជាងមុន!",
        "subtitle": "ដោះស្រាយបញ្ហាដោយយល់ចិត្ត = ស្ពានធ្វើឲ្យស្នេហាកាន់តែរឹងមាំ!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "ratana",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ យើងពីរនាក់ ទល់នឹងបញ្ហា។ ទីពីរ៖ កុំគាស់កកាយរឿងចាស់។ ទីបី៖ សម្រាកម្ភៃនាទីពេលកំហឹងឡើង!",
        "subtitle": "1. Team vs Problem • 2. កុំគាស់រឿងចាស់ • 3. សម្រាក 20 នាទី!",
    },
    {
        "id": "08b_rules_45",
        "voice": "srey",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bridge_rise",
        "tts_text": "ទីបួន៖ ប្រើប្រយោគ «ខ្ញុំមានអារម្មណ៍» ជំនួសការចោទប្រកាន់។ ហើយទីប្រាំ៖ ហ៊ានសុំទោស និងអោបគ្នាឲ្យលឿន!",
        "subtitle": "4. ប្រើ «ខ្ញុំមានអារម្មណ៍...» • 5. សុំទោស & អោបគ្នាឲ្យលឿន!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "ratana",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "តើចំណុចមួយណាដែលគូស្នេហ៍អ្នកគួរសាកអនុវត្តមុនគេ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីប្រាំបួន៖ ការផ្លាស់ប្តូរមួយភាគរយជារៀងរាល់ថ្ងៃ!",
        "subtitle": "ចំណុចណាដែលអ្នកចង់អនុវត្តមុន? Comment & Subscribe តាមដានភាគទី 9!",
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


def make_harmony_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "bell_pause":
        n = int(0.45 * sr)
        t = np.linspace(0, 0.45, n, dtype=np.float32)
        bell = (0.24 * np.sin(2 * np.pi * 587.33 * t) + 0.12 * np.sin(2 * np.pi * 1174.66 * t)) * np.exp(-t * 6.0)
        return (bell * _env(n, 0.005, 0.09, sr)).astype(np.float32)
    if kind == "heart_chime":
        n = int(0.44 * sr)
        t = np.linspace(0, 0.44, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.5)
        t2 = np.maximum(0.0, t - 0.11)
        c2 = 0.24 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 5.2) * (t >= 0.11)
        return ((c1 + c2) * _env(n, 0.005, 0.09, sr)).astype(np.float32)
    if kind == "bridge_rise":
        n = int(0.50 * sr)
        t = np.linspace(0, 0.50, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 293.66 * t) * np.exp(-t * 4.8)
        t2 = np.maximum(0.0, t - 0.10)
        c2 = 0.20 * np.sin(2 * np.pi * 369.99 * t2) * np.exp(-t2 * 4.5) * (t >= 0.10)
        t3 = np.maximum(0.0, t - 0.20)
        c3 = 0.25 * np.sin(2 * np.pi * 440.00 * t3) * np.exp(-t3 * 4.0) * (t >= 0.20)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.09, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.62 * sr)
        t = np.linspace(0, 0.62, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 293.66 * t)
            + 0.15 * np.sin(2 * np.pi * 369.99 * t)
            + 0.15 * np.sin(2 * np.pi * 440.00 * t)
            + 0.14 * np.sin(2 * np.pi * 554.37 * t)
        ) * np.exp(-t * 3.8)
        return (chord * _env(n, 0.010, 0.12, sr)).astype(np.float32)
    if kind == "soft_ping":
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        ping = 0.26 * np.sin(2 * np.pi * 880.0 * t) * np.exp(-t * 11.0)
        return (ping * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.28 * sr)
    t = np.linspace(0, 0.28, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.28)) ** 1.5).astype(np.float32)


def synth_acoustic_rhodes_duet(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 92 BPM Warm Acoustic Guitar & Soft Rhodes Duet (Dmaj7 -> Bm7 -> Gmaj7 -> A6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 92.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [293.66, 369.99, 440.00, 554.37],  # Dmaj7
        [246.94, 293.66, 369.99, 440.00],  # Bm7
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [220.00, 277.18, 329.63, 369.99],  # A6
    ]
    bass_notes = [146.83, 123.47, 98.00, 110.00]
    plucks = [
        [(0.0, 293.66), (0.5, 440.00), (1.0, 554.37), (2.0, 440.00), (3.0, 369.99)],
        [(0.0, 246.94), (0.5, 369.99), (1.5, 440.00), (2.5, 369.99), (3.5, 293.66)],
        [(0.0, 196.00), (1.0, 293.66), (1.5, 369.99), (2.5, 440.00), (3.5, 369.99)],
        [(0.0, 220.00), (1.0, 329.63), (2.0, 369.99), (3.0, 329.63)],
    ]

    rng = np.random.default_rng(8081)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    soft_kick = 0.14 * np.sin(2 * np.pi * (70 * np.exp(-kt * 20) + 40) * kt) * np.exp(-kt * 16)

    sn = int(0.032 * sr)
    st = np.linspace(0, 0.032, sn, dtype=np.float32)
    brush = 0.020 * uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=8) * np.exp(-st * 72)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm Rhodes pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.10, 0.25, sr)
        for j, freq in enumerate(chord):
            tone = 0.072 * np.sin(2 * np.pi * freq * t) + 0.015 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.4)
            pan = 0.35 + 0.30 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Gentle acoustic fingerstyle pluck
        for step_b, gf in plucks[b % len(plucks)]:
            gs0 = b0 + int(round(step_b * beat * sr))
            gl = min(n - gs0, int(0.90 * sr))
            if gl <= 0:
                continue
            tg = np.arange(gl, dtype=np.float32) / sr
            pluck = (0.058 * np.sin(2 * np.pi * gf * tg) + 0.020 * np.sin(2 * np.pi * gf * 2.0 * tg) * np.exp(-tg * 6.0)) * np.exp(-tg * 3.6)
            pluck *= _env(gl, 0.005, 0.08, sr)
            pan = 0.42 + 0.16 * math.cos(step_b)
            bgm[gs0 : gs0 + gl, 0] += pluck * (1.0 - pan)
            bgm[gs0 : gs0 + gl, 1] += pluck * pan

        # 3. Warm upright bass root
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.5, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(1.0 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.13 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.2) * _env(bl, 0.015, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Gentle heartbeat pulse
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += soft_kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += soft_kick[:kl]
        for s_i in range(4):
            ss0 = b0 + int(round((s_i + 0.5) * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += brush[:sl] * 0.85
                bgm[ss0 : ss0 + sl, 1] += brush[:sl] * 1.15

    fade_in = min(n, int(1.2 * sr))
    fade_out = min(n, int(2.8 * sr))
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

        sfx = make_harmony_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_acoustic_rhodes_duet(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 8 — ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! (Team vs. Problem: Healthy Couple Fights)",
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

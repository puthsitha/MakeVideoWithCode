"""
Personal YouTube Season 1 — Topic 7: Dual-Voice Cue-Exact Khmer VO (khunneary_female.wav + chavchet_male.wav)
+ Original 96 BPM Soft Ambient Piano & Warm Lo-Fi Harp Groove + Mindful Foley SFX (-16 LUFS)
Topic: កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ
Outputs (inside personal/youtube/season_1/topic7/output/):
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
    "lina": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
    "piseth": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "lina": OUT_DIR / "ref_lina_khunneary_mono.wav",
    "piseth": OUT_DIR / "ref_piseth_chavchet_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer mindset & self-worth cues across 9 editorial scenes (~4.2 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — THE 2-MINUTE MOOD KILLER ─────────
    {
        "id": "00a_cold_scroll",
        "voice": "lina",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_compare",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "page_flip",
        "tts_text": "ព្រឹកឡើងអារម្មណ៍ល្អធម្មតាសោះ តែគ្រាន់តែអូសមើលហ្វេសប៊ុកពីរនាទី ឃើញមិត្តភក្តិរៀបការ ទិញផ្ទះ ឡើងតំណែង...",
        "subtitle": "ព្រឹកឡើងអារម្មណ៍ល្អសោះ តែអូសមើល Feed 2 នាទី ឃើញគេទិញផ្ទះ រៀបការ ឡើងតំណែង...",
    },
    {
        "id": "00b_cold_drop",
        "voice": "lina",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_compare",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "mirror_ping",
        "tts_text": "រំពេចនោះ អារម្មណ៍យើងធ្លាក់ចុះភ្លាម! ហើយចាប់ផ្តើមសួរខ្លួនឯងថា ហេតុអ្វីបានជាអាយុប៉ុនគ្នា តែគេទៅមុខលឿនម្ល៉េះ?",
        "subtitle": "ភ្លាមៗអារម្មណ៍ធ្លាក់ចុះ៖ «ហេតុអ្វីអាយុប៉ុនគ្នា តែគេទៅមុខលឿនម្ល៉េះ?»",
    },
    {
        "id": "00c_cold_truth",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_compare",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិតអ្នកមិនបានយឺតទេ! អ្នកគ្រាន់តែកំពុងប្រៀបធៀបជីវិតពិតក្រោយឆាករបស់អ្នក ជាមួយឈុតឆាកល្អបំផុតមួយភាគរយរបស់គេប៉ុណ្ណោះ!",
        "subtitle": "អ្នកមិនបានយឺតទេ — អ្នកគ្រាន់តែប្រៀបក្រោយឆាកយើង នឹង Highlight 1% របស់គេ!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "soft_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីប្រាំពីរ! កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ — របៀបឈ្នះអារម្មណ៍ច្រណែន និងរកសន្តិភាពផ្លូវចិត្តឡើងវិញ!",
        "subtitle": "ភាគទី 7៖ កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ — ឈ្នះការច្រណែន & ស្តារសន្តិភាពចិត្ត!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "lina",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bloom_rise",
        "tts_text": "ក្នុងវីដេអូនេះ យើងនឹងបកស្រាយល្បិចមួយភាគរយលើអ៊ីនធឺណិត ពេលវេលារីករបស់មនុស្សម្នាក់ៗ និងវិធីបីជំហានឈប់ប្រៀបធៀប!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ Highlight 1% vs 99% • នាឡិកាជីវិតផ្សេងគ្នា • Detox 3 ជំហាន!",
    },

    # ───────── SCENE 3: CH 1 — HIGHLIGHT REEL 1% VS BEHIND-THE-SCENES 99% ─────────
    {
        "id": "02a_stage_reel",
        "voice": "lina",
        "chapter_idx": 1,
        "chapter_label": "02 Highlight vs Reality",
        "visual": "yt_highlight_vs_bts",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "សូមមើលឲ្យច្បាស់! នៅលើអនឡាញ មនុស្សគ្រប់គ្នាបង្ហោះតែស្នាមញញឹម ជោគជ័យ ផ្ទះស្អាត និងដំណើរកម្សាន្ត — នោះគឺមួយភាគរយលើឆាក!",
        "subtitle": "លើអនឡាញ (1% Highlight)៖ បង្ហោះតែស្នាមញញឹម ជោគជ័យ និងរូបភាពស្អាតៗ!",
    },
    {
        "id": "02b_stage_bts",
        "voice": "piseth",
        "chapter_idx": 1,
        "chapter_label": "02 Highlight vs Reality",
        "visual": "yt_highlight_vs_bts",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "mirror_ping",
        "tts_text": "ប៉ុន្តែគ្មាននរណាបង្ហោះយប់ដែលគេយំ បំណុលដែលគេសង ឬ កំហុសដែលគេធ្លាប់ដួលទេ — នោះគឺកៅសិបប្រាំបួនភាគរយក្រោយឆាក!",
        "subtitle": "ក្រោយឆាក (99% Reality)៖ ភាពហត់នឿយ បំណុល និងយប់ដែលដួលតែម្នាក់ឯង!",
    },
    {
        "id": "02c_stage_unfair",
        "voice": "piseth",
        "chapter_idx": 1,
        "chapter_label": "02 Highlight vs Reality",
        "visual": "yt_highlight_vs_bts",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ដូច្នេះពេលអ្នកយកជីវិតពេញទាំងមូលរបស់អ្នក មកប្រៀបនឹងរូបថតកាត់តរបស់គេ — ការប្រៀបធៀបនោះអយុត្តិធម៌តាំងពីដំបូងម៉្លេះ!",
        "subtitle": "យកជីវិតពិត 99% មកប្រៀបនឹងរូបកាត់ត 1% = អយុត្តិធម៌តាំងពីដំបូង!",
    },

    # ───────── SCENE 4: CH 2 — 3 HIDDEN COSTS OF CONSTANT COMPARISON ─────────
    {
        "id": "03a_cost_joy",
        "voice": "lina",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_comparison_costs",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "mirror_ping",
        "tts_text": "ការប្រៀបធៀបខ្លួនឯងរាល់ថ្ងៃ ធ្វើឲ្យបាត់បង់អ្វីខ្លះ? ទីមួយ៖ វាលួចសម្លាប់ក្តីរីករាយលើអ្វីដែលអ្នកខំរកបានដោយញើសឈាម!",
        "subtitle": "តម្លៃបង់ #1៖ លួចក្តីរីករាយពីសមិទ្ធផលដែលអ្នកខំសាងដោយញើសឈាម!",
    },
    {
        "id": "03b_cost_money",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_comparison_costs",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_flip",
        "tts_text": "ទីពីរ៖ វាជំរុញឲ្យអ្នកចាយលុយលើរបស់មិនចាំបាច់ ដើម្បីរត់ដេញតាមល្បឿនអ្នកដទៃ រហូតជាប់បំណុល!",
        "subtitle": "តម្លៃបង់ #2៖ ចាយលុយហួសសមត្ថភាពដើម្បីរត់តាមគេ រហូតជាប់បំណុល!",
    },
    {
        "id": "03c_cost_focus",
        "voice": "lina",
        "chapter_idx": 2,
        "chapter_label": "03 3 Hidden Costs",
        "visual": "yt_comparison_costs",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "soft_chime",
        "tts_text": "និងទីបី៖ រាល់នាទីដែលអ្នកអង្គុយច្រណែនគេ គឺជានាទីដែលអ្នកបាត់បង់ការផ្ដោតអារម្មណ៍ក្នុងការកសាងជីវិតខ្លួនឯង!",
        "subtitle": "តម្លៃបង់ #3៖ ខាតពេល និងថាមពលផ្តោតលើការអភិវឌ្ឍខ្លួនឯង!",
    },

    # ───────── SCENE 5: CH 3 — DIFFERENT TIMELINES, SAME WORTH ─────────
    {
        "id": "04a_time_race",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 Your Own Timeline",
        "visual": "yt_timeline_bloom",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "soft_chime",
        "tts_text": "ចូរចងចាំថា ជីវិតមនុស្សមិនមែនជាការប្រណាំងលើផ្លូវតែមួយទេ! ម្នាក់ៗមានចំណុចចាប់ផ្តើម និងរដូវកាលរីកផ្កាខុសៗគ្នា!",
        "subtitle": "ជីវិតមិនមែនការប្រណាំងផ្លូវតែមួយទេ — ម្នាក់ៗមានរដូវកាលរីកផ្កាផ្សេងគ្នា!",
    },
    {
        "id": "04b_time_seasons",
        "voice": "lina",
        "chapter_idx": 3,
        "chapter_label": "04 Your Own Timeline",
        "visual": "yt_timeline_bloom",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bloom_rise",
        "tts_text": "អ្នកខ្លះជោគជ័យតាំងពីអាយុម្ភៃពីរឆ្នាំ តែអ្នកខ្លះទៀតចាប់ផ្តើមរឹងមាំខ្លាំងនៅអាយុសាមសិប ឬ សាមសិបប្រាំឆ្នាំ — វាមិនមែនជាការចាញ់ទេ!",
        "subtitle": "អ្នកខ្លះរីកអាយុ 22 • អ្នកខ្លះរីកអាយុ 30 ឬ 35 — យឺតបន្តិច មិនមែនចាញ់ទេ!",
    },
    {
        "id": "04c_time_roots",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 Your Own Timeline",
        "visual": "yt_timeline_bloom",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "warm_chord",
        "tts_text": "ដូចដើមឫស្សីអ៊ីចឹង វាចំណាយពេលចាក់ឫសក្រោមដីយ៉ាងជ្រៅជាច្រើនឆ្នាំ — មុននឹងលូតឡើងខ្ពស់ត្រដែតគួរឲ្យភ្ញាក់ផ្អើល!",
        "subtitle": "ដូចដើមឫស្សី៖ ចាក់ឫសជ្រៅក្រោមដីមុន → ទើបលូតឡើងខ្ពស់ និងរឹងមាំ!",
    },

    # ───────── SCENE 6: CH 4 — THE ONLY FAIR COMPARISON (YESTERDAY'S YOU) ─────────
    {
        "id": "05a_fair_mirror",
        "voice": "lina",
        "chapter_idx": 4,
        "chapter_label": "05 Compare With Yourself",
        "visual": "yt_yesterday_you",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "mirror_ping",
        "tts_text": "ប្រសិនបើអ្នកពិតជាចង់ប្រៀបធៀប សូមប្រៀបធៀបអ្នកថ្ងៃនេះ ជាមួយខ្លួនអ្នកកាលពីមួយឆ្នាំមុន!",
        "subtitle": "ការប្រៀបធៀបតែមួយដែលយុត្តិធម៌៖ អ្នកថ្ងៃនេះ vs ខ្លួនអ្នក 1 ឆ្នាំមុន!",
    },
    {
        "id": "05b_fair_check",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 Compare With Yourself",
        "visual": "yt_yesterday_you",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "តើឆ្នាំនេះអ្នកចេះគ្រប់គ្រងអារម្មណ៍ល្អជាងមុនទេ? ចេះសន្សំលុយជាងមុនទេ? ឬ ចេះរើសមនុស្សល្អៗជុំវិញខ្លួនជាងមុនទេ?",
        "subtitle": "សួរខ្លួនឯង៖ តើចិត្តស្ងប់ជាងមុន? សន្សំលុយល្អជាងមុន? ចេះរៀនថ្មីជាងមុន?",
    },
    {
        "id": "05c_fair_win",
        "voice": "lina",
        "chapter_idx": 4,
        "chapter_label": "05 Compare With Yourself",
        "visual": "yt_yesterday_you",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bloom_rise",
        "tts_text": "ទោះបីជាអ្នករីកចម្រើនជាងម្សិលមិញតែមួយជំហានតូចក៏ដោយ — នោះគឺជាជ័យជម្នះពិតប្រាកដដែលគ្មាននរណាដណ្តើមបាន!",
        "subtitle": "រីកចម្រើនជាងម្សិលមិញតែ 1 ជំហានតូច = ជ័យជម្នះពិតប្រាកដ!",
    },

    # ───────── SCENE 7: CH 5 — 3-STEP COMPARISON DETOX MATRIX ─────────
    {
        "id": "06a_detox_mute",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Detox",
        "visual": "yt_detox_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "notification_mute",
        "tts_text": "នេះជាវិធីបន្សាបការប្រៀបធៀបបីជំហាន! ទីមួយ៖ ហ៊ានចុច Mute ឬ Unfollow គណនីណាដែលធ្វើឲ្យអ្នកអានហើយចិត្តមិនស្ងប់!",
        "subtitle": "ជំហាន #1៖ Mute ឬ Unfollow គណនីដែលធ្វើឲ្យអ្នកមើលហើយមិនស្ងប់ចិត្ត!",
    },
    {
        "id": "06b_detox_envy",
        "voice": "lina",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Detox",
        "visual": "yt_detox_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីពីរ៖ ប្តូរពីអារម្មណ៍ច្រណែន ទៅជាការចង់រៀន! សួរថា «តើគាត់មានទម្លាប់អ្វីល្អ ដែលខ្ញុំអាចរៀនយកមកអនុវត្តបាន?»",
        "subtitle": "ជំហាន #2៖ ប្តូរការច្រណែន → ជាការរៀនសូត្រពីទម្លាប់ល្អរបស់គេ!",
    },
    {
        "id": "06c_detox_journal",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 3-Step Detox",
        "visual": "yt_detox_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bloom_rise",
        "tts_text": "និងទីបី៖ មុនចូលគេង សរសេររឿងល្អបីយ៉ាងដែលអ្នកមាន និងខំធ្វើបាននៅថ្ងៃនេះ ដើម្បីឲ្យខួរក្បាលរៀនដឹងគុណ!",
        "subtitle": "ជំហាន #3៖ កត់រឿងល្អ 3 យ៉ាងរៀងរាល់យប់ ដើម្បីបង្វឹកចិត្តឲ្យចេះដឹងគុណ!",
    },

    # ───────── SCENE 8: CH 6 — PROTECTING YOUR GRATITUDE & PEACE ─────────
    {
        "id": "07a_peace_content",
        "voice": "lina",
        "chapter_idx": 6,
        "chapter_label": "07 Daily Peace",
        "visual": "yt_gratitude_shield",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "warm_chord",
        "tts_text": "ពេលអ្នកចេះអរគុណចំពោះដំណើរខ្លួនឯង ចិត្តអ្នកនឹងធូរស្រាល ហើយការងារ និងទំនាក់ទំនងក៏ចាប់ផ្តើមរីកចម្រើនដោយស្វ័យប្រវត្តិ!",
        "subtitle": "ចិត្តស្ងប់ & ចេះដឹងគុណ = ការងារ & ទំនាក់ទំនងរីកចម្រើនកាន់តែល្អ!",
    },
    {
        "id": "07b_peace_enough",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 Daily Peace",
        "visual": "yt_gratitude_shield",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "អ្នកមានប៉ុណ្ណា ក៏នៅតែមានអ្នកមានជាងអ្នក — ដូច្នេះសុភមង្គលពិត គឺការដឹងថាពេលណា «គ្រប់គ្រាន់» សម្រាប់ចិត្តខ្លួនឯង!",
        "subtitle": "តែងតែមានអ្នកមានជាង — សុភមង្គលពិតគឺការដឹងពាក្យថា «គ្រប់គ្រាន់»!",
    },
    {
        "id": "07c_peace_garden",
        "voice": "lina",
        "chapter_idx": 6,
        "chapter_label": "07 Daily Peace",
        "visual": "yt_gratitude_shield",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "bloom_rise",
        "tts_text": "ឈប់ឈរមើលសួនផ្កាអ្នកជិតខាង ហើយយកទឹកនោះមកស្រោចសួនផ្កាខ្លួនឯង — មិនយូរទេ វានឹងរីកស្គុះស្គាយយ៉ាងស្រស់ស្អាត!",
        "subtitle": "ឈប់មើលសួនអ្នកដទៃ — យកទឹកមកស្រោចសួនខ្លួនឯង ទើបរីកស្អាត!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_peace_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ចាំថាអនឡាញគឺមួយភាគរយ មិនមែនជីវិតពេញទេ។ ទីពីរ៖ ទទួលយកនាឡិកាជីវិតផ្ទាល់ខ្លួន។ ទីបី៖ Mute គណនីដែលបំបាក់ទឹកចិត្ត!",
        "subtitle": "1. អនឡាញ = 1% ប៉ុណ្ណោះ • 2. គោរពនាឡិកាខ្លួនឯង • 3. Mute Feed អវិជ្ជមាន",
    },
    {
        "id": "08b_rules_45",
        "voice": "lina",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_peace_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bloom_rise",
        "tts_text": "ទីបួន៖ ប្រៀបធៀបតែជាមួយខ្លួនអ្នកកាលពីម្សិលមិញប៉ុណ្ណោះ។ ហើយទីប្រាំ៖ សរសេររឿងល្អបីយ៉ាងរៀងរាល់យប់មុនចូលគេង!",
        "subtitle": "4. ប្រៀបធៀបតែនឹងខ្លួនឯងម្សិលមិញ • 5. កត់រឿងល្អ 3 យ៉ាងរាល់យប់!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_peace_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "តើរឿងល្អមួយណាដែលអ្នកចង់អរគុណខ្លួនឯងនៅថ្ងៃនេះ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីប្រាំបី៖ ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់!",
        "subtitle": "រឿងល្អណាដែលអ្នកអរគុណខ្លួនឯងថ្ងៃនេះ? Comment & Subscribe តាមដានភាគទី 8!",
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


def make_mind_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "mirror_ping":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        ping = 0.28 * np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t * 10.0)
        return (ping * _env(n, 0.004, 0.07, sr)).astype(np.float32)
    if kind == "notification_mute":
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, dtype=np.float32)
        f = 880.0 - 440.0 * (t / 0.28)
        mute = 0.28 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 11.0)
        return (mute * _env(n, 0.004, 0.05, sr)).astype(np.float32)
    if kind == "bloom_rise":
        n = int(0.48 * sr)
        t = np.linspace(0, 0.48, n, dtype=np.float32)
        c1 = 0.22 * np.sin(2 * np.pi * 440.0 * t) * np.exp(-t * 5.0)
        t2 = np.maximum(0.0, t - 0.09)
        c2 = 0.22 * np.sin(2 * np.pi * 554.37 * t2) * np.exp(-t2 * 4.8) * (t >= 0.09)
        t3 = np.maximum(0.0, t - 0.18)
        c3 = 0.26 * np.sin(2 * np.pi * 659.25 * t3) * np.exp(-t3 * 4.2) * (t >= 0.18)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.09, sr)).astype(np.float32)
    if kind == "warm_chord":
        n = int(0.60 * sr)
        t = np.linspace(0, 0.60, n, dtype=np.float32)
        chord = (
            0.18 * np.sin(2 * np.pi * 261.63 * t)
            + 0.16 * np.sin(2 * np.pi * 329.63 * t)
            + 0.16 * np.sin(2 * np.pi * 392.00 * t)
            + 0.14 * np.sin(2 * np.pi * 493.88 * t)
        ) * np.exp(-t * 3.8)
        return (chord * _env(n, 0.010, 0.12, sr)).astype(np.float32)
    if kind == "soft_chime":
        n = int(0.40 * sr)
        t = np.linspace(0, 0.40, n, dtype=np.float32)
        tone = 0.26 * np.sin(2 * np.pi * 783.99 * t) * np.exp(-t * 8.0)
        return (tone * _env(n, 0.005, 0.08, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.30 * sr)
    t = np.linspace(0, 0.30, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.30)) ** 1.5).astype(np.float32)


def synth_ambient_piano_harp(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 96 BPM Soft Ambient Piano & Warm Lo-Fi Harp Groove (Am9 -> Fmaj7 -> Cmaj7 -> G6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 96.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63],          # Fmaj7
        [261.63, 329.63, 392.00, 493.88],          # Cmaj7
        [196.00, 246.94, 293.66, 329.63],          # G6
    ]
    bass_notes = [110.00, 87.31, 130.81, 98.00]
    arps = [
        [(0.0, 493.88), (0.5, 440.00), (1.0, 392.00), (2.0, 523.25), (3.0, 392.00)],
        [(0.0, 329.63), (0.5, 440.00), (1.5, 523.25), (2.5, 440.00), (3.5, 349.23)],
        [(0.0, 392.00), (1.0, 493.88), (1.5, 523.25), (2.5, 493.88), (3.5, 392.00)],
        [(0.0, 329.63), (1.0, 392.00), (2.0, 440.00), (3.0, 392.00)],
    ]

    rng = np.random.default_rng(7071)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    soft_kick = 0.15 * np.sin(2 * np.pi * (74 * np.exp(-kt * 22) + 42) * kt) * np.exp(-kt * 16)

    sn = int(0.035 * sr)
    st = np.linspace(0, 0.035, sn, dtype=np.float32)
    brush = 0.022 * uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=8) * np.exp(-st * 70)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm felt-piano ambient pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.09, 0.25, sr)
        for j, freq in enumerate(chord):
            tone = 0.072 * np.sin(2 * np.pi * freq * t) + 0.016 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 2.0)
            pan = 0.36 + 0.28 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Gentle lo-fi harp arpeggio
        for step_b, hf in arps[b % len(arps)]:
            hs0 = b0 + int(round(step_b * beat * sr))
            hl = min(n - hs0, int(0.85 * sr))
            if hl <= 0:
                continue
            th = np.arange(hl, dtype=np.float32) / sr
            pluck = (0.056 * np.sin(2 * np.pi * hf * th) + 0.016 * np.sin(2 * np.pi * hf * 2.0 * th)) * np.exp(-th * 3.8)
            pluck *= _env(hl, 0.006, 0.09, sr)
            pan = 0.44 + 0.14 * math.sin(step_b)
            bgm[hs0 : hs0 + hl, 0] += pluck * (1.0 - pan)
            bgm[hs0 : hs0 + hl, 1] += pluck * pan

        # 3. Soft warm bass root
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.5, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(1.0 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.13 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.3) * _env(bl, 0.015, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Minimal calm pulse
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

        sfx = make_mind_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_ambient_piano_harp(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 7 — កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! (Stop Comparing Your Behind-the-Scenes)",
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

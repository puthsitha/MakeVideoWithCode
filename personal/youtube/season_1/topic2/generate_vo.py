"""
Personal YouTube Season 1 — Topic 2: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + khunneary_female.wav)
+ Warm 84 BPM Acoustic Guitar & Felt-Piano Sunset Ballad + Gentle Relationship Foley SFX (-16 LUFS)
Topic: អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ
Outputs (inside personal/youtube/season_1/topic2/output/):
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
    "bopha": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "dara": OUT_DIR / "ref_dara_chavchet_mono.wav",
    "bopha": OUT_DIR / "ref_bopha_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer couple & emotional presence cues across 9 editorial scenes (~4.8 min total)
# All numbers spelled out cleanly in Khmer words inside `tts_text` for natural VoxCPM2 speech!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — SITTING CLOSE, HEARTS FAR APART ─────────
    {
        "id": "00a_cold_table",
        "voice": "bopha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_dinner",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "phone_ping",
        "tts_text": "ធ្លាប់មានអារម្មណ៍បែបនេះអត់? អង្គុយតុបាយជាមួយមនុស្សដែលយើងស្រឡាញ់ ចម្ងាយគ្នាត្រឹមតែកន្លះម៉ែត្រសោះ តែម្នាក់ៗបែរជាឱនមុខមើលទូរស័ព្ទរៀងៗខ្លួន ស្ងាត់ជ្រងំដូចអ្នកដទៃ។",
        "subtitle": "អង្គុយជិតគ្នាត្រឹម 0.5 ម៉ែត្រ — តែម្នាក់ៗឱនមើលទូរស័ព្ទ ស្ងាត់ដូចអ្នកដទៃ!",
    },
    {
        "id": "00b_cold_lonely",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_dinner",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "sigh_chime",
        "tts_text": "ដឹងអត់ថា អារម្មណ៍ឯកាបំផុតក្នុងជីវិត មិនមែនជាការរស់នៅតែម្នាក់ឯងទេ តែគឺការអង្គុយជាប់គ្នាជាមួយដៃគូ ហើយមានអារម្មណ៍ថាគេគ្មានចិត្តនៅទីនេះជាមួយយើង!",
        "subtitle": "ឯកាបំផុតមិនមែននៅម្នាក់ឯងទេ — តែគឺអង្គុយជិតគ្នា ហើយចិត្តនៅឆ្ងាយ!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "bopha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_dinner",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_warm",
        "tts_text": "ការពិតគឺ ក្តីស្រឡាញ់កម្រនឹងបែកបាក់ដោយសាររឿងឈ្លោះគ្នាធំៗតែមួយលើកណាស់ តែវាសាបរលាបទៅបន្តិចម្តងៗ ដោយសារភាពព្រងើយកន្តើយតូចៗជារៀងរាល់ថ្ងៃ!",
        "subtitle": "ក្តីស្រឡាញ់មិនស្លាប់ដោយសារជម្លោះធំ ១ លើកទេ — តែសាបដោយសារព្រងើយកន្តើយរាល់ថ្ងៃ!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_main",
        "voice": "dara",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "page_turn",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីពីរនៃមេរៀនជីវិត និងទំនាក់ទំនង! អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ — របៀបស្តារក្តីស្រឡាញ់ និងភាពកក់ក្តៅឡើងវិញក្នុងសម័យទូរស័ព្ទ។",
        "subtitle": "ភាគទី 2៖ អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ — វិធីស្តារក្តីស្រឡាញ់ក្នុងសម័យទូរស័ព្ទ",
    },
    {
        "id": "01b_title_promise",
        "voice": "bopha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "bell_resolve",
        "tts_text": "ក្នុងវីដេអូនេះ យើងនឹងស្វែងយល់ពីអាការៈញៀនទូរស័ព្ទបំផ្លាញស្នេហា សញ្ញាស្ងាត់ទាំងបួន ចិត្តវិទ្យានៃការស្នើសុំការយកចិត្តទុកដាក់ និងទម្លាប់ម្ភៃនាទីរាល់ល្ងាចដែលធ្វើឲ្យគូស្នេហ៍ស្រឡាញ់គ្នាដូចថ្ងៃដំបូង!",
        "subtitle": "មើលចប់ដឹងភ្លាម៖ 4 សញ្ញាប្រេះឆា • ចិត្តវិទ្យាគូស្នេហ៍ • ពិធី 20 នាទីស្តារក្តីស្រឡាញ់!",
    },

    # ───────── SCENE 3: CH 1 — THE PHUBBING DISTANCE GAP ─────────
    {
        "id": "02a_phub_define",
        "voice": "dara",
        "chapter_idx": 1,
        "chapter_label": "02 Phubbing Distance",
        "visual": "yt_phubbing_distance",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "phone_ping",
        "tts_text": "ក្នុងចិត្តវិទ្យាទំនើប គេហៅទម្លាប់មើលទូរស័ព្ទហើយមិនស្តាប់មនុស្សនៅចំពោះមុខថា Phubbing។ រាងកាយអាចអង្គុយជិតគ្នាកន្លះម៉ែត្រ តែអារម្មណ៍វិញបែរជាឆ្ងាយគ្នាដល់ទៅមួយពាន់គីឡូម៉ែត្រ!",
        "subtitle": "Phubbing៖ រាងកាយជិតគ្នា 0.5m — តែអារម្មណ៍ឆ្ងាយគ្នា 1,000 km!",
    },
    {
        "id": "02b_phub_signal",
        "voice": "bopha",
        "chapter_idx": 1,
        "chapter_label": "02 Phubbing Distance",
        "visual": "yt_phubbing_distance",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "sigh_chime",
        "tts_text": "រាល់ពេលអ្នកមើលអេក្រង់ពេលដៃគូកំពុងនិយាយ ទោះអ្នកមិនបាននិយាយអ្វីក៏ដោយ តែទង្វើនោះកំពុងផ្ញើសារស្ងាត់មួយថា វីដេអូក្នុងទូរស័ព្ទសំខាន់ជាងរឿងរបស់អ្នក!",
        "subtitle": "សារស្ងាត់ពីអេក្រង់៖ «អ្វីនៅក្នុងទូរស័ព្ទ សំខាន់ជាងមនុស្សនៅចំពោះមុខ!»",
    },
    {
        "id": "02c_phub_bridge",
        "voice": "dara",
        "chapter_idx": 1,
        "chapter_label": "02 Phubbing Distance",
        "visual": "yt_phubbing_distance",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "screen_lock",
        "tts_text": "តែដំណឹងល្អគឺ គ្រាន់តែយើងដាក់ទូរស័ព្ទចុះផ្កាប់មុខ ហើយងាកមកសម្លឹងភ្នែកគ្នា ស្ពានបេះដូងដែលដាច់នោះអាចតភ្ជាប់មកវិញបានភ្លាមៗ!",
        "subtitle": "ដាក់ទូរស័ព្ទផ្កាប់មុខ + សម្លឹងភ្នែកគ្នា → តភ្ជាប់ស្ពានបេះដូងឡើងវិញ!",
    },

    # ───────── SCENE 4: CH 2 — 4 SILENT CRACKS IN MODERN RELATIONSHIPS ─────────
    {
        "id": "03a_crack_meal",
        "voice": "bopha",
        "chapter_idx": 2,
        "chapter_label": "03 4 Silent Cracks",
        "visual": "yt_four_silent_cracks",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "phone_ping",
        "tts_text": "តើទម្លាប់ស្ងាត់ទាំងបួនណាខ្លះដែលកំពុងបង្កកស្នេហា? ទីមួយគឺ ញ៉ាំបាយបណ្តើរ អូសទូរស័ព្ទបណ្តើរ។ ពេលបាយល្ងាចជាម៉ោងមាសតែមួយគត់របស់គ្រួសារ តែបែរជាប្រគល់វាឲ្យទៅអេក្រង់ទៅវិញ។",
        "subtitle": "1. ញ៉ាំបាយបណ្តើរ អូសទូរស័ព្ទបណ្តើរ — បាត់បង់ម៉ោងមាសរបស់គ្រួសារ!",
    },
    {
        "id": "03b_crack_dry",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 4 Silent Cracks",
        "visual": "yt_four_silent_cracks",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "sigh_chime",
        "tts_text": "ទីពីរគឺ ការឆ្លើយតបខ្លីៗដោយមិនបានស្តាប់ ដូចជា អឹម អូខេ បាទ ឬចាស ទាំងភ្នែកនៅជាប់ហ្គេម ឬតិកតុក។ យូរៗទៅ ដៃគូនឹងលែងចង់ចែករំលែករឿងក្នុងចិត្តទៀតហើយ។",
        "subtitle": "2. ឆ្លើយខ្លីៗ «អឹម / អូខេ» ភ្នែកជាប់អេក្រង់ → ដៃគូលែងចង់និយាយរក!",
    },
    {
        "id": "03c_crack_compare",
        "voice": "bopha",
        "chapter_idx": 2,
        "chapter_label": "03 4 Silent Cracks",
        "visual": "yt_four_silent_cracks",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "phone_ping",
        "tts_text": "ទីបីគឺ ការប្រៀបធៀបដៃគូខ្លួនឯងទៅនឹងគូស្នេហ៍ល្អឥតខ្ចោះលើបណ្តាញសង្គម។ យើងឃើញតែឈុតផ្អែមល្ហែមសាមសិបវិនាទីរបស់គេ ហើយភ្លេចមើលការលះបង់ពិតប្រាកដរបស់មនុស្សក្បែរខ្លួន។",
        "subtitle": "3. ប្រៀបធៀបនឹងគូស្នេហ៍លើ Social Media — ភ្លេចមើលតម្លៃមនុស្សក្បែរខ្លួន!",
    },
    {
        "id": "03d_crack_bed",
        "voice": "dara",
        "chapter_idx": 2,
        "chapter_label": "03 4 Silent Cracks",
        "visual": "yt_four_silent_cracks",
        "focus_slot": 3,
        "gap_before": 0.26,
        "sfx": "sigh_chime",
        "tts_text": "ហើយទីបួនគឺ ពេលចូលគេង បែរខ្នងដាក់គ្នាហើយមើលទូរស័ព្ទរហូតដល់ងងុយ។ មុនគេងដប់នាទីគួរតែជាពេលលួងលោមចិត្តគ្នា មិនមែនជាពេលស្តាប់រឿងអ្នកដទៃទេ!",
        "subtitle": "4. បែរខ្នងដាក់គ្នាមើលទូរស័ព្ទមុនគេង — បាត់បង់ភាពកក់ក្តៅចុងក្រោយនៃថ្ងៃ!",
    },

    # ───────── SCENE 5: CH 3 — SMALL BIDS FOR CONNECTION (GOTTMAN) ─────────
    {
        "id": "04a_bid_what",
        "voice": "bopha",
        "chapter_idx": 3,
        "chapter_label": "04 Small Bids",
        "visual": "yt_bids_for_connection",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_turn",
        "tts_text": "អ្នកចិត្តវិទ្យាគូស្នេហ៍ដ៏ល្បី លោកបណ្ឌិត ចន ហ្គតមែន បានរកឃើញអាថ៌កំបាំងមួយឈ្មោះថា សំណើតូចៗដើម្បីតភ្ជាប់ចិត្ត។ ដូចជាពេលដៃគូនិយាយថា ថ្ងៃនេះធ្វើការហត់ណាស់ ឬបង្ហាញរូបកំប្លែងមួយឲ្យអ្នកមើល។",
        "subtitle": "Small Bids៖ «ថ្ងៃនេះហត់ណាស់» • បង្ហាញរូបកំប្លែង • សួរ «ហូបបាយនៅ?»",
    },
    {
        "id": "04b_bid_away",
        "voice": "dara",
        "chapter_idx": 3,
        "chapter_label": "04 Small Bids",
        "visual": "yt_bids_for_connection",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "sigh_chime",
        "tts_text": "ពេលនោះអ្នកមានជម្រើសពីរ។ បើអ្នកព្រងើយកន្តើយ ឬមើលរំលងដើម្បីអូសទូរស័ព្ទបន្ត ដៃគូនឹងមានអារម្មណ៍ត្រូវបានបដិសេធ ហើយគណនីបេះដូងរបស់អ្នកទាំងពីរនឹងដកពិន្ទុបន្តិចម្តងៗ។",
        "subtitle": "បែរមុខចេញ (Turn Away) ❌ → ដៃគូអន់ចិត្ត & គណនីបេះដូងដកពិន្ទុ!",
    },
    {
        "id": "04c_bid_toward",
        "voice": "bopha",
        "chapter_idx": 3,
        "chapter_label": "04 Small Bids",
        "visual": "yt_bids_for_connection",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_warm",
        "tts_text": "ផ្ទុយទៅវិញ គូស្នេហ៍ដែលរស់នៅជាមួយគ្នាបានយូរ ឆ្លើយតបវិជ្ជមានដល់ទៅប៉ែតសិបប្រាំមួយភាគរយ! គ្រាន់តែឈប់ប្រាំវិនាទី ញញឹម ហើយសួរថា មានរឿងអីប្រាប់បងឬអូនមក — ពិន្ទុស្នេហាកើនភ្លាម!",
        "subtitle": "បែរមករកគ្នា (Turn Toward 86%) ✅ → ឈប់ 5 វិនាទីស្តាប់ = បូកពិន្ទុបេះដូង!",
    },

    # ───────── SCENE 6: CH 4 — THE 3 LEVELS OF EMOTIONAL PRESENCE ─────────
    {
        "id": "05a_lvl_physical",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 3 Levels of Presence",
        "visual": "yt_three_presence_levels",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "screen_lock",
        "tts_text": "ដើម្បីឲ្យដៃគូមានអារម្មណ៍កក់ក្តៅពិតប្រាកដ យើងត្រូវឡើងឲ្យដល់កម្រិតវត្តមានទាំងបី។ កម្រិតទីមួយគឺ វត្តមានរាងកាយស្អាតស្អំ៖ ដាក់ទូរស័ព្ទឆ្ងាយពីដៃ ឬផ្កាប់អេក្រង់ចុះ បិទសំឡេងរំខាន។",
        "subtitle": "កម្រិត 1៖ វត្តមានស្អាត — ដាក់ទូរស័ព្ទផ្កាប់មុខ & បិទសំឡេង Notification",
    },
    {
        "id": "05b_lvl_listen",
        "voice": "bopha",
        "chapter_idx": 4,
        "chapter_label": "05 3 Levels of Presence",
        "visual": "yt_three_presence_levels",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "page_turn",
        "tts_text": "កម្រិតទីពីរគឺ ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីកាត់សេចក្តី ឬប្រញាប់បង្រៀនទេ។ ជួនកាលមនុស្សដែលយើងស្រឡាញ់មិនទាន់ត្រូវការដំណោះស្រាយភ្លាមទេ គេគ្រាន់តែចង់ឲ្យយើងស្តាប់ដោយអស់ពីចិត្ត!",
        "subtitle": "កម្រិត 2៖ ស្តាប់ដើម្បីយល់ — កុំប្រញាប់កាត់សេចក្តី ឬបង្រៀនភ្លាមៗ!",
    },
    {
        "id": "05c_lvl_safety",
        "voice": "dara",
        "chapter_idx": 4,
        "chapter_label": "05 3 Levels of Presence",
        "visual": "yt_three_presence_levels",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_warm",
        "tts_text": "ហើយកម្រិតទីបីខ្ពស់បំផុតគឺ សុវត្ថិភាពផ្លូវចិត្ត៖ សម្លឹងភ្នែក កាន់ដៃគ្នា ហើយប្រាប់ថា មិនអីទេ បងឬអូននៅទីនេះជាមួយអ្នកជានិច្ច។ នេះហើយជាកាដូថ្លៃបំផុតដែលលុយទិញមិនបាន!",
        "subtitle": "កម្រិត 3៖ សុវត្ថិភាពផ្លូវចិត្ត — សម្លឹងភ្នែក កាន់ដៃ & នៅក្បែរគ្នាពិតប្រាកដ!",
    },

    # ───────── SCENE 7: CH 5 — THE 20-MINUTE PHONE-FREE EVENING RITUAL ─────────
    {
        "id": "06a_ritual_rule",
        "voice": "bopha",
        "chapter_idx": 5,
        "chapter_label": "06 20-Min Ritual",
        "visual": "yt_twenty_min_ritual",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "screen_lock",
        "tts_text": "សាកល្បងវិធីងាយៗមួយនេះចាប់ពីល្ងាចនេះទៅ៖ ពិធីម្ភៃនាទីគ្មានទូរស័ព្ទ! រៀងរាល់ល្ងាចពេលបាយ ឬមុនគេង សូមយកទូរស័ព្ទទាំងពីរទៅសាកនៅជ្រុងម្ខាងនៃបន្ទប់។",
        "subtitle": "ពិធី 20 នាទីគ្មានទូរស័ព្ទ៖ ដាក់ទូរស័ព្ទទាំង 2 សាកនៅឆ្ងាយពីតុបាយ/គ្រែ!",
    },
    {
        "id": "06b_ritual_qs",
        "voice": "dara",
        "chapter_idx": 5,
        "chapter_label": "06 20-Min Ritual",
        "visual": "yt_twenty_min_ritual",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_resolve",
        "tts_text": "ជំនួសឲ្យការសួរថា ថ្ងៃនេះធម្មតាទេ សូមប្តូរមកសួរសំណួរកក់ក្តៅបីនេះវិញ៖ ថ្ងៃនេះមានរឿងអីសប្បាយបំផុត? មានរឿងអីធ្វើឲ្យហត់ចិត្តអត់? ហើយចុងសប្តាហ៍នេះចង់ទៅណាជាមួយគ្នា?",
        "subtitle": "3 សំណួរកក់ក្តៅ៖ 1. រឿងសប្បាយថ្ងៃនេះ? • 2. ហត់ចិត្តរឿងអី? • 3. ចុងសប្តាហ៍ទៅណា?",
    },
    {
        "id": "06c_ritual_magic",
        "voice": "bopha",
        "chapter_idx": 5,
        "chapter_label": "06 20-Min Ritual",
        "visual": "yt_twenty_min_ritual",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_warm",
        "tts_text": "គ្រាន់តែម្ភៃនាទីក្នុងមួយថ្ងៃ តែស្មើជាងមួយរយម្ភៃម៉ោងនៃការយល់ចិត្តគ្នាក្នុងមួយឆ្នាំ! ធ្វើជាប់តែមួយសប្តាហ៍ អ្នកនឹងឃើញផ្ទះកក់ក្តៅជាងមុនឆ្ងាយណាស់!",
        "subtitle": "20 នាទី/ថ្ងៃ = ជាង 120 ម៉ោងនៃភាពកក់ក្តៅក្នុង 1 ឆ្នាំ!",
    },

    # ───────── SCENE 8: CH 6 — HOW TO BRING IT UP WITHOUT BLAMING ─────────
    {
        "id": "07a_talk_gentle",
        "voice": "dara",
        "chapter_idx": 6,
        "chapter_label": "07 Gentle Talk",
        "visual": "yt_healing_weekend_reset",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_turn",
        "tts_text": "បើដៃគូអ្នកកំពុងជាប់ទូរស័ព្ទខ្លាំង កុំបន្ទោសថា អ្នកឯងស្រឡាញ់ទូរស័ព្ទជាងខ្ញុំ! តែសូមនិយាយដោយក្តីស្រឡាញ់ថា ខ្ញុំនឹកពេលដែលយើងនិយាយលេងជាមួយគ្នា តោះយើងដាក់ទូរស័ព្ទចុះម្ភៃនាទីបានអត់?",
        "subtitle": "កុំបន្ទោស ❌ — ប្រើពាក្យ «ខ្ញុំនឹកពេលយើងជជែកគ្នា តោះដាក់ទូរស័ព្ទចុះ 20 នាទី?» ✅",
    },
    {
        "id": "07b_talk_date",
        "voice": "bopha",
        "chapter_idx": 6,
        "chapter_label": "07 Gentle Talk",
        "visual": "yt_healing_weekend_reset",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_resolve",
        "tts_text": "ហើយនៅចុងសប្តាហ៍ សូមរៀបចំណាត់ផឹកកាហ្វេ ឬដើរលេងមាត់ទន្លេមួយម៉ោងដោយមិនចាំបាច់ថតផុសភ្លាមៗទេ — ទុកឲ្យការចងចាំនៅក្នុងបេះដូង មុននឹងនៅលើហ្វេសប៊ុក!",
        "subtitle": "ណាត់កាហ្វេចុងសប្តាហ៍ 1 ម៉ោងគ្មានអេក្រង់ — ទុកអនុស្សាវរីយ៍ក្នុងបេះដូងមុនផុស!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN HABITS & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "bopha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Love Habits",
        "visual": "yt_five_love_rules",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_turn",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ទម្លាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ តុបាយជាតំបន់គ្មានទូរស័ព្ទ។ ទីពីរ៖ ឆ្លើយតបសំណើតូចៗរបស់ដៃគូដោយស្នាមញញឹម។ ទីបី៖ ស្តាប់ដោយភ្នែក និងបេះដូង មិនប្រញាប់កាត់សេចក្តី។",
        "subtitle": "1. តុបាយគ្មានទូរស័ព្ទ • 2. ឆ្លើយតប Bid ដោយញញឹម • 3. ស្តាប់ដោយបេះដូង",
    },
    {
        "id": "08b_rules_45",
        "voice": "dara",
        "chapter_idx": 7,
        "chapter_label": "08 5 Love Habits",
        "visual": "yt_five_love_rules",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "heart_warm",
        "tts_text": "ទីបួន៖ អនុវត្តពិធីម្ភៃនាទីជជែកគ្នារាល់ល្ងាចមុនចូលគេង។ ហើយទីប្រាំ៖ ប្រើពាក្យ ខ្ញុំនឹកអ្នក ជំនួសការស្តីបន្ទោស ហើយណាត់ជួបគ្នាគ្មានអេក្រង់រៀងរាល់ចុងសប្តាហ៍!",
        "subtitle": "4. ពិធីជជែកគ្នា 20 នាទីរាល់ល្ងាច • 5. និយាយ «នឹកអ្នក» ជំនួសការបន្ទោស!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "bopha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Love Habits",
        "visual": "yt_five_love_rules",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "bell_resolve",
        "tts_text": "សាកផ្ញើវីដេអូនេះឲ្យមនុស្សដែលអ្នកស្រឡាញ់ ហើយខំមិនប្រាប់ខាងក្រោមថា ល្ងាចនេះអ្នកហ៊ានដាក់ទូរស័ព្ទចុះម្ភៃនាទីអត់? កុំភ្លេចចុច Like និង Subscribe ដើម្បីតាមដានភាគទីបីអំពីវិធីឈ្នះទម្លាប់លេងទូរស័ព្ទប្រាំនាទីក្លាយជាពីរម៉ោង! ជួបគ្នាវីដេអូក្រោយ!",
        "subtitle": "ផ្ញើវីដេអូនេះឲ្យមនុស្សជាទីស្រឡាញ់ & Subscribe តាមដានភាគ 3!",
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


def make_relationship_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "phone_ping":
        # Crisp modern double notification ping
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        p1 = 0.36 * np.sin(2 * np.pi * 1174.66 * t) * np.exp(-t * 14.0)
        t2 = np.maximum(0.0, t - 0.11)
        p2 = 0.40 * np.sin(2 * np.pi * 1567.98 * t2) * np.exp(-t2 * 13.0) * (t >= 0.11)
        return ((p1 + p2) * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "screen_lock":
        # Tactile phone click-off
        n = int(0.16 * sr)
        t = np.linspace(0, 0.16, n, dtype=np.float32)
        click = (0.35 * np.sin(2 * np.pi * 680 * np.exp(-t * 25) * t) + 0.18 * rng.standard_normal(n).astype(np.float32)) * np.exp(-t * 40.0)
        return (click * _env(n, 0.002, 0.03, sr)).astype(np.float32)
    if kind == "sigh_chime":
        # Soft gentle descending minor third bell
        n = int(0.55 * sr)
        t = np.linspace(0, 0.55, n, dtype=np.float32)
        c1 = 0.28 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.5)
        t2 = np.maximum(0.0, t - 0.14)
        c2 = 0.26 * np.sin(2 * np.pi * 440.00 * t2) * np.exp(-t2 * 5.8) * (t >= 0.14)
        return ((c1 + c2) * _env(n, 0.008, 0.10, sr)).astype(np.float32)
    if kind == "heart_warm":
        # Warm ascending acoustic Fmaj7 swell
        n = int(0.68 * sr)
        t = np.linspace(0, 0.68, n, dtype=np.float32)
        s = np.zeros(n, dtype=np.float32)
        for idx, freq in enumerate((349.23, 440.00, 523.25, 659.25)):
            ts = np.maximum(0.0, t - idx * 0.06)
            s += 0.20 * np.sin(2 * np.pi * freq * ts) * np.exp(-ts * 4.2) * (t >= idx * 0.06)
        return (s * _env(n, 0.01, 0.14, sr)).astype(np.float32)
    if kind == "bell_resolve":
        # Warm uplifting triad chime
        n = int(0.60 * sr)
        t = np.linspace(0, 0.60, n, dtype=np.float32)
        c1 = 0.28 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 5.2)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.26 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 5.0) * (t >= 0.08)
        t3 = np.maximum(0.0, t - 0.16)
        c3 = 0.30 * np.sin(2 * np.pi * 783.99 * t3) * np.exp(-t3 * 4.5) * (t >= 0.16)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.12, sr)).astype(np.float32)
    # Default: warm paper/cloth page_turn
    n = int(0.32 * sr)
    t = np.linspace(0, 0.32, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=16)
    return (noise * 0.30 * np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5).astype(np.float32)


def synth_warm_sunset_ballad(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 84 BPM Warm Sunset Acoustic Guitar & Felt-Piano Ballad (Fmaj7 -> Dm7 -> Bbmaj7 -> C6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 84.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Intimate warm sunset progression: Fmaj7 -> Dm7 -> Bbmaj7 -> C6
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 220.00, 261.63, 349.23],  # Dm7
        [116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [130.81, 196.00, 220.00, 329.63],  # C6
    ]
    bass_notes = [87.31, 73.42, 116.54, 130.81]
    melodies = [
        [(0.0, 523.25), (1.5, 587.33), (2.5, 659.25)],
        [(0.0, 587.33), (1.5, 523.25), (3.0, 440.00)],
        [(0.0, 466.16), (1.5, 523.25), (2.5, 587.33)],
        [(0.0, 523.25), (1.5, 440.00), (2.5, 392.00)],
    ]

    rng = np.random.default_rng(2027)
    kn = int(0.16 * sr)
    kt = np.linspace(0, 0.16, kn, dtype=np.float32)
    soft_kick = 0.16 * np.sin(2 * np.pi * (82 * np.exp(-kt * 22) + 42) * kt) * np.exp(-kt * 16)

    bn_sh = int(0.045 * sr)
    bt_sh = np.linspace(0, 0.045, bn_sh, dtype=np.float32)
    brush = 0.026 * uniform_filter1d(rng.standard_normal(bn_sh).astype(np.float32), size=6) * np.exp(-bt_sh * 55)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm felt-piano sustained pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.08, 0.28, sr)
        for j, freq in enumerate(chord):
            tone = (
                0.088 * np.sin(2 * np.pi * freq * t)
                + 0.024 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.2)
            ) * np.exp(-t * 0.35)
            pan = 0.32 + 0.36 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Gentle fingerstyle acoustic guitar arpeggio (8th-note wave)
        arp_pattern = [0, 1, 2, 3, 2, 1, 3, 2]
        for step_i, note_idx in enumerate(arp_pattern):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.55 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[note_idx] * 2.0
            pluck = (
                0.052 * np.sin(2 * np.pi * pf * tp)
                + 0.018 * np.sin(2 * np.pi * pf * 2.0 * tp) * np.exp(-tp * 10.0)
            ) * np.exp(-tp * 5.2) * _env(pl, 0.005, 0.07, sr)
            pan_p = 0.36 if step_i % 2 == 0 else 0.64
            bgm[p0 : p0 + pl, 0] += pluck * (1.0 - pan_p)
            bgm[p0 : p0 + pl, 1] += pluck * pan_p

        # 3. Soft warm upright bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b in (0.0, 2.0):
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(1.2 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.13 * np.sin(2 * np.pi * bf * tb) * np.exp(-tb * 1.9) * _env(bl, 0.015, 0.16, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Delicate music-box / felt-piano top motif
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.85 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (
                0.074 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 3.0)
                + 0.016 * np.sin(2 * np.pi * mf * 2.0 * tm) * np.exp(-tm * 9.0)
            ) * _env(ml, 0.008, 0.12, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.45
            bgm[ms0 : ms0 + ml, 1] += mel * 0.55

        # 5. Subtle warm heartbeat pulse + soft jazz brush
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += soft_kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += soft_kick[:kl]
        for b_i in (1.0, 3.0):
            bs0 = b0 + int(round(b_i * beat * sr))
            bl = min(n - bs0, bn_sh)
            if bl > 0:
                bgm[bs0 : bs0 + bl, 0] += brush[:bl] * 0.9
                bgm[bs0 : bs0 + bl, 1] += brush[:bl] * 1.1

    fade_in = min(n, int(1.2 * sr))
    fade_out = min(n, int(2.8 * sr))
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

        sfx = make_relationship_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_warm_sunset_ballad(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 2 — អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ (Rebuilding Emotional Presence)",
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

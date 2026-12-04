"""
Personal YouTube Season 1 — Topic 3: Dual-Voice Cue-Exact Khmer VO (king_male.wav + aba_male.wav)
+ Original 92 BPM Minimalist Chillwave / Ambient Focus Pulse + Custom Focus & Sleep Foley SFX (-16 LUFS)
Topic: លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់! របៀបឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍
Outputs (inside personal/youtube/season_1/topic3/output/):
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
    "vichea": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "coach": ROOT_DIR / "assets/voices/stories/aba_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "vichea": OUT_DIR / "ref_vichea_king_mono.wav",
    "coach": OUT_DIR / "ref_coach_aba_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer focus, dopamine & sleep cues across 9 editorial scenes (~5 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — 5 MINUTES TO 2:00 AM ─────────
    {
        "id": "00a_cold_1030",
        "voice": "vichea",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_2am",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "notif_buzz",
        "tts_text": "ធ្លាប់អត់? ម៉ោងដប់កន្លះយប់ឡើងគ្រែគេង ប្រាប់ខ្លួនឯងថាសុំឆែកទូរស័ព្ទតែប្រាំនាទីទេ ចាំបិទភ្នែកគេង។",
        "subtitle": "ម៉ោង 10:30 PM ប្រាប់ខ្លួនឯងថា «សុំលេងតែ 5 នាទីទេ ចាំគេង!»",
    },
    {
        "id": "00b_cold_2am",
        "voice": "coach",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_2am",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "clock_tick",
        "tts_text": "តែគ្រាន់តែអូសពីមួយវីដេអូទៅមួយវីដេអូ ដឹងខ្លួនឡើងម៉ោងពីរយប់បាត់! ស្អែកឡើងភ្ញាក់ទាំងឈឺក្បាល អស់កម្លាំង ហើយខឹងខ្លួនឯងដដែល។",
        "subtitle": "ដឹងខ្លួនឡើងម៉ោង 2:15 AM! ស្អែកឡើងអស់កម្លាំង & ស្អប់ខ្លួនឯង!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "coach",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_2am",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "focus_chime",
        "tts_text": "ការពិតគឺ អ្នកមិនមែនជាមនុស្សខ្ជិលទេ — តែអាល់ហ្គោរីដឹមត្រូវបានរចនាឡើងជាពិសេស ដើម្បីចាប់យកចំណាប់អារម្មណ៍និងដំណេករបស់អ្នក!",
        "subtitle": "អ្នកមិនមែនខ្ជិលទេ — តែ Algorithm ត្រូវបានរចនាដើម្បីលួចពេលវេលាអ្នក!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_main",
        "voice": "vichea",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "scroll_whoosh",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីបីនៃមេរៀនអភិវឌ្ឍខ្លួន! លេងទូរស័ព្ទប្រាំនាទីសោះ ដឹងខ្លួនឡើងម៉ោងពីរយប់ — របៀបឈ្នះទម្លាប់អូសអេក្រង់ និងស្តារការផ្តោតអារម្មណ៍។",
        "subtitle": "ភាគទី 3៖ លេងទូរស័ព្ទ 5 នាទីសោះ... ដឹងខ្លួនម៉ោង 2 យប់! វិធីស្តារការផ្តោតអារម្មណ៍",
    },
    {
        "id": "01b_title_promise",
        "voice": "coach",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "sunrise_bell",
        "tts_text": "ក្នុងវីដេអូនេះ អ្នកនឹងយល់ពីអន្ទាក់ដូប៉ាមីន ចោរលួចការផ្តោតទាំងបួន ជណ្តើរឧបសគ្គបីជំហាន និងផែនការប្រាំពីរថ្ងៃដើម្បីយកពេលវេលានិងដំណេកស្ងប់មកវិញ!",
        "subtitle": "មើលចប់ដឹងភ្លាម៖ អន្ទាក់ Dopamine • ក្បួនឧបសគ្គ 3 ជំហាន • ផែនការ Detox 7 ថ្ងៃ!",
    },

    # ───────── SCENE 3: CH 1 — THE 5-MINUTE TIME WARP CLOCK ─────────
    {
        "id": "02a_warp_start",
        "voice": "vichea",
        "chapter_idx": 1,
        "chapter_label": "02 5-Min Time Warp",
        "visual": "yt_time_warp_clock",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "clock_tick",
        "tts_text": "ចូរមើលនាឡិកាលួចពេលវេលានេះ។ ចាប់ពីម៉ោងដប់កន្លះ ពេលអ្នកបើកវីដេអូខ្លីប្រាំនាទី ប្រព័ន្ធខួរក្បាលចូលក្នុងស្ថានភាពគ្មានការរំខាន ហើយភ្លេចពេលវេលាភ្លាមៗ។",
        "subtitle": "10:30 PM → ខួរក្បាលចូល Time Warp ភ្លេចពេលវេលាពេលអូសវីដេអូខ្លី!",
    },
    {
        "id": "02b_warp_midnight",
        "voice": "coach",
        "chapter_idx": 1,
        "chapter_label": "02 5-Min Time Warp",
        "visual": "yt_time_warp_clock",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "notif_buzz",
        "tts_text": "ពន្លឺពណ៌ខៀវពីអេក្រង់ក៏បញ្ឈប់អ័រម៉ូនងងុយគេងមេឡាតូនីន ធ្វើឲ្យម៉ោងដប់ពីរអធ្រាត្រ ដល់ម៉ោងពីរដប់ប្រាំយប់ ភ្នែកនៅតែភ្លឺមិនព្រមងងុយ!",
        "subtitle": "12:00 AM → 2:15 AM៖ Blue Light បំផ្លាញអ័រម៉ូនដំណេក Melatonin!",
    },
    {
        "id": "02c_warp_cost",
        "voice": "coach",
        "chapter_idx": 1,
        "chapter_label": "02 5-Min Time Warp",
        "visual": "yt_time_warp_clock",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "dopamine_pop",
        "tts_text": "គិតមើល៖ បើអូសអេក្រង់ឥតប្រយោជន៍ត្រឹមបីម៉ោងក្នុងមួយថ្ងៃ មួយឆ្នាំអ្នកបាត់បង់ជាងមួយពាន់ម៉ោង — ស្មើនឹងការរៀនជំនាញថ្មីមួយចេះស្ទាត់!",
        "subtitle": "3 ម៉ោង/ថ្ងៃ = បាត់ជាង 1,095 ម៉ោង/ឆ្នាំ (ស្មើជំនាញថ្មី 1 ទាំងស្រុង!)",
    },

    # ───────── SCENE 4: CH 2 — THE CHEAP DOPAMINE TRAP ─────────
    {
        "id": "03a_dopa_spike",
        "voice": "coach",
        "chapter_idx": 2,
        "chapter_label": "03 Dopamine Trap",
        "visual": "yt_dopamine_trap",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "dopamine_pop",
        "tts_text": "ហេតុអ្វីបានជាអានសៀវភៅដប់នាទីធុញ តែមើលវីដេអូខ្លីបីម៉ោងមិនចេះធុញ? ចម្លើយគឺ ដូប៉ាមីនថោក! រាល់ម្ភៃវិនាទីអូសម្តង ខួរក្បាលទទួលរង្វាន់ថ្មីភ្លាមៗ។",
        "subtitle": "Cheap Dopamine Spike៖ អូស ១ ដង ទទួលភាពរីករាយភ្លាមៗ ខ្ពស់ខុសធម្មតា!",
    },
    {
        "id": "03b_dopa_crash",
        "voice": "vichea",
        "chapter_idx": 2,
        "chapter_label": "03 Dopamine Trap",
        "visual": "yt_dopamine_trap",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "notif_buzz",
        "tts_text": "តែពេលបិទទូរស័ព្ទចុះ កម្រិតដូប៉ាមីនធ្លាក់ចុះក្រោមបន្ទាត់ធម្មតា! នោះហើយធ្វើឲ្យការងារ ការសិក្សា និងសៀវភៅ មើលទៅគួរឲ្យធុញទ្រាន់ខ្លាំង!",
        "subtitle": "Dopamine Crash៖ ធ្លាក់ក្រោមបន្ទាត់ដើម → ធ្វើឲ្យសៀវភៅ & ការងារមើលទៅធុញ!",
    },
    {
        "id": "03c_dopa_deep",
        "voice": "coach",
        "chapter_idx": 2,
        "chapter_label": "03 Dopamine Trap",
        "visual": "yt_dopamine_trap",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "focus_chime",
        "tts_text": "ផ្ទុយទៅវិញ ការផ្តោតអារម្មណ៍ស៊ីជម្រៅផ្តល់ដូប៉ាមីនស្ថិរភាព ដែលឡើងយឺតៗតែរក្សាថាមពលនិងមោទនភាពបានពេញមួយថ្ងៃ!",
        "subtitle": "Deep Focus Curve៖ ឡើងយឺតៗ តែមានស្ថិរភាព & មោទនភាពពេញ ១ ថ្ងៃ!",
    },

    # ───────── SCENE 5: CH 3 — THE 4 HIDDEN FOCUS THIEVES ─────────
    {
        "id": "04a_thief_notif",
        "voice": "vichea",
        "chapter_idx": 3,
        "chapter_label": "04 4 Focus Thieves",
        "visual": "yt_four_focus_thieves",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "notif_buzz",
        "tts_text": "ចូរស្គាល់ចោរលួចការផ្តោតទាំងបួន។ ទីមួយគឺ សំឡេងរំខាននៅលើអេក្រង់ជាប់។ គ្រាន់តែទូរស័ព្ទញ័រពីរវិនាទី ខួរក្បាលត្រូវការម្ភៃបីនាទីដើម្បីផ្តោតឡើងវិញ!",
        "subtitle": "1. Notification រំខាន ២ វិនាទី → ខួរក្បាលបាត់ការផ្តោតដល់ 23 នាទី!",
    },
    {
        "id": "04b_thief_bedside",
        "voice": "coach",
        "chapter_idx": 3,
        "chapter_label": "04 4 Focus Thieves",
        "visual": "yt_four_focus_thieves",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "clock_tick",
        "tts_text": "ទីពីរគឺ ការដាក់ទូរស័ព្ទសាកជាប់ខ្នើយគេង។ ព្រឹកភ្ញាក់មិនទាន់លុបមុខផង ក៏យកបញ្ហាអ្នកដទៃមកដាក់ក្នុងខួរក្បាលមុនគេ!",
        "subtitle": "2. សាកទូរស័ព្ទជាប់ខ្នើយគេង — ភ្ញាក់ឡើងដកដង្ហើមភ្លាម អូសព័ត៌មានភ្លាម!",
    },
    {
        "id": "04c_thief_morning",
        "voice": "vichea",
        "chapter_idx": 3,
        "chapter_label": "04 4 Focus Thieves",
        "visual": "yt_four_focus_thieves",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "scroll_whoosh",
        "tts_text": "ទីបីគឺ ការអូសបណ្តាញសង្គមរៀងរាល់ពេលអផ្សុក ឬរង់ចាំដប់វិនាទី។ ខួរក្បាលលែងចេះនៅស្ងៀមហើយបង្កើតគំនិតថ្មីទៀតហើយ!",
        "subtitle": "3. អូសអេក្រង់រាល់ពេលអផ្សុក — បាត់ភាពស្ងប់ស្ងាត់ និងគំនិតច្នៃប្រឌិត!",
    },
    {
        "id": "04d_thief_infinite",
        "voice": "coach",
        "chapter_idx": 3,
        "chapter_label": "04 4 Focus Thieves",
        "visual": "yt_four_focus_thieves",
        "focus_slot": 3,
        "gap_before": 0.26,
        "sfx": "dopamine_pop",
        "tts_text": "ហើយទីបួនគឺ ទំព័រអូសគ្មានទីបញ្ចប់។ ពីមុនសៀវភៅមានទំព័រចុងក្រោយ តែវីដេអូខ្លីសព្វថ្ងៃគ្មានទីបញ្ចប់ឲ្យខួរក្បាលដឹងថាត្រូវឈប់ទេ!",
        "subtitle": "4. Infinite Scroll គ្មានទំព័រចុងក្រោយ — ខួរក្បាលគ្មានសញ្ញាឲ្យឈប់!",
    },

    # ───────── SCENE 6: CH 4 — THE 3-STEP FRICTION SYSTEM ─────────
    {
        "id": "05a_fric_notif",
        "voice": "coach",
        "chapter_idx": 4,
        "chapter_label": "05 3-Step Friction",
        "visual": "yt_friction_system",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "focus_chime",
        "tts_text": "កុំប្រើកម្លាំងចិត្តទប់អូសអេក្រង់ តែត្រូវប្រើប្រព័ន្ធបង្កើតឧបសគ្គបីជំហាន! ជំហានទីមួយ៖ បិទសាររំខានគ្រប់អែបកម្សាន្ត ហើយយករូបអែបចេញពីអេក្រង់មុខ។",
        "subtitle": "ជំហាន 1៖ បិទ Notification អែបកម្សាន្ត & លាក់ចេញពី Home Screen!",
    },
    {
        "id": "05b_fric_gray",
        "voice": "vichea",
        "chapter_idx": 4,
        "chapter_label": "05 3-Step Friction",
        "visual": "yt_friction_system",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "scroll_whoosh",
        "tts_text": "ជំហានទីពីរ៖ កំណត់អេក្រង់ទៅជាពណ៌សខ្មៅចាប់ពីម៉ោងប្រាំបួនកន្លះយប់។ ពេលគ្មានពណ៌ភ្លឺចែងចាំង ទូរស័ព្ទនឹងមើលទៅគួរឲ្យធុញភ្លាមៗ!",
        "subtitle": "ជំហាន 2៖ បើក Grayscale (សខ្មៅ) ម៉ោង 9:30 PM — កាត់ភាពទាក់ទាញ 80%!",
    },
    {
        "id": "05c_fric_plug",
        "voice": "coach",
        "chapter_idx": 4,
        "chapter_label": "05 3-Step Friction",
        "visual": "yt_friction_system",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "sunrise_bell",
        "tts_text": "ហើយជំហានទីបីខ្លាំងបំផុត៖ ទិញនាឡិការោទ៍ធម្មតាមួយ ហើយសាកទូរស័ព្ទនៅក្រៅបន្ទប់គេង ឬឆ្ងាយពីគ្រែបីម៉ែត្រ!",
        "subtitle": "ជំហាន 3៖ សាកទូរស័ព្ទក្រៅគ្រែ 3m — ប្រើនាឡិការោទ៍ធម្មតាដាស់ពេលព្រឹក!",
    },

    # ───────── SCENE 7: CH 5 — THE 25-MIN DEEP FOCUS PROTOCOL ─────────
    {
        "id": "06a_prot_warm",
        "voice": "vichea",
        "chapter_idx": 5,
        "chapter_label": "06 25-Min Protocol",
        "visual": "yt_25min_focus_reset",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "clock_tick",
        "tts_text": "ពេលព្រឹក ចង់ផ្តោតធ្វើការឬរៀនឡើងវិញ សូមប្រើរូបមន្តម្ភៃប្រាំនាទី! ដំបូង ដាក់ទូរស័ព្ទក្នុងកាបូប ឬបន្ទប់ផ្សេង ហើយសរសេរគោលដៅតែមួយលើក្រដាស។",
        "subtitle": "នាទី 0–2៖ ទុកទូរស័ព្ទឆ្ងាយពីតុ & កំណត់កិច្ចការសំខាន់តែ ១ លើក្រដាស!",
    },
    {
        "id": "06b_prot_sprint",
        "voice": "coach",
        "chapter_idx": 5,
        "chapter_label": "06 25-Min Protocol",
        "visual": "yt_25min_focus_reset",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "focus_chime",
        "tts_text": "បន្ទាប់មកចុចនាឡិកាម្ភៃប្រាំនាទីធ្វើការឥតបើកទូរស័ព្ទ។ បីនាទីដំបូងអាចនឹងរសាប់រសល់ តែឈានដល់នាទីទីប្រាំ ខួរក្បាលនឹងហូរចូលការផ្តោតអារម្មណ៍យ៉ាងរលូន!",
        "subtitle": "នាទី 2–25៖ Sprint ផ្តោត 100% — ឆ្លងផុត 5 នាទីដំបូង ខួរក្បាលហូររលូន!",
    },
    {
        "id": "06c_prot_rest",
        "voice": "vichea",
        "chapter_idx": 5,
        "chapter_label": "06 25-Min Protocol",
        "visual": "yt_25min_focus_reset",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "sunrise_bell",
        "tts_text": "ចប់ម្ភៃប្រាំនាទី សម្រាកប្រាំនាទីដោយក្រោកដើរ ផឹកទឹក ឬមើលមេឃ — កុំសម្រាកដោយការអូសទូរស័ព្ទ ព្រោះវាធ្វើឲ្យខួរក្បាលហត់ជាងមុន!",
        "subtitle": "សម្រាក 5 នាទី៖ ផឹកទឹក & មើលឆ្ងាយ ❌ កុំអូសទូរស័ព្ទពេលសម្រាក!",
    },

    # ───────── SCENE 8: CH 6 — THE 7-DAY RESET & REPLACEMENT ─────────
    {
        "id": "07a_detox_plan",
        "voice": "coach",
        "chapter_idx": 6,
        "chapter_label": "07 7-Day Reset",
        "visual": "yt_7day_detox_plan",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "scroll_whoosh",
        "tts_text": "សាកអនុវត្តផែនការប្រាំពីរថ្ងៃនេះ៖ ថ្ងៃទីមួយដល់ទីបី បិទសាររំខាន និងសាកទូរស័ព្ទឆ្ងាយគ្រែ។ ថ្ងៃទីបួនដល់ទីប្រាំពីរ មិនប៉ះបណ្តាញសង្គមសាមសិបនាទីដំបូងពេលព្រឹក!",
        "subtitle": "ផែនការ 7 ថ្ងៃ៖ ថ្ងៃ 1–3 សាកក្រៅគ្រែ • ថ្ងៃ 4–7 អត់ Social Media 30 នាទីព្រឹក!",
    },
    {
        "id": "07b_detox_replace",
        "voice": "vichea",
        "chapter_idx": 6,
        "chapter_label": "07 7-Day Reset",
        "visual": "yt_7day_detox_plan",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "sunrise_bell",
        "tts_text": "ហើយជំនួសម៉ោងយប់មុនគេងដោយសៀវភៅក្រដាសដប់ទំព័រ ឬស្តាប់ភ្លេងស្ងប់ចិត្ត។ គ្រាន់តែមួយសប្តាហ៍ អ្នកនឹងគេងលក់ស្កប់ស្កល់ ហើយខួរក្បាលភ្លឺថ្លាឡើងវិញ!",
        "subtitle": "ជំនួសម៉ោងយប់ដោយសៀវភៅ 10 ទំព័រ → គេងលក់ស្កប់ & ខួរក្បាលភ្លឺថ្លា!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN FOCUS RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "coach",
        "chapter_idx": 7,
        "chapter_label": "08 5 Focus Rules",
        "visual": "yt_five_focus_rules",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "scroll_whoosh",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ សាកទូរស័ព្ទឆ្ងាយគ្រែពេលយប់។ ទីពីរ៖ បិទសំឡេងរំខានគ្រប់អែបកម្សាន្ត។ ទីបី៖ បើកអេក្រង់សខ្មៅចាប់ពីម៉ោងប្រាំបួនកន្លះយប់។",
        "subtitle": "1. សាកក្រៅគ្រែ • 2. បិទ Notification កម្សាន្ត • 3. អេក្រង់ Grayscale 9:30 PM",
    },
    {
        "id": "08b_rules_45",
        "voice": "vichea",
        "chapter_idx": 7,
        "chapter_label": "08 5 Focus Rules",
        "visual": "yt_five_focus_rules",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "focus_chime",
        "tts_text": "ទីបួន៖ គ្មានទូរស័ព្ទសាមសិបនាទីដំបូងពេលព្រឹក។ ហើយទីប្រាំ៖ ប្រើរូបមន្តម្ភៃប្រាំនាទីផ្តោតអារម្មណ៍ ហើយសម្រាកដោយផឹកទឹកជំនួសការអូសអេក្រង់!",
        "subtitle": "4. គ្មានអេក្រង់ 30 នាទីព្រឹក • 5. ផ្តោត 25 នាទី / សម្រាកគ្មានទូរស័ព្ទ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "vichea",
        "chapter_idx": 7,
        "chapter_label": "08 5 Focus Rules",
        "visual": "yt_five_focus_rules",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "sunrise_bell",
        "tts_text": "ចុះអ្នកវិញ យប់មិញចូលគេងម៉ោងប៉ុន្មានដោយសារទូរស័ព្ទ? ខំមិនខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីបួនអំពីលុយតូចៗដែលស៊ីលុយធំ! ជួបគ្នានៅវីដេអូក្រោយ!",
        "subtitle": "យប់មិញគេងម៉ោងប៉ុន្មាន? Comment ខាងក្រោម & Subscribe តាមដានភាគ 4!",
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


def make_focus_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "notif_buzz":
        # Modern double vibration + bright ping
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        ping = (0.36 * np.sin(2 * np.pi * 1396.91 * t) + 0.16 * np.sin(2 * np.pi * 185.0 * t)) * np.exp(-t * 11.0)
        return (ping * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "clock_tick":
        # Crisp double wooden clock tick-tock
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        c1 = 0.34 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 48.0)
        t2 = np.maximum(0.0, t - 0.14)
        c2 = 0.28 * np.sin(2 * np.pi * 980 * t2) * np.exp(-t2 * 48.0) * (t >= 0.14)
        return ((c1 + c2) * _env(n, 0.002, 0.04, sr)).astype(np.float32)
    if kind == "dopamine_pop":
        # Rising bubble pop
        n = int(0.26 * sr)
        t = np.linspace(0, 0.26, n, dtype=np.float32)
        f = 420.0 + 920.0 * (t / 0.26)
        pop = 0.36 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 10.5)
        return (pop * _env(n, 0.004, 0.04, sr)).astype(np.float32)
    if kind == "focus_chime":
        # Clean crystalline fifth bell (A4 -> E5)
        n = int(0.55 * sr)
        t = np.linspace(0, 0.55, n, dtype=np.float32)
        c1 = 0.30 * np.sin(2 * np.pi * 440.0 * t) * np.exp(-t * 5.8)
        t2 = np.maximum(0.0, t - 0.09)
        c2 = 0.28 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 5.2) * (t >= 0.09)
        return ((c1 + c2) * _env(n, 0.006, 0.10, sr)).astype(np.float32)
    if kind == "sunrise_bell":
        # Uplifting Am9 -> G6 bright morning triad chime
        n = int(0.62 * sr)
        t = np.linspace(0, 0.62, n, dtype=np.float32)
        c1 = 0.26 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 5.0)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.26 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 4.8) * (t >= 0.08)
        t3 = np.maximum(0.0, t - 0.16)
        c3 = 0.30 * np.sin(2 * np.pi * 783.99 * t3) * np.exp(-t3 * 4.2) * (t >= 0.16)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.12, sr)).astype(np.float32)
    # Default: swipe scroll_whoosh
    n = int(0.30 * sr)
    t = np.linspace(0, 0.30, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.30 * np.maximum(0.0, np.sin(np.pi * t / 0.30)) ** 1.5).astype(np.float32)


def synth_ambient_focus_pulse(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 92 BPM Minimalist Chillwave & Ambient Focus Pulse (Am9 -> Fmaj7 -> Cmaj9 -> G6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 92.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Modern calm focus progression: Am9 -> Fmaj7 -> Cmaj9 -> G6
    chords = [
        [220.00, 261.63, 329.63, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [261.63, 329.63, 392.00, 587.33],  # Cmaj9
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    bass_notes = [110.00, 87.31, 130.81, 98.00]
    marimba_patterns = [
        [(0.0, 659.25), (1.0, 523.25), (2.5, 493.88)],
        [(0.0, 523.25), (1.5, 440.00), (3.0, 659.25)],
        [(0.0, 587.33), (1.5, 523.25), (2.5, 392.00)],
        [(0.0, 493.88), (1.5, 587.33), (2.5, 659.25)],
    ]

    rng = np.random.default_rng(3031)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    kick = 0.19 * np.sin(2 * np.pi * (86 * np.exp(-kt * 24) + 44) * kt) * np.exp(-kt * 18)

    hn = int(0.032 * sr)
    ht = np.linspace(0, 0.032, hn, dtype=np.float32)
    hat = 0.030 * uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4) * np.exp(-ht * 70)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm ambient chillwave synth pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.07, 0.24, sr)
        for j, freq in enumerate(chord):
            vib = 1.0 + 0.0014 * np.sin(2 * np.pi * 2.1 * t + j)
            tone = 0.086 * np.sin(2 * np.pi * freq * vib * t) + 0.020 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.5)
            pan = 0.32 + 0.36 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Gentle kalimba/marimba 8th-note focus pulse
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.38 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            pluck = (0.044 * np.sin(2 * np.pi * pf * tp) + 0.012 * np.sin(2 * np.pi * pf * 3.0 * tp)) * np.exp(-tp * 10.5) * _env(pl, 0.004, 0.05, sr)
            pan_p = 0.40 if step_i % 2 == 0 else 0.60
            bgm[p0 : p0 + pl, 0] += pluck * (1.0 - pan_p)
            bgm[p0 : p0 + pl, 1] += pluck * pan_p

        # 3. Deep warm sub/upright bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.5, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.95 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.2) * _env(bl, 0.012, 0.14, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Crisp marimba bell motif
        for step_b, mf in marimba_patterns[b % len(marimba_patterns)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.70 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = 0.076 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 4.2) * _env(ml, 0.005, 0.10, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.46
            bgm[ms0 : ms0 + ml, 1] += mel * 0.54

        # 5. Soft steady focus pulse kick & brushed hat
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                g = 0.6 if h_i % 2 == 1 else 0.3
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * g
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * g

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

        sfx = make_focus_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_ambient_focus_pulse(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 3 — លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់ (Reclaim Focus & Sleep)",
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

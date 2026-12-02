"""
Personal YouTube Season 1 — Topic 1: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + king_male.wav)
+ Warm 98 BPM Editorial Finance Lo-Fi Rhodes Song + Crisp Cash/Coin Foley SFX (-16 LUFS)
Topic: ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់! រូបមន្តគ្រប់គ្រងលុយ ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា
Outputs (inside personal/youtube/season_1/topic1/output/):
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
    "sokha": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "mentor": ROOT_DIR / "assets/voices/stories/king_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "sokha": OUT_DIR / "ref_sokha_chavchet_mono.wav",
    "mentor": OUT_DIR / "ref_mentor_king_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 28 cue-exact Khmer personal finance dialogue lines across 9 editorial scenes (~4.5 min total)
# All numbers spelled out cleanly in Khmer words inside `tts_text` for natural VoxCPM2 speech!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — PAYDAY KING VS DAY 12 NOODLES ─────────
    {
        "id": "00a_cold_payday",
        "voice": "sokha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_payday",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "cash_ding",
        "tts_text": "ធ្លាប់អត់? ថ្ងៃទីមួយ ប្រាក់ខែទើបតែចូលគណនីភ្លាម អារម្មណ៍ដូចសេដ្ឋី! កាហ្វេប្រ៊េនក៏ហ៊ានផឹក សាច់អាំងក៏ហ៊ានប៉ាវមិត្តភក្តិ ឃើញអីស្កេនភ្លាមមិនសួរតម្លៃទេ!",
        "subtitle": "ថ្ងៃទី 1 ប្រាក់ខែចូលភ្លាម អារម្មណ៍ដូចសេដ្ឋី — ស្កេនគ្មានសួរតម្លៃ!",
    },
    {
        "id": "00b_cold_day12",
        "voice": "mentor",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_payday",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "alert_buzz",
        "tts_text": "តែមិនទាន់ដល់ពាក់កណ្តាលខែផង ទើបតែថ្ងៃទីដប់ពីរសោះ បើកមើលគណនីធនាគារ លុយសល់តែពីរពាន់ប្រាំរយរៀល! ចុងក្រោយអង្គុយកាច់មីកញ្ចប់ពាក់កណ្តាល មើលរូបសាច់អាំងក្លែមទឹកភ្នែក។",
        "subtitle": "ទើបតែថ្ងៃទី 12 សោះ លុយសល់ 2,500៛ — ចុងខែអង្គុយញ៉ាំមីកញ្ចប់!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "mentor",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_payday",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "coin_clink",
        "tts_text": "ការពិតគឺ មនុស្សភាគច្រើនដាច់លុយចុងខែ មិនមែនមកពីប្រាក់ខែតិចតែមួយមុខទេ តែមកពីយើងគ្មានប្រព័ន្ធបែងចែកលុយតាំងពីថ្ងៃប្រាក់ខែចូល!",
        "subtitle": "ដាច់លុយចុងខែ មិនមែនត្រឹមតែប្រាក់ខែតិចទេ — តែមកពីគ្មានប្រព័ន្ធបែងចែកលុយ!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_main",
        "voice": "sokha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "page_whoosh",
        "tts_text": "សូមស្វាគមន៍មកកាន់មេរៀនហិរញ្ញវត្ថុផ្ទាល់ខ្លួនថ្ងៃនេះ! ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ — រូបមន្តគ្រប់គ្រងលុយ ហាសិប សាមសិប ម្ភៃ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា។",
        "subtitle": "ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ — រូបមន្តគ្រប់គ្រងលុយ 50/30/20 សម្រាប់កម្ពុជា",
    },
    {
        "id": "01b_title_promise",
        "voice": "mentor",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.25,
        "sfx": "success_chime",
        "tts_text": "ក្នុងវីដេអូនេះ យើងនឹងបង្ហាញមូលហេតុលុយបាត់រហ័ស ឧទាហរណ៍បែងចែកប្រាក់ខែប្រាំរយដុល្លារជាក់ស្តែង និងច្បាប់មាសប្រាំចំណុចដែលអ្នកអាចយកទៅប្រើភ្លាមនៅដើមខែក្រោយ។ តោះចាប់ផ្តើម!",
        "subtitle": "មើលចប់ដឹងភ្លាម៖ វិធីបែងចែកប្រាក់ខែ $500 ជាក់ស្តែង & ច្បាប់មាសទាំង 5!",
    },

    # ───────── SCENE 3: CH 1 — THE DAY 1 TO DAY 28 SALARY DRAIN CURVE ─────────
    {
        "id": "02a_drain_week1",
        "voice": "sokha",
        "chapter_idx": 1,
        "chapter_label": "02 Salary Drain Curve",
        "visual": "yt_salary_drain_curve",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_whoosh",
        "tts_text": "ចូរមើលក្រាហ្វលំហូរប្រាក់ខែរបស់អ្នកធ្វើការទូទៅ។ ពីថ្ងៃទីមួយដល់ថ្ងៃទីប្រាំ លុយធ្លាក់ចុះដល់ទៅហាសិបភាគរយភ្លាម ដោយសារថ្លៃផ្ទះ ទឹកភ្លើង និងការចាយអបអរថ្ងៃប្រាក់ខែចូល។",
        "subtitle": "ថ្ងៃទី 1–5៖ លុយធ្លាក់ចុះ 50% ភ្លាម (ថ្លៃផ្ទះ + អបអរថ្ងៃបើកប្រាក់ខែ)",
    },
    {
        "id": "02b_drain_day12",
        "voice": "mentor",
        "chapter_idx": 1,
        "chapter_label": "02 Salary Drain Curve",
        "visual": "yt_salary_drain_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "alert_buzz",
        "tts_text": "ចូលដល់ថ្ងៃទីដប់ពីរ លុយនៅសល់ក្រោមម្ភៃភាគរយ។ ពេលនោះហើយដែលអ្នកចាប់ផ្តើមតានតឹង បិទសេវាគេចពីមិត្តភក្តិ ហើយត្រូវរស់នៅយ៉ាងត្បិតត្បៀតរហូតដល់ដាច់ខែ។",
        "subtitle": "ថ្ងៃទី 12៖ លុយសល់ក្រោម 20% — ចាប់ផ្តើមស្ត្រេស & គេចមិត្តភក្តិ!",
    },
    {
        "id": "02c_drain_cycle",
        "voice": "mentor",
        "chapter_idx": 1,
        "chapter_label": "02 Salary Drain Curve",
        "visual": "yt_salary_drain_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "coin_clink",
        "tts_text": "បើអ្នកនៅតែចាយមុនហើយចាំសល់ទើបសន្សំ ទោះបីប្រាក់ខែឡើងពីប្រាំរយ ដល់មួយពាន់ដុល្លារ ក៏ចុងខែនៅតែសល់សូន្យដដែល!",
        "subtitle": "ចាយមុន ចាំសល់ទើបសន្សំ → ទោះប្រាក់ខែឡើង $1,000 ក៏នៅតែអស់ដដែល!",
    },

    # ───────── SCENE 4: CH 2 — THE 4 SILENT SALARY KILLERS IN CAMBODIA ─────────
    {
        "id": "03a_killer_qr",
        "voice": "sokha",
        "chapter_idx": 2,
        "chapter_label": "03 4 Salary Killers",
        "visual": "yt_four_silent_killers",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "qr_beep",
        "tts_text": "តើលុយយើងបាត់ទៅណាខ្លះ? ឃាតករទីមួយគឺ ការស្កេនឃ្យូអរដោយមិនឈឺចិត្ត! ពេលកាន់ក្រដាសប្រាក់ យើងស្ដាយលុយ តែពេលស្កេនទូរស័ព្ទ គ្រាន់តែពីរវិនាទី លុយហោះចេញដោយមិនដឹងខ្លួន។",
        "subtitle": "1. ស្កេន KHQR លឿនពេក — ចាយលុយឌីជីថលអត់មានអារម្មណ៍ឈឺចិត្ត!",
    },
    {
        "id": "03b_killer_coffee",
        "voice": "mentor",
        "chapter_idx": 2,
        "chapter_label": "03 4 Salary Killers",
        "visual": "yt_four_silent_killers",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "coin_clink",
        "tts_text": "ឃាតករទីពីរគឺ កាហ្វេប្រ៊េន និងតែគុជរាល់ថ្ងៃ។ មួយកែវបីដុល្លារ មើលទៅតិចតួចណាស់ តែបូកសាមសិបថ្ងៃ ស្មើកៅសិបដុល្លារ មួយឆ្នាំស្មើជាងមួយពាន់ដុល្លារ!",
        "subtitle": "2. កាហ្វេ/តែគុជ $3/ថ្ងៃ = $90/ខែ = ជាង $1,080 ក្នុង 1 ឆ្នាំ!",
    },
    {
        "id": "03c_killer_flash",
        "voice": "sokha",
        "chapter_idx": 2,
        "chapter_label": "03 4 Salary Killers",
        "visual": "yt_four_silent_killers",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "alert_buzz",
        "tts_text": "ឃាតករទីបីគឺ ការទិញអនឡាញពេលយប់ និងប្រូម៉ូសិនបញ្ចុះតម្លៃ។ ទិញរបស់មិនចាំបាច់ដោយសារឃើញគេលក់ធូរថ្លៃ ដឹងខ្លួនឡើងប្រអប់ដឹកដល់ផ្ទះពេញបន្ទប់។",
        "subtitle": "3. ទិញអនឡាញពេលយប់ & Flash Sale — ទិញរបស់មិនចាំបាច់ពេញបន្ទប់!",
    },
    {
        "id": "03d_killer_social",
        "voice": "mentor",
        "chapter_idx": 2,
        "chapter_label": "03 4 Salary Killers",
        "visual": "yt_four_silent_killers",
        "focus_slot": 3,
        "gap_before": 0.26,
        "sfx": "alert_buzz",
        "tts_text": "ហើយឃាតករទីបួនគឺ សម្ពាធសង្គម និងការក្រែងចិត្តមិត្តភក្តិ។ ខ្លាចគេថាអត់លុយ ក៏ប្រឹងប៉ាវមួយតុដើមខែ តែអ្នកដែលអង្គុយដាច់បាយចុងខែ គឺខ្លួនឯងតែម្នាក់គត់!",
        "subtitle": "4. ក្រែងចិត្តមិត្តភក្តិ & ប៉ាវមួយតុ — ហ៊ឺហាដើមខែ ដាច់លុយចុងខែតែឯង!",
    },

    # ───────── SCENE 5: CH 3 — THE 50/30/20 THREE-JAR SYSTEM ─────────
    {
        "id": "04a_jar_needs",
        "voice": "mentor",
        "chapter_idx": 3,
        "chapter_label": "04 50/30/20 System",
        "visual": "yt_three_jars_rule",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "jar_fill",
        "tts_text": "ដំណោះស្រាយសាមញ្ញបំផុតដែលពិភពលោកប្រើ គឺក្បួនកែវបី ហាសិប សាមសិប ម្ភៃ។ កែវទីមួយ ហាសិបភាគរយ សម្រាប់ចំណាយចាំបាច់៖ ថ្លៃផ្ទះ ទឹកភ្លើង អាហារប្រចាំថ្ងៃ សាំងម៉ូតូ និងផ្ញើជូនឪពុកម្តាយ។",
        "subtitle": "កែវទី 1 — 50% ចំណាយចាំបាច់ (ថ្លៃផ្ទះ, អាហារ, សាំង, ជួយគ្រួសារ)",
    },
    {
        "id": "04b_jar_wants",
        "voice": "sokha",
        "chapter_idx": 3,
        "chapter_label": "04 50/30/20 System",
        "visual": "yt_three_jars_rule",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "jar_fill",
        "tts_text": "កែវទីពីរ សាមសិបភាគរយ សម្រាប់ការកម្សាន្ត និងចំណង់ផ្ទាល់ខ្លួន៖ កាហ្វេ សាច់អាំងជុំមិត្តភក្តិ មើលកុន ឬទិញសម្លៀកបំពាក់។ អ្នកអាចចាយកែវនេះដោយសប្បាយចិត្ត តែហាមចាយលើសដែនកំណត់!",
        "subtitle": "កែវទី 2 — 30% កម្សាន្ត & ផ្ទាល់ខ្លួន (កាហ្វេ, ជុំមិត្តភក្តិ, ទិញអីវ៉ាន់)",
    },
    {
        "id": "04c_jar_savings",
        "voice": "mentor",
        "chapter_idx": 3,
        "chapter_label": "04 50/30/20 System",
        "visual": "yt_three_jars_rule",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "success_chime",
        "tts_text": "ហើយកែវទីបី ម្ភៃភាគរយ សម្រាប់សន្សំ និងវិនិយោគអនាគត! កែវនេះត្រូវចាក់សោទុកដាច់ខាត ហើយត្រូវដកទុកមុនគេភ្លាម នៅនាទីដំបូងដែលប្រាក់ខែចូល!",
        "subtitle": "កែវទី 3 — 20% សន្សំ & វិនិយោគ (ដកទុកមុនគេ ហើយចាក់សោដាច់ខាត!)",
    },

    # ───────── SCENE 6: CH 4 — REAL $500 CAMBODIAN SALARY EXAMPLE ─────────
    {
        "id": "05a_ex_total",
        "voice": "sokha",
        "chapter_idx": 4,
        "chapter_label": "05 $500 Real Example",
        "visual": "yt_500_cambodia_budget",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "cash_ding",
        "tts_text": "ឧទាហរណ៍ជាក់ស្តែង! សន្មតថាអ្នកមានប្រាក់ខែប្រាំរយដុល្លារ ឬប្រហែលពីរលានរៀលក្នុងមួយខែនៅភ្នំពេញ។ តើត្រូវបែងចែកលុយនេះយ៉ាងម៉េចឲ្យរស់ស្រួល ហើយនៅសល់លុយសន្សំ?",
        "subtitle": "ឧទាហរណ៍ជាក់ស្តែង៖ ប្រាក់ខែ $500/ខែ (≈ 2,000,000៛) នៅភ្នំពេញ",
    },
    {
        "id": "05b_ex_needs",
        "voice": "mentor",
        "chapter_idx": 4,
        "chapter_label": "05 $500 Real Example",
        "visual": "yt_500_cambodia_budget",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "coin_clink",
        "tts_text": "ហាសិបភាគរយគឺ ពីររយហាសិបដុល្លារ៖ ថ្លៃបន្ទប់ជួលនិងទឹកភ្លើងប៉ែតសិបដុល្លារ បាយទឹកប្រចាំថ្ងៃមួយរយម្ភៃដុល្លារ សាំងម៉ូតូនិងកាតទូរស័ព្ទម្ភៃដុល្លារ ហើយផ្ញើជូនអ្នកផ្ទះសាមសិបដុល្លារ។",
        "subtitle": "50% ($250)៖ ផ្ទះ $80 • បាយប្រចាំថ្ងៃ $120 • សាំង/កាត $20 • គ្រួសារ $30",
    },
    {
        "id": "05c_ex_wants",
        "voice": "sokha",
        "chapter_idx": 4,
        "chapter_label": "05 $500 Real Example",
        "visual": "yt_500_cambodia_budget",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "coin_clink",
        "tts_text": "សាមសិបភាគរយគឺ មួយរយហាសិបដុល្លារ សម្រាប់កាហ្វេ ជួបជុំមិត្តភក្តិ និងទិញរបស់ដែលអ្នកចង់បាន។ គិតទៅប្រហែលប្រាំដុល្លារក្នុងមួយថ្ងៃ — មិនបាច់រឹតត្បិតរហូតពិបាកចិត្តទេ!",
        "subtitle": "30% ($150)៖ កម្សាន្ត & កាហ្វេ (≈ $5/ថ្ងៃ — រស់ស្រួល មិនបាច់ត្បិតពេក!)",
    },
    {
        "id": "05d_ex_savings",
        "voice": "mentor",
        "chapter_idx": 4,
        "chapter_label": "05 $500 Real Example",
        "visual": "yt_500_cambodia_budget",
        "focus_slot": 3,
        "gap_before": 0.26,
        "sfx": "success_chime",
        "tts_text": "ហើយម្ភៃភាគរយគឺ មួយរយដុល្លាររាល់ខែ! ក្នុងមួយឆ្នាំអ្នកនឹងសន្សំបានមួយពាន់ពីររយដុល្លារ — គ្រប់គ្រាន់សម្រាប់មូលនិធិបន្ទាន់ ឬចាប់ផ្តើមវិនិយោគដំបូងរបស់អ្នក!",
        "subtitle": "20% ($100/ខែ) = $1,200 ក្នុង 1 ឆ្នាំ — ក្លាយជាមូលនិធិសុវត្ថិភាព!",
    },

    # ───────── SCENE 7: CH 5 — 3-ACCOUNT AUTO-SPLIT SYSTEM ─────────
    {
        "id": "06a_split_why",
        "voice": "sokha",
        "chapter_idx": 5,
        "chapter_label": "06 3-Account Auto-Split",
        "visual": "yt_auto_split_system",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_whoosh",
        "tts_text": "តែបើទុកលុយទាំងអស់ក្នុងគណនីធនាគារតែមួយ ពេលស្កេនឃ្យូអរ ច្បាស់ជាចាយច្រឡំប៉ះលុយសន្សំមិនខាន! តើមានវិធីណាការពារខ្លួនឯងបាន?",
        "subtitle": "ទុកលុយក្នុងកុងតែ 1 → ពេលស្កេន KHQR ដឹងតែចាយច្រឡំប៉ះលុយសន្សំ!",
    },
    {
        "id": "06b_split_flow",
        "voice": "mentor",
        "chapter_idx": 5,
        "chapter_label": "06 3-Account Auto-Split",
        "visual": "yt_auto_split_system",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "qr_beep",
        "tts_text": "ប្រើប្រព័ន្ធគណនីបីដាច់ដោយឡែក! គណនីទីមួយទុកទទួលប្រាក់ខែនិងបង់ថ្លៃផ្ទះ។ គណនីទីពីរផ្ទេរលុយសាមសិបភាគរយចូលសម្រាប់ស្កេនចាយប្រចាំថ្ងៃ។ ហើយគណនីទីបីបើកសន្សំប្រាក់មានកាលកំណត់ ឬលាក់កាតកុំភ្ជាប់ស្កេន!",
        "subtitle": "បំបែកជា 3 កុង៖ កុងចំណាយចាំបាច់ • កុងស្កេនប្រចាំថ្ងៃ • កុងសន្សំចាក់សោ!",
    },
    {
        "id": "06c_split_habit",
        "voice": "mentor",
        "chapter_idx": 5,
        "chapter_label": "06 3-Account Auto-Split",
        "visual": "yt_auto_split_system",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "success_chime",
        "tts_text": "ធ្វើបែបនេះ អ្នកមិនចាំបាច់ប្រើកម្លាំងចិត្តទប់ខ្លួនឯងរាល់ថ្ងៃទេ — ព្រោះប្រព័ន្ធជាអ្នកការពារលុយសន្សំជំនួសអ្នកដោយស្វ័យប្រវត្តិ!",
        "subtitle": "កុំពឹងលើកម្លាំងចិត្ត — ប្រើប្រព័ន្ធ 3 កុងការពារលុយសន្សំស្វ័យប្រវត្តិ!",
    },

    # ───────── SCENE 8: CH 6 — 3-MONTH EMERGENCY SHIELD ─────────
    {
        "id": "07a_shield_goal",
        "voice": "mentor",
        "chapter_idx": 6,
        "chapter_label": "07 Emergency Shield",
        "visual": "yt_emergency_shield",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "jar_fill",
        "tts_text": "គោលដៅសន្សំដំបូងបំផុត មិនទាន់រត់ទៅរកស៊ី ឬទិញភាគហ៊ុនភ្លាមទេ តែគឺការសាងខែលសុវត្ថិភាពឲ្យរស់បានបីទៅប្រាំមួយខែ បើសិនជាឈឺថ្កាត់ ឬប្តូរការងារ។",
        "subtitle": "គោលដៅដំបូង៖ សាងមូលនិធិបន្ទាន់ទុករស់បាន 3–6 ខែ (Emergency Fund)",
    },
    {
        "id": "07b_shield_debt",
        "voice": "sokha",
        "chapter_idx": 6,
        "chapter_label": "07 Emergency Shield",
        "visual": "yt_emergency_shield",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "success_chime",
        "tts_text": "ពេលអ្នកមានខែលសុវត្ថិភាពនេះនៅក្នុងដៃ អ្នកនឹងលែងត្រូវបង្ខំចិត្តខ្ចីលុយការប្រាក់ខ្ពស់ ហើយគេងលក់ស្រួលជាងមុនឆ្ងាយណាស់ ទោះដល់ថ្ងៃទីម្ភៃប្រាំក៏នៅតែញញឹម!",
        "subtitle": "មានខែលបន្ទាន់ → លែងខ្ចីការប្រាក់ខ្ពស់ • ថ្ងៃទី 25 នៅតែញញឹមស្ងប់ចិត្ត!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN PAYDAY RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "mentor",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_golden_rules",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_whoosh",
        "tts_text": "សូម Pause ហើយថតអេក្រង់ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ផ្ទេរលុយសន្សំម្ភៃភាគរយទុកភ្លាមនៅថ្ងៃទីមួយ។ ទីពីរ៖ បំបែកកុងស្កេនប្រចាំថ្ងៃដាច់ពីកុងសន្សំ។ ទីបី៖ គិតម្ភៃបួនម៉ោងមុនទិញរបស់អនឡាញ។",
        "subtitle": "1. សន្សំ 20% ថ្ងៃទី 1 • 2. បំបែកកុងស្កេន • 3. គិត 24 ម៉ោងមុនទិញអនឡាញ",
    },
    {
        "id": "08b_rules_45",
        "voice": "mentor",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_golden_rules",
        "focus_slot": 1,
        "gap_before": 0.26,
        "sfx": "coin_clink",
        "tts_text": "ទីបួន៖ កំណត់កញ្ចប់លុយកាហ្វេនិងជួបជុំមិត្តភក្តិឲ្យច្បាស់។ ហើយទីប្រាំ៖ សាងមូលនិធិបន្ទាន់បីខែជាមុនសិន ទើបចាប់ផ្តើមវិនិយោគបង្កើនទ្រព្យ!",
        "subtitle": "4. កំណត់កញ្ចប់កាហ្វេ/ជុំមិត្ត • 5. សាងមូលនិធិបន្ទាន់ 3 ខែមុនវិនិយោគ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "sokha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_golden_rules",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "success_chime",
        "tts_text": "ចុះអ្នកវិញ រាល់ខែដាច់លុយតាំងពីថ្ងៃទីប៉ុន្មាន? សូមខំមិនខាងក្រោម ហើយកុំភ្លេចចុច Like និង Subscribe ដើម្បីតាមដានភាគទីពីរអំពីទំនាក់ទំនងគូស្នេហ៍ផងណា! ជួបគ្នានៅវីដេអូក្រោយ!",
        "subtitle": "រាល់ខែដាច់លុយថ្ងៃទីប៉ុន្មាន? Comment ខាងក្រោម & Subscribe តាមដានភាគ 2!",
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


def make_finance_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "cash_ding":
        n = int(0.48 * sr)
        t = np.linspace(0, 0.48, n, dtype=np.float32)
        bell = (0.45 * np.sin(2 * np.pi * 1568 * t) + 0.35 * np.sin(2 * np.pi * 2093 * t) + 0.18 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 9.5)
        return (bell * _env(n, 0.004, 0.08, sr)).astype(np.float32)
    if kind == "qr_beep":
        n = int(0.24 * sr)
        t = np.linspace(0, 0.24, n, dtype=np.float32)
        f = np.where(t < 0.09, 1320.0, 1760.0)
        tone = 0.42 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 10.0)
        return (tone * _env(n, 0.005, 0.04, sr)).astype(np.float32)
    if kind == "alert_buzz":
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        tone = (0.36 * np.sin(2 * np.pi * 240 * t) + 0.22 * np.sin(2 * np.pi * 310 * t)) * np.exp(-t * 8.5)
        return (tone * _env(n, 0.005, 0.06, sr)).astype(np.float32)
    if kind == "coin_clink":
        n = int(0.26 * sr)
        t = np.linspace(0, 0.26, n, dtype=np.float32)
        tone = (0.38 * np.sin(2 * np.pi * 2349 * t) + 0.26 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 16.0)
        return (tone * _env(n, 0.003, 0.04, sr)).astype(np.float32)
    if kind == "jar_fill":
        n = int(0.45 * sr)
        t = np.linspace(0, 0.45, n, dtype=np.float32)
        f = 520.0 + 780.0 * (t / 0.45)
        tone = 0.34 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 5.0)
        return (tone * _env(n, 0.01, 0.08, sr)).astype(np.float32)
    if kind == "success_chime":
        n = int(0.55 * sr)
        t = np.linspace(0, 0.55, n, dtype=np.float32)
        c1 = 0.30 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 6.0)
        c2 = 0.28 * np.sin(2 * np.pi * 659.25 * np.maximum(0, t - 0.07)) * np.exp(-np.maximum(0, t - 0.07) * 6.0) * (t >= 0.07)
        c3 = 0.32 * np.sin(2 * np.pi * 783.99 * np.maximum(0, t - 0.14)) * np.exp(-np.maximum(0, t - 0.14) * 5.5) * (t >= 0.14)
        return ((c1 + c2 + c3) * _env(n, 0.005, 0.10, sr)).astype(np.float32)
    # Default: warm paper page_whoosh
    n = int(0.32 * sr)
    t = np.linspace(0, 0.32, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.32 * np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5).astype(np.float32)


def synth_warm_finance_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 98 BPM Warm Editorial Lo-Fi Rhodes & Acoustic Finance Groove (Cmaj7 -> Am7 -> Fmaj7 -> G6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 98.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Warm uplifting Cmaj7 -> Am7 -> Fmaj7 -> G6 progression
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    bass_notes = [130.81, 110.00, 87.31, 98.00]
    melodies = [
        [(0.0, 523.25), (1.5, 659.25), (2.5, 587.33)],
        [(0.0, 523.25), (1.0, 493.88), (2.5, 440.00)],
        [(0.0, 440.00), (1.5, 523.25), (3.0, 659.25)],
        [(0.0, 587.33), (1.5, 523.25), (2.5, 493.88)],
    ]

    rng = np.random.default_rng(108)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    kick = 0.22 * np.sin(2 * np.pi * (92 * np.exp(-kt * 26) + 46) * kt) * np.exp(-kt * 20)

    rn = int(0.065 * sr)
    rt = np.linspace(0, 0.065, rn, dtype=np.float32)
    rim = (0.09 * np.sin(2 * np.pi * 420 * rt) + 0.05 * rng.standard_normal(rn).astype(np.float32)) * np.exp(-rt * 48)

    tn = int(0.028 * sr)
    tt = np.linspace(0, 0.028, tn, dtype=np.float32)
    shaker = 0.036 * rng.standard_normal(tn).astype(np.float32) * np.exp(-tt * 80)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm electric Rhodes pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.05, 0.20, sr)
        for j, freq in enumerate(chord):
            vib = 1.0 + 0.0016 * np.sin(2 * np.pi * 2.4 * t + j)
            tone = 0.092 * np.sin(2 * np.pi * freq * vib * t) + 0.026 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.4)
            pan = 0.35 + 0.30 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Gentle plucked guitar/kalimba arpeggio
        for step_i in range(4):
            p0 = b0 + int(round((step_i + 0.5) * beat * sr))
            pl = min(n - p0, int(0.35 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * 2.0
            pluck = (0.048 * np.sin(2 * np.pi * pf * tp) + 0.015 * np.sin(2 * np.pi * pf * 2.0 * tp)) * np.exp(-tp * 9.0) * _env(pl, 0.004, 0.05, sr)
            pan_p = 0.38 if step_i % 2 == 0 else 0.62
            bgm[p0 : p0 + pl, 0] += pluck * (1.0 - pan_p)
            bgm[p0 : p0 + pl, 1] += pluck * pan_p

        # 3. Warm rounded bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.9 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.14 * np.sin(2 * np.pi * bf * mult * tb) + 0.035 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.4) * _env(bl, 0.012, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Warm Rhodes bell motif
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.70 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (0.082 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 3.6) + 0.022 * np.sin(2 * np.pi * mf * 2.0 * tm) * np.exp(-tm * 12.0)) * _env(ml, 0.005, 0.09, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.46
            bgm[ms0 : ms0 + ml, 1] += mel * 0.54

        # 5. Cozy lo-fi groove percussion
        for k_b in (0.0, 2.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for r_b in (1.0, 3.0):
            rs0 = b0 + int(round(r_b * beat * sr))
            rl = min(n - rs0, rn)
            if rl > 0:
                bgm[rs0 : rs0 + rl, 0] += rim[:rl] * 0.9
                bgm[rs0 : rs0 + rl, 1] += rim[:rl] * 1.1
        for t_i in range(8):
            ts0 = b0 + int(round((t_i * 0.5) * beat * sr))
            tl = min(n - ts0, tn)
            if tl > 0:
                g = 0.65 if t_i % 2 == 0 else 0.35
                bgm[ts0 : ts0 + tl, 0] += shaker[:tl] * g
                bgm[ts0 : ts0 + tl, 1] += shaker[:tl] * g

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

    total_sec = cursor + 2.4
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_finance_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_warm_finance_song(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.20 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.48 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.52, 1.0).astype(np.float32)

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
        "topic": "Personal YouTube Topic 1 — ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ (50/30/20 Personal Finance System)",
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

"""
Personal YouTube Season 2 — Topic 15: Dual-Voice Cue-Exact Khmer VO (khunneary_female.wav + chavchet_male.wav)
+ Original 88 BPM Warm Tea & Soft Rhodes Sanctuary Groove + Calm Foley SFX (-16 LUFS)
Topic: អស់កម្លាំងផ្លូវចិត្ត (Burnout)៖ មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ!
Outputs (inside personal/youtube/season_2/topic15/output/):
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
    "neary": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
    "piseth": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "neary": OUT_DIR / "ref_neary_khunneary_mono.wav",
    "piseth": OUT_DIR / "ref_piseth_chavchet_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer mental health & burnout recovery cues across 9 Dusk Lavender-Mist Tea Sanctuary scenes
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation.
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — "WHY AM I TIRED EVEN AFTER SLEEPING?" ─────────
    {
        "id": "00a_cold_tired",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_burnout",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "whoosh_page",
        "tts_text": "គេងប្រាំបីម៉ោងហើយ តែភ្ញាក់ឡើងនៅតែហត់! អង្គុយមុខកុំព្យូទ័ររាប់ម៉ោង តែខួរក្បាលទទេស្អាត មិនចង់ធ្វើអ្វីសោះ!",
        "subtitle": "គេង 8 ម៉ោងហើយ តែភ្ញាក់ឡើងនៅតែហត់ — ខ្ជិល ឬ Burnout?",
    },
    {
        "id": "00b_cold_guilt",
        "voice": "neary",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_burnout",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "breath_soft",
        "tts_text": "មនុស្សជាច្រើនបន្ទោសខ្លួនឯងថា «ខ្ញុំខ្ជិលណាស់»... តែការពិត អ្នកមិនមែនខ្ជិលទេ — តែថ្មខួរក្បាលរបស់អ្នកធ្លាក់ដល់ដប់ភាគរយហើយ!",
        "subtitle": "មិនមែនខ្ជិលទេ — ថ្មខួរក្បាលធ្លាក់ដល់ 10% ហើយ!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "piseth",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_burnout",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "Burnout មិនមែនជាការខ្វះកម្លាំងចិត្តទេ — តែជាសញ្ញាថា «ខួរក្បាល និង រាងកាយ» កំពុងសុំជំនួយពីអ្នក!",
        "subtitle": "Burnout = សញ្ញាថាខួរក្បាល & រាងកាយកំពុងសុំជំនួយ!",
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
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ភាគទីដប់ប្រាំ៖ អស់កម្លាំងផ្លូវចិត្ត Burnout — មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ!",
        "subtitle": "EP 15៖ អស់កម្លាំងផ្លូវចិត្ត (Burnout vs. Laziness)!",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "piseth",
        "chapter_idx": 1,
        "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_pour",
        "tts_text": "ថ្ងៃនេះ នារី និង ពិសិដ្ឋ នឹងបង្ហាញពី ថ្មថាមពលផ្លូវចិត្ត សញ្ញាស្ងាត់ៗទាំងប្រាំ និងវិធីសាកថ្មសែសិបប្រាំបីម៉ោង!",
        "subtitle": "៣ ឧបករណ៍៖ ថ្មផ្លូវចិត្ត • 5 សញ្ញាស្ងាត់ • វិធីសាកថ្ម 48h!",
    },

    # ───────── SCENE 3: MENTAL BATTERY GAUGE ─────────
    {
        "id": "02a_bat_full",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Mental Battery",
        "visual": "yt_mental_battery",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "ខួរក្បាលអ្នកដូចថ្មទូរស័ព្ទអញ្ចឹង! ពេលធ្វើការជាប់គ្នាគ្មានឈប់ ថាមពលធ្លាក់ពីមួយរយ មកសែសិបប្រាំភាគរយ!",
        "subtitle": "ខួរក្បាលដូចថ្មទូរស័ព្ទ៖ 100% → 45% (តានតឹង)!",
    },
    {
        "id": "02b_bat_low",
        "voice": "piseth",
        "chapter_idx": 2,
        "chapter_label": "03 Mental Battery",
        "visual": "yt_mental_battery",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_calm",
        "tts_text": "បើអ្នកបង្ខំប្រើបន្ត ថ្មនឹងធ្លាក់ដល់ដប់ពីរភាគរយ — ចិត្តឆេវឆាវ ស្ពឹកស្រពន់ និងបន្ទោសខ្លួនឯងរាល់ថ្ងៃ!",
        "subtitle": "បង្ខំប្រើបន្ត → ធ្លាក់ដល់ 12% (Burnout ក្រហម)!",
    },
    {
        "id": "02c_bat_charge",
        "voice": "neary",
        "chapter_idx": 2,
        "chapter_label": "03 Mental Battery",
        "visual": "yt_mental_battery",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ដំណោះស្រាយមិនមែនជាការបង្ខំខ្លួនឯងឲ្យខំថែមទេ — តែជាការ «ដោតសាកថ្មសែសិបប្រាំបីម៉ោង» ដោយគ្មានអារម្មណ៍ខុស!",
        "subtitle": "ដំណោះស្រាយ៖ សាកថ្ម 48h ដោយគ្មានអារម្មណ៍ខុស!",
    },

    # ───────── SCENE 4: 5 SILENT SIGNS OF BURNOUT ─────────
    {
        "id": "03a_sign_body",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 5 Silent Signs",
        "visual": "yt_five_silent_signs",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "breath_soft",
        "tts_text": "សញ្ញាស្ងាត់ទីមួយ និងទីពីរ៖ ហត់នឿយរ៉ាំរ៉ៃទោះបីគេងគ្រប់ និងឈឺក្បាល ឬតឹងស្មាដោយគ្មានមូលហេតុ!",
        "subtitle": "សញ្ញា 1–2៖ ហត់រ៉ាំរ៉ៃទោះគេងគ្រប់ • តឹងស្មា & ឈឺក្បាល!",
    },
    {
        "id": "03b_sign_mood",
        "voice": "neary",
        "chapter_idx": 3,
        "chapter_label": "04 5 Silent Signs",
        "visual": "yt_five_silent_signs",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_pour",
        "tts_text": "សញ្ញាទីបី និងទីបួន៖ ឆាប់ខឹងនឹងរឿងតូចតាច និងបាត់បង់អារម្មណ៍រីករាយចំពោះរឿងដែលអ្នកធ្លាប់ស្រឡាញ់!",
        "subtitle": "សញ្ញា 3–4៖ ឆាប់ខឹងរឿងតូចតាច • លែងសប្បាយនឹងអ្វី!",
    },
    {
        "id": "03c_sign_mind",
        "voice": "piseth",
        "chapter_idx": 3,
        "chapter_label": "04 5 Silent Signs",
        "visual": "yt_five_silent_signs",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "bell_calm",
        "tts_text": "សញ្ញាទីប្រាំ គឺ «ខួរក្បាលអ័ព្ទ»៖ អានប្រយោគដដែលបីដងមិនយល់ ភ្លេចភ្លាំងញឹកញាប់ និងចង់ពន្យារពេលគ្រប់រឿង!",
        "subtitle": "សញ្ញា 5៖ ខួរក្បាលអ័ព្ទ — អាន 3 ដងមិនយល់ & ភ្លេចភ្លាំង!",
    },

    # ───────── SCENE 5: 14-DAY ENERGY RECOVERY CURVE ─────────
    {
        "id": "04a_cur_push",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 14-Day Curve",
        "visual": "yt_recovery_curve",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វដប់បួនថ្ងៃនេះ៖ ពេលអ្នកបង្ខំខំធ្វើការទាំងហត់ និងអូសទូរស័ព្ទយប់ជ្រៅ ថាមពលធ្លាក់ចុះជាបន្តបន្ទាប់!",
        "subtitle": "បង្ខំធ្វើការទាំងហត់ → ថាមពលធ្លាក់ជាប់ 14 ថ្ងៃ!",
    },
    {
        "id": "04b_cur_reset",
        "voice": "piseth",
        "chapter_idx": 4,
        "chapter_label": "05 14-Day Curve",
        "visual": "yt_recovery_curve",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ផ្ទុយទៅវិញ ពេលអ្នកហ៊ានឈប់សម្រាកពិតប្រាកដពីរថ្ងៃ គេងគ្រប់ម៉ោង ថាមពល និងការផ្តោតអារម្មណ៍នឹងងើបឡើងវិញយ៉ាងលឿន!",
        "subtitle": "ឈប់សម្រាក 48h ពិតប្រាកដ → ថាមពលងើបឡើងវិញ!",
    },
    {
        "id": "04c_cur_rest",
        "voice": "neary",
        "chapter_idx": 4,
        "chapter_label": "05 14-Day Curve",
        "visual": "yt_recovery_curve",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការសម្រាកមិនមែនជាការខាតពេលទេ — តែជាផ្នែកមួយនៃការធ្វើការឲ្យបានយូរ និងល្អជាងមុន!",
        "subtitle": "ការសម្រាក = ផ្នែកមួយនៃភាពជោគជ័យយូរអង្វែង!",
    },

    # ───────── SCENE 6: LAZINESS VS BURNOUT ─────────
    {
        "id": "05a_diff_lazy",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Difference",
        "visual": "yt_lazy_vs_burnout",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "breath_soft",
        "tts_text": "ខុសគ្នាយ៉ាងម៉េច? មនុស្ស «ខ្ជិល» មិនចង់ធ្វើអ្វីសោះ ហើយពេលដេកអូសទូរស័ព្ទ គាត់មានអារម្មណ៍សប្បាយចិត្តធម្មតា!",
        "subtitle": "ខ្ជិល៖ អត់ចង់ធ្វើអ្វី ហើយសម្រាកដោយសប្បាយចិត្ត!",
    },
    {
        "id": "05b_diff_burn",
        "voice": "neary",
        "chapter_idx": 5,
        "chapter_label": "06 Difference",
        "visual": "yt_lazy_vs_burnout",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "bell_calm",
        "tts_text": "ចំណែកអ្នក «Burnout» វិញ ចង់ធ្វើការណាស់ តែរាងកាយធ្វើមិនរួច — ហើយសូម្បីពេលគេងសម្រាក ក៏នៅតែមានអារម្មណ៍ខុស!",
        "subtitle": "Burnout៖ ចង់ធ្វើតែធ្វើមិនរួច — សម្រាកក៏នៅមានអារម្មណ៍ខុស!",
    },
    {
        "id": "05c_diff_kind",
        "voice": "piseth",
        "chapter_idx": 5,
        "chapter_label": "06 Difference",
        "visual": "yt_lazy_vs_burnout",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "បើអ្នកកំពុងមានអារម្មណ៍ខុសពេលសម្រាក នោះជាភស្តុតាងច្បាស់ណាស់ថា អ្នកមិនមែនខ្ជិលទេ — អ្នកហត់ពេកហើយ!",
        "subtitle": "មានអារម្មណ៍ខុសពេលសម្រាក = អ្នកហត់ពេកហើយ!",
    },

    # ───────── SCENE 7: 48-HOUR WEEKEND RESET MATRIX ─────────
    {
        "id": "06a_mat_sleep",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 48h Reset",
        "visual": "yt_reset_matrix",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "ជំហានសាកថ្មទីមួយ៖ ដេកឲ្យគ្រប់! ឈប់ដាក់ម៉ោងរោទ៍នៅថ្ងៃសម្រាក ហើយទុកឲ្យរាងកាយជួសជុលប្រព័ន្ធប្រសាទដោយធម្មជាតិ!",
        "subtitle": "១. គេងឲ្យគ្រប់ — ឈប់ដាក់ម៉ោងរោទ៍ថ្ងៃសម្រាក!",
    },
    {
        "id": "06b_mat_screen",
        "voice": "piseth",
        "chapter_idx": 6,
        "chapter_label": "07 48h Reset",
        "visual": "yt_reset_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_pour",
        "tts_text": "ទីពីរ៖ បិទសារការងារ & អេក្រង់! ការអូសទូរស័ព្ទមើលព័ត៌មានរាប់ម៉ោង មិនបានឲ្យខួរក្បាលសម្រាកទេ — តែធ្វើឲ្យវាកាន់តែហត់!",
        "subtitle": "២. បិទសារការងារ & កាត់អេក្រង់ — ឲ្យខួរក្បាលស្ងប់!",
    },
    {
        "id": "06c_mat_slow",
        "voice": "neary",
        "chapter_idx": 6,
        "chapter_label": "07 48h Reset",
        "visual": "yt_reset_matrix",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី៖ ធ្វើរឿងយឺតៗដោយដៃ! ដើរហាត់ប្រាណក្រោមពន្លឺថ្ងៃ ផឹកតែក្តៅ ឬជួបមនុស្សដែលធ្វើឲ្យអ្នកញញឹមដោយគ្មានសម្ពាធ!",
        "subtitle": "៣. ដើរក្រោមថ្ងៃ • ផឹកតែក្តៅ • ជួបមនុស្សស្និទ្ធ!",
    },

    # ───────── SCENE 8: DAILY ANTI-BURNOUT HABITS ─────────
    {
        "id": "07a_hab_stop",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 Daily Shield",
        "visual": "yt_daily_shield",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "breath_soft",
        "tts_text": "ដើម្បីកុំឲ្យ Burnout ត្រឡប់មកវិញ៖ កំណត់ម៉ោងបិទការងារច្បាស់លាស់! ដល់ម៉ោងប្រាំមួយល្ងាច បិទការជូនដំណឹងក្រុមហ៊ុន!",
        "subtitle": "១. កំណត់ម៉ោងបិទការងារ (6:00 PM Stop)!",
    },
    {
        "id": "07b_hab_no",
        "voice": "neary",
        "chapter_idx": 7,
        "chapter_label": "08 Daily Shield",
        "visual": "yt_daily_shield",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_pour",
        "tts_text": "និងហ៊ាននិយាយពាក្យ «ចាំស្អែក» ចំពោះការងារដែលមិនបន្ទាន់ — ពិភពលោកនឹងមិនរលំទេ បើអ្នកសម្រាកមួយល្ងាច!",
        "subtitle": "២. ហ៊ាននិយាយ «ចាំស្អែក» — អ្នកជាមនុស្ស មិនមែនម៉ាស៊ីន!",
    },
    {
        "id": "07c_hab_worth",
        "voice": "piseth",
        "chapter_idx": 7,
        "chapter_label": "08 Daily Shield",
        "visual": "yt_daily_shield",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ចងចាំថា តម្លៃរបស់អ្នក មិនមែនវាស់ដោយចំនួនការងារដែលអ្នកទ្រាំបានទេ — អ្នកស័ក្តិសមនឹងក្តីស្ងប់សុខរាល់ថ្ងៃ!",
        "subtitle": "តម្លៃអ្នកមិនវាស់ដោយភាពហត់នឿយទេ — អ្នកស័ក្តិសមនឹងក្តីស្ងប់!",
    },

    # ───────── SCENE 9: 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_reset_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.36,
        "sfx": "soft_chime",
        "tts_text": "សង្ខេបច្បាប់មាសប្រាំចំណុច៖ ទីមួយ ឈប់បន្ទោសខ្លួនឯងថាខ្ជិល! ទីពីរ មើលសញ្ញាស្ងាត់ៗទាំងប្រាំ! ទីបី សម្រាកសែសិបប្រាំបីម៉ោង!",
        "subtitle": "១. កុំបន្ទោសខ្លួន • ២. មើល 5 សញ្ញា • ៣. សម្រាក 48h!",
    },
    {
        "id": "08b_rules_45",
        "voice": "piseth",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_reset_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "tea_pour",
        "tts_text": "ទីបួន បិទសារការងារក្រោយម៉ោងប្រាំមួយល្ងាច! និងទីប្រាំ ផ្តល់តម្លៃដល់ដំណេក និងពន្លឺថ្ងៃរាល់ថ្ងៃ!",
        "subtitle": "៤. បិទការងារក្រោយ 6 PM • ៥. គេងគ្រប់ & ដើរក្រោមថ្ងៃ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "neary",
        "chapter_idx": 8,
        "chapter_label": "09 Golden Rules",
        "visual": "yt_five_reset_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ចុច Subscribe ដើម្បីតាមដានភាគទីដប់ប្រាំមួយ៖ ជ្រើសរើសដៃគូជីវិត — សញ្ញាប្រាំយ៉ាងដែលត្រូវមើលមុនរៀបការ! ជួបគ្នាភាគក្រោយ!",
        "subtitle": "EP 16 បន្ទាប់៖ សញ្ញា ៥ យ៉ាងមុនរៀបការ!",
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


def make_calm_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.36 * sr)
        t = np.linspace(0.0, 0.36, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1501)
        env = np.sin(np.pi * t / 0.36) ** 1.6
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=34) * env * 0.24
    if name == "breath_soft":
        n = int(0.52 * sr)
        t = np.linspace(0.0, 0.52, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(1502)
        env = np.sin(np.pi * t / 0.52) ** 1.8
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=48) * env * 0.20
    if name == "tea_pour":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 14.0) * (1.0 - np.exp(-t * 90.0))
        return (0.14 * np.sin(2 * np.pi * 660.0 * t) + 0.08 * np.sin(2 * np.pi * 990.0 * t)) * env
    if name == "bell_calm":
        n = int(0.75 * sr)
        t = np.linspace(0.0, 0.75, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 4.5) * (1.0 - np.exp(-t * 120.0))
        return (0.16 * np.sin(2 * np.pi * 587.33 * t) + 0.10 * np.sin(2 * np.pi * 1174.66 * t)) * env
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.15 * np.sin(2 * np.pi * 622.25 * t) + 0.10 * np.sin(2 * np.pi * 932.33 * t)) * env
    # warm_chord (Ebmaj9)
    n = int(1.05 * sr)
    t = np.linspace(0.0, 1.05, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.2) * (1.0 - np.exp(-t * 50.0))
    freqs = [155.56, 196.00, 233.08, 293.66, 349.23]
    sig = sum(0.062 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def synth_tea_sanctuary_bgm(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 88 BPM Warm Tea & Soft Rhodes Sanctuary Lullaby (Ebmaj7 -> Cm7 -> Abmaj7 -> Bb6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 88.0
    bar = 4.0 * beat
    chords = [
        [155.56, 196.00, 233.08, 293.66],  # Ebmaj7
        [130.81, 155.56, 196.00, 233.08],  # Cm7
        [207.65, 261.63, 311.13, 392.00],  # Abmaj7
        [233.08, 293.66, 349.23, 392.00],  # Bb6
    ]
    basses = [77.78, 65.41, 103.83, 116.54]
    n_bars = int(math.ceil(duration_sec / bar))

    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        # Silk pad
        env = np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0)) ** 0.65
        pl = np.zeros_like(lt)
        pr = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.045 * np.sin(2 * np.pi * f * lt)
            if fi % 2 == 0:
                pl += tone
                pr += tone * 0.78
            else:
                pr += tone
                pl += tone * 0.78
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        # Soft sub-bass on beat 0
        ln = min(n - b0, int(3.2 * beat * sr))
        if ln > 0:
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 1.1) * (1.0 - np.exp(-bt * 40.0))
            bgm[b0 : b0 + ln, 0] += b_sig
            bgm[b0 : b0 + ln, 1] += b_sig

        # Gentle Rhodes bell melody notes
        for hi, hpos in enumerate((0.0, 1.5, 2.5)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.6 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            bell = 0.046 * np.sin(2 * np.pi * f * pt) * np.exp(-pt * 3.8) * (1.0 - np.exp(-pt * 140.0))
            bgm[s0 : s0 + ln, 0] += bell * (0.85 if hi % 2 == 0 else 0.55)
            bgm[s0 : s0 + ln, 1] += bell * (0.55 if hi % 2 == 0 else 0.85)

    fade_in = min(n, int(1.2 * sr))
    fade_out = min(n, int(3.0 * sr))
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

        sfx = make_calm_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_tea_sanctuary_bgm(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.22 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.50 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)

    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo_track * 0.96 + bgm[:n_total, 0] * 0.34 * duck + sfx_track[:, 0]
    master[:, 1] = vo_track * 0.96 + bgm[:n_total, 1] * 0.34 * duck + sfx_track[:, 1]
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
        "topic": "Personal YouTube Season 2 Topic 15 — អស់កម្លាំងផ្លូវចិត្ត (Burnout)",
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

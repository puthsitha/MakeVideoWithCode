"""
Personal YouTube Season 1 — Topic 5: Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav + khunneary_female.wav)
+ Original 92 BPM Warm Acoustic Fingerstyle & Soft Rhodes BGM + Subtle Foley SFX (-16 LUFS)
Topic: ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតបាន?
Outputs (inside personal/youtube/season_1/topic5/output/):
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
    "vannak": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "kanha": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "vannak": OUT_DIR / "ref_vannak_chavchet_mono.wav",
    "kanha": OUT_DIR / "ref_kanha_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer relationship & value psychology cues across 9 editorial scenes (~4.4 min total)
# Every number in `tts_text` is spelled out in Khmer words for natural VoxCPM2 pronunciation!
CUES: List[Dict[str, object]] = [
    # ───────── SCENE 1: COLD OPEN — THE SCROLL & QUIET COMPARISON ─────────
    {
        "id": "00a_cold_scroll",
        "voice": "kanha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_feed",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "page_flip",
        "tts_text": "រាល់ពេលបើកហ្វេសប៊ុក ឬ ធីកថក ម្ដងៗ ឃើញគេបង្ហោះបាច់ផ្កាធំៗ កាបូបប្រ៊េនថ្លៃៗ និងអាហារពេលល្ងាចនៅភោជនីយដ្ឋានប្រណីត...",
        "subtitle": "បើកមើល Social Media ឃើញគេបង្ហោះបាច់ផ្កាធំៗ កាបូបប្រ៊េន និងហាងថ្លៃៗ...",
    },
    {
        "id": "00b_cold_small",
        "voice": "kanha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_feed",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "rain_drop",
        "tts_text": "ដល់ពេលងាកមកមើលជីវិតខ្លួនឯង ដែលគ្រាន់តែជិះម៉ូតូហូបអាហារធម្មតា ពេលខ្លះក៏លួចតូចចិត្ត និងសួរខ្លួនឯងថា តើគាត់ស្រឡាញ់យើងគ្រប់គ្រាន់ឬអត់?",
        "subtitle": "ងាកមកមើលខ្លួនឯងជិះម៉ូតូហូបបាយធម្មតា ពេលខ្លះក៏លួចប្រៀបធៀប និងតូចចិត្ត!",
    },
    {
        "id": "00c_cold_truth",
        "voice": "vannak",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_feed",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "heart_pulse",
        "tts_text": "តែឈប់សិន! តើកាដូថ្លៃៗពិតជាអាចវាស់កម្រិតនៃក្តីស្រឡាញ់បានមែនឬ? ថ្ងៃនេះពួកយើងនឹងបកស្រាយការពិតដែលមនុស្សជាច្រើនមើលរំលង!",
        "subtitle": "តើកាដូថ្លៃពិតជាវាស់ក្តីស្រឡាញ់បានមែនឬ? មកមើលការពិតដែលមនុស្សភាគច្រើនមើលរំលង!",
    },

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    {
        "id": "01a_title_welcome",
        "voice": "vannak",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "soft_chime",
        "tts_text": "សូមស្វាគមន៍មកកាន់ភាគទីប្រាំ! ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ — ហេតុអ្វីបានជាកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតប្រាកដបានយូរអង្វែង?",
        "subtitle": "ភាគទី 5៖ ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិត?",
    },
    {
        "id": "01b_title_roadmap",
        "voice": "kanha",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "yt_title_cover",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "sparkle_pop",
        "tts_text": "ក្នុងវីដេអូនេះ អ្នកនឹងយល់ពីអន្ទាក់នៃការប្រៀបធៀបលើបណ្តាញសង្គម ចិត្តសាស្ត្រនៃក្តីសុខយូរអង្វែង និងទម្លាប់កក់ក្តៅទាំងប្រាំដែលមានតម្លៃជាងលុយ!",
        "subtitle": "មេរៀនថ្ងៃនេះ៖ អន្ទាក់ Social Media • ចិត្តសាស្ត្រសុភមង្គល • ទម្លាប់កក់ក្តៅ 5 យ៉ាង!",
    },

    # ───────── SCENE 3: CH 1 — THE SOCIAL MEDIA HIGHLIGHT TRAP ─────────
    {
        "id": "02a_trap_highlight",
        "voice": "kanha",
        "chapter_idx": 1,
        "chapter_label": "02 Social Media Trap",
        "visual": "yt_social_media_trap",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "រឿងដំបូងដែលត្រូវដឹង គឺមនុស្សគ្រប់គ្នាបង្ហោះតែវីដេអូរយៈពេលដប់ប្រាំវិនាទី ដែលល្អឥតខ្ចោះបំផុត មិនមែនបង្ហោះការពិតពេញម្ភៃបួនម៉ោងទេ!",
        "subtitle": "1. គេបង្ហោះតែ Highlight 15 វិនាទីដ៏ល្អឥតខ្ចោះ មិនមែនជីវិតពិត 24 ម៉ោងទេ!",
    },
    {
        "id": "02b_trap_debt",
        "voice": "vannak",
        "chapter_idx": 1,
        "chapter_label": "02 Social Media Trap",
        "visual": "yt_social_media_trap",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "scale_clink",
        "tts_text": "គួរឲ្យស្តាយ គូស្នេហ៍ខ្លះហ៊ានបង្ខំខ្លួនខ្ចីលុយ ឬ បង់រំលស់ទិញរបស់ថ្លៃ ដើម្បីឲ្យមើលទៅស្អាតមុខកាមេរ៉ា តែចុងខែបែរជាឈ្លោះគ្នាដោយសារខ្វះលុយ!",
        "subtitle": "2. បង្ខំចិត្តបង់រំលស់ទិញរបស់ថ្លៃឲ្យស្អាតមុខកាមេរ៉ា តែចុងខែឈ្លោះគ្នារឿងខ្វះលុយ!",
    },
    {
        "id": "02c_trap_mirror",
        "voice": "vannak",
        "chapter_idx": 1,
        "chapter_label": "02 Social Media Trap",
        "visual": "yt_social_media_trap",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "soft_chime",
        "tts_text": "ក្តីស្រឡាញ់ពិតមិនមែនជាការសម្ដែងឲ្យអ្នកដទៃសរសើរឡើយ — តែវាជាអារម្មណ៍សុវត្ថិភាព និងស្ងប់ចិត្តពេលអ្នកទាំងពីរនៅជាមួយគ្នាតែពីរនាក់!",
        "subtitle": "3. ក្តីស្រឡាញ់ពិតគឺភាពស្ងប់ចិត្តពេលនៅជាមួយគ្នា មិនមែនការសម្ដែងឲ្យគេមើលទេ!",
    },

    # ───────── SCENE 4: CH 2 — PRICE TAG VS TRUE VALUE SCALE ─────────
    {
        "id": "03a_scale_gift",
        "voice": "kanha",
        "chapter_idx": 2,
        "chapter_label": "03 Price vs Value Scale",
        "visual": "yt_price_vs_value_scale",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "scale_clink",
        "tts_text": "សាកដាក់លើជញ្ជីងប្រៀបធៀបមើល! ម្នាក់ឲ្យកាដូតម្លៃប្រាំរយដុល្លារម្ដងម្កាល តែពេលអ្នកឈឺ ឬ ហត់នឿយ គាត់រវល់រហូតគ្មានពេលលើកទូរស័ព្ទ!",
        "subtitle": "កាដូថ្លៃ $500 ម្ដងម្កាល តែពេលអ្នកឈឺ ឬ ហត់នឿយ គាត់បែរជាគ្មានពេលស្ដាប់!",
    },
    {
        "id": "03b_scale_rain",
        "voice": "vannak",
        "chapter_idx": 2,
        "chapter_label": "03 Price vs Value Scale",
        "visual": "yt_price_vs_value_scale",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "rain_drop",
        "tts_text": "ឯម្នាក់ទៀត ទោះគ្មានកាដូប្រ៊េនធំដុំ តែពេលមេឃភ្លៀងធ្លាក់ខ្លាំង គាត់ជិះម៉ូតូកាត់ភ្លៀងមករកអ្នក យកអាវភ្លៀង និងមួកសុវត្ថិភាពមកពាក់ឲ្យអ្នកភ្លាម!",
        "subtitle": "អ្នកដែលជិះម៉ូតូកាត់ភ្លៀងយកអាវភ្លៀង & មួកមកឲ្យអ្នក → នោះទើបជាតម្លៃពិត!",
    },
    {
        "id": "03c_scale_winner",
        "voice": "kanha",
        "chapter_idx": 2,
        "chapter_label": "03 Price vs Value Scale",
        "visual": "yt_price_vs_value_scale",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "heart_pulse",
        "tts_text": "ពេលវេលា សកម្មភាពតូចៗ និងភាពស្មោះត្រង់ គឺជារបស់ដែលមនុស្សមិនស្រឡាញ់ពិត មិនអាចក្លែងបន្លំបានយូរឡើយ!",
        "subtitle": "តម្លៃលុយទិញបានតែវត្ថុ — តែពេលវេលា និងការយកចិត្តទុកដាក់ ទិញអត់បានទេ!",
    },

    # ───────── SCENE 5: CH 3 — HEDONIC ADAPTATION VS EMOTIONAL SAFETY ─────────
    {
        "id": "04a_curve_spike",
        "voice": "vannak",
        "chapter_idx": 3,
        "chapter_label": "04 Happiness Psychology",
        "visual": "yt_hedonic_decay_chart",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "តាមចិត្តសាស្ត្រ ហេតុអ្វីកាដូថ្លៃៗធ្វើឲ្យយើងសប្បាយតែបណ្តោះអាសន្ន? ព្រោះខួរក្បាលមនុស្សមានទម្លាប់ស៊ាំទៅនឹងវត្ថុថ្មីយ៉ាងលឿន!",
        "subtitle": "ចិត្តសាស្ត្រ Hedonic Adaptation៖ ខួរក្បាលស៊ាំនឹងរបស់ថ្មីលឿនណាស់!",
    },
    {
        "id": "04b_curve_fade",
        "voice": "kanha",
        "chapter_idx": 3,
        "chapter_label": "04 Happiness Psychology",
        "visual": "yt_hedonic_decay_chart",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ពេលបានទូរស័ព្ទ ឬ កាបូបថ្មី យើងរំភើបខ្លាំងរយៈពេលពីរសប្តាហ៍ដំបូង — តែមួយខែក្រោយ អារម្មណ៍រំភើបនោះធ្លាក់ចុះមកធម្មតាវិញ!",
        "subtitle": "កាដូថ្លៃ៖ រំភើបខ្លាំង 2 សប្តាហ៍ដំបូង → 1 ខែក្រោយធ្លាក់ចុះស៊ាំធម្មតាវិញ!",
    },
    {
        "id": "04c_curve_compound",
        "voice": "vannak",
        "chapter_idx": 3,
        "chapter_label": "04 Happiness Psychology",
        "visual": "yt_hedonic_decay_chart",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "sparkle_pop",
        "tts_text": "ផ្ទុយទៅវិញ អារម្មណ៍កក់ក្តៅ ការស្ដាប់យល់ចិត្ត និងការជឿជាក់គ្នា កាន់តែចំណាស់ឆ្នាំ កាន់តែកើនតម្លៃដូចការប្រាក់សមាសនៃសុភមង្គល!",
        "subtitle": "ភាពកក់ក្តៅ & ការជឿជាក់៖ កាន់តែយូរឆ្នាំ កាន់តែកើនឡើងដូចការប្រាក់សមាស!",
    },

    # ───────── SCENE 6: CH 4 — 5 SILENT PROOFS OF REAL LOVE ─────────
    {
        "id": "05a_proof_12",
        "voice": "kanha",
        "chapter_idx": 4,
        "chapter_label": "05 5 Silent Proofs",
        "visual": "yt_five_silent_proofs",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "heart_pulse",
        "tts_text": "ដូច្នេះ តើធ្វើដូចម្ដេចដើម្បីមើលឃើញក្តីស្រឡាញ់ពិត? ទីមួយ៖ គាត់នៅក្បែរអ្នកពេលអ្នកជួបថ្ងៃពិបាក ហើយទីពីរ៖ គាត់ចងចាំរឿងតូចៗដែលអ្នកចូលចិត្ត!",
        "subtitle": "ភស្តុតាង #1–2៖ នៅក្បែរពេលអ្នកជួបថ្ងៃលំបាក • ចាំព័ត៌មានលម្អិតតូចៗពីអ្នក!",
    },
    {
        "id": "05b_proof_34",
        "voice": "vannak",
        "chapter_idx": 4,
        "chapter_label": "05 5 Silent Proofs",
        "visual": "yt_five_silent_proofs",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីបី៖ គាត់ការពារសន្តិភាពផ្លូវចិត្តអ្នក មិននិយាយមើលងាយពេលខឹង។ ហើយទីបួន៖ គាត់ហ៊ាននិយាយរឿងលុយកាក់ និងអនាគតដោយស្មោះត្រង់!",
        "subtitle": "ភស្តុតាង #3–4៖ ការពារសន្តិភាពផ្លូវចិត្ត • ហ៊ាននិយាយរឿងលុយកាក់ដោយស្មោះត្រង់!",
    },
    {
        "id": "05c_proof_5",
        "voice": "kanha",
        "chapter_idx": 4,
        "chapter_label": "05 5 Silent Proofs",
        "visual": "yt_five_silent_proofs",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "sparkle_pop",
        "tts_text": "និងទីប្រាំ៖ គាត់តែងតែអបអរសាទរគ្រប់ជំហានជោគជ័យតូចៗរបស់អ្នក — ភស្តុតាងទាំងប្រាំនេះ អស់លុយសូន្យដុល្លារ តែមានតម្លៃមហាសាល!",
        "subtitle": "ភស្តុតាង #5៖ អបអរគ្រប់ភាពជោគជ័យតូចៗរបស់អ្នក — អស់ $0 តែមានតម្លៃមហាសាល!",
    },

    # ───────── SCENE 7: CH 5 — 3 HIGH-HEART LOW-COST RITUALS IN CAMBODIA ─────────
    {
        "id": "06a_ritual_walk",
        "voice": "vannak",
        "chapter_idx": 5,
        "chapter_label": "06 Low-Cost High-Heart",
        "visual": "yt_zero_cost_matrix",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "page_flip",
        "tts_text": "នេះជាទម្លាប់កក់ក្តៅបីយ៉ាងនៅស្រុកយើង ដែលចំណាយតិចតែបន្ថែមភាពស្និទ្ធស្នាលខ្លាំង! ទីមួយ៖ ដើរលេងមាត់ទន្លេ ឬ ញ៉ាំអាហារតាមផ្លូវជុំគ្នាពេលល្ងាច!",
        "subtitle": "ទម្លាប់ #1៖ ដើរលេងមាត់ទន្លេ ឬ ញ៉ាំអាហារតាមផ្លូវពេលល្ងាចជុំគ្នា ($3–$5)!",
    },
    {
        "id": "06b_ritual_tea",
        "voice": "kanha",
        "chapter_idx": 5,
        "chapter_label": "06 Low-Cost High-Heart",
        "visual": "yt_zero_cost_matrix",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីពីរ៖ ឆុងតែក្តៅ ឬ ធ្វើម្ហូបសាមញ្ញមួយមុខនៅផ្ទះពេលដៃគូត្រឡប់មកពីធ្វើការហត់នឿយ — កាយវិការតូចមួយនេះ កក់ក្តៅជាងមុខម្ហូបថ្លៃរយដង!",
        "subtitle": "ទម្លាប់ #2៖ ឆុងតែក្តៅ ឬ ធ្វើម្ហូបសាមញ្ញនៅផ្ទះពេលគេត្រឡប់ពីធ្វើការហត់!",
    },
    {
        "id": "06c_ritual_20min",
        "voice": "vannak",
        "chapter_idx": 5,
        "chapter_label": "06 Low-Cost High-Heart",
        "visual": "yt_zero_cost_matrix",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "heart_pulse",
        "tts_text": "ទីបី៖ ចំណាយពេលម្ភៃនាទីរៀងរាល់យប់ ទុកទូរស័ព្ទចុះ រួចសួរនាំ និងស្ដាប់គ្នាដោយយកចិត្តទុកដាក់ — គ្មានអ្វីបង្កើតចំណងមេត្រីល្អជាងការស្ដាប់ទេ!",
        "subtitle": "ទម្លាប់ #3៖ 20 នាទីរៀងរាល់យប់ដាក់ទូរស័ព្ទចុះ ស្ដាប់គ្នាដោយអស់ពីចិត្ត!",
    },

    # ───────── SCENE 8: CH 6 — HEALTHY GIFTING WITHOUT DEBT ─────────
    {
        "id": "07a_balance_truth",
        "voice": "kanha",
        "chapter_idx": 6,
        "chapter_label": "07 Healthy Gifting",
        "visual": "yt_healthy_balance",
        "focus_slot": 0,
        "gap_before": 0.65,
        "sfx": "soft_chime",
        "tts_text": "កុំយល់ច្រឡំ! ការឲ្យកាដូក្នុងថ្ងៃពិសេស គឺជារឿងគួរឲ្យស្រឡាញ់ណាស់ — ឲ្យតែវាចេញពីក្តីរីករាយពិត មិនមែនចេញពីបំណុល ឬ ការអួត!",
        "subtitle": "ការឲ្យកាដូថ្ងៃពិសេសជារឿងល្អ — ឲ្យតែចេញពីចិត្តរីករាយ មិនមែនចេញពីបំណុល!",
    },
    {
        "id": "07b_balance_budget",
        "voice": "vannak",
        "chapter_idx": 6,
        "chapter_label": "07 Healthy Gifting",
        "visual": "yt_healthy_balance",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "scale_clink",
        "tts_text": "គោលការណ៍ល្អបំផុត គឺកំណត់ថវិកាកាដូតាមលទ្ធភាពពិតប្រាកដ ដោយមិនប៉ះពាល់ប្រាក់សន្សំ ហើយផ្តល់តម្លៃលើកាតសរសេរដៃ និងអនុស្សាវរីយ៍ជាងតម្លៃប្រាក់!",
        "subtitle": "កំណត់ថវិកាតាមលទ្ធភាពពិត • កុំប៉ះពាល់លុយសន្សំ • ភ្ជាប់កាតសរសេរដៃមានន័យ!",
    },
    {
        "id": "07c_balance_future",
        "voice": "kanha",
        "chapter_idx": 6,
        "chapter_label": "07 Healthy Gifting",
        "visual": "yt_healthy_balance",
        "focus_slot": 2,
        "gap_before": 0.26,
        "sfx": "sparkle_pop",
        "tts_text": "លុយដែលសន្សំបានពីការមិនចាយអួតគេ អ្នកទាំងពីរអាចយកទៅកសាងមូលដ្ឋានគ្រួសារ ទិញផ្ទះ ឬ ដើរកម្សាន្តរួមគ្នាយ៉ាងមានសុភមង្គល!",
        "subtitle": "សន្សំលុយមិនអួតគេ → កសាងផ្ទះ អនាគតគ្រួសារ និងដើរកម្សាន្តរួមគ្នា!",
    },

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    {
        "id": "08a_rules_123",
        "voice": "vannak",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 0,
        "gap_before": 0.70,
        "sfx": "page_flip",
        "tts_text": "សូម Pause ហើយថតអេក្រង់គោលការណ៍ទាំងប្រាំនេះទុក! ទីមួយ៖ ឈប់ប្រៀបធៀបស្នេហាខ្លួនឯងនឹងរូបភាពអនឡាញ។ ទីពីរ៖ វាស់តម្លៃតាមទង្វើប្រចាំថ្ងៃ។ ទីបី៖ បង្កើតពេលវេលាម្ភៃនាទីគ្មានទូរស័ព្ទ!",
        "subtitle": "1. កុំប្រៀបធៀបនឹង Feed • 2. មើលទង្វើប្រចាំថ្ងៃ • 3. 20 នាទីគ្មានទូរស័ព្ទ",
    },
    {
        "id": "08b_rules_45",
        "voice": "kanha",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "heart_pulse",
        "tts_text": "ទីបួន៖ ឲ្យកាដូក្នុងលទ្ធភាពដោយក្តីរីករាយ គ្មានបំណុល។ ហើយទីប្រាំ៖ អរគុណដៃគូរាល់ថ្ងៃចំពោះរឿងតូចៗដែលគាត់ធ្វើសម្រាប់អ្នក!",
        "subtitle": "4. កាដូតាមលទ្ធភាព គ្មានបំណុល • 5. អរគុណរឿងតូចៗរៀងរាល់ថ្ងៃ!",
    },
    {
        "id": "08c_outro_cta",
        "voice": "vannak",
        "chapter_idx": 7,
        "chapter_label": "08 5 Golden Rules",
        "visual": "yt_five_love_rules_outro",
        "focus_slot": 2,
        "gap_before": 0.30,
        "sfx": "sparkle_pop",
        "tts_text": "តើទង្វើតូចៗអ្វីដែលដៃគូ ឬ គ្រួសារអ្នកធ្លាប់ធ្វើ ហើយអ្នកចាំអត់ភ្លេច? ខំមិនចែករំលែកខាងក្រោម ហើយចុច Like និង Subscribe ដើម្បីតាមដានភាគទីប្រាំមួយ៖ សម្បកក្រៅអ្នកមាន ប៉ះអ្នកមានពិតប្រាកដ!",
        "subtitle": "ទង្វើតូចណាដែលអ្នកចាំមិនភ្លេច? Comment & Subscribe តាមដានភាគទី 6!",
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


def make_love_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "rain_drop":
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        f = 720.0 + 960.0 * (t / 0.32)
        drip = 0.34 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 13.0)
        return (drip * _env(n, 0.004, 0.06, sr)).astype(np.float32)
    if kind == "heart_pulse":
        n = int(0.38 * sr)
        t = np.linspace(0, 0.38, n, dtype=np.float32)
        b1 = 0.36 * np.sin(2 * np.pi * 110.0 * t) * np.exp(-t * 18.0)
        t2 = np.maximum(0.0, t - 0.13)
        b2 = 0.28 * np.sin(2 * np.pi * 124.0 * t2) * np.exp(-t2 * 18.0) * (t >= 0.13)
        chime = 0.14 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 8.0)
        return ((b1 + b2 + chime) * _env(n, 0.005, 0.07, sr)).astype(np.float32)
    if kind == "scale_clink":
        n = int(0.34 * sr)
        t = np.linspace(0, 0.34, n, dtype=np.float32)
        c1 = 0.28 * np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 12.0)
        t2 = np.maximum(0.0, t - 0.09)
        c2 = 0.24 * np.sin(2 * np.pi * 1567.98 * t2) * np.exp(-t2 * 12.0) * (t >= 0.09)
        return ((c1 + c2) * _env(n, 0.003, 0.06, sr)).astype(np.float32)
    if kind == "sparkle_pop":
        n = int(0.56 * sr)
        t = np.linspace(0, 0.56, n, dtype=np.float32)
        c1 = 0.24 * np.sin(2 * np.pi * 523.25 * t) * np.exp(-t * 5.2)
        t2 = np.maximum(0.0, t - 0.08)
        c2 = 0.24 * np.sin(2 * np.pi * 659.25 * t2) * np.exp(-t2 * 5.0) * (t >= 0.08)
        t3 = np.maximum(0.0, t - 0.16)
        c3 = 0.28 * np.sin(2 * np.pi * 783.99 * t3) * np.exp(-t3 * 4.4) * (t >= 0.16)
        return ((c1 + c2 + c3) * _env(n, 0.006, 0.10, sr)).astype(np.float32)
    if kind == "soft_chime":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        tone = (0.28 * np.sin(2 * np.pi * 659.25 * t) + 0.14 * np.sin(2 * np.pi * 987.77 * t)) * np.exp(-t * 7.5)
        return (tone * _env(n, 0.005, 0.08, sr)).astype(np.float32)
    # Default: warm paper page_flip
    n = int(0.30 * sr)
    t = np.linspace(0, 0.30, n, dtype=np.float32)
    noise = uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=14)
    return (noise * 0.28 * np.maximum(0.0, np.sin(np.pi * t / 0.30)) ** 1.5).astype(np.float32)


def synth_warm_fingerstyle_bgm(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 92 BPM Warm Acoustic Fingerstyle Guitar & Soft Rhodes Groove (Fmaj7 -> Dm7 -> Bbmaj7 -> C7sus4)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 92.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    n_bars = int(math.ceil(total_sec / bar_sec)) + 1

    # Gentle heartfelt Fmaj7 -> Dm7 -> Bbmaj7 -> C9 progression
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 220.00, 261.63, 349.23],  # Dm7
        [116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [130.81, 196.00, 233.08, 293.66],  # C9sus
    ]
    bass_notes = [87.31, 73.42, 116.54, 130.81]
    arps = [
        [(0.0, 349.23), (0.5, 440.00), (1.0, 523.25), (1.5, 659.25), (2.0, 523.25), (2.5, 440.00), (3.0, 523.25), (3.5, 659.25)],
        [(0.0, 293.66), (0.5, 440.00), (1.0, 523.25), (1.5, 698.46), (2.0, 523.25), (2.5, 440.00), (3.0, 523.25), (3.5, 587.33)],
        [(0.0, 233.08), (0.5, 349.23), (1.0, 440.00), (1.5, 587.33), (2.0, 440.00), (2.5, 349.23), (3.0, 440.00), (3.5, 523.25)],
        [(0.0, 261.63), (0.5, 392.00), (1.0, 466.16), (1.5, 587.33), (2.0, 523.25), (2.5, 440.00), (3.0, 392.00), (3.5, 523.25)],
    ]

    rng = np.random.default_rng(5051)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    soft_kick = 0.16 * np.sin(2 * np.pi * (76 * np.exp(-kt * 22) + 42) * kt) * np.exp(-kt * 16)

    bn_len = int(0.04 * sr)
    bt = np.linspace(0, 0.04, bn_len, dtype=np.float32)
    brush = 0.025 * uniform_filter1d(rng.standard_normal(bn_len).astype(np.float32), size=6) * np.exp(-bt * 65)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Warm Rhodes bell pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.08, 0.24, sr)
        for j, freq in enumerate(chord):
            tone = 0.078 * np.sin(2 * np.pi * freq * t) + 0.018 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.8)
            pan = 0.36 + 0.28 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Fingerstyle acoustic guitar 8th-note arpeggio
        for step_b, gf in arps[b % len(arps)]:
            gs0 = b0 + int(round(step_b * beat * sr))
            gl = min(n - gs0, int(0.75 * sr))
            if gl <= 0:
                continue
            tg = np.arange(gl, dtype=np.float32) / sr
            pluck = (0.056 * np.sin(2 * np.pi * gf * tg) + 0.018 * np.sin(2 * np.pi * gf * 2.0 * tg)) * np.exp(-tg * 4.4)
            pluck *= _env(gl, 0.005, 0.08, sr)
            pan = 0.42 + 0.16 * math.sin(step_b)
            bgm[gs0 : gs0 + gl, 0] += pluck * (1.0 - pan)
            bgm[gs0 : gs0 + gl, 1] += pluck * pan

        # 3. Deep warm upright bass (root + gentle 5th on beat 2.5)
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.5, 1.498)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(1.1 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = 0.14 * np.sin(2 * np.pi * bf * mult * tb) * np.exp(-tb * 2.2) * _env(bl, 0.015, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Soft heartbeat kick & brushed snare/shaker
        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += soft_kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += soft_kick[:kl]
        for s_i in range(4):
            ss0 = b0 + int(round((s_i + 0.5) * beat * sr))
            sl = min(n - ss0, bn_len)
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

        sfx = make_love_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_warm_fingerstyle_bgm(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Topic 5 — ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! (Love Doesn't Have to Be Expensive)",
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

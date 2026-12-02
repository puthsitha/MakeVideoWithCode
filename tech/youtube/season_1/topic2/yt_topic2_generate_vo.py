"""
YouTube Long-Form (1920x1080) — Topic 2: Khmer Font & Unicode Fixes in Mobile Apps
VoxCPM2 Zero-Shot Khmer Voiceover + Procedural Tech Lo-Fi BGM + Synced SFX Pipeline

- Reference voice: assets/chavchet_male.wav (cloned via mlx-community/VoxCPM2-8bit on Apple Silicon)
- Natural speech-driven timeline (1.0x speed, zero robotic speedup, guaranteed 5–10 min duration)
- Outputs:
    output/yt_topic2_vo_segments/<id>.wav   (cached per-segment VO)
    output/yt_topic2_vo_khmer.wav           (clean mono/stereo VO timeline)
    output/yt_topic2_audio_master.wav       (VO + auto-ducked chill tech BGM + synced SFX)
    output/yt_topic2_timings.json           (exact segment timestamps for 1920x1080 renderer)
    output/yt_topic2_subtitles.srt          (YouTube CC subtitle file)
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

HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLE_PATH = Path("assets/chavchet_male.wav")
REF_MONO_PATH = Path("output/ref_chavchet_male_mono.wav")
SEGMENTS_DIR = Path("output/yt_topic2_vo_segments")
VO_TIMELINE_PATH = Path("output/yt_topic2_vo_khmer.wav")
MASTER_AUDIO_PATH = Path("output/yt_topic2_audio_master.wav")
TIMING_REPORT_PATH = Path("output/yt_topic2_timings.json")
SRT_PATH = Path("output/yt_topic2_subtitles.srt")

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 36 crisp Khmer segments spanning all 7 chapters (~6:00–7:30 natural speech duration).
# `tts_text` uses clean Khmer + spoken phonetic/natural words (no raw code symbols or digits)
# so VoxCPM2 pronounces every phrase smoothly with chavchet_male.wav.
# `subtitle` preserves exact developer syntax for on-screen captions and YouTube SRT.
SEGMENTS: List[Dict[str, object]] = [
    # ───────────────────────── CHAPTER 0: HOOK ─────────────────────────
    {
        "id": "00a_hook_en",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_en_clean",
        "gap_before": 0.45,
        "sfx": "ui_click",
        "tts_text": "ធ្លាប់អត់? សរសេរកម្មវិធីទូរស័ព្ទជាភាសាអង់គ្លេសឡើងស្អាត... មើលទៅដូចកម្មវិធីក្រុមហ៊ុនធំៗអ៊ីចឹង!",
        "subtitle": "ធ្លាប់អត់? សរសេរ Mobile App ជាភាសាអង់គ្លេសឡើងស្អាត ដូច App ក្រុមហ៊ុនធំៗ!",
    },
    {
        "id": "00b_hook_kh_break",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_kh_broken",
        "gap_before": 0.40,
        "sfx": "glitch_buzz",
        "tts_text": "តែដល់ពេលប្តូរភាសាមកជាភាសាខ្មែរភ្លាម... អូហូ! ជើងអក្សរដាច់បាត់! ស្រៈលើដាច់សក់! បាក់បន្ទាត់ខុសកណ្តាលពាក្យ! ហើយភ្ញៀវវាយរកពាក្យភ្នំពេញ បែរជារកមិនឃើញទៅវិញ!",
        "subtitle": "តែប្តូរមកភាសាខ្មែរភ្លាម... ដាច់ជើង ដាច់សក់ បាក់បន្ទាត់ខុស និង Search រកមិនឃើញ!",
    },
    {
        "id": "00c_hook_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_slam",
        "gap_before": 0.45,
        "sfx": "whoosh_impact",
        "tts_text": "បើអ្នកជាជូនីញ័រម៉ូបាលឌីវេឡុបភើនៅខ្មែរ មិនថាប្រើ Flutter, React Native, iOS ឬ Android ទេ ធានាថាធ្លាប់ឈឺក្បាលរឿងនេះមួយរយភាគរយ!",
        "subtitle": "មិនថាប្រើ Flutter, React Native, iOS ឬ Android — Junior Dev នៅខ្មែរធ្លាប់ជួប 100%!",
    },
    {
        "id": "00d_hook_intro",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_slam",
        "gap_before": 0.35,
        "sfx": "chapter_chime",
        "tts_text": "ថ្ងៃនេះ ខ្ញុំនឹងបង្ហាញពីបញ្ហាអក្សរខ្មែរធំៗទាំងបួន និងវិធីកែឲ្យស្អាតដូចកម្មវិធីធនាគារ និងស៊ុបភើអែបធំៗនៅកម្ពុជា។ តោះ ចាប់ផ្តើម!",
        "subtitle": "ថ្ងៃនេះយើងនឹងដោះស្រាយបញ្ហាអក្សរខ្មែរធំៗទាំង 4 ឲ្យស្អាតដូច App ធនាគារ! តោះចាប់ផ្តើម!",
    },

    # ───────────────────────── CHAPTER 1: WHY KHMER BREAKS ─────────────────────────
    {
        "id": "01a_anatomy_intro",
        "chapter_idx": 1,
        "chapter_label": "02 Why Khmer?",
        "visual": "anatomy_en_vs_kh",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "មុននឹងទៅមើលកូដ យើងត្រូវយល់សិនថា ហេតុអ្វីបានជាអក្សរខ្មែរចូលចិត្តខូចនៅលើកម្មវិធីទូរស័ព្ទ?",
        "subtitle": "មុននឹងមើលកូដ៖ ហេតុអ្វីអក្សរខ្មែរចូលចិត្តខូចនៅលើ Mobile App?",
    },
    {
        "id": "01b_anatomy_3layers",
        "chapter_idx": 1,
        "chapter_label": "02 Why Khmer?",
        "visual": "anatomy_3zones",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "អក្សរអង់គ្លេសភាគច្រើនរត់តែមួយជួរផ្តេកស្មើគ្នាទេ។ តែអក្សរខ្មែរយើងមានដល់ទៅបីជាន់បញ្ឈរ គឺជាន់កណ្តាលជាព្យញ្ជនៈ ជាន់លើជាស្រៈលើនិងវណ្ណយុត្តិ ហើយជាន់ក្រោមជាជើងអក្សរនិងស្រៈក្រោម។",
        "subtitle": "អក្សរខ្មែរមាន 3 ជាន់បញ្ឈរ៖ ស្រៈលើ/វណ្ណយុត្តិ + ព្យញ្ជនៈ + ជើងអក្សរ/ស្រៈក្រោម",
    },
    {
        "id": "01c_anatomy_stack",
        "chapter_idx": 1,
        "chapter_label": "02 Why Khmer?",
        "visual": "anatomy_3zones",
        "gap_before": 0.40,
        "sfx": "error_pop",
        "tts_text": "ពាក្យខ្លះដូចពាក្យ ស្ត្រី មានជើងអក្សរត្រួតគ្នាដល់ទៅពីរជាន់ទៀត! អ៊ីចឹងហើយ ពេលយើងប្រើស្តាយលំនាំដើមដែលគេឌីហ្សាញសម្រាប់អក្សរអង់គ្លេស វាដឹងតែកាត់សក់ ឬដាច់ជើងភ្លាម!",
        "subtitle": "ពាក្យដូច «ស្ត្រី» មានជើងត្រួត 2 ជាន់ — ប្រើ Default Style អង់គ្លេសដឹងតែដាច់សក់/ដាច់ជើង!",
    },

    # ───────────────────────── CHAPTER 2: BUG #1 CLIPPING ─────────────────────────
    {
        "id": "02a_clip_intro",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_clip_problem",
        "gap_before": 1.25,
        "sfx": "chapter_chime",
        "tts_text": "ឥឡូវចូលដល់បញ្ហាទីមួយ៖ អក្សរខ្មែរដាច់សក់ ឬដាច់ជើង នៅក្នុងប៊ូតុង កាត ឬប្រអប់បញ្ចូលអក្សរ។",
        "subtitle": "បញ្ហាទី 1: អក្សរខ្មែរដាច់សក់ ឬដាច់ជើង (Ascender/Descender Clipping)",
    },
    {
        "id": "02b_clip_cause",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_clip_problem",
        "gap_before": 0.40,
        "sfx": "error_pop",
        "tts_text": "មូលហេតុធំបំផុតពីរយ៉ាង គឺអ្នកសរសេរកូដថ្មីៗតែងកំណត់កម្ពស់ថេរតូចពេកដាក់លើប្រអប់ ឬក៏កំណត់គម្លាតបន្ទាត់ជិតគ្នាពេក។",
        "subtitle": "មូលហេតុ 2 យ៉ាង៖ ដាក់ Fixed Height តូចពេក ឬ lineHeight ជិតគ្នាពេក",
    },
    {
        "id": "02c_clip_flutter",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_flutter_code",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "សម្រាប់អ្នកប្រើ Flutter៖ កុំដាក់ SizedBox កំណត់កម្ពស់ថេរដូចជាសែសិបភីកសែលគ្របលើ TextField ឲ្យសោះ! ផ្ទុយទៅវិញ កំណត់ height មួយចុចប្រាំមួយ ដល់មួយចុចប្រាំបី ក្នុង TextStyle ហើយប្រើ contentPadding ជំនួសវិញ។",
        "subtitle": "Flutter: កុំដាក់ SizedBox(height: 36) — ប្រើ height: 1.7 + contentPadding ជំនួសវិញ!",
    },
    {
        "id": "02d_clip_flutter_strut",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_flutter_code",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "ហើយត្រូវប្រយ័ត្នជាមួយ StrutStyle ផងដែរ ព្រោះបើបើក forceStrutHeight ជាមួយកម្ពស់តូច វានឹងកាត់ជើងអក្សរខ្មែរចោលភ្លាម!",
        "subtitle": "ប្រយ័ត្ន StrutStyle(forceStrutHeight: true) ដែលមាន height តូច — វាកាត់ជើងអក្សរភ្លាម!",
    },
    {
        "id": "02e_clip_rn",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_rn_code",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "សម្រាប់អ្នកប្រើ React Native មានអន្ទាក់ធំមួយនៅលើ Android! អ្នកខ្លះឃើញវីដេអូបរទេសណែនាំឲ្យបិទ includeFontPadding ជា false ដើម្បីឲ្យអក្សរអង់គ្លេសស្មើកណ្តាល។",
        "subtitle": "React Native Android Trap: កុំដាក់ includeFontPadding: false លើអក្សរខ្មែរ!",
    },
    {
        "id": "02f_clip_rn_fix",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_rn_code",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "តែពេលដាក់លើអក្សរខ្មែរ វាកាត់សក់និងជើងខ្ទេច! អ៊ីចឹងត្រូវទុក includeFontPadding ជា true ជានិច្ច កំណត់ lineHeight យ៉ាងតិចមួយចុចប្រាំមួយដងនៃទំហំអក្សរ ហើយប្រើ paddingVertical ជំនួសកម្ពស់ថេរ។",
        "subtitle": "ទុក includeFontPadding: true + lineHeight: 28 (1.75x) + paddingVertical!",
    },
    {
        "id": "02g_clip_native",
        "chapter_idx": 2,
        "chapter_label": "03 Clipping Fix",
        "visual": "bug1_native_code",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "ចំណែក Android Jetpack Compose ក៏កុំបិទ includeFontPadding ដែរ ហើយដាក់ lineHeight ម្ភៃប្រាំបី sp សម្រាប់អក្សរដប់ប្រាំមួយ។ ឯលើ iOS SwiftUI ជៀសវាងដាក់ frame height រឹតត្បិត តែប្រើ lineSpacing និង padding បញ្ឈរជំនួសវិញ ធានាស្អាតទាំងពីរប្រព័ន្ធ!",
        "subtitle": "Compose: includeFontPadding = true, lineHeight = 28.sp | SwiftUI: .lineSpacing(6)",
    },

    # ───────────────────────── CHAPTER 3: BUG #2 WRAPPING & SUBSTRING ─────────────────────────
    {
        "id": "03a_wrap_intro",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_zwsp_diagram",
        "gap_before": 1.25,
        "sfx": "chapter_chime",
        "tts_text": "បញ្ហាទីពីរ៖ បាក់បន្ទាត់ខុសកន្លែង និងកាត់អក្សរដាច់ជើងចេញពីគ្នា!",
        "subtitle": "បញ្ហាទី 2: បាក់បន្ទាត់ខុស & កាត់ String ដាច់ជើងអក្សរ!",
    },
    {
        "id": "03b_wrap_zwsp",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_zwsp_diagram",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "ភាសាអង់គ្លេសប្រើដកឃ្លាដើម្បីញែកពាក្យមួយៗ។ តែភាសាខ្មែរយើងអត់ដកឃ្លាទេ យើងប្រើតួអក្សរមើលមិនឃើញឈ្មោះថា Zero-Width Space ដើម្បីប្រាប់ប្រព័ន្ធថាកន្លែងណាអាចចុះបន្ទាត់បាន។",
        "subtitle": "ភាសាខ្មែរមិនដកឃ្លារវាងពាក្យទេ — វាប្រើ Zero-Width Space (\\u200B) និង ICU Word Breaker",
    },
    {
        "id": "03c_wrap_substring_bug",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_scissor_demo",
        "gap_before": 0.45,
        "sfx": "scissor_snip",
        "tts_text": "កំហុសធំមួយដែលជូនីញ័រស្ទើរគ្រប់គ្នាធ្លាប់ធ្វើ គឺពេលចង់កាត់អក្សរឲ្យខ្លីដើម្បីដាក់លើកាត អ្នកទៅប្រើ substring តាមចំនួនតួអក្សរ!",
        "subtitle": "កំហុសធំបំផុត៖ កាត់អក្សរខ្មែរដោយប្រើ .substring(0, 8) ❌",
    },
    {
        "id": "03d_wrap_cluster_explain",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_scissor_demo",
        "gap_before": 0.40,
        "sfx": "error_pop",
        "tts_text": "អក្សរខ្មែរមួយព្យាង្គដូចពាក្យ ក្រុម វាផ្សំពីព្យញ្ជនៈ សញ្ញាជើង ព្យញ្ជនៈជើង និងស្រៈ។ ពេលអ្នកកាត់តាម substring វាកាត់ចំកណ្តាលកញ្ចប់អក្សរ ធ្វើឲ្យសល់សញ្ញាជើងអណ្តែត ឬលេចរង្វង់ចុចៗ ខូចផ្ទាំងកម្មវិធីទាំងស្រុង!",
        "subtitle": ".substring() កាត់ចំកណ្តាល UTF-16 Cluster → សល់ជើង '្' ឬរង្វង់ចុចៗ '◌' ខូច UI!",
    },
    {
        "id": "03e_wrap_ui_fix",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_grapheme_code",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "វិធីដោះស្រាយមានពីរជំហានងាយៗ! ទីមួយ បើគ្រាន់តែចង់កាត់បង្ហាញលើអេក្រង់ កុំកាត់ដោយដៃ! ប្រើ maxLines និង TextOverflow ellipsis ក្នុង Flutter ឬ numberOfLines ក្នុង React Native ឲ្យប្រព័ន្ធជួយកាត់ស្វ័យប្រវត្តិ។",
        "subtitle": "វិធីទី 1: កុំកាត់ដោយដៃ — ប្រើ maxLines + TextOverflow.ellipsis / numberOfLines!",
    },
    {
        "id": "03f_wrap_grapheme_fix",
        "chapter_idx": 3,
        "chapter_label": "04 Wrap & Cut",
        "visual": "bug2_grapheme_code",
        "gap_before": 0.40,
        "sfx": "success_ding",
        "tts_text": "ទីពីរ បើចាំបាច់ត្រូវកាត់ក្នុងកូដពិតមែន ត្រូវកាត់តាម Grapheme Cluster ជានិច្ច! ក្នុង Flutter ប្រើ package characters។ ក្នុង React Native ប្រើ Intl Segmenter។ ក្នុង Android ប្រើ BreakIterator។ ហើយលើ iOS Swift វិញ prefix វាស្គាល់ Grapheme Cluster ជាស្រេចពីកំណើត!",
        "subtitle": "វិធីទី 2: កាត់តាម Grapheme — characters (Flutter) / Intl.Segmenter (RN) / BreakIterator (Android) / Swift prefix!",
    },

    # ───────────────────────── CHAPTER 4: BUG #3 CUSTOM FONTS ─────────────────────────
    {
        "id": "04a_font_intro",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_font_showdown",
        "gap_before": 1.25,
        "sfx": "chapter_chime",
        "tts_text": "បញ្ហាទីបី៖ ហ្វុនខ្មែរលាយអង់គ្លេសមើលមិនស៊ីគ្នា និងដាក់ហ្វុនខ្លួនឯងហើយអត់ដើរ!",
        "subtitle": "បញ្ហាទី 3: Font លាយអង់គ្លេសមិនស្អាត & Custom Font មិនដើរ (iOS vs Android)",
    },
    {
        "id": "04b_font_legacy_warn",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_font_showdown",
        "gap_before": 0.40,
        "sfx": "error_pop",
        "tts_text": "ធ្លាប់ឃើញអត់? អក្សរខ្មែរឡើងធំ តែលេខដុល្លារតូចមួយគ្រាប់ ឬដាក់លើ Android បែរជាចេញប្រអប់បួនជ្រុង? ដំបូងបំផុត ឈប់ប្រើហ្វុនចាស់ៗដែលមិនមែន Unicode ដូចជា Limon ទៀត!",
        "subtitle": "ឈប់ប្រើ Font ចាស់ៗដែលមិនមែន Unicode (Limon/ABC) — វាចេញប្រអប់ □□□ និងដាច់ជើង!",
    },
    {
        "id": "04c_font_recommend",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_font_showdown",
        "gap_before": 0.40,
        "sfx": "sparkle",
        "tts_text": "សម្រាប់ Mobile UI សម័យថ្មី ខ្ញុំណែនាំ Google Fonts ល្អបំផុតពីរ គឺ Kantumruy Pro និង Noto Sans Khmer។ ជាពិសេស Kantumruy Pro វាមានទំហំអក្សរឡាតាំង និងអក្សរខ្មែរស៊ីគ្នាស្អាតខ្លាំងណាស់ ហើយមានទម្ងន់គ្រប់តាំងពី Regular រហូតដល់ Bold។",
        "subtitle": "Font ល្អបំផុតសម្រាប់ Mobile UI៖ ⭐ Kantumruy Pro & Noto Sans Khmer (Google Fonts)",
    },
    {
        "id": "04d_font_flutter",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_flutter_fallback",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "នៅក្នុង Flutter បើអ្នកចង់ឲ្យអក្សរអង់គ្លេស និងលេខប្រើហ្វុន Inter ហើយអក្សរខ្មែរប្រើ Kantumruy Pro សូមកុំសរសេរ if else ចែកភាសាឲ្យរញ៉េរញ៉ៃ! គ្រាន់តែកំណត់ fontFamily ជា Inter ហើយថែម fontFamilyFallback ជា Kantumruy Pro ក្នុង ThemeData ជាការស្រេច!",
        "subtitle": "Flutter Pro Tip: fontFamily: 'Inter' + fontFamilyFallback: ['KantumruyPro'] ក្នុង ThemeData!",
    },
    {
        "id": "04e_font_rn_gotcha",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_rn_ios_android",
        "gap_before": 0.45,
        "sfx": "warning_bell",
        "tts_text": "ចំណែកអ្នកប្រើ React Native ត្រូវចាំអន្ទាក់ដ៏ល្បីនេះឲ្យជាប់! នៅលើ Android វាហៅហ្វុនតាមឈ្មោះ File។ តែនៅលើ iOS វាហៅតាម PostScript Name នៅខាងក្នុង File ហ្វុននោះ! អ៊ីចឹងប្តូរឈ្មោះ File ឲ្យដូច PostScript Name តែម្តង។",
        "subtitle": "RN Gotcha: Android ហៅតាម File Name | iOS ហៅតាម PostScript Name → ដាក់ឈ្មោះឲ្យដូចគ្នា!",
    },
    {
        "id": "04f_font_rn_bold",
        "chapter_idx": 4,
        "chapter_label": "05 Fonts & iOS/Android",
        "visual": "bug3_rn_ios_android",
        "gap_before": 0.40,
        "sfx": "success_ding",
        "tts_text": "ហើយមួយទៀត លើ Android បើដាក់ fontFamily ហើយថែម fontWeight bold ជាន់លើ វានឹង Reset ទៅហ្វុនដើមវិញភ្លាម! ត្រូវហៅ KantumruyPro Bold ដោយផ្ទាល់ដោយមិនបាច់ដាក់ fontWeight ទេ។ ឯ Native iOS ចុះឈ្មោះក្នុង Info plist ហើយ Android ដាក់ក្នុង res font XML។",
        "subtitle": "Android RN: ហៅ 'KantumruyPro-Bold' ផ្ទាល់ (កុំដាក់ fontWeight: 'bold' ជាន់លើ!)",
    },

    # ───────────────────────── CHAPTER 5: BUG #4 SEARCH & DIGITS ─────────────────────────
    {
        "id": "05a_search_intro",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_xray_mystery",
        "gap_before": 1.25,
        "sfx": "chapter_chime",
        "tts_text": "បញ្ហាទីបួន — នេះជា Bug លាក់មុខដែលធ្វើឲ្យជូនីញ័រដេកអត់លក់៖ វាយអក្សរខ្មែរដូចគ្នាបេះបិទ តែ Search រកមិនឃើញ!",
        "subtitle": "បញ្ហាទី 4: វាយអក្សរខ្មែរដូចគ្នាបេះបិទ តែ Search រកមិនឃើញ!",
    },
    {
        "id": "05b_search_telegram",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_xray_mystery",
        "gap_before": 0.40,
        "sfx": "xray_scan",
        "tts_text": "ឧទាហរណ៍ ក្នុង Database អ្នកទុកឈ្មោះថា ភ្នំពេញ។ ភ្ញៀវកូពីពាក្យ ភ្នំពេញ ពី Telegram ឬ Facebook មកដាក់ក្នុងប្រអប់ Search... មើលដោយភ្នែកទទេដូចគ្នាបេះបិទ តែបែរជាចេញថារកមិនឃើញ!",
        "subtitle": "ភ្ញៀវ Copy «ភ្នំពេញ» ពី Telegram/Facebook មក Search → មើលដូចគ្នា តែ 0 Results ❌",
    },
    {
        "id": "05c_search_why",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_xray_reveal",
        "gap_before": 0.40,
        "sfx": "error_pop",
        "tts_text": "ហេតុអ្វី? ទីមួយ វាជាប់ Zero-Width Space លាក់នៅកណ្តាលពាក្យ។ ទីពីរ Keyboard ខ្មែរលើ iOS និង Android ពេលខ្លះរៀបលំដាប់ Unicode ខុសគ្នា ដូចជាវាយស្រៈ អេ បូក អា ផ្សេងពីស្រៈ អោ តែមួយគ្រាប់ — មើលឃើញដូចគ្នា តែកូដខាងក្នុងខុសគ្នាស្រឡះ!",
        "subtitle": "មូលហេតុសម្ងាត់ 2: ជាប់ \\u200B លាក់ខាងក្នុង + លំដាប់ Unicode ខុសគ្នា (េ+ា ≠ ោ)!",
    },
    {
        "id": "05d_search_fix",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_normalizer_code",
        "gap_before": 0.45,
        "sfx": "code_pop",
        "tts_text": "វិធីដោះស្រាយដូចស៊ីញ័រ៖ បង្កើត Function normalizeKhmerSearch មួយ ដើម្បីលុប Zero-Width Characters ទាំងអស់ចេញ ធ្វើ Unicode NFC Normalization និងបង្រួមស្រៈ អេ បូក អា ទៅជា អោ ទាំងពេលរក្សាទុកក្នុង Database និងពេល Search!",
        "subtitle": "Fix: normalizeKhmerSearch() — លុប \\u200B-\\u200D + NFC + បង្រួម េ+ា → ោ!",
    },
    {
        "id": "05e_bonus_digits",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_digits_code",
        "gap_before": 0.45,
        "sfx": "bonus_chime",
        "tts_text": "ហើយ Bonus Tip មួយទៀតដែលសំខាន់ខ្លាំងនៅស្រុកខ្មែរ! ពេលភ្ញៀវបើក Keyboard ខ្មែរ ហើយវាយលេខទូរស័ព្ទ OTP ឬចំនួនប្រាក់ KHQR ជាលេខខ្មែរ សូន្យ មួយ ពីរ បី... បើអ្នកយកទៅបម្លែងជាលេខផ្ទាល់ កម្មវិធីនឹង Error ឬចេញ NaN ភ្លាម!",
        "subtitle": "Bonus ខ្មែរ៖ ភ្ញៀវវាយលេខខ្មែរ (០១២ ៣៤៥...) ក្នុង Phone/OTP/KHQR → Parse ទៅជា NaN ❌!",
    },
    {
        "id": "05f_bonus_digits_fix",
        "chapter_idx": 5,
        "chapter_label": "06 Search & Digits",
        "visual": "bug4_digits_code",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "អ៊ីចឹងត្រូវសរសេរ Input Formatter តូចមួយ បម្លែងលេខខ្មែរ សូន្យដល់ប្រាំបួន ទៅជាលេខអារ៉ាប់ 0 ដល់ 9 ដោយស្វ័យប្រវត្តិជានិច្ច!",
        "subtitle": "Fix: khmerDigitsToAscii() បម្លែង ០-៩ → 0-9 ស្វ័យប្រវត្តិគ្រប់ Input!",
    },

    # ───────────────────────── CHAPTER 6: CHECKLIST & OUTRO ─────────────────────────
    {
        "id": "06a_checklist_12",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_checklist",
        "gap_before": 1.25,
        "sfx": "checklist_pop",
        "tts_text": "សរុបមកវិញ អ្នកអាចថតអេក្រង់ Checklist ទាំងបួននេះទុកប្រើក្នុងគ្រប់ Project បាន! ទីមួយ ដាក់ lineHeight មួយចុចប្រាំមួយ ដល់មួយចុចប្រាំបី ហើយកុំបិទ includeFontPadding លើ Android។ ទីពីរ កុំកាត់អក្សរខ្មែរដោយ substring តែប្រើ Grapheme Cluster ឬ maxLines ជំនួសវិញ។",
        "subtitle": "✅ 1. lineHeight 1.6–1.8x + includeFontPadding: true | ✅ 2. ប្រើ Grapheme Cluster / maxLines",
    },
    {
        "id": "06b_checklist_34",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_checklist",
        "gap_before": 0.40,
        "sfx": "checklist_pop",
        "tts_text": "ទីបី ប្រើហ្វុន Unicode ទំនើបដូច Kantumruy Pro ឬ Noto Sans Khmer ហើយប្រយ័ត្នឈ្មោះហ្វុនលើ iOS និង Android។ ទីបួន លុប Zero-Width Space និង Normalize មុន Search ហើយកុំភ្លេចបម្លែងលេខខ្មែរក្នុង Input!",
        "subtitle": "✅ 3. Kantumruy Pro / Noto Sans Khmer | ✅ 4. លុប \\u200B + Normalize + បម្លែងលេខ ០-៩ → 0-9",
    },
    {
        "id": "06c_cta_engage",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_cta",
        "gap_before": 0.55,
        "sfx": "sparkle",
        "tts_text": "បើវីដេអូនេះជួយសន្សំពេល Debug របស់អ្នកបាន កុំភ្លេចចុច Like និង Share ទៅមិត្តភក្តិអ្នកសរសេរកូដយើងផង!",
        "subtitle": "ជួយសន្សំពេល Debug មែនទេ? កុំភ្លេចចុច Like & Share ទៅមិត្តភក្តិ Dev យើងផង! 👍",
    },
    {
        "id": "06d_cta_next",
        "chapter_idx": 6,
        "chapter_label": "07 Checklist",
        "visual": "outro_cta",
        "gap_before": 0.40,
        "sfx": "outro_swell",
        "tts_text": "ខំមិនខាងក្រោមប្រាប់ខ្ញុំផង តើអ្នកកំពុងប្រើ Flutter, React Native, iOS ឬ Android? ហើយចង់ឲ្យវីដេអូក្រោយយើងនិយាយពីការតភ្ជាប់ KHQR Payment ឬវិធីកែ App កុំឲ្យ Lag លើទូរស័ព្ទ Android តម្លៃមួយរយដុល្លារ? ជួបគ្នានៅវីដេអូក្រោយ សូមអរគុណ!",
        "subtitle": "Comment ខាងក្រោម៖ ប្រើ Stack មួយណា? វីដេអូក្រោយចង់មើល KHQR Payment ឬ Fix Lag លើ Android $100?",
    },
]


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def ensure_voxcpm2_local(repo_id: str) -> Path:
    from huggingface_hub import snapshot_download
    from huggingface_hub.utils import LocalEntryNotFoundError

    try:
        local_dir = snapshot_download(repo_id=repo_id, local_files_only=True)
        print(f"[OK] Found local VoxCPM2 cache: {local_dir}")
        return Path(local_dir)
    except LocalEntryNotFoundError:
        print(f"[DOWNLOAD] Downloading {repo_id} from Hugging Face...")
        return Path(snapshot_download(repo_id=repo_id, local_files_only=False))


def prepare_reference_voice(src_path: Path) -> Path:
    if not src_path.exists():
        raise FileNotFoundError(f"Voice sample not found: {src_path}")
    REF_MONO_PATH.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src_path),
        "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
        str(REF_MONO_PATH),
    ]
    subprocess.check_call(cmd)
    print(f"[VOICE] Prepared mono 48kHz reference: {src_path} -> {REF_MONO_PATH}")
    return REF_MONO_PATH


def normalize_segment_rms(wav: np.ndarray, target_dbfs: float = -16.0) -> np.ndarray:
    if wav.size == 0:
        return wav
    active = wav[np.abs(wav) > 0.01]
    rms = float(np.sqrt(np.mean(active * active))) if active.size > 100 else float(np.sqrt(np.mean(wav * wav)))
    if rms < 1e-6:
        return wav
    target = 10 ** (target_dbfs / 20.0)
    gain = float(np.clip(target / rms, 0.25, 4.0))
    out = wav * gain
    peak = float(np.max(np.abs(out)))
    if peak > 0.89:
        out = out * (0.89 / peak)
    return out.astype(np.float32)


def resample_mono_if_needed(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or wav.size == 0:
        return wav.astype(np.float32)
    n_dst = int(round(len(wav) * dst_sr / src_sr))
    x_old = np.linspace(0.0, 1.0, len(wav), endpoint=False)
    x_new = np.linspace(0.0, 1.0, n_dst, endpoint=False)
    return np.interp(x_new, x_old, wav).astype(np.float32)


def synthesize_all_segments(force: bool = False) -> Tuple[List[Dict[str, object]], float]:
    """Synthesize all 36 Khmer VO segments using VoxCPM2 + chavchet_male.wav (with caching)."""
    ref_wav = prepare_reference_voice(VOICE_SAMPLE_PATH)
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)

    need_synth = [
        seg for seg in SEGMENTS
        if force or not (SEGMENTS_DIR / f"{seg['id']}.wav").exists()
    ]

    model = None
    use_mlx = is_apple_silicon()
    model_sr = TARGET_SAMPLE_RATE

    if need_synth:
        if use_mlx:
            from mlx_audio.tts.utils import load_model

            model_path = ensure_voxcpm2_local(HF_MLX_REPO_ID)
            print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning '{VOICE_SAMPLE_PATH.name}' ({len(need_synth)} segments to synth)...")
            model = load_model(str(model_path))
            model_sr = int(getattr(model, "sample_rate", TARGET_SAMPLE_RATE))
        else:
            from voxcpm import VoxCPM

            model_path = ensure_voxcpm2_local(HF_TORCH_REPO_ID)
            model = VoxCPM.from_pretrained(str(model_path), load_denoiser=False)
            model_sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", TARGET_SAMPLE_RATE))
    else:
        print(f"[CACHE] All {len(SEGMENTS)} VO segments already cached in {SEGMENTS_DIR}")

    loaded_wavs: List[np.ndarray] = []
    for idx, seg in enumerate(SEGMENTS, start=1):
        sid = str(seg["id"])
        seg_path = SEGMENTS_DIR / f"{sid}.wav"

        if seg_path.exists() and not force:
            wav, file_sr = sf.read(str(seg_path), dtype="float32")
            wav = wav.flatten() if wav.ndim == 1 else np.mean(wav, axis=1)
            wav = resample_mono_if_needed(wav, file_sr, TARGET_SAMPLE_RATE)
        else:
            text = str(seg["tts_text"])
            print(f"[TTS-KM {idx:02d}/{len(SEGMENTS)}] Synthesizing {sid}...")
            if use_mlx:
                chunks = [
                    np.asarray(res.audio, dtype=np.float32).flatten()
                    for res in model.generate(
                        text=text,
                        ref_audio=str(ref_wav),
                        cfg_value=2.0,
                        inference_timesteps=10,
                    )
                ]
                wav = np.concatenate(chunks) if chunks else np.zeros(TARGET_SAMPLE_RATE, dtype=np.float32)
            else:
                wav = np.asarray(
                    model.generate(
                        text=text,
                        reference_wav_path=str(ref_wav),
                        cfg_value=2.0,
                        inference_timesteps=10,
                    ),
                    dtype=np.float32,
                ).flatten()

            wav = resample_mono_if_needed(wav, model_sr, TARGET_SAMPLE_RATE)
            # Clean leading/trailing silence trim
            nz = np.where(np.abs(wav) > 0.008)[0]
            if len(nz) > 0:
                i0 = max(0, int(nz[0]) - int(0.04 * TARGET_SAMPLE_RATE))
                i1 = min(len(wav), int(nz[-1]) + int(0.14 * TARGET_SAMPLE_RATE))
                wav = wav[i0:i1]

            wav = normalize_segment_rms(wav, target_dbfs=-16.0)
            fade_n = min(int(0.025 * TARGET_SAMPLE_RATE), len(wav) // 4)
            if fade_n > 0:
                ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
                wav[:fade_n] *= ramp
                wav[-fade_n:] *= ramp[::-1]

            sf.write(str(seg_path), wav, samplerate=TARGET_SAMPLE_RATE, subtype="PCM_16")
            print(f"    -> {sid}: {len(wav)/TARGET_SAMPLE_RATE:.2f}s saved")

        loaded_wavs.append(wav)

    # Assemble speech-driven timeline. Guarantee at least 305.0s (5m05s) for YouTube long-form spec.
    outro_tail = 4.5
    raw_total = sum(float(s["gap_before"]) for s in SEGMENTS) + sum(len(w) / TARGET_SAMPLE_RATE for w in loaded_wavs) + outro_tail
    extra_gap_per_seg = 0.0
    if raw_total < 306.0:
        extra_gap_per_seg = (306.0 - raw_total) / len(SEGMENTS)
        print(f"[PACE] Natural speech total={raw_total:.1f}s -> adding +{extra_gap_per_seg:.2f}s visual breathing pause per segment to hit >= 5:06.")

    total_sec = raw_total + extra_gap_per_seg * len(SEGMENTS)
    timeline = np.zeros(int(math.ceil(total_sec * TARGET_SAMPLE_RATE)), dtype=np.float32)

    timings: List[Dict[str, object]] = []
    cursor = 0.0
    for seg, wav in zip(SEGMENTS, loaded_wavs):
        gap = float(seg["gap_before"]) + extra_gap_per_seg
        seg_start = cursor + gap
        dur = len(wav) / TARGET_SAMPLE_RATE
        seg_end = seg_start + dur

        i0 = int(round(seg_start * TARGET_SAMPLE_RATE))
        i1 = min(len(timeline), i0 + len(wav))
        timeline[i0:i1] += wav[: i1 - i0]

        timings.append(
            {
                "id": seg["id"],
                "chapter_idx": seg["chapter_idx"],
                "chapter_label": seg["chapter_label"],
                "visual": seg["visual"],
                "sfx": seg["sfx"],
                "start": round(seg_start, 3),
                "end": round(seg_end, 3),
                "duration": round(dur, 3),
                "subtitle": seg["subtitle"],
                "tts_text": seg["tts_text"],
            }
        )
        cursor = seg_end

    # Assign display windows (`scene_start`..`scene_end`) with zero gaps between frames
    for idx, t in enumerate(timings):
        t["scene_start"] = 0.0 if idx == 0 else timings[idx - 1]["end"]
        t["scene_end"] = round(total_sec, 3) if idx == len(timings) - 1 else t["end"]

    peak = float(np.max(np.abs(timeline))) if timeline.size else 0.0
    if peak > 0.89:
        timeline *= 0.89 / peak

    sf.write(str(VO_TIMELINE_PATH), timeline, samplerate=TARGET_SAMPLE_RATE, subtype="PCM_16")
    print(f"[VO] Saved full Khmer voiceover -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec//60)}m {int(total_sec%60):02d}s)")
    return timings, total_sec


# ───────────────────────── PROCEDURAL TECH LO-FI BGM & SFX ─────────────────────────
def _adsr(n: int, sr: int, atk: float = 0.01, rel: float = 0.08) -> np.ndarray:
    env = np.ones(n, dtype=np.float32)
    na = min(int(atk * sr), n // 2)
    nr = min(int(rel * sr), n // 2)
    if na > 0:
        env[:na] = np.linspace(0.0, 1.0, na, dtype=np.float32)
    if nr > 0:
        env[-nr:] = np.linspace(1.0, 0.0, nr, dtype=np.float32)
    return env


def make_sfx(kind: str, sr: int) -> np.ndarray:
    """Synthesize crisp stereo tech UI/chapter SFX."""
    def stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
        l = np.cos((pan + 1.0) * np.pi / 4.0)
        r = np.sin((pan + 1.0) * np.pi / 4.0)
        return np.stack([mono * l, mono * r], axis=1).astype(np.float32)

    if kind == "ui_click":
        n = int(0.08 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * np.pi * (1400 * np.exp(-t * 35)) * t) * np.exp(-t * 55)
        return stereo(sig * 0.40)

    if kind == "glitch_buzz":
        n = int(0.45 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(42)
        noise = rng.normal(0, 0.25, n).astype(np.float32)
        buzz = np.sign(np.sin(2 * np.pi * 135 * t)) * 0.28 + np.sin(2 * np.pi * 88 * t) * 0.25
        gate = ((np.sin(2 * np.pi * 24 * t) > -0.2).astype(np.float32))
        sig = (buzz + noise) * gate * np.exp(-t * 4.5)
        return stereo(sig * 0.42)

    if kind == "whoosh_impact":
        n = int(0.55 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(7)
        noise = uniform_filter1d(rng.normal(0, 1, n).astype(np.float32), size=16)
        whoosh = noise * np.sin(np.pi * np.clip(t / 0.35, 0, 1)) ** 2 * 0.35
        thump = np.sin(2 * np.pi * (120 * np.exp(-t * 9)) * t) * np.exp(-t * 8) * 0.55
        return stereo((whoosh + thump) * 0.50)

    if kind == "chapter_chime":
        n = int(0.80 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        # Clean Cmaj9 rising tech marimba triad
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([523.25, 659.25, 783.99, 1046.50]):
            s0 = int(i * 0.065 * sr)
            rem = n - s0
            if rem <= 0:
                continue
            tt = np.arange(rem, dtype=np.float32) / sr
            tone = (np.sin(2 * np.pi * freq * tt) + 0.25 * np.sin(4 * np.pi * freq * tt)) * np.exp(-tt * 6.0)
            out[s0:] += tone * 0.16
        return stereo(out)

    if kind == "code_pop":
        n = int(0.16 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 480.0 + 420.0 * (1.0 - np.exp(-t * 28.0))
        sig = np.sin(2 * np.pi * freq * t) * np.exp(-t * 22.0) * 0.34
        return stereo(sig)

    if kind == "error_pop":
        n = int(0.32 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([310.0, 235.0]):
            s0 = int(i * 0.11 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += (np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(6 * np.pi * freq * tt)) * np.exp(-tt * 14.0) * 0.24
        return stereo(out)

    if kind == "success_ding":
        n = int(0.55 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([659.25, 987.77]):
            s0 = int(i * 0.08 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 7.5) * 0.24
        return stereo(out)

    if kind == "scissor_snip":
        n = int(0.28 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(19)
        hi = rng.normal(0, 1, n).astype(np.float32)
        hi = hi - uniform_filter1d(hi, size=6)
        snip = hi * np.exp(-t * 24.0) * 0.45 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 32.0) * 0.22
        return stereo(snip)

    if kind in ("sparkle", "bonus_chime", "checklist_pop"):
        n = int(0.60 * sr)
        out = np.zeros(n, dtype=np.float32)
        notes = [783.99, 987.77, 1174.66, 1567.98] if kind != "checklist_pop" else [587.33, 880.0]
        for i, freq in enumerate(notes):
            s0 = int(i * 0.055 * sr)
            rem = n - s0
            if rem <= 0:
                continue
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 8.0) * 0.18
        return stereo(out)

    if kind == "warning_bell":
        n = int(0.45 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = (np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 7.5) * 0.25
        return stereo(sig)

    if kind == "xray_scan":
        n = int(0.85 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 320.0 + 480.0 * np.sin(np.pi * t / 0.85)
        sig = np.sin(2 * np.pi * np.cumsum(freq) / sr) * _adsr(n, sr, 0.10, 0.18) * 0.22
        return stereo(sig)

    if kind == "outro_swell":
        n = int(1.60 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        chord = sum(np.sin(2 * np.pi * f * t) for f in [261.63, 329.63, 392.00, 493.88, 587.33]) / 5.0
        sig = chord * _adsr(n, sr, 0.35, 0.70) * 0.30
        return stereo(sig)

    return np.zeros((int(0.1 * sr), 2), dtype=np.float32)


def generate_tech_lofi_bgm(duration_sec: float, sr: int) -> np.ndarray:
    """Generate a smooth, non-fatiguing coding-tutorial lo-fi synth BGM loop (92 BPM)."""
    bpm = 92.0
    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s
    loop_bars = 8
    loop_s = loop_bars * bar_s
    n_loop = int(round(loop_s * sr))
    t_loop = np.arange(n_loop, dtype=np.float32) / sr

    left = np.zeros(n_loop, dtype=np.float32)
    right = np.zeros(n_loop, dtype=np.float32)

    # Warm chill Am9 -> Fmaj7 -> Cmaj9 -> G6 progression (2 bars each = 8 bars)
    chords = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [196.00, 261.63, 329.63, 392.00, 587.33],  # Cmaj9/G
        [196.00, 246.94, 293.66, 329.63, 440.00],  # G6/9
    ]
    bass_roots = [110.00, 87.31, 130.81, 98.00]

    for c_idx, freqs in enumerate(chords):
        s0 = int(round(c_idx * 2 * bar_s * sr))
        s1 = int(round((c_idx + 1) * 2 * bar_s * sr))
        s1 = min(s1, n_loop)
        seg_n = s1 - s0
        tt = np.arange(seg_n, dtype=np.float32) / sr
        pad_env = _adsr(seg_n, sr, atk=0.22, rel=0.35)

        pad_l = np.zeros(seg_n, dtype=np.float32)
        pad_r = np.zeros(seg_n, dtype=np.float32)
        for fi, f in enumerate(freqs):
            detune = 1.0 + (0.0018 if fi % 2 == 0 else -0.0018)
            pad_l += np.sin(2 * np.pi * f * tt) * 0.055
            pad_r += np.sin(2 * np.pi * (f * detune) * tt) * 0.055
        # Soft sub-bass pulse
        bf = bass_roots[c_idx]
        bass = np.sin(2 * np.pi * bf * tt) * (0.75 + 0.25 * np.sin(2 * np.pi * (bpm / 120.0) * tt)) * 0.14
        left[s0:s1] += (pad_l + bass) * pad_env
        right[s0:s1] += (pad_r + bass) * pad_env

        # Gentle Rhodes-style plucked eighth-note arpeggio
        step_s = beat_s / 2.0
        steps_in_chord = 16
        for st in range(steps_in_chord):
            if st in (3, 7, 11, 15):
                continue  # leave airy rests
            note_f = freqs[(st % (len(freqs) - 1)) + 1] * 2.0
            p0 = s0 + int(round(st * step_s * sr))
            pn = min(int(0.45 * sr), n_loop - p0)
            if pn <= 16:
                continue
            nt = np.arange(pn, dtype=np.float32) / sr
            pluck = (np.sin(2 * np.pi * note_f * nt) + 0.2 * np.sin(4 * np.pi * note_f * nt)) * np.exp(-nt * 7.0) * 0.045
            pan = 0.35 if st % 2 == 0 else -0.35
            left[p0 : p0 + pn] += pluck * (1.0 - pan * 0.4)
            right[p0 : p0 + pn] += pluck * (1.0 + pan * 0.4)

    # Soft lo-fi muted kick on beats 1 & 3, subtle shaker on offbeats
    rng = np.random.default_rng(101)
    for b in range(loop_bars * 4):
        b0 = int(round(b * beat_s * sr))
        if b % 4 in (0, 2):
            kn = min(int(0.18 * sr), n_loop - b0)
            kt = np.arange(kn, dtype=np.float32) / sr
            kick = np.sin(2 * np.pi * (95.0 * np.exp(-kt * 18.0) + 42.0) * kt) * np.exp(-kt * 16.0) * 0.16
            left[b0 : b0 + kn] += kick
            right[b0 : b0 + kn] += kick
        # Soft hat on offbeat
        h0 = b0 + int(round(0.5 * beat_s * sr))
        hn = min(int(0.045 * sr), n_loop - h0)
        if hn > 10:
            ht = np.arange(hn, dtype=np.float32) / sr
            hat = rng.normal(0, 1, hn).astype(np.float32)
            hat = (hat - uniform_filter1d(hat, size=4)) * np.exp(-ht * 55.0) * 0.032
            left[h0 : h0 + hn] += hat
            right[h0 : h0 + hn] += hat

    loop_st = np.stack([left, right], axis=1)
    # Tile cleanly to full video duration
    total_n = int(math.ceil(duration_sec * sr))
    reps = int(math.ceil(total_n / n_loop))
    bgm = np.tile(loop_st, (reps, 1))[:total_n].copy()

    # Smooth 1.2s fade in, 3.0s fade out
    fi = min(int(1.2 * sr), total_n // 4)
    fo = min(int(3.0 * sr), total_n // 4)
    bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return bgm


def mix_master_audio(timings: List[Dict[str, object]], total_sec: float) -> None:
    vo_mono, sr = sf.read(str(VO_TIMELINE_PATH), dtype="float32")
    vo_mono = vo_mono.flatten() if vo_mono.ndim == 1 else np.mean(vo_mono, axis=1)
    total_n = len(vo_mono)

    print(f"[BGM] Synthesizing chill tech lo-fi BGM ({total_sec:.1f}s @ {sr}Hz)...")
    bgm = generate_tech_lofi_bgm(total_n / sr, sr)[:total_n]

    # Build synced SFX track
    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for t in timings:
        kind = str(t.get("sfx", ""))
        if not kind:
            continue
        clip = make_sfx(kind, sr)
        # Place SFX slightly before speech onset (0.18s) so it punctuates transitions cleanly
        t_pos = max(0.05, float(t["start"]) - 0.18)
        idx = int(round(t_pos * sr))
        end = min(total_n, idx + len(clip))
        if end > idx:
            sfx_track[idx:end] += clip[: end - idx]

    # Smooth voice-presence auto-ducking
    env = maximum_filter1d(np.abs(vo_mono), size=int(0.32 * sr))
    env = uniform_filter1d(env, size=int(0.40 * sr))
    duck = np.clip(env / 0.028, 0.0, 1.0)
    bgm_gain = 0.34 - 0.22 * duck  # 0.34 during transitions, crisp 0.12 underneath narration

    vo_st = np.stack([vo_mono, vo_mono], axis=1)
    mixed = vo_st * 1.05 + bgm * bgm_gain[:, None] + sfx_track * 0.72

    peak = float(np.max(np.abs(mixed)))
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.12) * 0.912 / np.tanh(1.12)

    sf.write(str(MASTER_AUDIO_PATH), mixed.astype(np.float32), samplerate=sr, subtype="PCM_16")
    print(f"[MASTER] Mixed VO + auto-ducked BGM + SFX -> {MASTER_AUDIO_PATH}")


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def write_outputs(timings: List[Dict[str, object]], total_sec: float) -> None:
    meta = {
        "title": "បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់ក្នុង Mobile App — វិធីដោះស្រាយ 100%",
        "resolution": "1920x1080",
        "fps": 30,
        "sample_rate": TARGET_SAMPLE_RATE,
        "voice_sample": str(VOICE_SAMPLE_PATH),
        "total_duration_sec": round(total_sec, 3),
        "chapters": [],
        "segments": timings,
    }
    seen_ch = set()
    for t in timings:
        ci = int(t["chapter_idx"])
        if ci not in seen_ch:
            seen_ch.add(ci)
            meta["chapters"].append({
                "index": ci,
                "label": t["chapter_label"],
                "start": t["scene_start"],
            })

    TIMING_REPORT_PATH.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export YouTube SRT captions
    srt_lines: List[str] = []
    for i, t in enumerate(timings, start=1):
        srt_lines.append(str(i))
        srt_lines.append(f"{fmt_srt_time(float(t['start']))} --> {fmt_srt_time(float(t['end']))}")
        srt_lines.append(str(t["subtitle"]))
        srt_lines.append("")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[META] Wrote {TIMING_REPORT_PATH} and {SRT_PATH}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate VoxCPM2 Khmer VO + BGM/SFX for YouTube Topic 2")
    ap.add_argument("--force", action="store_true", help="Re-synthesize all VO segments ignoring cache")
    args = ap.parse_args()

    timings, total_sec = synthesize_all_segments(force=args.force)
    mix_master_audio(timings, total_sec)
    write_outputs(timings, total_sec)
    print(f"\n[ALL DONE] Ready for 1920x1080 video render! Duration: {int(total_sec//60)}:{int(total_sec%60):02d}")


if __name__ == "__main__":
    main()

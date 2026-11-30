"""
YouTube Topic 3 — Dual-Voice Khmer Voiceover + Procedural Tech Lo-Fi BGM + Synced SFX
Topic: App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច!

Voices cloned via VoxCPM2 MLX (`mlx-community/VoxCPM2-8bit`):
  - `female` (Junior Dev):    assets/khunneary_female.wav
  - `male`   (Senior Mentor): assets/chavchet_male.wav

All outputs saved neatly under `yt_topic3/output/`:
  - yt_topic3/output/vo_segments/<id>.wav
  - yt_topic3/output/vo_khmer.wav
  - yt_topic3/output/audio_master.wav
  - yt_topic3/output/timings.json
  - yt_topic3/output/subtitles.srt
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

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLES: Dict[str, Path] = {
    "female": ROOT_DIR / "assets/khunneary_female.wav",
    "male": ROOT_DIR / "assets/chavchet_male.wav",
}
REF_MONO_DIR = OUT_DIR / "ref_voices"
SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 36 lively dual-host Khmer segments (~6:30–8:00 natural 1.0x narration).
# Female (khunneary_female) = relatable Cambodian Junior Mobile Dev
# Male   (chavchet_male)    = friendly Senior Mobile Architect
SEGMENTS: List[Dict[str, object]] = [
    # ───────────────────────── CHAPTER 0: COLD OPEN HOOK ─────────────────────────
    {
        "id": "00a_hook_panic",
        "voice": "female",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_60fps_vs_14fps",
        "gap_before": 0.40,
        "sfx": "glitch_buzz",
        "tts_text": "បងអើយ! ជួយផង! កម្មវិធីខ្ញុំរត់លើទូរស័ព្ទខ្លួនឯងឡើងលឿនហុកសិបហ្វ្រេម... តែពេលផ្ញើឲ្យភ្ញៀវតេស្តលើទូរស័ព្ទ Android តម្លៃមួយរយដុល្លារ ភ្ញៀវថា Lag អូសមិនចង់ទៅសោះ!",
        "subtitle": "App Run លើទូរស័ព្ទខ្លួនឯង 60 FPS... តែលើ Android $100 ភ្ញៀវថា Lag គាំងអេក្រង់!",
    },
    {
        "id": "00b_hook_reality",
        "voice": "male",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_cambodia_market",
        "gap_before": 0.35,
        "sfx": "warning_bell",
        "tts_text": "នេះជាបញ្ហាពិតនៅស្រុកខ្មែរណាអូន! Developer យើងប្រើ iPhone ថ្មី ឬទូរស័ព្ទ RAM ដប់ពីរជី... តែភ្ញៀវភាគច្រើននៅកម្ពុជា ប្រើ Android RAM បីទៅបួនជី និងសេវា 4G ធម្មតាទេ!",
        "subtitle": "Dev ប្រើ Flagship 12GB RAM — តែភ្ញៀវភាគច្រើនប្រើ Android 3GB–4GB RAM!",
    },
    {
        "id": "00c_hook_title",
        "voice": "male",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_slam",
        "gap_before": 0.40,
        "sfx": "whoosh_impact",
        "tts_text": "មិនថាអ្នកសរសេរដោយ Flutter, React Native, Android Kotlin ឬ iOS Swift ទេ បើមិនប្រយ័ត្នកំហុសទាំងប្រាំនេះ កម្មវិធីអ្នកដឹងតែ Lag លើទូរស័ព្ទភ្ញៀវ!",
        "subtitle": "មូលហេតុ 5 ដែលធ្វើឲ្យ Mobile App Lag លើ Android $100 (Flutter / RN / Android / iOS)",
    },
    {
        "id": "00d_hook_roadmap",
        "voice": "female",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_roadmap_5fixes",
        "gap_before": 0.35,
        "sfx": "chapter_chime",
        "tts_text": "អ៊ីចឹងថ្ងៃនេះ ពួកយើងនឹងបកស្រាយមូលហេតុទាំងប្រាំ និងវិធីកែឲ្យកម្មវិធីអ្នករត់ Smooth ហុកសិបហ្វ្រេម ដូចទូរស័ព្ទថ្លៃៗអ៊ីចឹង! តោះ ចាប់ផ្តើម!",
        "subtitle": "ថ្ងៃនេះកែ 5 ចំណុចនេះឲ្យ App រត់ Smooth 60 FPS គ្រប់ទូរស័ព្ទ! តោះចាប់ផ្តើម!",
    },

    # ───────────────────────── CHAPTER 1: THE 16.6ms RULE ─────────────────────────
    {
        "id": "01a_frame_budget_q",
        "voice": "female",
        "chapter_idx": 1,
        "chapter_label": "02 16.6ms Rule",
        "visual": "rule_16ms_budget",
        "gap_before": 1.10,
        "sfx": "chapter_chime",
        "tts_text": "បង! មុននឹងទៅមើលកូដ ហេតុអ្វីបានជាទូរស័ព្ទថោកៗងាយមើលឃើញ Lag ខ្លាំងម្ល៉េះ?",
        "subtitle": "ហេតុអ្វីទូរស័ព្ទ Android តម្លៃ $100 ងាយ Lag ជាងទូរស័ព្ទ Flagship ខ្លាំងម្ល៉េះ?",
    },
    {
        "id": "01b_frame_budget_a",
        "voice": "male",
        "chapter_idx": 1,
        "chapter_label": "02 16.6ms Rule",
        "visual": "rule_16ms_jank",
        "gap_before": 0.35,
        "sfx": "code_pop",
        "tts_text": "សាមញ្ញណាស់! ដើម្បីឲ្យអេក្រង់ដើរ Smooth ហុកសិបហ្វ្រេមក្នុងមួយវិនាទី កូដយើងមានពេលត្រឹមតែដប់ប្រាំមួយចុចប្រាំមួយមីលីវិនាទីប៉ុណ្ណោះក្នុងការគូរមួយរូបភាព។",
        "subtitle": "ច្បាប់ 60 FPS: 1000ms ÷ 60 = 16.6ms ក្នុង 1 Frame!",
    },
    {
        "id": "01c_frame_budget_drop",
        "voice": "male",
        "chapter_idx": 1,
        "chapter_label": "02 16.6ms Rule",
        "visual": "rule_16ms_jank",
        "gap_before": 0.35,
        "sfx": "error_pop",
        "tts_text": "លើ CPU ខ្លាំង វាគូរចប់ក្នុងប្រាំមីលីវិនាទី។ តែលើ Android មួយរយដុល្លារ ការងារដូចគ្នាអាចអស់ដល់សែសិបប្រាំមីលីវិនាទី ធ្វើឲ្យធ្លាក់មកសល់ដប់ប្រាំហ្វ្រេមភ្លាម!",
        "subtitle": "Flagship: 5ms ✅ (60 FPS)  vs  Budget Android: 45ms ❌ (14 FPS Jank!)",
    },

    # ───────────────────────── CHAPTER 2: BOTTLENECK #1 REBUILDS ─────────────────────────
    {
        "id": "02a_rebuild_q",
        "voice": "female",
        "chapter_idx": 2,
        "chapter_label": "03 Rebuilds",
        "visual": "bug1_rebuild_storm",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "មូលហេតុទីមួយ! ពេលខ្ញុំចុចប៊ូតុង Like តែមួយគ្រាប់ ហេតុអ្វីបានជាអេក្រង់ទាំងមូលដូចរអាក់រអួល?",
        "subtitle": "មូលហេតុទី 1: ចុច Like តែ 1 គ្រាប់ តែ Rebuild ពេញអេក្រង់ទាំងមូល!",
    },
    {
        "id": "02b_rebuild_explain",
        "voice": "male",
        "chapter_idx": 2,
        "chapter_label": "03 Rebuilds",
        "visual": "bug1_rebuild_tree",
        "gap_before": 0.35,
        "sfx": "error_pop",
        "tts_text": "ព្រោះអូនហៅ setState នៅ Widget ខាងលើបង្អស់! ពេលចុចប៊ូតុងមួយ វាគូរអេក្រង់ទាំងមូលឡើងវិញ ទាំង Header ទាំងបញ្ជីផលិតផល និងរូបភាពទាំងអស់!",
        "subtitle": "ហៅ setState() នៅ Root → Rebuild ទាំង Header, List និង Card 50 គ្រាប់ឥតប្រយោជន៍!",
    },
    {
        "id": "02c_rebuild_flutter",
        "voice": "male",
        "chapter_idx": 2,
        "chapter_label": "03 Rebuilds",
        "visual": "bug1_flutter_const",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "វិធីកែក្នុង Flutter៖ ប្រើពាក្យ const លើគ្រប់ Widget ដែលមិនប្តូរ បំបែកប៊ូតុង Like ចេញជា Widget តូចដោយឡែក ហើយប្រើ ValueListenableBuilder ឬ Riverpod select ដើម្បី Rebuild តែកន្លែងដែលប្តូរប៉ុណ្ណោះ!",
        "subtitle": "Flutter Fix: ដាក់ const + បំបែក Widget តូច + ValueListenableBuilder / Riverpod select()",
    },
    {
        "id": "02d_rebuild_rn",
        "voice": "male",
        "chapter_idx": 2,
        "chapter_label": "03 Rebuilds",
        "visual": "bug1_rn_memo",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "ចំណែក React Native វិញ៖ គ្រប Row នីមួយៗដោយ React memo ប្រើ useCallback សម្រាប់ Function ចុច ហើយកុំបង្កើត Inline Object Style ថ្មីរាល់ពេល Render ឲ្យសោះ!",
        "subtitle": "React Native Fix: React.memo + useCallback + ជៀសវាង inline style={{}} ក្នុង List!",
    },
    {
        "id": "02e_rebuild_native",
        "voice": "female",
        "chapter_idx": 2,
        "chapter_label": "03 Rebuilds",
        "visual": "bug1_native_recomp",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "ហើយលើ Android Jetpack Compose ប្រើ remember និង Immutable Model ឯ iOS SwiftUI បែងចែក Observable View ឲ្យតូចៗ ធានាថាការចុចនីមួយៗលឿនភ្លាម!",
        "subtitle": "Compose: remember + @Immutable | SwiftUI: Scoped @Observable Subviews!",
    },

    # ───────────────────────── CHAPTER 3: BOTTLENECK #2 HEAVY LISTS ─────────────────────────
    {
        "id": "03a_list_q",
        "voice": "female",
        "chapter_idx": 3,
        "chapter_label": "04 Virtual Lists",
        "visual": "bug2_scrollview_boom",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "ចុះមូលហេតុទីពីរវិញបង? ពេលខ្ញុំទាញផលិតផលប្រាំរយមុខពី API មកដាក់ក្នុង ScrollView... គ្រាន់តែបើកទំព័រភ្លាម ទូរស័ព្ទគាំងពីរបីវិនាទីតែម្តង!",
        "subtitle": "មូលហេតុទី 2: ដាក់ផលិតផល 500 មុខចូល SingleChildScrollView / ScrollView.map()!",
    },
    {
        "id": "03b_list_explain",
        "voice": "male",
        "chapter_idx": 3,
        "chapter_label": "04 Virtual Lists",
        "visual": "bug2_virtualization",
        "gap_before": 0.35,
        "sfx": "error_pop",
        "tts_text": "អូហូ នោះជាកំហុសធំបំផុត! ScrollView ធម្មតា វាបង្កើត Widget ទាំងប្រាំរយគ្រាប់ក្នុង RAM ព្រមគ្នាតែម្តង ទោះបីភ្នែកភ្ញៀវមើលឃើញតែប្រាំមួយធាតុលើអេក្រង់ក៏ដោយ!",
        "subtitle": "ScrollView ធម្មតា Mount 500 ធាតុក្នុង RAM ព្រមគ្នា → ពេញ RAM & គាំងលើ Android 3GB!",
    },
    {
        "id": "03c_list_flutter",
        "voice": "male",
        "chapter_idx": 3,
        "chapter_label": "04 Virtual Lists",
        "visual": "bug2_flutter_builder",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "ដំណោះស្រាយគឺ Virtualization! ក្នុង Flutter ត្រូវប្រើ ListView builder ជានិច្ច ហើយបើ Card មានកម្ពស់ស្មើគ្នា ថែម itemExtent មួយបន្ទាត់ទៀត វាជួយឲ្យការអូសលឿនជាងមុនទ្វេដង!",
        "subtitle": "Flutter: ប្រើ ListView.builder + itemExtent (គូរតែ 6–8 items ដែលឃើញលើអេក្រង់!)",
    },
    {
        "id": "03d_list_rn_native",
        "voice": "male",
        "chapter_idx": 3,
        "chapter_label": "04 Virtual Lists",
        "visual": "bug2_rn_flashlist",
        "gap_before": 0.40,
        "sfx": "success_ding",
        "tts_text": "ក្នុង React Native កុំប្រើ ScrollView map ឲ្យសោះ — ប្រើ Shopify FlashList ឬ FlatList ដែលមាន getItemLayout និង removeClippedSubviews! ឯ Android ប្រើ LazyColumn ជាមួយ key ហើយ iOS ប្រើ LazyVStack!",
        "subtitle": "RN: FlashList / FlatList (getItemLayout) | Android: LazyColumn(key) | iOS: LazyVStack!",
    },

    # ───────────────────────── CHAPTER 4: BOTTLENECK #3 GIANT IMAGES ─────────────────────────
    {
        "id": "04a_img_q",
        "voice": "female",
        "chapter_idx": 4,
        "chapter_label": "05 Images & RAM",
        "visual": "bug3_image_ram_bomb",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "មូលហេតុទីបីនេះ ខ្ញុំស្មានមិនដល់សោះ! ហេតុអ្វីបានជារូបភាពក្នុងហាងលក់ទំនិញធ្វើឲ្យ App Crash បិទខ្លួនឯងរហូត?",
        "subtitle": "មូលហេតុទី 3: រូបភាពធំៗ 5MB ធ្វើឲ្យ Android 3GB RAM Crash បិទ App!",
    },
    {
        "id": "04b_img_math",
        "voice": "male",
        "chapter_idx": 4,
        "chapter_label": "05 Images & RAM",
        "visual": "bug3_ram_math",
        "gap_before": 0.35,
        "sfx": "warning_bell",
        "tts_text": "មើលគណិតវិទ្យានេះ! ម្ចាស់ហាងថតរូបកាមេរ៉ាដប់ពីរមេហ្គាភីកសែល ទំហំបួនពាន់គុណបីពាន់ភីកសែល Upload ឡើង Server។ ពេលទូរស័ព្ទពន្លារូបនោះចូល RAM មួយសន្លឹកស៊ី RAM ដល់ទៅសែសិបប្រាំបីមេហ្គាបៃ!",
        "subtitle": "រូប 4000×3000px × 4 bytes = 48 MB RAM ក្នុង 1 សន្លឹក! (10 រូប = 480 MB 💥)",
    },
    {
        "id": "04c_img_bomb",
        "voice": "female",
        "chapter_idx": 4,
        "chapter_label": "05 Images & RAM",
        "visual": "bug3_ram_math",
        "gap_before": 0.35,
        "sfx": "error_pop",
        "tts_text": "អូហូ! គ្រាន់តែអូសមើលផលិតផលដប់មុខ ស៊ី RAM ជិតប្រាំរយមេហ្គាបៃបាត់ទៅហើយ! មិនចម្លែកទេដែល Android តម្លៃមួយរយដុល្លារ Crash ភ្លាម!",
        "subtitle": "Card តូចតែ 150px តែដាក់រូប 4000px → ខ្ជះខ្ជាយ RAM លើស 100 ដង!",
    },
    {
        "id": "04d_img_fix_flutter",
        "voice": "male",
        "chapter_idx": 4,
        "chapter_label": "05 Images & RAM",
        "visual": "bug3_img_code_fix",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "វិធីកែដ៏ឆ្លាតវៃមានពីរជាន់៖ ទីមួយ ឲ្យ Backend ឬ CDN បំប្លែងជា WebP ទំហំតូចល្មមបួនរយភីកសែល។ ទីពីរ ក្នុង Flutter ប្រើ CachedNetworkImage ហើយថែម memCacheWidth បួនរយ ដើម្បីកាត់បន្ថយ RAM ជាងកៅសិបភាគរយ!",
        "subtitle": "Fix: CDN WebP (?w=400) + Flutter CachedNetworkImage(memCacheWidth: 400)!",
    },
    {
        "id": "04e_img_fix_rn",
        "voice": "male",
        "chapter_idx": 4,
        "chapter_label": "05 Images & RAM",
        "visual": "bug3_img_rn_native",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "ចំណែក React Native ប្រើ expo-image ដែលមាន Disk Cache លឿនខ្លាំង ឯ Android ប្រើ Coil និង iOS ប្រើ Kingfisher ឬ Nuke ដើម្បី Downsample រូបភាពស្វ័យប្រវត្តិ!",
        "subtitle": "RN: expo-image (disk cache) | Android: Coil | iOS: Kingfisher / Nuke!",
    },

    # ───────────────────────── CHAPTER 5: BOTTLENECK #4 MAIN THREAD BLOCKING ─────────────────────────
    {
        "id": "05a_thread_q",
        "voice": "female",
        "chapter_idx": 5,
        "chapter_label": "06 Main Thread",
        "visual": "bug4_ui_freeze",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "ចុះមូលហេតុទីបួនវិញបង? ពេល App កំពុងទាញទិន្នន័យធំៗ ឬបង្ហាប់រូបភាព ហេតុអ្វីបានជា Loading Spinner ឈប់វិល ហើយចុចអីក៏អត់ដើរ?",
        "subtitle": "មូលហេតុទី 4: Loading Spinner គាំងឈប់វិល! Main / UI Thread ត្រូវបាន Block!",
    },
    {
        "id": "05b_thread_explain",
        "voice": "male",
        "chapter_idx": 5,
        "chapter_label": "06 Main Thread",
        "visual": "bug4_lane_diagram",
        "gap_before": 0.35,
        "sfx": "warning_bell",
        "tts_text": "ព្រោះអូនដាក់ការងារធ្ងន់ៗដូចជា Parse JSON ធំៗ ការគណនា ឬ Compress រូបភាព នៅលើ Main Thread តែមួយជាមួយផ្លូវគូរ UI! វាដូចឡានកុងតឺន័រខូចកណ្តាលផ្លូវ ធ្វើឲ្យកកស្ទះទាំងអស់!",
        "subtitle": "JSON Parse / Image Compress លើ Main Thread = ស្ទះចរាចរណ៍ UI ទាំងមូល!",
    },
    {
        "id": "05c_thread_flutter",
        "voice": "male",
        "chapter_idx": 5,
        "chapter_label": "06 Main Thread",
        "visual": "bug4_flutter_isolate",
        "gap_before": 0.40,
        "sfx": "code_pop",
        "tts_text": "ក្នុង Flutter ស្រួលណាស់! គ្រាន់តែរុញការងារធ្ងន់ទៅ Background Thread ដោយប្រើ Isolate run ឬ compute តែមួយបន្ទាត់ប៉ុណ្ណោះ — Loading Spinner នឹងវិលរលូនគ្មានរអាក់រអួលឡើយ!",
        "subtitle": "Flutter Fix: Isolate.run(() => parseBigJson(raw)) — UI នៅ Smooth 60 FPS!",
    },
    {
        "id": "05d_thread_rn_native",
        "voice": "male",
        "chapter_idx": 5,
        "chapter_label": "06 Main Thread",
        "visual": "bug4_rn_native_bg",
        "gap_before": 0.40,
        "sfx": "success_ding",
        "tts_text": "ក្នុង React Native ប្រើ Reanimated Worklets សម្រាប់ Animation ឲ្យរត់លើ UI Thread ដោយផ្ទាល់។ ឯ Android Kotlin ប្រើ withContext Dispatchers Default ហើយ iOS Swift ប្រើ Task detached នៅ Background!",
        "subtitle": "RN: Reanimated Worklets | Android: Dispatchers.Default | iOS: Swift Background Task!",
    },

    # ───────────────────────── CHAPTER 6: BOTTLENECK #5 LEAKS & DEBUG MYTH ─────────────────────────
    {
        "id": "06a_leak_q",
        "voice": "female",
        "chapter_idx": 6,
        "chapter_label": "07 Leaks & Profile",
        "visual": "bug5_memory_leak",
        "gap_before": 1.15,
        "sfx": "chapter_chime",
        "tts_text": "ដល់មូលហេតុទីប្រាំចុងក្រោយហើយ! ពេលបើក App ដំបូងដើរលឿនធម្មតា តែប្រើបានដប់នាទីទៅ កាន់តែយឺតទៅៗ រួចក៏រលត់បាត់!",
        "subtitle": "មូលហេតុទី 5: Memory Leak (ភ្លេច Dispose) & កំហុស Test លើ Debug Mode!",
    },
    {
        "id": "06b_leak_explain",
        "voice": "male",
        "chapter_idx": 6,
        "chapter_label": "07 Leaks & Profile",
        "visual": "bug5_dispose_code",
        "gap_before": 0.35,
        "sfx": "code_pop",
        "tts_text": "នោះជា Memory Leak! Junior ឧស្សាហ៍បង្កើត TextEditingController, StreamSubscription ឬ Timer តែភ្លេចលុបចោលពេលបិទទំព័រ។ ក្នុង Flutter ត្រូវហៅ dispose ក្នុង React Native ត្រូវ return cleanup ក្នុង useEffect ជានិច្ច!",
        "subtitle": "Flutter: controller.dispose() + sub.cancel() | RN: return () => clearInterval(id)!",
    },
    {
        "id": "06c_debug_myth",
        "voice": "male",
        "chapter_idx": 6,
        "chapter_label": "07 Leaks & Profile",
        "visual": "bug5_debug_vs_release",
        "gap_before": 0.40,
        "sfx": "sparkle",
        "tts_text": "ហើយមានរឿងសំខាន់មួយទៀតដែល Junior តែងភ្លេច៖ កុំវាស់ល្បឿន App លើ Debug Mode ឲ្យសោះ! Debug Mode យឺតជាងពិតប្រាកដបីទៅប្រាំដង! ត្រូវ Test លើ Profile Mode ឬ Release APK ហើយបើក DevTools Performance Overlay មើល FPS ពិតប្រាកដ!",
        "subtitle": "Pro Tip: កុំវាស់ FPS លើ Debug Mode! ប្រើ flutter run --profile / Release APK + DevTools!",
    },

    # ───────────────────────── CHAPTER 7: CHECKLIST & DUAL-HOST OUTRO ─────────────────────────
    {
        "id": "07a_checklist_13",
        "voice": "female",
        "chapter_idx": 7,
        "chapter_label": "08 Checklist",
        "visual": "outro_checklist_13",
        "gap_before": 1.15,
        "sfx": "checklist_pop",
        "tts_text": "អរគុណច្រើនបង! អ៊ីចឹងសរុបមកវិញ អ្នកទាំងអស់គ្នាអាចថតអេក្រង់ Checklist ទាំងប្រាំនេះទុកបាន៖ ទីមួយ ប្រើ const និង React memo កាត់បន្ថយ Rebuild។ ទីពីរ ប្រើ ListView builder និង FlashList។ ទីបី បង្រួមទំហំរូបភាព WebP និង Cache!",
        "subtitle": "✅ 1. const / React.memo | ✅ 2. ListView.builder / FlashList | ✅ 3. WebP + memCacheWidth",
    },
    {
        "id": "07b_checklist_45",
        "voice": "male",
        "chapter_idx": 7,
        "chapter_label": "08 Checklist",
        "visual": "outro_checklist_all5",
        "gap_before": 0.35,
        "sfx": "checklist_pop",
        "tts_text": "ទីបួន រុញការងារធ្ងន់ទៅ Isolate ឬ Background Thread។ ហើយទីប្រាំ កុំភ្លេច Dispose Listener និងត្រូវ Test លើ Release ឬ Profile Mode លើទូរស័ព្ទ Android ពិតប្រាកដ!",
        "subtitle": "✅ 4. Isolate / Background Thread | ✅ 5. Dispose Leaks + Test លើ Profile/Release Mode!",
    },
    {
        "id": "07c_outro_like",
        "voice": "female",
        "chapter_idx": 7,
        "chapter_label": "08 Checklist",
        "visual": "outro_like_share",
        "gap_before": 0.45,
        "sfx": "sparkle",
        "tts_text": "បើវីដេអូនេះជួយឲ្យកម្មវិធីរបស់អ្នកដើរលឿន Smooth ហុកសិបហ្វ្រេម កុំភ្លេចចុច Like និង Share ទៅមិត្តភក្តិអ្នកសរសេរកូដផងណា!",
        "subtitle": "ជួយឲ្យ App ដើរ Smooth 60 FPS មែនទេ? កុំភ្លេចចុច Like & Share ផងណា! 👍",
    },
    {
        "id": "07d_outro_cta",
        "voice": "male",
        "chapter_idx": 7,
        "chapter_label": "08 Checklist",
        "visual": "outro_cta",
        "gap_before": 0.35,
        "sfx": "outro_swell",
        "tts_text": "ខំមិនខាងក្រោមប្រាប់ពួកយើងផង តើអ្នកធ្លាប់ជួប Bug មួយណាខ្លាំងជាងគេ? ហើយវីដេអូក្រោយចង់មើលការតភ្ជាប់ KHQR Payment Deep Link ឬកំហុសប្រាំយ៉ាងដែលធ្វើឲ្យធ្លាក់ Interview? ជួបគ្នានៅវីដេអូក្រោយ សូមអរគុណ!",
        "subtitle": "Comment: ធ្លាប់ជួប Bug មួយណា? វីដេអូក្រោយចង់មើល KHQR Payment ឬ 5 កំហុសធ្លាក់ Interview?",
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


def prepare_reference_voices() -> Dict[str, Path]:
    REF_MONO_DIR.mkdir(parents=True, exist_ok=True)
    prepared: Dict[str, Path] = {}
    for role, src in VOICE_SAMPLES.items():
        if not src.exists():
            raise FileNotFoundError(f"Voice sample not found: {src}")
        dst = REF_MONO_DIR / f"ref_{role}_mono.wav"
        cmd = [
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(src), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
            str(dst),
        ]
        subprocess.check_call(cmd)
        prepared[role] = dst
        print(f"[VOICE] Prepared '{role}' reference: {src.name} -> {dst.name}")
    return prepared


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
    refs = prepare_reference_voices()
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
            print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} (dual-voice: khunneary_female + chavchet_male, {len(need_synth)} segments)...")
            model = load_model(str(model_path))
            model_sr = int(getattr(model, "sample_rate", TARGET_SAMPLE_RATE))
        else:
            from voxcpm import VoxCPM

            model_path = ensure_voxcpm2_local(HF_TORCH_REPO_ID)
            model = VoxCPM.from_pretrained(str(model_path), load_denoiser=False)
            model_sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", TARGET_SAMPLE_RATE))
    else:
        print(f"[CACHE] All {len(SEGMENTS)} dual-voice VO segments already cached in {SEGMENTS_DIR}")

    loaded_wavs: List[np.ndarray] = []
    for idx, seg in enumerate(SEGMENTS, start=1):
        sid = str(seg["id"])
        voice_role = str(seg["voice"])
        seg_path = SEGMENTS_DIR / f"{sid}.wav"

        if seg_path.exists() and not force:
            wav, file_sr = sf.read(str(seg_path), dtype="float32")
            wav = wav.flatten() if wav.ndim == 1 else np.mean(wav, axis=1)
            wav = resample_mono_if_needed(wav, file_sr, TARGET_SAMPLE_RATE)
        else:
            text = str(seg["tts_text"])
            ref_wav = refs[voice_role]
            print(f"[TTS-KM {idx:02d}/{len(SEGMENTS)}] ({voice_role:6s}) Synthesizing {sid}...")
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
            print(f"    -> {sid} ({voice_role}): {len(wav)/TARGET_SAMPLE_RATE:.2f}s saved")

        loaded_wavs.append(wav)

    outro_tail = 4.2
    raw_total = sum(float(s["gap_before"]) for s in SEGMENTS) + sum(len(w) / TARGET_SAMPLE_RATE for w in loaded_wavs) + outro_tail
    extra_gap_per_seg = 0.0
    if raw_total < 306.0:
        extra_gap_per_seg = (306.0 - raw_total) / len(SEGMENTS)
        print(f"[PACE] Natural total={raw_total:.1f}s -> adding +{extra_gap_per_seg:.2f}s pause per segment to guarantee >= 5:06.")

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
                "voice": seg["voice"],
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

    for idx, t in enumerate(timings):
        t["scene_start"] = 0.0 if idx == 0 else timings[idx - 1]["end"]
        t["scene_end"] = round(total_sec, 3) if idx == len(timings) - 1 else t["end"]

    peak = float(np.max(np.abs(timeline))) if timeline.size else 0.0
    if peak > 0.89:
        timeline *= 0.89 / peak

    sf.write(str(VO_TIMELINE_PATH), timeline, samplerate=TARGET_SAMPLE_RATE, subtype="PCM_16")
    print(f"[VO] Saved dual-voice Khmer VO -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec//60)}m {int(total_sec%60):02d}s)")
    return timings, total_sec


# ───────────────────────── PROCEDURAL MODERN TECH BGM & SFX ─────────────────────────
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
    def stereo(mono: np.ndarray) -> np.ndarray:
        return np.stack([mono, mono], axis=1).astype(np.float32)

    if kind == "glitch_buzz":
        n = int(0.45 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(42)
        noise = rng.normal(0, 0.25, n).astype(np.float32)
        buzz = np.sign(np.sin(2 * np.pi * 135 * t)) * 0.26 + np.sin(2 * np.pi * 88 * t) * 0.24
        gate = (np.sin(2 * np.pi * 24 * t) > -0.2).astype(np.float32)
        return stereo((buzz + noise) * gate * np.exp(-t * 4.5) * 0.42)

    if kind == "whoosh_impact":
        n = int(0.55 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(7)
        noise = uniform_filter1d(rng.normal(0, 1, n).astype(np.float32), size=16)
        whoosh = noise * np.sin(np.pi * np.clip(t / 0.35, 0, 1)) ** 2 * 0.35
        thump = np.sin(2 * np.pi * (120 * np.exp(-t * 9)) * t) * np.exp(-t * 8) * 0.55
        return stereo((whoosh + thump) * 0.48)

    if kind == "chapter_chime":
        n = int(0.80 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([587.33, 739.99, 880.00, 1174.66]):  # Bright Dmaj9 chime
            s0 = int(i * 0.065 * sr)
            rem = n - s0
            if rem <= 0:
                continue
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += (np.sin(2 * np.pi * freq * tt) + 0.22 * np.sin(4 * np.pi * freq * tt)) * np.exp(-tt * 6.0) * 0.16
        return stereo(out)

    if kind == "code_pop":
        n = int(0.16 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 500.0 + 440.0 * (1.0 - np.exp(-t * 28.0))
        return stereo(np.sin(2 * np.pi * freq * t) * np.exp(-t * 22.0) * 0.34)

    if kind == "error_pop":
        n = int(0.32 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([310.0, 235.0]):
            s0 = int(i * 0.11 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += (np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(6 * np.pi * freq * tt)) * np.exp(-tt * 14.0) * 0.24
        return stereo(out)

    if kind == "success_ding":
        n = int(0.55 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([659.25, 987.77]):
            s0 = int(i * 0.08 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 7.5) * 0.24
        return stereo(out)

    if kind == "warning_bell":
        n = int(0.45 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        return stereo((np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t * 7.5) * 0.24)

    if kind in ("sparkle", "checklist_pop"):
        n = int(0.60 * sr)
        out = np.zeros(n, dtype=np.float32)
        notes = [783.99, 987.77, 1174.66, 1567.98] if kind == "sparkle" else [587.33, 880.0]
        for i, freq in enumerate(notes):
            s0 = int(i * 0.055 * sr)
            rem = n - s0
            if rem <= 0:
                continue
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 8.0) * 0.18
        return stereo(out)

    if kind == "outro_swell":
        n = int(1.60 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        chord = sum(np.sin(2 * np.pi * f * t) for f in [293.66, 369.99, 440.00, 554.37, 659.25]) / 5.0
        return stereo(chord * _adsr(n, sr, 0.35, 0.70) * 0.30)

    return np.zeros((int(0.1 * sr), 2), dtype=np.float32)


def generate_upbeat_tech_bgm(duration_sec: float, sr: int) -> np.ndarray:
    """Upbeat, crisp 98 BPM tech-explainer lo-fi groove (Em9 -> Cmaj7 -> Gmaj9 -> D6)."""
    bpm = 98.0
    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s
    loop_bars = 8
    n_loop = int(round(loop_bars * bar_s * sr))

    left = np.zeros(n_loop, dtype=np.float32)
    right = np.zeros(n_loop, dtype=np.float32)

    chords = [
        [164.81, 196.00, 246.94, 293.66, 369.99],  # Em9
        [130.81, 164.81, 196.00, 246.94, 329.63],  # Cmaj7
        [196.00, 246.94, 293.66, 369.99, 440.00],  # Gmaj9
        [146.83, 185.00, 220.00, 246.94, 329.63],  # D6/9
    ]
    bass_roots = [82.41, 65.41, 98.00, 73.42]

    for c_idx, freqs in enumerate(chords):
        s0 = int(round(c_idx * 2 * bar_s * sr))
        s1 = min(int(round((c_idx + 1) * 2 * bar_s * sr)), n_loop)
        seg_n = s1 - s0
        tt = np.arange(seg_n, dtype=np.float32) / sr
        pad_env = _adsr(seg_n, sr, atk=0.18, rel=0.30)

        pad_l = np.zeros(seg_n, dtype=np.float32)
        pad_r = np.zeros(seg_n, dtype=np.float32)
        for fi, f in enumerate(freqs):
            det = 1.0 + (0.0016 if fi % 2 == 0 else -0.0016)
            pad_l += np.sin(2 * np.pi * f * tt) * 0.052
            pad_r += np.sin(2 * np.pi * (f * det) * tt) * 0.052
        bf = bass_roots[c_idx]
        bass = np.sin(2 * np.pi * bf * tt) * (0.76 + 0.24 * np.sin(2 * np.pi * (bpm / 120.0) * tt)) * 0.14
        left[s0:s1] += (pad_l + bass) * pad_env
        right[s0:s1] += (pad_r + bass) * pad_env

        step_s = beat_s / 2.0
        for st in range(16):
            if st in (2, 7, 10, 15):
                continue
            note_f = freqs[(st % (len(freqs) - 1)) + 1] * 2.0
            p0 = s0 + int(round(st * step_s * sr))
            pn = min(int(0.42 * sr), n_loop - p0)
            if pn <= 16:
                continue
            nt = np.arange(pn, dtype=np.float32) / sr
            pluck = (np.sin(2 * np.pi * note_f * nt) + 0.18 * np.sin(4 * np.pi * note_f * nt)) * np.exp(-nt * 7.5) * 0.044
            pan = 0.35 if st % 2 == 0 else -0.35
            left[p0 : p0 + pn] += pluck * (1.0 - pan * 0.4)
            right[p0 : p0 + pn] += pluck * (1.0 + pan * 0.4)

    rng = np.random.default_rng(303)
    for b in range(loop_bars * 4):
        b0 = int(round(b * beat_s * sr))
        if b % 4 in (0, 2):
            kn = min(int(0.16 * sr), n_loop - b0)
            kt = np.arange(kn, dtype=np.float32) / sr
            kick = np.sin(2 * np.pi * (96.0 * np.exp(-kt * 19.0) + 44.0) * kt) * np.exp(-kt * 17.0) * 0.16
            left[b0 : b0 + kn] += kick
            right[b0 : b0 + kn] += kick
        h0 = b0 + int(round(0.5 * beat_s * sr))
        hn = min(int(0.042 * sr), n_loop - h0)
        if hn > 10:
            ht = np.arange(hn, dtype=np.float32) / sr
            hat = rng.normal(0, 1, hn).astype(np.float32)
            hat = (hat - uniform_filter1d(hat, size=4)) * np.exp(-ht * 56.0) * 0.032
            left[h0 : h0 + hn] += hat
            right[h0 : h0 + hn] += hat

    loop_st = np.stack([left, right], axis=1)
    total_n = int(math.ceil(duration_sec * sr))
    reps = int(math.ceil(total_n / n_loop))
    bgm = np.tile(loop_st, (reps, 1))[:total_n].copy()

    fi = min(int(1.2 * sr), total_n // 4)
    fo = min(int(3.0 * sr), total_n // 4)
    bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return bgm


def mix_master_audio(timings: List[Dict[str, object]], total_sec: float) -> None:
    vo_mono, sr = sf.read(str(VO_TIMELINE_PATH), dtype="float32")
    vo_mono = vo_mono.flatten() if vo_mono.ndim == 1 else np.mean(vo_mono, axis=1)
    total_n = len(vo_mono)

    print(f"[BGM] Synthesizing upbeat tech lo-fi BGM ({total_sec:.1f}s @ {sr}Hz)...")
    bgm = generate_upbeat_tech_bgm(total_n / sr, sr)[:total_n]

    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for t in timings:
        kind = str(t.get("sfx", ""))
        if not kind:
            continue
        clip = make_sfx(kind, sr)
        t_pos = max(0.05, float(t["start"]) - 0.16)
        idx = int(round(t_pos * sr))
        end = min(total_n, idx + len(clip))
        if end > idx:
            sfx_track[idx:end] += clip[: end - idx]

    env = maximum_filter1d(np.abs(vo_mono), size=int(0.30 * sr))
    env = uniform_filter1d(env, size=int(0.38 * sr))
    duck = np.clip(env / 0.028, 0.0, 1.0)
    bgm_gain = 0.34 - 0.22 * duck

    vo_st = np.stack([vo_mono, vo_mono], axis=1)
    mixed = vo_st * 1.05 + bgm * bgm_gain[:, None] + sfx_track * 0.72

    peak = float(np.max(np.abs(mixed)))
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.12) * 0.912 / np.tanh(1.12)

    sf.write(str(MASTER_AUDIO_PATH), mixed.astype(np.float32), samplerate=sr, subtype="PCM_16")
    print(f"[MASTER] Mixed dual-voice VO + ducked BGM + SFX -> {MASTER_AUDIO_PATH}")


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def write_outputs(timings: List[Dict[str, object]], total_sec: float) -> None:
    meta = {
        "title": "App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច!",
        "resolution": "1920x1080",
        "fps": 30,
        "sample_rate": TARGET_SAMPLE_RATE,
        "voices": {k: str(v.name) for k, v in VOICE_SAMPLES.items()},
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

    srt_lines: List[str] = []
    for i, t in enumerate(timings, start=1):
        srt_lines.append(str(i))
        srt_lines.append(f"{fmt_srt_time(float(t['start']))} --> {fmt_srt_time(float(t['end']))}")
        srt_lines.append(str(t["subtitle"]))
        srt_lines.append("")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"[META] Wrote {TIMING_REPORT_PATH} and {SRT_PATH}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Dual-Voice VoxCPM2 Khmer VO + BGM/SFX for YouTube Topic 3")
    ap.add_argument("--force", action="store_true", help="Re-synthesize all VO segments ignoring cache")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timings, total_sec = synthesize_all_segments(force=args.force)
    mix_master_audio(timings, total_sec)
    write_outputs(timings, total_sec)
    print(f"\n[ALL DONE] Topic 3 dual-voice audio ready! Duration: {int(total_sec//60)}:{int(total_sec%60):02d}")


if __name__ == "__main__":
    main()

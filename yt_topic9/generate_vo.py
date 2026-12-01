"""
YouTube Topic 9 — Dual-Voice Cue-Exact Khmer VO (tena_male.wav + pu_nouy_male.wav)
+ Modern Tech-Documentary Lo-Fi Pulse Song + Crisp Documentary Foley SFX (-16 LUFS)
Topic: ឈប់វង្វេង State Management! Bloc vs Riverpod vs Zustand vs ViewModel — មួយណាល្អបំផុត?!
Skill applied: https://vidraft-ai.com/skills/modern-stickman-documentary-engine
Pronunciation notes: BLoC -> ប្លុក, Zustand -> ហ្សូតាន់
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLES: Dict[str, Path] = {
    "tena": ROOT_DIR / "assets/voices/singers/tena_male.wav",
    "pu_nouy": ROOT_DIR / "assets/voices/fun/pu_nouy_male.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "tena": OUT_DIR / "ref_tena_male_mono.wav",
    "pu_nouy": OUT_DIR / "ref_pu_nouy_male_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 36 cue-exact Khmer documentary narration lines across 12 Modern Stickman Documentary scenes!
# Dual-voice dynamic documentary dialogue:
#   - "tena"    (tena_male.wav):    Documentary Host / Junior Dev Dara perspective
#   - "pu_nouy" (pu_nouy_male.wav): Senior Tech Lead / Reality Checks & Pro Tips
# Pronunciation: BLoC -> ប្លុក, Zustand -> ហ្សូតាន់
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: COLD OPEN — THE STATE MANAGEMENT WAR ─────────────────────────
    {
        "id": "00a_cold_chaos",
        "voice": "tena",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "doc_cold_open_war",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "doc_pulse",
        "tts_text": "សូមស្វាគមន៍មកកាន់ឯកសារបច្ចេកវិទ្យាថ្ងៃនេះ! ធ្លាប់ទេ? បើក YouTube ចង់រៀន State Management... វីដេអូទីមួយស្រែកថា ប្រើ ប្លុក ទៅ! វីដេអូទីពីរស្រែកថា ប្លុក សរសេរវែងណាស់ ប្រើ Riverpod ល្អជាង! ឯវីដេអូទីបីស្រែកថា ប្រើ ហ្សូតាន់ ទៅ!",
        "subtitle": "វីដេអូ 1 ថាប្រើ BLoC • វីដេអូ 2 ថាប្រើ Riverpod • វីដេអូ 3 ថាប្រើ Zustand!",
    },
    {
        "id": "00b_cold_freeze",
        "voice": "pu_nouy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "doc_cold_open_war",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "alert_ping",
        "tts_text": "ចុងក្រោយ Junior Mobile Dev ឈ្មោះ តារា ជាប់គាំងបីសប្តាហ៍ពេញ មិនទាន់សរសេរបានសូម្បីតែមួយ Screen! ការពិតគឺ គ្មាន Library ណាល្អដាច់គេគ្រប់ករណីនោះទេ — វាអាស្រ័យលើគម្រោង និងក្រុមការងាររបស់អ្នក!",
        "subtitle": "ជាប់គាំង 3 សប្តាហ៍មិនទាន់សរសេរបាន 1 Screen! គ្មាន Library ណាល្អដាច់គេគ្រប់ករណីទេ!",
    },

    # ───────────────────────── SCENE 02: DOCUMENTARY TITLE COVER ─────────────────────────
    {
        "id": "00c_title_main",
        "voice": "tena",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "doc_title_poster",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "dossier_flip",
        "tts_text": "ថ្ងៃនេះ យើងមកបើកសំណុំរឿងប្រៀបធៀប State Management ធំៗទាំងបួន៖ ប្លុក, Riverpod, ហ្សូតាន់ និង Native ViewModel ឲ្យច្បាស់ដល់ឫសគល់ ដើម្បីឈប់វង្វេងជារៀងរហូត!",
        "subtitle": "ឈប់វង្វេង State Management! BLoC vs Riverpod vs Zustand vs ViewModel!",
    },
    {
        "id": "00d_title_goal",
        "voice": "pu_nouy",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "doc_title_poster",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "មើលចប់វីដេអូនេះ អ្នកនឹងដឹងភ្លាមក្នុងដប់វិនាទី ថាតើ App បន្ទាប់របស់អ្នកគួរជ្រើសរើសមួយណាទាំង Flutter, React Native, iOS និង Android! តោះ ចូលសាច់រឿង!",
        "subtitle": "មើលចប់វីដេអូនេះ ដឹងភ្លាមក្នុង 10 វិនាទីថាគួររើសមួយណាគ្រប់ Stack!",
    },

    # ───────────────────────── SCENE 03: CH 1 — WHAT STATE ACTUALLY IS ─────────────────────────
    {
        "id": "01a_state_ui",
        "voice": "pu_nouy",
        "chapter_idx": 1,
        "chapter_label": "02 3 Types of State",
        "visual": "doc_what_is_state",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "មុនប្រៀបធៀប Library ត្រូវយល់សិនថា State មានបីប្រភេទធំៗ! ទីមួយគឺ Local UI State ដូចជាប៊ូតុងបិទបើក ប្រអប់អក្សរ ឬ Tab បច្ចុប្បន្ន — អាហ្នឹងប្រើ setState ឬ useState ធម្មតាបានហើយ កុំធ្វើឲ្យស្មុគស្មាញ!",
        "subtitle": "1. Local UI State (Toggle, Tab, TextInput) → ប្រើ setState / useState ធម្មតាបានហើយ!",
    },
    {
        "id": "01b_state_app",
        "voice": "tena",
        "chapter_idx": 1,
        "chapter_label": "02 3 Types of State",
        "visual": "doc_what_is_state",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ទីពីរគឺ Shared App State ដែលប្រើរួមគ្នាគ្រប់អេក្រង់ ដូចជាគណនីអ្នកប្រើ កន្ត្រកទំនិញ ឬអត្រាប្តូរប្រាក់ដុល្លារ និងរៀល — ត្រង់នេះហើយដែលអ្នកត្រូវការ State Management ពិតប្រាកដ!",
        "subtitle": "2. Shared App State (User Session, Cart, USD/KHR Rate) → ត្រូវការ State Manager!",
    },
    {
        "id": "01c_state_server",
        "voice": "pu_nouy",
        "chapter_idx": 1,
        "chapter_label": "02 3 Types of State",
        "visual": "doc_what_is_state",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "និងទីបីគឺ Server Cache State ដូចជាទិន្នន័យទាញពី API ការផ្ទុក Loading, Error និង Offline Cache! ដឹងបែងចែកបីនេះ គឺឈ្នះពាក់កណ្តាលផ្លូវហើយ!",
        "subtitle": "3. Server Cache State (API Lists, Loading/Error, Offline Cache)!",
    },

    # ───────────────────────── SCENE 04: CH 2 — FLUTTER BLOC / CUBIT DOSSIER ─────────────────────────
    {
        "id": "02a_bloc_flow",
        "voice": "tena",
        "chapter_idx": 2,
        "chapter_label": "03 Flutter BLoC / Cubit",
        "visual": "doc_bloc_dossier",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "សំណុំរឿងទីមួយ៖ Flutter ប្លុក និង Cubit! គោលការណ៍របស់វាតឹងរ៉ឹង និងច្បាស់លាស់ណាស់៖ UI បញ្ជូន Event ចូល ប្លុក ហើយ ប្លុក បញ្ចេញ State ថ្មីត្រឡប់មក UI វិញតាមលំដាប់តែមួយទិស!",
        "subtitle": "BLoC: លំហូរតឹងរ៉ឹង 1 ទិស (UI → Event → BLoC → New State) ងាយដេញ Trace Bug!",
    },
    {
        "id": "02b_bloc_jobs",
        "voice": "pu_nouy",
        "chapter_idx": 2,
        "chapter_label": "03 Flutter BLoC / Cubit",
        "visual": "doc_bloc_dossier",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ចំណុចខ្លាំងបំផុតនៅកម្ពុជា៖ ធនាគារ ក្រុមហ៊ុន Fintech និងក្រុមធំៗដែលមាន Dev ដប់នាក់ឡើង ស្រឡាញ់ ប្លុក ខ្លាំងណាស់ ព្រោះគ្រប់គ្នាសរសេរកូដតាមគំរូតែមួយ និងសរសេរ Unit Test ស្រួលបំផុត!",
        "subtitle": "ចំណុចខ្លាំង: ធនាគារ & Fintech កម្ពុជានិយមខ្លាំង • ក្រុមធំសរសេរតាម Pattern តែមួយ!",
    },
    {
        "id": "02c_bloc_catch",
        "voice": "tena",
        "chapter_idx": 2,
        "chapter_label": "03 Flutter BLoC / Cubit",
        "visual": "doc_bloc_dossier",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "alert_ping",
        "tts_text": "គុណវិបត្តិគឺ Boilerplate ច្រើន — ជួនកាលគ្រាន់តែធ្វើប៊ូតុងរាប់លេខ ត្រូវបង្កើតដល់ទៅបីបួន File! គន្លឹះប្រូ៖ សម្រាប់ Screen ធម្មតា ប្រើ Cubit កាត់បន្ថយកូដពាក់កណ្តាល តែនៅរក្សាស្តង់ដារ ប្លុក ដដែល!",
        "subtitle": "គន្លឹះ Pro: Screen ធម្មតាប្រើ Cubit (កូដខ្លី 50%) — ទុក Full BLoC សម្រាប់ Flow ស្មុគស្មាញ!",
    },

    # ───────────────────────── SCENE 05: CH 3 — FLUTTER RIVERPOD DOSSIER ─────────────────────────
    {
        "id": "03a_rp_power",
        "voice": "pu_nouy",
        "chapter_idx": 3,
        "chapter_label": "04 Flutter Riverpod",
        "visual": "doc_riverpod_dossier",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "សំណុំរឿងទីពីរ៖ Flutter Riverpod! វាកើតមកដើម្បីជួសជុលរាល់បញ្ហារបស់ Provider ចាស់៖ មាន Compile-Time Safety មិនបាច់ពឹង BuildContext ហើយលុបបំបាត់បញ្ហា ProviderNotFoundException ទាំងស្រុង!",
        "subtitle": "Riverpod: Compile-Safe • គ្មាន BuildContext Pain • គ្មាន ProviderNotFoundException!",
    },
    {
        "id": "03b_rp_async",
        "voice": "tena",
        "chapter_idx": 3,
        "chapter_label": "04 Flutter Riverpod",
        "visual": "doc_riverpod_dossier",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ចំណុចដែល Startup និង Solo Dev ចូលចិត្តបំផុតគឺ AsyncValue និង Auto-Dispose! ទាញ API មកភ្លាម វាចែក Loading, Data និង Error ឲ្យស្រាប់ ហើយសម្អាត Memory ស្វ័យប្រវត្តិពេលបិទអេក្រង់!",
        "subtitle": "ចំណុចខ្លាំង: AsyncValue (Loading/Data/Error ស្រាប់) + AutoDispose សម្អាត RAM ស្វ័យប្រវត្តិ!",
    },
    {
        "id": "03c_rp_catch",
        "voice": "pu_nouy",
        "chapter_idx": 3,
        "chapter_label": "04 Flutter Riverpod",
        "visual": "doc_riverpod_dossier",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "alert_ping",
        "tts_text": "តែប្រយ័ត្ន! ដោយសារ Riverpod មានភាពបត់បែនខ្ពស់ និងមាន Provider ច្រើនប្រភេទ បើក្រុម Junior មិនកំណត់វិន័យ Folder ឲ្យច្បាស់ ងាយនឹងបង្កើត Provider រាយប៉ាយពេញ Project ណាស់!",
        "subtitle": "ចំណុចប្រយ័ត្ន: បត់បែនខ្លាំង → បើគ្មានវិន័យ Folder ច្បាស់ ងាយបែក Providers រាយប៉ាយ!",
    },

    # ───────────────────────── SCENE 06: CH 4 — REACT NATIVE ZUSTAND + TANSTACK ─────────────────────────
    {
        "id": "04a_zu_light",
        "voice": "tena",
        "chapter_idx": 4,
        "chapter_label": "05 React Native Zustand",
        "visual": "doc_zustand_dossier",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "សំណុំរឿងទីបី សម្រាប់អ្នក React Native៖ ហ្សូតាន់! ជំនាន់មុនអ្នក React ឈឺក្បាលនឹង Redux រុំ Provider ប្រាំជាន់ តែ ហ្សូតាន់ មានទំហំត្រឹមមួយ Kilobyte បង្កើត Store ត្រឹមដប់បន្ទាត់ប្រើបានភ្លាម!",
        "subtitle": "Zustand: ទំហំ ~1KB • សរសេរ Store 10 បន្ទាត់ប្រើបានភ្លាម • គ្មាន Provider Nesting Hell!",
    },
    {
        "id": "04b_zu_perf",
        "voice": "pu_nouy",
        "chapter_idx": 4,
        "chapter_label": "05 React Native Zustand",
        "visual": "doc_zustand_dossier",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ចំណុចខ្លាំងគឺ Selective Re-render! Component ណាទាញតែតម្លៃ userName វានឹង Re-render តែពេល userName ប្តូរប៉ុណ្ណោះ ធ្វើឲ្យ App React Native ដើររលូនលើទូរស័ព្ទ Android តម្លៃថោក!",
        "subtitle": "Selective Re-render: ប្តូរតែ Field ណា Re-render តែ Component នោះ — រលូនលើ Android ថោក!",
    },
    {
        "id": "04c_zu_combo",
        "voice": "tena",
        "chapter_idx": 4,
        "chapter_label": "05 React Native Zustand",
        "visual": "doc_zustand_dossier",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "doc_resolve",
        "tts_text": "រូបមន្តស្តង់ដារមាសរបស់ React Native សម័យថ្មី៖ ទុក ហ្សូតាន់ សម្រាប់ Client App State ហើយផ្គូផ្គងជាមួយ TanStack Query សម្រាប់ទាញ និង Cache ទិន្នន័យ API ធានាស្អាតដាច់!",
        "subtitle": "Golden Combo: Zustand (App State) + TanStack Query (API Cache & Retry)!",
    },

    # ───────────────────────── SCENE 07: CH 5 — NATIVE VIEWMODEL / @OBSERVABLE ─────────────────────────
    {
        "id": "05a_vm_android",
        "voice": "pu_nouy",
        "chapter_idx": 5,
        "chapter_label": "06 Native ViewModel",
        "visual": "doc_viewmodel_dossier",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "សំណុំរឿងទីបួន៖ Native ViewModel! ធ្លាប់ឆ្ងល់ទេ ហេតុអ្វីអ្នកសរសេរ Native មិនសូវឈ្លោះគ្នារឿង State Management? លើ Android Kotlin Google បង្កើត Jetpack ViewModel ភ្ជាប់ StateFlow មកឲ្យស្រាប់ រក្សាទិន្នន័យមិនបាត់ទោះបង្វិលអេក្រង់!",
        "subtitle": "Android Native: Jetpack ViewModel + StateFlow (Official Google Lifecycle-Aware)!",
    },
    {
        "id": "05b_vm_ios",
        "voice": "tena",
        "chapter_idx": 5,
        "chapter_label": "06 Native ViewModel",
        "visual": "doc_viewmodel_dossier",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ចំណែកលើ iOS SwiftUI Apple បញ្ចេញ Macro ថ្មី @Observable ដែលតាមដានតែ Property ណាដែល View ប្រើពិតប្រាកដ កាត់បន្ថយ Boilerplate @Published ចាស់ៗអស់រលីង!",
        "subtitle": "iOS Native: SwiftUI @Observable Macro — តាមដានតែ Property ដែល View ប្រើពិត!",
    },
    {
        "id": "05c_vm_lesson",
        "voice": "pu_nouy",
        "chapter_idx": 5,
        "chapter_label": "06 Native ViewModel",
        "visual": "doc_viewmodel_dossier",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "doc_resolve",
        "tts_text": "មេរៀនដ៏ធំ៖ មិនថាអ្នកប្រើ ប្លុក, Riverpod, ហ្សូតាន់ ឬ ViewModel ទេ — បេះដូងរបស់វាដូចគ្នាទាំងអស់ គឺបំបែក Business Logic ចេញពី UI និងបញ្ជូន State តាមទិសដៅតែមួយ!",
        "subtitle": "បេះដូងដូចគ្នាទាំង 4: បំបែក Logic ចេញពី UI + Unidirectional Data Flow!",
    },

    # ───────────────────────── SCENE 08: CH 6 — 4-WAY DOCUMENTARY SCORECARD MATRIX ─────────────────────────
    {
        "id": "06a_mat_bloc",
        "voice": "tena",
        "chapter_idx": 6,
        "chapter_label": "07 4-Way Scorecard",
        "visual": "doc_4way_matrix",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "តោះ មើលតារាងពិន្ទុប្រៀបធៀបទាំងបួន! ទីមួយ ប្លុក និង Cubit៖ ពិន្ទុខ្ពស់ដាច់ខាងការងារធនាគារ និងក្រុមធំនៅកម្ពុជា ប៉ុន្តែត្រូវការពេលរៀន និងសរសេរកូដរៀងច្រើនបន្តិច!",
        "subtitle": "BLoC / Cubit: Cambodia Bank Jobs 95% • Team Scale 95% • Coding Speed 70%",
    },
    {
        "id": "06b_mat_rp",
        "voice": "pu_nouy",
        "chapter_idx": 6,
        "chapter_label": "07 4-Way Scorecard",
        "visual": "doc_4way_matrix",
        "focus_slot": 1,
        "gap_before": 0.25,
        "sfx": "meter_tick",
        "tts_text": "ទីពីរ Riverpod៖ ឈ្នះដាច់ខាងល្បឿនសរសេរ Async API និងភាពទំនើបសម្រាប់ Startup និង Portfolio Project ប៉ុន្តែត្រូវការវិន័យរៀបចំកូដល្អ!",
        "subtitle": "Riverpod: Coding Speed 92% • Async API 96% • Startup Fit 95%",
    },
    {
        "id": "06c_mat_zu",
        "voice": "tena",
        "chapter_idx": 6,
        "chapter_label": "07 4-Way Scorecard",
        "visual": "doc_4way_matrix",
        "focus_slot": 2,
        "gap_before": 0.25,
        "sfx": "meter_tick",
        "tts_text": "ទីបី ហ្សូតាន់ បូក TanStack Query៖ ស្រួលរៀនលឿនបំផុត ល្បឿនកូដកំពូល ជាជម្រើសលេខមួយសម្រាប់ React Native ឆ្នាំនេះ!",
        "subtitle": "Zustand + Query: Easy Learning 96% • Coding Speed 95% • RN Default 95%",
    },
    {
        "id": "06d_mat_vm",
        "voice": "pu_nouy",
        "chapter_idx": 6,
        "chapter_label": "07 4-Way Scorecard",
        "visual": "doc_4way_matrix",
        "focus_slot": 3,
        "gap_before": 0.25,
        "sfx": "doc_resolve",
        "tts_text": "និងទីបួន Native ViewModel និង @Observable៖ ស្តង់ដារផ្លូវការពី Google និង Apple Zero Dependencies និងស្ថេរភាពរយភាគរយ!",
        "subtitle": "Native ViewModel / @Observable: Official Support 100% • Stability 98%!",
    },

    # ───────────────────────── SCENE 09: CH 7 — 3 DEADLY JUNIOR MISTAKES ─────────────────────────
    {
        "id": "07a_mis_over",
        "voice": "pu_nouy",
        "chapter_idx": 7,
        "chapter_label": "08 3 Deadly Mistakes",
        "visual": "doc_3_deadly_mistakes",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "alert_ping",
        "tts_text": "ប្រយ័ត្នកំហុសធំទាំងបីដែល Junior តែងធ្លាក់ចូល! កំហុសទីមួយ៖ Over-Engineering! App មានតែបីអេក្រង់ តែបង្កើត ប្លុក សែសិប File និង Clean Architecture ប្រាំជាន់ រហូតឈឺក្បាលបោះបង់ចោល!",
        "subtitle": "Mistake #1: Over-Engineering — App 3 Screens តែបង្កើត 40 BLoC Files!",
    },
    {
        "id": "07b_mis_god",
        "voice": "tena",
        "chapter_idx": 7,
        "chapter_label": "08 3 Deadly Mistakes",
        "visual": "doc_3_deadly_mistakes",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "alert_ping",
        "tts_text": "កំហុសទីពីរ៖ ញាត់គ្រប់យ៉ាងចូល Global Store តែមួយ! ទាំងប៊ូតុង Checkbox, ព័ត៌មាន User, និងទិន្នន័យ API លាយច្របល់គ្នា ប្តូរតែមួយកន្លែង Rebuild ពេញ App ឡើង Lag!",
        "subtitle": "Mistake #2: ញាត់គ្រប់យ៉ាងចូល God-Store តែមួយ → ប្តូរ 1 កន្លែង Rebuild ពេញ App!",
    },
    {
        "id": "07c_mis_hop",
        "voice": "pu_nouy",
        "chapter_idx": 7,
        "chapter_label": "08 3 Deadly Mistakes",
        "visual": "doc_3_deadly_mistakes",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "alert_ping",
        "tts_text": "និងកំហុសទីបី៖ ដូរ Library រៀងរាល់ថ្ងៃចន្ទ! សប្តាហ៍នេះរៀន GetX សប្តាហ៍ក្រោយដូរទៅ Riverpod ហើយបន្ទាប់ដូរទៅ ប្លុក — ចុងក្រោយអត់ចេះមួយណាឲ្យច្បាស់សោះ!",
        "subtitle": "Mistake #3: ដូរ Library រាល់សប្តាហ៍ — រៀន 1 ឲ្យច្បាស់ដល់ឫសល្អជាងស្គាល់ 5 លំៗ!",
    },

    # ───────────────────────── SCENE 10: CH 8 — 10-SECOND DECISION RULE ─────────────────────────
    {
        "id": "08a_dec_flutter",
        "voice": "tena",
        "chapter_idx": 8,
        "chapter_label": "09 10-Sec Decision Rule",
        "visual": "doc_decision_tree",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "នេះគឺជារូបមន្តសម្រេចចិត្តក្នុងដប់វិនាទី ឈប់ស្មានទៀត! បើអ្នករៀន Flutter ដើម្បីដាក់ការងារធនាគារ ឬក្រុមហ៊ុនធំនៅភ្នំពេញ៖ រៀន ប្លុក និង Cubit មុនគេ! បើធ្វើ Startup ឬ Portfolio លឿន៖ ប្រើ Riverpod!",
        "subtitle": "Flutter: Bank/Enterprise Job → BLoC / Cubit | Startup / Fast Portfolio → Riverpod!",
    },
    {
        "id": "08b_dec_rn",
        "voice": "pu_nouy",
        "chapter_idx": 8,
        "chapter_label": "09 10-Sec Decision Rule",
        "visual": "doc_decision_tree",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "បើអ្នកសរសេរ React Native៖ ឈប់ពិបាកគិត! ចាប់យក ហ្សូតាន់ សម្រាប់ App State និង TanStack Query សម្រាប់ API — គូនេះគ្របដណ្តប់កៅសិបប្រាំភាគរយនៃគម្រោងពិតហើយ!",
        "subtitle": "React Native: Zustand (App State) + TanStack Query (Server State) = 95% Ready!",
    },
    {
        "id": "08c_dec_native",
        "voice": "tena",
        "chapter_idx": 8,
        "chapter_label": "09 10-Sec Decision Rule",
        "visual": "doc_decision_tree",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "doc_resolve",
        "tts_text": "ហើយបើអ្នកសរសេរ Native៖ ប្រើ Jetpack ViewModel + StateFlow សម្រាប់ Android និង SwiftUI @Observable សម្រាប់ iOS តាមស្តង់ដារផ្លូវការតែម្តង!",
        "subtitle": "Native: Android Jetpack ViewModel + StateFlow | iOS SwiftUI @Observable!",
    },

    # ───────────────────────── SCENE 11: PAUSE & SCREENSHOT — 5 TIMELESS LAWS ─────────────────────────
    {
        "id": "09a_law_1",
        "voice": "pu_nouy",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden Laws",
        "visual": "doc_5_golden_rules",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "dossier_flip",
        "tts_text": "ឈប់វីដេអូហើយ Screenshot ច្បាប់មាសទាំងប្រាំនេះទុក! ទីមួយ៖ ទុក Local UI State នៅក្នុង Widget ដោយ setState ឬ useState កុំរុញចូល Global Store!",
        "subtitle": "01. Local UI State (Tabs, Toggles) → ទុកក្នុង Widget ផ្ទាល់ កុំរុញចូល Global Store!",
    },
    {
        "id": "09b_law_2",
        "voice": "tena",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden Laws",
        "visual": "doc_5_golden_rules",
        "focus_slot": 1,
        "gap_before": 0.25,
        "sfx": "meter_tick",
        "tts_text": "ទីពីរ៖ បំបែក Business Logic និងការហៅ API ចេញពី UI Screen ឲ្យដាច់ ដើម្បីងាយកែ និងសរសេរ Unit Tests!",
        "subtitle": "02. បំបែក Business Logic & API ចេញពី UI Screen ដើម្បីងាយ Test 100%!",
    },
    {
        "id": "09c_law_3",
        "voice": "pu_nouy",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden Laws",
        "visual": "doc_5_golden_rules",
        "focus_slot": 2,
        "gap_before": 0.25,
        "sfx": "meter_tick",
        "tts_text": "ទីបី៖ ប្រើ Selective Listen ឬ Selector ជានិច្ច ដើម្បី Rebuild តែផ្នែកតូចដែលផ្លាស់ប្តូរ មិនឲ្យ App ដើរ Lag!",
        "subtitle": "03. ប្រើ Selector / Selective Watch ជានិច្ច ដើម្បីកុំឲ្យ Rebuild ពេញអេក្រង់!",
    },
    {
        "id": "09d_law_4",
        "voice": "tena",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden Laws",
        "visual": "doc_5_golden_rules",
        "focus_slot": 3,
        "gap_before": 0.25,
        "sfx": "meter_tick",
        "tts_text": "ទីបួន៖ គ្រប់ Async State ត្រូវតែមានបួនស្ថានភាពច្បាស់លាស់៖ Loading, Data, Empty និង Error Retry!",
        "subtitle": "04. គ្រប់ API State ត្រូវគ្រប់ 4 ស្ថានភាព: Loading • Data • Empty • Error Retry!",
    },
    {
        "id": "09e_law_5",
        "voice": "pu_nouy",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden Laws",
        "visual": "doc_5_golden_rules",
        "focus_slot": 4,
        "gap_before": 0.25,
        "sfx": "doc_resolve",
        "tts_text": "និងទីប្រាំ៖ រើសយកមួយដែលត្រូវនឹង Stack របស់អ្នក ហើយសង់ App ពិតឲ្យចប់ — កុំដូរ Library តាម Trend រាល់សប្តាហ៍!",
        "subtitle": "05. រើស 1 ឲ្យត្រូវ Stack ហើយ Ship App ពិតឲ្យចប់ — ឈប់ដូរ Library តាម Trend!",
    },

    # ───────────────────────── SCENE 12: OUTRO & NEXT-VIDEO VOTE ─────────────────────────
    {
        "id": "10a_cta_1",
        "voice": "tena",
        "chapter_idx": 10,
        "chapter_label": "11 Outro & Vote",
        "visual": "doc_outro_cta",
        "focus_slot": 0,
        "gap_before": 0.75,
        "sfx": "doc_resolve",
        "tts_text": "អរគុណសម្រាប់ការទស្សនា! Comment ប្រាប់ផង តើសព្វថ្ងៃអ្នកកំពុងប្រើ State Management មួយណា? ហើយបោះឆ្នោតវីដេអូក្រោយ៖ លេខ ១ ប្រើ AI Coding ដូច Cursor, Copilot ឬ Gemini កំពុងធ្វើឲ្យ Junior Dev ថយចុះមែនទេ? វិធីប្រើឲ្យឆ្លាតជាងមុន!",
        "subtitle": "Comment 1: AI Coding (Cursor / Copilot / Gemini) — វិធីប្រើឲ្យឆ្លាតជាងមុន!",
    },
    {
        "id": "10b_cta_2",
        "voice": "pu_nouy",
        "chapter_idx": 10,
        "chapter_label": "11 Outro & Vote",
        "visual": "doc_outro_cta",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "meter_tick",
        "tts_text": "ឬ លេខ ២ របៀបចាប់ និងជួសជុល Production Crash ពិតៗដោយប្រើ Firebase Crashlytics និង Sentry! កុំភ្លេច Like, Share និង Subscribe ជួបគ្នាវីដេអូក្រោយ!",
        "subtitle": "Comment 2: ចាប់ & ជួសជុល Production Crash ពិតៗ (Crashlytics & Sentry)!",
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
        return Path(snapshot_download(repo_id=repo_id, local_files_only=False))


def prepare_reference_voices() -> Dict[str, Path]:
    refs: Dict[str, Path] = {}
    for key, src_path in VOICE_SAMPLES.items():
        if not src_path.exists():
            raise FileNotFoundError(f"Voice sample not found: {src_path}")
        out_ref = REF_MONO_PATHS[key]
        out_ref.parent.mkdir(parents=True, exist_ok=True)
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src_path), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
            "-af", "highpass=f=75,loudnorm=I=-18:TP=-1.5:LRA=9",
            str(out_ref),
        ])
        print(f"[VOICE] Prepared {key} ({src_path.name}) reference -> {out_ref}")
        refs[key] = out_ref
    return refs


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012) -> np.ndarray:
    if wav.size == 0:
        return wav
    env = uniform_filter1d(np.abs(wav), size=max(1, int(sr * 0.025)))
    idx = np.where(env > thresh)[0]
    if idx.size == 0:
        return wav
    s0 = max(0, int(idx[0]) - int(sr * 0.035))
    s1 = min(len(wav), int(idx[-1]) + int(sr * 0.075))
    return wav[s0:s1]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-10))
    if rms < 1e-5:
        return wav
    return np.clip(wav * min(4.0, target_rms / rms), -0.94, 0.94)


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]

    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning 'tena_male.wav' + 'pu_nouy_male.wav' ({len(pending)} cues)...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            vkey = str(cue.get("voice", "tena"))
            ref_path = ref_paths[vkey]
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] Synthesizing {cid} ({vkey})...")
            chunks: List[np.ndarray] = []
            sr = TARGET_SAMPLE_RATE
            for res in model.generate(
                text=str(cue["tts_text"]),
                ref_audio=str(ref_path),
                cfg_value=2.0,
                inference_timesteps=10,
            ):
                audio_chunk = np.asarray(res.audio, dtype=np.float32).squeeze()
                if audio_chunk.ndim > 1:
                    audio_chunk = audio_chunk.mean(axis=-1)
                chunks.append(audio_chunk)
                sr = int(getattr(res, "sample_rate", TARGET_SAMPLE_RATE))
            wav = np.concatenate(chunks) if chunks else np.zeros(int(sr * 1.0), dtype=np.float32)
            wav = normalize_segment(trim_silence(wav, sr))
            if sr != TARGET_SAMPLE_RATE:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                    tmp_p = Path(tf.name)
                sf.write(str(tmp_p), wav, sr)
                subprocess.check_call([
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(tmp_p), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE), str(out_p),
                ])
                tmp_p.unlink(missing_ok=True)
                wav, sr = sf.read(str(out_p), dtype="float32")
            else:
                sf.write(str(out_p), wav, TARGET_SAMPLE_RATE)
            print(f"    -> {cid} [{vkey}]: {len(wav) / TARGET_SAMPLE_RATE:.2f}s saved")

    for cue in CUES:
        cid = str(cue["id"])
        wav, sr = sf.read(str(SEGMENTS_DIR / f"{cid}.wav"), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=-1)
        results[cid] = (wav, int(sr))
    return results


# ───────────────────────── MODERN TECH-DOCUMENTARY LO-FI PULSE SONG + SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_doc_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Sleek modern documentary Foley & subtle cinematic UI audio cues."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "doc_pulse":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        sub = 0.36 * np.sin(2 * np.pi * (95 * np.exp(-t * 9) + 52) * t) * np.exp(-t * 7.5)
        shimmer = 0.14 * np.sin(2 * np.pi * 440.0 * t) * np.exp(-t * 10.0)
        return (sub + shimmer) * _env(n, 0.008, 0.14, sr)
    if kind == "dossier_flip":
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        band = uniform_filter1d(noise, size=6) - uniform_filter1d(noise, size=36)
        tone = 0.14 * np.sin(2 * np.pi * np.linspace(380, 660, n) * t)
        return (0.34 * band + tone) * _env(n, 0.02, 0.12, sr)
    if kind == "meter_tick":
        n = int(0.18 * sr)
        t = np.linspace(0, 0.18, n, dtype=np.float32)
        ping = 0.26 * np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 18.0)
        return ping * _env(n, 0.003, 0.05, sr)
    if kind == "alert_ping":
        n = int(0.34 * sr)
        t = np.linspace(0, 0.34, n, dtype=np.float32)
        s1 = 0.22 * np.sin(2 * np.pi * 392.0 * t) * np.exp(-t * 12.0)
        s2 = 0.24 * np.sin(2 * np.pi * 293.66 * np.maximum(0.0, t - 0.08)) * np.exp(-np.maximum(0.0, t - 0.08) * 10.0) * (t >= 0.08)
        return (s1 + s2) * _env(n, 0.004, 0.10, sr)
    # doc_resolve
    n = int(0.85 * sr)
    t = np.linspace(0, 0.85, n, dtype=np.float32)
    chord = (
        0.16 * np.sin(2 * np.pi * 220.00 * t)
        + 0.14 * np.sin(2 * np.pi * 261.63 * t)
        + 0.15 * np.sin(2 * np.pi * 329.63 * t)
        + 0.12 * np.sin(2 * np.pi * 440.00 * t)
    ) * np.exp(-t * 2.8)
    return chord * _env(n, 0.04, 0.35, sr)


def synth_documentary_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    Sleek Modern Tech-Documentary Lo-Fi Pulse Song (106 BPM, A Minor -> Fmaj7 -> Cmaj7 -> G6):
    - Warm cinematic electric piano & analog synth pad (Vox / Johnny Harris / Fern documentary vibe!)
    - Subtle 16th-note documentary synth pulse arpeggio (keeps intelligent forward momentum!)
    - Expressive 8-bar melodic Rhodes / glass-marimba documentary motif
    - Deep velvety sub-warm bassline + crisp minimal documentary tick/rimshot/kick groove
    - Normalized to 0.19 RMS so background music is unmistakably audible & classy under voice!
    """
    print(f"[BGM] Synthesizing Modern Tech-Documentary Song ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 106.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Intelligent cinematic progression: Am9 -> Fmaj7 -> Cmaj7 -> G6
    chords = [
        (220.00, 261.63, 329.63, 392.00),
        (174.61, 220.00, 261.63, 329.63),
        (261.63, 329.63, 392.00, 493.88),
        (196.00, 246.94, 293.66, 329.63),
    ]
    bass_notes = [110.00, 87.31, 130.81, 98.00]
    # 8-bar expressive documentary melody (A section bars 0-3, B lift bars 4-7)
    melodies = [
        [(0.0, 523.25), (1.0, 493.88), (1.5, 440.00), (2.5, 392.00), (3.25, 440.00)],
        [(0.0, 440.00), (0.75, 523.25), (1.5, 659.25), (2.75, 523.25)],
        [(0.0, 659.25), (1.0, 587.33), (2.0, 523.25), (3.0, 493.88)],
        [(0.0, 587.33), (1.0, 493.88), (2.0, 440.00), (3.0, 392.00)],
        [(0.0, 659.25), (0.75, 783.99), (1.5, 659.25), (2.5, 587.33), (3.25, 523.25)],
        [(0.0, 523.25), (1.0, 659.25), (2.0, 587.33), (3.0, 523.25)],
        [(0.0, 783.99), (1.0, 659.25), (2.0, 587.33), (3.0, 523.25)],
        [(0.0, 587.33), (1.0, 523.25), (2.0, 493.88), (3.0, 440.00)],
    ]

    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(909)

    # Minimal sleek documentary percussion one-shots
    kn = int(0.18 * sr)
    kt = np.linspace(0, 0.18, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (96 * np.exp(-kt * 22) + 44) * kt) * np.exp(-kt * 14)

    rn = int(0.06 * sr)
    rt = np.linspace(0, 0.06, rn, dtype=np.float32)
    rim = (0.14 * np.sin(2 * np.pi * 840 * rt) + 0.07 * (rng.standard_normal(rn).astype(np.float32))) * np.exp(-rt * 48)

    tn = int(0.032 * sr)
    tt = np.linspace(0, 0.032, tn, dtype=np.float32)
    tick = 0.048 * (rng.standard_normal(tn).astype(np.float32) - uniform_filter1d(rng.standard_normal(tn).astype(np.float32), size=4)) * np.exp(-tt * 75)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Lush warm documentary analog pad + electric Rhodes sustain
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.06, 0.22, sr)
        for j, freq in enumerate(chord):
            vib = 1.0 + 0.0018 * np.sin(2 * np.pi * 2.2 * t + j)
            tone = 0.095 * np.sin(2 * np.pi * freq * vib * t) + 0.030 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.1)
            pan = 0.34 + 0.32 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Modern documentary 8th-note muted synth pulse (subtle forward momentum!)
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.24 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)]
            pulse = (0.055 * np.sin(2 * np.pi * pf * tp) + 0.018 * np.sin(2 * np.pi * pf * 2.0 * tp)) * np.exp(-tp * 11.0) * _env(pl, 0.005, 0.04, sr)
            pan_p = 0.40 if step_i % 2 == 0 else 0.60
            bgm[p0 : p0 + pl, 0] += pulse * (1.0 - pan_p)
            bgm[p0 : p0 + pl, 1] += pulse * pan_p

        # 3. Deep warm documentary bassline
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.5, 1.125)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.95 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.2) * _env(bl, 0.012, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Expressive Rhodes / glass-bell documentary melody hook
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.75 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (
                0.095 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 3.8)
                + 0.028 * np.sin(2 * np.pi * mf * 3.0 * tm) * np.exp(-tm * 14.0)
            ) * _env(ml, 0.006, 0.10, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.45
            bgm[ms0 : ms0 + ml, 1] += mel * 0.55

        # 5. Sleek documentary clockwork beat (deep kick on 0 & 2.5, soft rim on 1 & 3, subtle 8th ticks)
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
                bgm[rs0 : rs0 + rl, 0] += rim[:rl] * 0.85
                bgm[rs0 : rs0 + rl, 1] += rim[:rl] * 1.15
        for t_i in range(8):
            ts0 = b0 + int(round((t_i * 0.5) * beat * sr))
            tl = min(n - ts0, tn)
            if tl > 0:
                g = 0.70 if t_i % 2 == 0 else 0.40
                bgm[ts0 : ts0 + tl, 0] += tick[:tl] * g * 1.1
                bgm[ts0 : ts0 + tl, 1] += tick[:tl] * g * 0.9

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm = bgm * (0.19 / rms)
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
            "voice": str(cue.get("voice", "tena")),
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

        sfx = make_doc_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_documentary_song(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.20 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.45 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.55, 1.0).astype(np.float32)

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
            tl.append({"focus_slot": int(c["focus_slot"]), "local_start": ls, "local_end": le, "cue_id": c["id"]})
        sc["focus_timeline"] = tl

    report = {
        "topic": "Topic 9 — Stop Guessing State Management: Bloc vs Riverpod vs Zustand vs ViewModel",
        "voice_samples": {k: str(v.relative_to(ROOT_DIR)) for k, v in VOICE_SAMPLES.items()},
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines: List[str] = []
    for idx, item in enumerate(placed, start=1):
        srt_lines.append(f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['subtitle']}\n")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    m_wav, _ = sf.read(str(MASTER_AUDIO_PATH), dtype="float32")
    m_mono = m_wav.mean(axis=1)
    speech_mask = vo_env > 0.015
    pause_mask = (vo_env < 0.002) & (np.arange(len(m_mono)) > TARGET_SAMPLE_RATE * 2) & (np.arange(len(m_mono)) < len(m_mono) - TARGET_SAMPLE_RATE * 3)
    s_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[speech_mask] ** 2) + 1e-12)))
    p_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[pause_mask] ** 2) + 1e-12))) if pause_mask.any() else -99.0
    print(f"[DONE] Master audio: {MASTER_AUDIO_PATH} ({total_sec:.2f}s / {int(total_sec // 60)}:{int(total_sec % 60):02d})")
    print(f"[AUDIO CHECK] Speech+Song RMS: {s_db:.1f} dBFS | Pause Song-only RMS: {p_db:.1f} dBFS")
    print(f"[DONE] Timings: {TIMING_REPORT_PATH} ({len(scenes)} scenes, {len(placed)} cues) | SRT: {SRT_PATH}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_master_audio(force_tts=args.force_tts)


if __name__ == "__main__":
    main()

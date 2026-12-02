"""
YouTube Topic 10 — Cue-Exact Khmer VO (sdach_game_male.wav) + 3D Mystery-Tech Documentary Synth Song
+ Cinematic 3D Diorama Foley SFX (-16 LUFS)
Topic: AI Coding (Cursor / Copilot / Gemini) កំពុងធ្វើឲ្យ Junior Mobile Dev ថយចុះមែនទេ?! វិធីប្រើឲ្យឆ្លាត 10X!
Skill applied: https://vidraft-ai.com/skills/vidraft-3d-mannequin-documentary-video-engine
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

VOICE_SAMPLE_PATH = ROOT_DIR / "assets/voices/fun/sdach_game_male.wav"
REF_MONO_PATH = OUT_DIR / "ref_sdach_game_male_mono.wav"

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 35 cue-exact Khmer narration lines across 12 3D Mannequin Documentary scenes!
# Every single holographic card, warning, pro habit, and checklist law locks 1-to-1 to `focus_slot`.
CUES: List[Dict[str, object]] = [
    # ───────────────────────── SCENE 01: COLD OPEN — 45 SECONDS VS 5 SECONDS ─────────────────────────
    {
        "id": "00a_cold_fast",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "m3d_cold_open",
        "focus_slot": 0,
        "gap_before": 0.40,
        "sfx": "holo_boot",
        "tts_text": "សួស្តីអ្នកទាំងអស់គ្នា! សម័យនេះ Junior Mobile Dev អាចសង់អេក្រង់ Flutter ឬ React Native ពេញមួយក្នុងត្រឹមសែសិបប្រាំវិនាទី ដោយប្រើ Cursor, Copilot ឬ Gemini — ចុច Tab, Tab ហើយ Accept All ឡើងរលូនដូចវេទមន្ត!",
        "subtitle": "សង់ 1 Screen ក្នុង 45 វិនាទីដោយ Cursor / Copilot / Gemini — Tab, Tab, Accept All!",
    },
    {
        "id": "00b_cold_freeze",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "m3d_cold_open",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "ai_glitch",
        "tts_text": "ប៉ុន្តែ! ស្អែកឡើងចូលបន្ទប់ Interview ពេល Senior បិទ Wi-Fi ហើយសួរថា ហេតុអ្វីកូដបន្ទាត់ទីដប់បួននេះធ្វើឲ្យ Memory Leak? ស្រាប់តែស្ងាត់ជ្រងំ គាំងខួរក្បាលឆ្លើយមិនចេញសូម្បីមួយម៉ាត់!",
        "subtitle": "ពេល Interview បិទ Wi-Fi សួរ 'ហេតុអ្វីបន្ទាត់ទី 14 នេះ Leak Memory?' → គាំងស្ងាត់ជ្រងំ!",
    },

    # ───────────────────────── SCENE 02: 3D MANNEQUIN DOCUMENTARY TITLE ─────────────────────────
    {
        "id": "00c_title_main",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "m3d_title_diorama",
        "focus_slot": 0,
        "gap_before": 0.45,
        "sfx": "diorama_whoosh",
        "tts_text": "សូមស្វាគមន៍មកកាន់ឯកសារ 3D Mannequin Documentary ភាគបញ្ចប់! តើ AI Coding កំពុងធ្វើឲ្យ Junior Mobile Dev ថយចុះសមត្ថភាពពិតមែនទេ? ហើយតើត្រូវប្រើវាបែបណា ដើម្បីក្លាយជា Dev ឆ្លាតជាងមុនដប់ដង?",
        "subtitle": "AI Coding (Cursor / Copilot / Gemini) ធ្វើឲ្យ Junior ថយចុះមែនទេ?! វិធីប្រើឲ្យឆ្លាត 10X!",
    },
    {
        "id": "00d_title_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open",
        "visual": "m3d_title_diorama",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "វីដេអូនេះនឹងបកអាក្រាតអន្ទាក់ទាំងបីរបស់ Vibe Coding និងបង្ហាញក្បួនប្រើ AI ដូច Senior Developer ទាំងលើ Flutter, React Native, iOS និង Android! តោះ ចាប់ផ្តើម!",
        "subtitle": "អន្ទាក់ទាំង 3 នៃ Vibe Coding + ក្បួនប្រើ AI ដូច Senior Dev គ្រប់ Stack!",
    },

    # ───────────────────────── SCENE 03: CH 1 — THE ILLUSION OF SPEED ─────────────────────────
    {
        "id": "01a_speed_illusion",
        "chapter_idx": 1,
        "chapter_label": "02 Illusion of Speed",
        "visual": "m3d_illusion_speed",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "ជំពូកទីមួយ៖ អន្ទាក់នៃល្បឿនក្លែងក្លាយ! ពេល AI សរសេរកូដបីរយបន្ទាត់ឲ្យអ្នកក្នុងត្រឹមបីវិនាទី ខួរក្បាលយើងមានអារម្មណ៍ថា យើងកំពុងរៀនលឿន និងពូកែខ្លាំងណាស់!",
        "subtitle": "AI សរសេរ 300 បន្ទាត់ក្នុង 3 វិនាទី → មានអារម្មណ៍ដូច Senior Dev ភ្លាម!",
    },
    {
        "id": "01b_loop_hell",
        "chapter_idx": 1,
        "chapter_label": "02 Illusion of Speed",
        "visual": "m3d_illusion_speed",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "ai_glitch",
        "tts_text": "តែពេល App ចាប់ផ្តើមធំ ហើយលោត Bug ស្មុគស្មាញមួយ — អ្នកចំណាយពេលប្រាំមួយម៉ោងពេញ វាយប្រាប់ AI ថា please fix error, still error, fix again វិលវល់ជារង្វង់ ព្រោះអ្នកមិនយល់កូដដែល AI សរសេរផង!",
        "subtitle": "លោត Bug 1 ភ្លាម → ចំណាយ 6 ម៉ោងវាយ 'please fix error' វិលវល់ព្រោះអត់យល់កូដ!",
    },
    {
        "id": "01c_speed_truth",
        "chapter_idx": 1,
        "chapter_label": "02 Illusion of Speed",
        "visual": "m3d_illusion_speed",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ការពិតគឺ៖ ការសរសេរកូដមានត្រឹមម្ភៃភាគរយនៃការងារ Mobile Dev ទេ — ប៉ែតសិបភាគរយទៀត គឺការអានកូដ រចនាប្លង់ និងដោះស្រាយ Bug ពិតប្រាកដ!",
        "subtitle": "ការពិត: វាយកូដមានតែ 20% — 80% ទៀតគឺ អានកូដ, Architecture & Debugging!",
    },

    # ───────────────────────── SCENE 04: CH 2 — DANGER #1: DEBUGGING ATROPHY ─────────────────────────
    {
        "id": "02a_d1_paste",
        "chapter_idx": 2,
        "chapter_label": "03 Danger #1: Brain Atrophy",
        "visual": "m3d_trap1_brain_atrophy",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "គ្រោះថ្នាក់ទីមួយ៖ សាច់ដុំខួរក្បាល Debugging ត្រូវចុះខ្សោយ! រាល់ពេលលោតអក្សរក្រហមក្នុង Terminal Junior ភាគច្រើនមិនអានសូម្បីមួយបន្ទាត់ កូពីទាំងដុលបោះចូល AI ឲ្យជួសជុលភ្លាម!",
        "subtitle": "Danger #1: លោត Error ក្រហមភ្លាម Copy បោះចូល AI ទាំងមិនអាន Stack Trace មួយបន្ទាត់!",
    },
    {
        "id": "02b_d1_mental",
        "chapter_idx": 2,
        "chapter_label": "03 Danger #1: Brain Atrophy",
        "visual": "m3d_trap1_brain_atrophy",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "ai_glitch",
        "tts_text": "ផលវិបាកគឺ ក្រោយរៀនមួយឆ្នាំ អ្នកនៅតែមិនយល់ថា Widget Lifecycle ដើរយ៉ាងម៉េច ហេតុអ្វី Async Await ជាប់គាំង ឬហេតុអ្វីរូបភាពពេញ RAM ធ្វើឲ្យ App បិទខ្លួនឯង!",
        "subtitle": "រៀន 1 ឆ្នាំនៅតែអត់យល់ Widget Lifecycle, Async/Await & Memory Leaks!",
    },
    {
        "id": "02c_d1_fix",
        "chapter_idx": 2,
        "chapter_label": "03 Danger #1: Brain Atrophy",
        "visual": "m3d_trap1_brain_atrophy",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ច្បាប់ដប់នាទី៖ ពេលជួប Error ត្រូវអាន Stack Trace ហើយសាកល្បងរកមូលហេតុដោយខ្លួនឯងយ៉ាងតិចដប់នាទីសិន មុននឹងសួរ AI — ការខំគិតដប់នាទីហ្នឹងហើយដែលបង្កើតសមត្ថភាពពិត!",
        "subtitle": "Rule 10 នាទី: អាន Stack Trace & គិតរកមូលហេតុខ្លួនឯង 10 នាទីសិន មុនសួរ AI!",
    },

    # ───────────────────────── SCENE 05: CH 3 — DANGER #2: SILENT BUGS & SECURITY ─────────────────────────
    {
        "id": "03a_d2_hallucinate",
        "chapter_idx": 3,
        "chapter_label": "04 Danger #2: Silent Bugs",
        "visual": "m3d_trap2_hallucinated_deps",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "គ្រោះថ្នាក់ទីពីរ៖ កូដចាស់ ហួសសម័យ និងកំហុសសុវត្ថិភាពស្ងាត់ៗ! AI តែងសរសេរ Package ចាស់ៗ ឬវិធីដែល Deprecated លើ Flutter និង React Native ជំនាន់ថ្មីដោយទំនុកចិត្តខ្ពស់ណាស់!",
        "subtitle": "Danger #2: AI សរសេរ Deprecated APIs & Package ចាស់ៗដោយទំនុកចិត្តខ្ពស់!",
    },
    {
        "id": "03b_d2_security",
        "chapter_idx": 3,
        "chapter_label": "04 Danger #2: Silent Bugs",
        "visual": "m3d_trap2_hallucinated_deps",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "ai_glitch",
        "tts_text": "ធ្ងន់ធ្ងរជាងនេះ៖ AI ឧស្សាហ៍ដាក់ Secret API Key ត្រង់ៗក្នុងកូដ Mobile រក្សា Token ក្នុង SharedPreferences ធម្មតាអត់ Encrypt ឬសរសេរ Loop ធ្ងន់ៗធ្វើឲ្យទូរស័ព្ទ Android តម្លៃមួយរយដុល្លារគាំង!",
        "subtitle": "ដាក់ API Key ត្រង់ៗក្នុង App • អត់ Encrypt Token • Loop ធ្ងន់ធ្វើឲ្យ Android $100 គាំង!",
    },
    {
        "id": "03c_d2_docs",
        "chapter_idx": 3,
        "chapter_label": "04 Danger #2: Silent Bugs",
        "visual": "m3d_trap2_hallucinated_deps",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ដំណោះស្រាយ៖ ផ្ទៀងផ្ទាត់ Package លើ pub.dev ឬ Official Docs ជានិច្ច ហើយកុំឲ្យ AI សម្រេចចិត្តរឿង Security ឬ Payment ជំនួសអ្នកដោយគ្មានការពិនិត្យដាច់ខាត!",
        "subtitle": "Fix: ផ្ទៀង Official Docs / pub.dev + ត្រួតពិនិត្យ Security & Payment ដោយខ្លួនឯង!",
    },

    # ───────────────────────── SCENE 06: CH 4 — DANGER #3: EXPOSED IN INTERVIEWS ─────────────────────────
    {
        "id": "04a_d3_spot",
        "chapter_idx": 4,
        "chapter_label": "05 Danger #3: Interview Trap",
        "visual": "m3d_trap3_interview_exposure",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "គ្រោះថ្នាក់ទីបី៖ បែកធ្លាយក្នុងត្រឹមប្រាំនាទីនៅពេលសម្ភាសន៍ការងារ! Tech Lead នៅភ្នំពេញបើកមើល GitHub ឃើញកូដស្អាតខ្លាំង តែពេលសួរផ្ទាល់មាត់ គេដឹងភ្លាមថាអ្នក Copy ពី AI ទាំងងងឹតងងុល!",
        "subtitle": "Danger #3: GitHub កូដស្អាតខ្លាំង តែសួរផ្ទាល់មាត់ 5 នាទី Tech Lead ដឹងភ្លាមថា Copy AI!",
    },
    {
        "id": "04b_d3_why",
        "chapter_idx": 4,
        "chapter_label": "05 Danger #3: Interview Trap",
        "visual": "m3d_trap3_interview_exposure",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "ai_glitch",
        "tts_text": "សំណួរងាយៗដែលសម្លាប់ Junior Copy-Paste៖ ហេតុអ្វីអ្នករើស ប្លុក ត្រង់នេះ? បើ API ដាច់តើ State ទៅជាយ៉ាងណា? សាកកែប៊ូតុងនេះបន្តិចមើល! បើអត់យល់កូដខ្លួនឯង ធ្លាក់ភ្លាម 100%!",
        "subtitle": "សំណួរសម្លាប់ Copy-Paste: 'ហេតុអ្វីរើស BLoC? បើ API ដាច់ម៉េច? សាកកែ Live មើល!'",
    },
    {
        "id": "04c_d3_value",
        "chapter_idx": 4,
        "chapter_label": "05 Danger #3: Interview Trap",
        "visual": "m3d_trap3_interview_exposure",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ចងចាំថា៖ ក្រុមហ៊ុនមិនជួលអ្នកមកចុច Copy-Paste ជំនួស ChatGPT ទេ — គេជួលអ្នកដើម្បីគិត រចនាប្រព័ន្ធ និងទទួលខុសត្រូវលើគុណភាពកូដដែលឡើងដល់ដៃអ្នកប្រើ!",
        "subtitle": "ក្រុមហ៊ុនជួលអ្នកឲ្យ គិត, Design & ទទួលខុសត្រូវកូដ — មិនមែនជួលមកចុច Copy-Paste ទេ!",
    },

    # ───────────────────────── SCENE 07: CH 5 — PRO HABIT #1: ARCHITECT FIRST ─────────────────────────
    {
        "id": "05a_h1_bad",
        "chapter_idx": 5,
        "chapter_label": "06 Pro Habit #1: Architect First",
        "visual": "m3d_rule1_architect_first",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "holo_boot",
        "tts_text": "ឥឡូវមករៀនវិធីប្រើ AI ឲ្យឆ្លាតជាងមុនដប់ដង! ទម្លាប់ប្រូទីមួយ៖ អ្នកជាស្ថាបត្យករ រីឯ AI ជាអ្នកជួយវាយកូដ! ឈប់វាយ Prompt ខ្លីៗគ្មានទិសដៅដូចជា make login screen ទៀត!",
        "subtitle": "Pro Habit #1: អ្នកជា Architect — AI ជាអ្នកជួយវាយកូដ! ឈប់ Prompt 'make login screen'!",
    },
    {
        "id": "05b_h1_spec",
        "chapter_idx": 5,
        "chapter_label": "06 Pro Habit #1: Architect First",
        "visual": "m3d_rule1_architect_first",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "មុនសួរ Cursor ឬ Gemini ត្រូវសរសេរ Spec បីចំណុចដោយខ្លួនឯងសិន៖ មួយ តើ Model ទិន្នន័យមានអ្វីខ្លះ? ពីរ តើត្រូវដាក់ក្នុង Folder Layer ណា? និងបី តើមាន Edge Case អ្វីខ្លះដូចជាដាច់អ៊ីនធឺណិត ឬលេខខុស?",
        "subtitle": "សរសេរ 3-Bullet Spec មុន Prompt: 1. Data Model • 2. Folder Layer • 3. Edge Cases!",
    },
    {
        "id": "05c_h1_result",
        "chapter_idx": 5,
        "chapter_label": "06 Pro Habit #1: Architect First",
        "visual": "m3d_rule1_architect_first",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ពេលអ្នកផ្តល់ប្លង់ច្បាស់លាស់បែបនេះ កូដដែល AI បង្កើតចេញមកស្អាតដូច Senior សរសេរ ហើយអ្នកក្តាប់ប្លង់ទាំងមូលក្នុងដៃបានរយភាគរយ!",
        "subtitle": "ផ្តល់ Spec ច្បាស់ → AI ចេញកូដស្អាតកម្រិត Senior + អ្នកក្តាប់ Architecture 100%!",
    },

    # ───────────────────────── SCENE 08: CH 6 — PRO HABIT #2: NO BLIND ACCEPT ─────────────────────────
    {
        "id": "06a_h2_diff",
        "chapter_idx": 6,
        "chapter_label": "07 Pro Habit #2: No Blind Accept",
        "visual": "m3d_rule2_explain_before_accept",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "ទម្លាប់ប្រូទីពីរ៖ ច្បាប់ហាមចុច Accept ទាំងបិទភ្នែក! រាល់ពេល AI បង្កើត Diff មក ត្រូវអានម្តងមួយបន្ទាត់ — បើបន្ទាត់ណាអ្នកមិនអាចពន្យល់ជាភាសាខ្មែរឲ្យមិត្តភក្តិស្តាប់យល់ទេ កុំទាន់ចុច Accept!",
        "subtitle": "Pro Habit #2: អាន Diff គ្រប់បន្ទាត់ — បើពន្យល់ជាខ្មែរមិនយល់ កុំទាន់ចុច Accept!",
    },
    {
        "id": "06b_h2_askwhy",
        "chapter_idx": 6,
        "chapter_label": "07 Pro Habit #2: No Blind Accept",
        "visual": "m3d_rule2_explain_before_accept",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "holo_boot",
        "tts_text": "ប្រើ Prompt មាសនេះសួរ AI វិញ៖ ពន្យល់ខ្ញុំផង ហេតុអ្វីអ្នកប្រើវិធីនេះ ហើយនឹងមានបញ្ហាអ្វីកើតឡើងបើខ្ញុំលុបបន្ទាត់នេះចោល? ភ្លាមៗ AI នឹងក្លាយជាគ្រូបង្រៀនផ្ទាល់ខ្លួនរបស់អ្នក!",
        "subtitle": "Prompt មាស: 'ពន្យល់ហេតុអ្វីប្រើវិធីនេះ & មានអ្វីខូចបើលុបបន្ទាត់នេះចោល?'",
    },
    {
        "id": "06c_h2_retain",
        "chapter_idx": 6,
        "chapter_label": "07 Pro Habit #2: No Blind Accept",
        "visual": "m3d_rule2_explain_before_accept",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ធ្វើបែបនេះតែបីខែ អ្នកនឹងរៀន Architecture និងវិធីដោះស្រាយបញ្ហាបានលឿនជាងការអង្គុយមើល Tutorial ធម្មតាដល់ទៅប្រាំដង!",
        "subtitle": "អនុវត្តតែ 3 ខែ → ចំណេះដឹងកើនលឿនជាងមើល Tutorial ធម្មតា 5 ដង!",
    },

    # ───────────────────────── SCENE 09: CH 7 — PRO HABIT #3: AI AS STRICT REVIEWER & TESTER ─────────────────────────
    {
        "id": "07a_h3_review",
        "chapter_idx": 7,
        "chapter_label": "08 Pro Habit #3: AI Reviewer & Tests",
        "visual": "m3d_rule3_ai_as_mentor",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "ទម្លាប់ប្រូទីបី ដែល Senior ចូលចិត្តប្រើបំផុត៖ ប្រើ AI ធ្វើជា Strict Code Reviewer! សរសេរកូដដោយខ្លួនឯងសិន រួចឲ្យ AI ជួយរកកំហុស Memory Leak, Race Condition និងបញ្ហាអក្សរខ្មែរ!",
        "subtitle": "Pro Habit #3: សរសេរកូដខ្លួនឯងសិន → ឲ្យ AI ធ្វើ Strict Code Reviewer រក Memory Leak!",
    },
    {
        "id": "07b_h3_tests",
        "chapter_idx": 7,
        "chapter_label": "08 Pro Habit #3: AI Reviewer & Tests",
        "visual": "m3d_rule3_ai_as_mentor",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "holo_boot",
        "tts_text": "និងប្រើ AI ជួយបង្កើត Unit Tests និង Edge Cases! ឧទាហរណ៍ ឲ្យវាបង្កើតតេស្តសម្រាប់ការគណនាលុយដុល្លារ និងរៀល ការដាច់សេវា 4G និងតម្លៃ Null — សន្សំពេលច្រើន ហើយកូដរឹងមាំ 100%!",
        "subtitle": "ប្រើ AI បង្កើត Unit Tests & Edge Cases (USD/KHR, Offline 4G, Null Safety)!",
    },
    {
        "id": "07c_h3_prompt",
        "chapter_idx": 7,
        "chapter_label": "08 Pro Habit #3: AI Reviewer & Tests",
        "visual": "m3d_rule3_ai_as_mentor",
        "focus_slot": 2,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "Prompt គំរូ៖ ដើរតួជា Senior Mobile Engineer ជួយពិនិត្យកូដខ្ញុំនេះ រកចំណុចខ្វះខាតបីកន្លែង និងសរសេរ Unit Test ប្រាំករណីឲ្យខ្ញុំ!",
        "subtitle": "Prompt: 'Act as a Senior Mobile Engineer — find 3 flaws & write 5 Unit Tests!'",
    },

    # ───────────────────────── SCENE 10: CH 8 — SIDE-BY-SIDE 3D COMPARISON ─────────────────────────
    {
        "id": "08a_cmp_vibe",
        "chapter_idx": 8,
        "chapter_label": "09 Blind Copy vs 10x Dev",
        "visual": "m3d_compare_vibe_vs_10x",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "ai_glitch",
        "tts_text": "ក្រឡេកមើលផ្លូវជីវិតពីរផ្សេងគ្នាក្នុងឆ្នាំ ២០២៧! Junior ទីមួយប្រើ AI ទាំងបិទខួរក្បាល៖ Copy-Paste មិនអាន ភ័យពេល Interview ហើយមិនអាចជួសជុល Bug ពិតលើ Production បានទេ!",
        "subtitle": "Blind AI Junior: Copy-Paste មិនអាន • ភ័យពេល Interview • ជាប់គាំងពេល Bug ពិត!",
    },
    {
        "id": "08b_cmp_10x",
        "chapter_idx": 8,
        "chapter_label": "09 Blind Copy vs 10x Dev",
        "visual": "m3d_compare_vibe_vs_10x",
        "focus_slot": 1,
        "gap_before": 0.30,
        "sfx": "check_chime",
        "tts_text": "ឯ Junior ទីពីរប្រើ AI ជាខួរក្បាលជំនួយ៖ គូរប្លង់ Spec មុន សួរពន្យល់គ្រប់បន្ទាត់ ឲ្យ AI ជួយ Review និងសរសេរ Test — គាត់ធ្វើការលឿនជាងគេ ហើយជាប់ការងារភ្លាមៗ!",
        "subtitle": "10x AI-Augmented Junior: គូរ Spec មុន • យល់គ្រប់បន្ទាត់ • AI Review & Tests → HIRED!",
    },

    # ───────────────────────── SCENE 11: PAUSE & SCREENSHOT — 5 GOLDEN AI LAWS ─────────────────────────
    {
        "id": "09a_law_1",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden AI Laws",
        "visual": "m3d_5_ai_laws",
        "focus_slot": 0,
        "gap_before": 0.85,
        "sfx": "diorama_whoosh",
        "tts_text": "ឈប់វីដេអូហើយ Screenshot ច្បាប់មាសប្រើ AI ទាំងប្រាំនេះទុក! ទីមួយ៖ ពេលជួប Error អាន Stack Trace និងគិតដោយខ្លួនឯងដប់នាទីសិន មុនសួរ AI!",
        "subtitle": "01. 10-Minute Rule: អាន Stack Trace & គិតខ្លួនឯង 10 នាទីសិន មុនសួរ AI!",
    },
    {
        "id": "09b_law_2",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden AI Laws",
        "visual": "m3d_5_ai_laws",
        "focus_slot": 1,
        "gap_before": 0.25,
        "sfx": "check_chime",
        "tts_text": "ទីពីរ៖ អ្នកជា Architect — សរសេរ 3-Bullet Spec (Model, Layer, Edge Cases) ជានិច្ច មុនឲ្យ AI សរសេរកូដ!",
        "subtitle": "02. Architect First: សរសេរ 3-Bullet Spec (Model, Layer, Edge Cases) មុន Prompt!",
    },
    {
        "id": "09c_law_3",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden AI Laws",
        "visual": "m3d_5_ai_laws",
        "focus_slot": 2,
        "gap_before": 0.25,
        "sfx": "check_chime",
        "tts_text": "ទីបី៖ ហាមចុច Accept ទាំងមិនយល់! បើពន្យល់ជាភាសាខ្មែរមិនចេញ ត្រូវសួរ AI ឲ្យបកស្រាយមូលហេតុសិន!",
        "subtitle": "03. No Blind Accept: បើពន្យល់ជាខ្មែរមិនយល់ សួរ AI ឲ្យបកស្រាយមុន Accept!",
    },
    {
        "id": "09d_law_4",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden AI Laws",
        "visual": "m3d_5_ai_laws",
        "focus_slot": 3,
        "gap_before": 0.25,
        "sfx": "check_chime",
        "tts_text": "ទីបួន៖ ប្រើ AI ធ្វើ Strict Code Reviewer រក Memory Leak, Security និងបង្កើត Unit Tests ឲ្យកូដអ្នក!",
        "subtitle": "04. AI As Reviewer & Tester: ឲ្យ AI ជួយ Audit Security & បង្កើត Unit Tests!",
    },
    {
        "id": "09e_law_5",
        "chapter_idx": 9,
        "chapter_label": "10 5 Golden AI Laws",
        "visual": "m3d_5_ai_laws",
        "focus_slot": 4,
        "gap_before": 0.25,
        "sfx": "finale_chord",
        "tts_text": "និងទីប្រាំ៖ ហាត់សរសេរកូដដោយបិទ AI មួយសប្តាហ៍ម្តង ដើម្បីរក្សាសាច់ដុំខួរក្បាលឲ្យមុតស្រួចគ្រប់ពេល Interview!",
        "subtitle": "05. AI-Off Practice Day: ហាត់សរសេរកូដបិទ AI 1 ដង/សប្តាហ៍ រក្សាខួរក្បាលមុតស្រួច!",
    },

    # ───────────────────────── SCENE 12: SEASON 1 FINALE (10/10) & SEASON 2 VOTE ─────────────────────────
    {
        "id": "10a_cta_1",
        "chapter_idx": 10,
        "chapter_label": "11 Season 1 Finale",
        "visual": "m3d_series_finale",
        "focus_slot": 0,
        "gap_before": 0.75,
        "sfx": "finale_chord",
        "tts_text": "អបអរសាទរ! យើងបានបញ្ចប់ស៊េរី Cambodia Mobile Dev ទាំងដប់ភាគពេញលេញហើយ! សូមអរគុណអ្នកទាំងអស់គ្នាដែលតាមដាន! Comment បោះឆ្នោតសម្រាប់ Season 2៖ លេខ ១ របៀបចាប់ និងជួសជុល Production Crash ដោយ Firebase Crashlytics និង Sentry!",
        "subtitle": "Season 2 Vote — Comment 1: Production Debugging (Firebase Crashlytics & Sentry)!",
    },
    {
        "id": "10b_cta_2",
        "chapter_idx": 10,
        "chapter_label": "11 Season 1 Finale",
        "visual": "m3d_series_finale",
        "focus_slot": 1,
        "gap_before": 0.28,
        "sfx": "check_chime",
        "tts_text": "ឬ លេខ ២ Mobile System Design សម្រាប់ Junior ដល់ Senior — ការរចនា Caching, Pagination និង Offline-First Architecture! កុំភ្លេច Like, Share និង Subscribe ជួបគ្នាក្នុង Season 2!",
        "subtitle": "Comment 2: Mobile System Design (Caching, Pagination & Offline-First)! Like & Subscribe!",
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


def prepare_reference_voice() -> Path:
    if not VOICE_SAMPLE_PATH.exists():
        raise FileNotFoundError(f"Voice sample not found: {VOICE_SAMPLE_PATH}")
    REF_MONO_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Extract cleanest 14-second male speech window (02s..16s) normalized to -18 LUFS
    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-ss", "2", "-t", "14",
        "-i", str(VOICE_SAMPLE_PATH), "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
        "-af", "highpass=f=75,loudnorm=I=-18:TP=-1.5:LRA=9",
        str(REF_MONO_PATH),
    ])
    print(f"[VOICE] Prepared sdach_game_male reference -> {REF_MONO_PATH}")
    return REF_MONO_PATH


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


def synthesize_all_cues(ref_path: Path, force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]

    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning 'sdach_game_male.wav' ({len(pending)} cues)...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] Synthesizing {cid}...")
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
            print(f"    -> {cid}: {len(wav) / TARGET_SAMPLE_RATE:.2f}s saved")

    for cue in CUES:
        cid = str(cue["id"])
        wav, sr = sf.read(str(SEGMENTS_DIR / f"{cid}.wav"), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=-1)
        results[cid] = (wav, int(sr))
    return results


# ───────────────────────── 3D MYSTERY-TECH DOCUMENTARY SYNTH SONG + SFX ─────────────────────────
def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_3d_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Sleek 3D Diorama & AI Hologram Foley SFX."""
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "holo_boot":
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, dtype=np.float32)
        sweep = 0.24 * np.sin(2 * np.pi * np.linspace(260, 780, n) * t) * np.exp(-t * 5.0)
        bell = 0.18 * np.sin(2 * np.pi * 1046.5 * np.maximum(0, t - 0.12)) * np.exp(-np.maximum(0, t - 0.12) * 12) * (t >= 0.12)
        return (sweep + bell) * _env(n, 0.01, 0.12, sr)
    if kind == "diorama_whoosh":
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        band = uniform_filter1d(noise, size=7) - uniform_filter1d(noise, size=44)
        sub = 0.22 * np.sin(2 * np.pi * np.linspace(140, 72, n) * t) * np.exp(-t * 8.0)
        return (0.34 * band + sub) * _env(n, 0.03, 0.14, sr)
    if kind == "ai_glitch":
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        sq = 0.22 * np.tanh(3.0 * np.sin(2 * np.pi * np.where(t < 0.14, 310.0, 215.0) * t)) * np.exp(-t * 9.0)
        return sq * _env(n, 0.004, 0.06, sr)
    if kind == "check_chime":
        n = int(0.36 * sr)
        t = np.linspace(0, 0.36, n, dtype=np.float32)
        c1 = 0.22 * np.sin(2 * np.pi * 622.25 * t) * np.exp(-t * 11.0)
        c2 = 0.26 * np.sin(2 * np.pi * 932.33 * np.maximum(0, t - 0.08)) * np.exp(-np.maximum(0, t - 0.08) * 9.0) * (t >= 0.08)
        return (c1 + c2) * _env(n, 0.004, 0.08, sr)
    # finale_chord
    n = int(1.30 * sr)
    t = np.linspace(0, 1.30, n, dtype=np.float32)
    ch = (
        0.16 * np.sin(2 * np.pi * 207.65 * t)
        + 0.15 * np.sin(2 * np.pi * 261.63 * t)
        + 0.15 * np.sin(2 * np.pi * 311.13 * t)
        + 0.13 * np.sin(2 * np.pi * 415.30 * t)
    )
    return ch * _env(n, 0.14, 0.55, sr)


def synth_3d_mystery_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    Cinematic 3D Investigative Tech-Mystery Synth Documentary Song (108 BPM, F Minor):
    - Lush cinematic analog pad chords (Fm9 -> DbMaj7 -> AbMaj7 -> Eb6)
    - Iconic Fern/LEMMiNO-inspired pulsing 16th/8th crystalline synth arpeggio
    - Deep velvety cinematic synth bass + crisp modern investigative snare/kick/shaker groove
    - Expressive 8-bar glass-lead melody hook
    - Normalized to 0.19 RMS so background music is unmistakably audible & atmospheric!
    """
    print(f"[BGM] Synthesizing 3D Mystery-Tech Documentary Song ({total_sec:.1f}s @ {sr}Hz)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 108.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Atmospheric F Minor documentary progression: Fm7 -> DbMaj7 -> AbMaj7 -> Eb6
    chords = [
        (174.61, 207.65, 261.63, 311.13),
        (138.59, 174.61, 207.65, 261.63),
        (207.65, 261.63, 311.13, 392.00),
        (155.56, 196.00, 233.08, 261.63),
    ]
    bass_notes = [87.31, 69.30, 103.83, 77.78]
    # 8-bar investigative synth-bell melody hook
    melodies = [
        [(0.0, 523.25), (0.75, 466.16), (1.5, 415.30), (2.5, 392.00), (3.25, 415.30)],
        [(0.0, 349.23), (1.0, 415.30), (2.0, 523.25), (3.0, 466.16)],
        [(0.0, 622.25), (0.75, 523.25), (1.5, 466.16), (2.5, 415.30)],
        [(0.0, 466.16), (1.0, 392.00), (2.0, 349.23), (3.0, 392.00)],
        [(0.0, 698.46), (0.75, 622.25), (1.5, 523.25), (2.5, 466.16), (3.25, 523.25)],
        [(0.0, 554.37), (1.0, 523.25), (2.0, 415.30), (3.0, 523.25)],
        [(0.0, 622.25), (0.75, 698.46), (1.5, 622.25), (2.5, 523.25)],
        [(0.0, 466.16), (1.0, 523.25), (2.0, 466.16), (3.0, 392.00)],
    ]

    n_bars = int(math.ceil(total_sec / bar_sec))
    rng = np.random.default_rng(1010)

    kn = int(0.18 * sr)
    kt = np.linspace(0, 0.18, kn, dtype=np.float32)
    kick = 0.26 * np.sin(2 * np.pi * (100 * np.exp(-kt * 23) + 42) * kt) * np.exp(-kt * 14)

    sn = int(0.09 * sr)
    st = np.linspace(0, 0.09, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=18)
    snare = (0.14 * sn_n + 0.11 * np.sin(2 * np.pi * 240 * st)) * np.exp(-st * 28)

    hn = int(0.036 * sr)
    ht = np.linspace(0, 0.036, hn, dtype=np.float32)
    hat = 0.050 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 68)

    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # 1. Lush warm analog documentary synth pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.07, 0.24, sr)
        for j, freq in enumerate(chord):
            det = 1.0 + 0.0022 * math.sin(j + 1.2)
            tone = 0.092 * np.sin(2 * np.pi * freq * t) + 0.035 * np.sin(2 * np.pi * freq * det * 2.0 * t) * np.exp(-t * 0.9)
            pan = 0.30 + 0.40 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # 2. Crystalline pulsing 8th-note synth arpeggio
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.28 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * (2.0 if step_i % 4 == 3 else 1.0)
            arp = (0.056 * np.sin(2 * np.pi * pf * tp) + 0.020 * np.sin(2 * np.pi * pf * 2.0 * tp)) * np.exp(-tp * 9.5) * _env(pl, 0.005, 0.05, sr)
            pan_a = 0.35 if step_i % 2 == 0 else 0.65
            bgm[p0 : p0 + pl, 0] += arp * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += arp * pan_a

        # 3. Deep velvety cinematic sub-bass
        bf = bass_notes[b % len(bass_notes)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.95 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.17 * np.sin(2 * np.pi * bf * mult * tb) + 0.045 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.1) * _env(bl, 0.012, 0.12, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # 4. Expressive glass-bell investigative melody hook
        for step_b, mf in melodies[b % len(melodies)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.70 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mel = (
                0.095 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 4.0)
                + 0.030 * np.sin(2 * np.pi * mf * 2.0 * tm) * np.exp(-tm * 12.0)
            ) * _env(ml, 0.006, 0.10, sr)
            bgm[ms0 : ms0 + ml, 0] += mel * 0.46
            bgm[ms0 : ms0 + ml, 1] += mel * 0.54

        # 5. Modern documentary percussion groove
        for k_b in (0.0, 2.5):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for s_b in (1.0, 3.0):
            ss0 = b0 + int(round(s_b * beat * sr))
            sl = min(n - ss0, sn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += snare[:sl] * 0.88
                bgm[ss0 : ss0 + sl, 1] += snare[:sl] * 1.12
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                g = 0.72 if h_i % 2 == 0 else 0.42
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * g * 1.08
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * g * 0.92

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
    ref_path = prepare_reference_voice()
    segs = synthesize_all_cues(ref_path, force=force_tts)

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

        sfx = make_3d_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_3d_mystery_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 10 — AI Coding (Cursor / Copilot / Gemini) Is Making Junior Mobile Devs Worse — Unless You Use It Like This",
        "voice_sample": str(VOICE_SAMPLE_PATH.relative_to(ROOT_DIR)),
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

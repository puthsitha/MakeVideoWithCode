"""
YouTube Season 2 Topic #20 (Season Finale) — 35mm Archival Prestige Documentary Edition
Junior ($400) to Senior ($2,000+) Mobile Dev in Cambodia — Complete 2027 Roadmap
- Dual-Host Khmer VO (`king_male.wav` Staff Architect + `khunneary_female.wav` Junior Dev)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 88 BPM Cinematic Documentary Piano, Cello Drone & Soft Felt Pulse (`0.19 RMS`, `0.36` gain, `0.55` ducking)
- Mastered to EBU R128 `-16 LUFS` (`48 kHz` stereo) + `timings.json` & `subtitles.srt`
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
from typing import Any, Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

VOICES = {
    "senior": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "junior": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_DIR = OUT_DIR / "ref_voices"
SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"


CUES: List[Dict[str, Any]] = [
    # ───────────────────────── SCENE 01: COLD OPEN ─────────────────────────
    {
        "id": "01a_cold_stuck_400",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Stuck at $400 After 3 Years of Coding?!",
        "visual": "fl_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "violin-sad.mp3",
        "tts_text": "បងអើយ! ខ្ញុំសរសេរ Code Flutter និង Kotlin បានបីឆ្នាំហើយ តែប្រាក់ខែនៅត្រឹមប្រាំមួយរយដុល្លារ ឯមិត្តភក្តិខ្លះឡើងដល់ពីរពាន់ដុល្លារ — តើខ្ញុំខ្វះចំណុចអ្វីឲ្យពិតប្រាកដ?",
        "subtitle": "ធ្វើ Mobile Dev 3 ឆ្នាំហើយ តែប្រាក់ខែនៅត្រឹម $400-$600?! ខុសគ្នាត្រង់ណាជាមួយ Senior $2,000+?",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: Stuck at $400 After 3 Years of Coding?!",
        "visual": "fl_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ការពិតក្រុមហ៊ុនមិនឲ្យប្រាក់ខែពីរពាន់ដុល្លារដោយសារចំនួនឆ្នាំទេ តែដោយសារការទទួលខុសត្រូវលើប្រព័ន្ធពិត! ថ្ងៃនេះជាវគ្គផ្តាច់ព្រ័ត្រ Season 2 យើងនឹងគូរផែនទីពី Junior ដល់ Senior ឆ្នាំ 2027!",
        "subtitle": "ឆ្នាំ 2027 មិនវាស់ដោយចំនួនឆ្នាំទេ — វាស់ដោយ Systems, Production Ownership & Impact!",
    },

    # ───────────────────────── SCENE 02: 35MM ARCHIVAL FINALE TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 35mm Documentary: Cambodia Mobile Dev 2027 Roadmap",
        "visual": "fl_title_archival",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់វគ្គផ្តាច់ព្រ័ត្រ Season 2 ភាគទី 20៖ ផែនទីក្លាយពី Junior 400 ដុល្លារ ទៅ Senior Mobile Dev ជាង 2,000 ដុល្លារនៅកម្ពុជាក្នុងឆ្នាំ 2027!",
        "subtitle": "Season 2 Finale EP 20: Junior ($400) -> Senior ($2,000+) Mobile Dev in Cambodia (2027)!",
    },
    {
        "id": "02b_title_pillars",
        "chapter_idx": 1,
        "chapter_label": "02 35mm Documentary: Cambodia Mobile Dev 2027 Roadmap",
        "visual": "fl_title_archival",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "គ្របដណ្តប់ទាំងជណ្តើរប្រាក់ខែពិតនៅកម្ពុជា ជំនាញ Production Engineering, Ownership Mindset, Team Multiplier, AI Era ឆ្នាំ 2027 និងការចរចាប្រាក់ខែ!",
        "subtitle": "Salary Tiers • Production Stack • Ownership • Team RFC • AI Verification • $2K+ Leverage!",
    },

    # ───────────────────────── SCENE 03: CAMBODIA 2027 SALARY TIERS ─────────────────────────
    {
        "id": "03a_junior_tier",
        "chapter_idx": 2,
        "chapter_label": "03 Cambodia 2027 Ladder: Junior vs Mid vs Senior Realities",
        "visual": "fl_salary_tiers",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ថ្នាក់ទីមួយ Junior ប្រាក់ខែ 400 ទៅ 700 ដុល្លារ៖ ចេះធ្វើ Screen តាម Figma និង crud API តែត្រូវការ Senior ចាំបែងចែក Task ឲ្យធ្វើជារៀងរាល់ថ្ងៃ និងពេលអែលរើធំៗត្រូវសុំជំនួយ!",
        "subtitle": "Junior ($400–$700): ធ្វើ UI + CRUD API តាម Guide — នៅត្រូវការ Mentor ប្រចាំថ្ងៃ!",
    },
    {
        "id": "03b_mid_tier",
        "chapter_idx": 2,
        "chapter_label": "03 Cambodia 2027 Ladder: Junior vs Mid vs Senior Realities",
        "visual": "fl_salary_tiers",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ចុះថ្នាក់ Mid-Level ប្រាំបីរយ ទៅ មួយពាន់បួនរយដុល្លារវិញបង? គឺអ្នកដែលអាចទទួល Feature ទាំងមូល ចេះ Debug Crash, State Management, API អែលរើ និង Deploy Store ដោយខ្លួនឯងបាន!",
        "subtitle": "Mid-Level ($800–$1,400): ទទួល Feature End-to-End ដោយខ្លួនឯង & Deploy Production បាន!",
    },
    {
        "id": "03c_senior_tier",
        "chapter_idx": 2,
        "chapter_label": "03 Cambodia 2027 Ladder: Junior vs Mid vs Senior Realities",
        "visual": "fl_salary_tiers",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "ឯថ្នាក់ Senior ចាប់ពី 1,800 ទៅជាង 3,000 ដុល្លារ គេមើល System ទាំងមូល មើល Reliability, Security, ការដឹកនាំ Team និងធ្វើឲ្យ App ជួយក្រុមហ៊ុនរកចំណូលពិត!",
        "subtitle": "Senior ($1,800–$3,000+): Own System Architecture, Reliability, Mentorship & Business ROI!",
    },

    # ───────────────────────── SCENE 04: PRODUCTION HARD SKILLS STACK ─────────────────────────
    {
        "id": "04a_core_architecture",
        "chapter_idx": 3,
        "chapter_label": "04 Hard Skills Upgrade: Production Mobile Engineering",
        "visual": "fl_hard_skills_stack",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ជំនាញបច្ចេកទេសទីមួយដើម្បីឈានឡើង Senior៖ កុំធ្វើត្រឹមតែបើក Screen! ត្រូវចេះ Offline-First Caching, Pagination, Smooth 60 FPS និង WebSockets Real-Time ដូចមេរៀន Season 2 យើង!",
        "subtitle": "Skill #1 (Architecture): Offline-First Sync, Smart Pagination, 60FPS & WebSockets Real-Time!",
    },
    {
        "id": "04b_production_ops",
        "chapter_idx": 3,
        "chapter_label": "04 Hard Skills Upgrade: Production Mobile Engineering",
        "visual": "fl_hard_skills_stack",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "និងអ្វីដែល Juniors ភាគច្រើនរំលង៖ ការតាមដាន Crashlytics Sentry, ការបង្រួម App Size, Security SSL Pinning និងការរៀបចំ CI CD Fastlane ឲ្យ Build ស្វ័យប្រវត្តិ!",
        "subtitle": "Skill #2 (Production Ops): Crashlytics + App Security + 60% Smaller APK + CI/CD Fastlane!",
    },
    {
        "id": "04c_native_bridge",
        "chapter_idx": 3,
        "chapter_label": "04 Hard Skills Upgrade: Production Mobile Engineering",
        "visual": "fl_hard_skills_stack",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "ទោះអ្នកប្រើ Flutter ឬ React Native ក៏ Senior ត្រូវហ៊ានបើក Xcode Swift និង Android Kotlin ដើម្បី Debug Native SDK ឬ Deep Links ពេល Library គាំង!",
        "subtitle": "Skill #3 (Native Depth): ចេះអាន & Debug Swift / Kotlin / Gradle / Xcode ពេល Plugin គាំង!",
    },

    # ───────────────────────── SCENE 05: OWNERSHIP MINDSET SHIFT ─────────────────────────
    {
        "id": "05a_ticket_taker_vs_owner",
        "chapter_idx": 4,
        "chapter_label": "05 Mindset Shift: Ticket-Taker vs End-to-End Owner",
        "visual": "fl_ownership_mindset",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "huh.mp3",
        "tts_text": "កំហុសធំបំផុតដែលទាញអ្នកទុកនៅប្រាំមួយរយដុល្លារ៖ និយាយថា ខ្ញុំធ្វើចប់កិច្ចការតាម Jira ហើយ ខាង Backend ខូចជារឿងគេ! Senior គឺជាម្ចាស់ប្រព័ន្ធ រហូតដល់ User ប្រើបានជោគជ័យ!",
        "subtitle": "Mindset Rule: កុំធ្វើជា Ticket-Taker — ក្លាយជា End-to-End Owner រហូតដល់ Users ប្រើបានពិត!",
    },
    {
        "id": "05b_root_cause_debug",
        "chapter_idx": 4,
        "chapter_label": "05 Mindset Shift: Ticket-Taker vs End-to-End Owner",
        "visual": "fl_ownership_mindset",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "ពេលមានអែលរើត្រូវរកមូលហេតុដើមដល់ទីបញ្ចប់ ទាំង Network Log, Payload, Database Latency និង Memory Leak — កុំប្រើវិធីបិទបាំងបញ្ហាដោយ try catch ទទេៗ!",
        "subtitle": "Root-Cause Debugging: តាមដាន Network + Backend Logs + Device State (ហាម Empty Catch!)",
    },
    {
        "id": "05c_business_impact",
        "chapter_idx": 4,
        "chapter_label": "05 Mindset Shift: Ticket-Taker vs End-to-End Owner",
        "visual": "fl_ownership_mindset",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ត្រូវចេះវាស់លទ្ធផលការងារជាលេខពិត៖ ឧទាហរណ៍ បង្កើន Crash-Free ដល់ 99.8 ភាគរយ ឬកាត់ពេល Checkout KHQR ឲ្យលឿនជាងមុន 2 ដង!",
        "subtitle": "Think in Business Impact: 99.8% Crash-Free • 2x Faster KHQR Checkout -> Promotions Follow!",
    },

    # ───────────────────────── SCENE 06: TEAM FORCE MULTIPLIER ─────────────────────────
    {
        "id": "06a_pr_code_review",
        "chapter_idx": 5,
        "chapter_label": "06 Senior = Force Multiplier: PR Reviews, RFCs & Mentoring",
        "visual": "fl_team_multiplier",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "Senior មិនមែនជាអ្នកសរសេរ Code ច្រើនជាងគេតែម្នាក់ឯងទេ — តែជាអ្នកជួយឲ្យ Team ទាំងមូលលឿនទ្វេដង! ត្រូវ Review Pull Request ដោយពន្យល់ហេតុផល និងរក Bug មុន Merge!",
        "subtitle": "PR Review Mastery: ចាប់ Memory Leaks, Edge Cases & បង្រៀនដោយសុភាពមុន Merge!",
    },
    {
        "id": "06b_rfc_docs",
        "chapter_idx": 5,
        "chapter_label": "06 Senior = Force Multiplier: PR Reviews, RFCs & Mentoring",
        "visual": "fl_team_multiplier",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "មុនសរសេរ Feature ធំៗ គួរតែសរសេរឯកសារ Design ខ្លីមួយទំព័រ ហៅថា RFC បង្ហាញ Trade-offs និង Diagram ឲ្យ Team យល់ស្របគ្នាជាមុន កុំឲ្យធ្វើខុសហើយលុបចោល!",
        "subtitle": "Write 1-Page RFC Docs: សរសេរ Architecture Trade-offs មុនសរសេរ Code -> Zero Rework!",
    },
    {
        "id": "06c_mentor_juniors",
        "chapter_idx": 5,
        "chapter_label": "06 Senior = Force Multiplier: PR Reviews, RFCs & Mentoring",
        "visual": "fl_team_multiplier",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ការបង្រៀន Juniors ឲ្យចេះ Debug និងរៀប Standard Repository ស្អាត ធ្វើឲ្យអ្នកមានតម្លៃមិនអាចខ្វះបានសម្រាប់ CTO ណាក៏ដោយ!",
        "subtitle": "Force Multiplier: ជួយ Juniors 4 នាក់ឡើង Level = Impact ស្មើអ្នកអភិវឌ្ឍ 4 នាក់!",
    },

    # ───────────────────────── SCENE 07: WINNING IN THE 2027 AI CODING ERA ─────────────────────────
    {
        "id": "07a_ai_copilot_speed",
        "chapter_idx": 6,
        "chapter_label": "07 2027 AI Advantage: Use AI 3X Faster Without Becoming Weak",
        "visual": "fl_ai_era_2027",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "នៅឆ្នាំ 2027 AI ជួយសរសេរ Boilerplate UI និង Unit Tests លឿនជាងមុនបីដង! Senior ឆ្លាតប្រើ AI ជាដៃគូ ដើម្បីចំណេញពេលទៅផ្តោតលើ Architecture!",
        "subtitle": "AI Velocity (2027): ប្រើ AI សម្រាប់ Boilerplate & Unit Tests (3x Speed) — កុំវាយដៃដដែលៗ!",
    },
    {
        "id": "07b_verify_not_blind",
        "chapter_idx": 6,
        "chapter_label": "07 2027 AI Advantage: Use AI 3X Faster Without Becoming Weak",
        "visual": "fl_ai_era_2027",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "emotional-damage.mp3",
        "tts_text": "តែបើ Copy Code ពី AI ទាំងងងឹតងងុល មិនអាន Security និង Lifecycle ពេល App Crash លើ Production គឺរកកន្លែងជួសជុលមិនឃើញឡើយ!",
        "subtitle": "Danger Zone: AI Copy-Paste ដោយមិនយល់ Memory, Security & Edge Cases = Bug កប់ជ្រៅ!",
    },
    {
        "id": "07c_system_thinking",
        "chapter_idx": 6,
        "chapter_label": "07 2027 AI Advantage: Use AI 3X Faster Without Becoming Weak",
        "visual": "fl_ai_era_2027",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ដូច្នេះតម្លៃរបស់ Senior ឆ្នាំ 2027 គឺ System Design, Security Judgment និង Debugging Intuition — អ្វីដែល Prompt ធម្មតាមិនអាចជំនួសបាន!",
        "subtitle": "Irreplaceable Skill: System Design + Production Judgment + Architectural Trade-Offs!",
    },

    # ───────────────────────── SCENE 08: $2,000+ CAREER LEVERAGE ─────────────────────────
    {
        "id": "08a_english_comms",
        "chapter_idx": 7,
        "chapter_label": "08 Unlocking $2,000+: English, Proof of Work & Negotiation",
        "visual": "fl_career_leverage",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ដើម្បីឈានដល់ពីរពាន់ ទៅ បីពាន់ដុល្លារនៅកម្ពុជា ភាសាអង់គ្លេសគឺជាស្ពានចាំបាច់! ហាត់សរសេរ Document, PR Summary និងពន្យល់ Technical Decision ឲ្យបានច្បាស់ដល់ក្រុមហ៊ុនអន្តរជាតិ!",
        "subtitle": "Leverage #1 (English Comms): សរសេរ PR / Docs ច្បាស់ = បើកទ្វារទៅក្រុមហ៊ុន Regional & Global!",
    },
    {
        "id": "08b_public_proof",
        "chapter_idx": 7,
        "chapter_label": "08 Unlocking $2,000+: English, Proof of Work & Negotiation",
        "visual": "fl_career_leverage",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "និងកុំលាក់ស្នាដៃទុកតែក្នុងកុំព្យូទ័រ! បង្ហាញ App ពិតលើ Store ដាក់ Case Study លើ LinkedIn និង GitHub ដើម្បីឲ្យ Recruiter ល្អៗរត់មករកអ្នកដោយខ្លួនឯង!",
        "subtitle": "Leverage #2 (Proof of Work): Live Store Apps + Open-Source + Tech Writeups on LinkedIn!",
    },
    {
        "id": "08c_salary_negotiation",
        "chapter_idx": 7,
        "chapter_label": "08 Unlocking $2,000+: English, Proof of Work & Negotiation",
        "visual": "fl_career_leverage",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "ពេលចរចាប្រាក់ខែ កុំប្រាប់ថាខ្ញុំចង់បានលុយបន្ថែម តែចូរបង្ហាញលេខ Impact ដូចជា ការកាត់ Crash 90 ភាគរយ និងដឹកនាំ Launch App ជោគជ័យ!",
        "subtitle": "Leverage #3 ($2,000+ Negotiation): ចរចាដោយលេខ Measurable Impact មិនមែនដោយការសុំ!",
    },

    # ───────────────────────── SCENE 09: 4-PILLAR SENIOR CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 4-Pillar $2,000+ Senior Promotion Checklist",
        "visual": "fl_senior_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "សរុបផែនទី 4 ចំណុចឈានដល់ Senior ពីរពាន់ដុល្លារ! ទីមួយ៖ ស្ទាត់ Production Engineering ទាំង Offline-First, Security, App Size និង CI CD!",
        "subtitle": "Pillar #01: Production Stack (Offline-First, WebSockets, Security, Speed & CI/CD)!",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 4-Pillar $2,000+ Senior Promotion Checklist",
        "visual": "fl_senior_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ មាន End-to-End Ownership រក Root Cause ដល់ទីបញ្ចប់ និងវាស់លទ្ធផលជា KPI ពិតប្រាកដ!",
        "subtitle": "Pillar #02: End-to-End Ownership + Root-Cause Debugging + Business KPIs!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 4-Pillar $2,000+ Senior Promotion Checklist",
        "visual": "fl_senior_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ក្លាយជា Team Force Multiplier តាមរយៈ Code Review, RFC Docs និងប្រើ AI ដោយមានការផ្ទៀងផ្ទាត់!",
        "subtitle": "Pillar #03: PR Reviews + 1-Page RFC + Verified AI Engineering Velocity!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 4-Pillar $2,000+ Senior Promotion Checklist",
        "visual": "fl_senior_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបួន៖ អភិវឌ្ឍភាសាអង់គ្លេស បង្ហាញស្នាដៃលើទីផ្សារ និងចរចាប្រាក់ខែដោយទំនុកចិត្ត!",
        "subtitle": "Pillar #04: English Comms + Public Proof of Work + $2,000+ Impact Negotiation!",
    },

    # ───────────────────────── SCENE 10: SEASON 2 FINALE WRAP -> SEASON 3 ─────────────────────────
    {
        "id": "10a_outro_s2_wrap",
        "chapter_idx": 9,
        "chapter_label": "10 Season 2 Complete! Thank You & Season 3 Preview",
        "visual": "fl_outro_s2_finale",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "អបអរសាទរដែលបានរៀនចប់ Season 2 ទាំង 10 ភាគពី Junior ដល់ Senior Mobile Dev! កុំភ្លេច Save Playlist នេះទុករៀនឡើងវិញ និង Share ឲ្យមិត្តភក្តិ Dev កម្ពុជា!",
        "subtitle": "Season 2 Complete (EP 11-20)! Save This Playlist & Share With Cambodia Devs!",
    },
    {
        "id": "10b_next_season3",
        "chapter_idx": 9,
        "chapter_label": "10 Season 2 Complete! Thank You & Season 3 Preview",
        "visual": "fl_outro_s2_finale",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ជួបគ្នាក្នុង Season 3 ឆាប់ៗនេះជាមួយប្រធានបទ AI-Native Mobile Apps, Staff Engineering និងការបង្កើត Indie SaaS រកចំណូលជាដុល្លារពីកម្ពុជា! Subscribe Tech Time ឥឡូវនេះ!",
        "subtitle": "Coming Next in Season 3: AI-Native Apps, Staff Architecture & Indie SaaS! Subscribe Tech Time!",
    },
]


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine().lower() in ("arm64", "aarch64")


def ensure_voxcpm2_local(repo_id: str = HF_MLX_REPO_ID) -> Path:
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(repo_id=repo_id))


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.008, pad_sec: float = 0.06) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(pad_sec * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms > 1e-6:
        wav = wav * (target_rms / rms)
    peak = float(np.max(np.abs(wav)) + 1e-8)
    if peak > 0.92:
        wav = wav * (0.92 / peak)
    return wav.astype(np.float32)


def prepare_reference_voices() -> Dict[str, Path]:
    REF_MONO_DIR.mkdir(parents=True, exist_ok=True)
    refs: Dict[str, Path] = {}
    for key, src in VOICES.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample '{key}': {src}")
        dst = REF_MONO_DIR / f"ref_{key}_mono.wav"
        if not dst.exists():
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-t", "12", "-ac", "1", "-ar", "24000", str(dst),
            ])
        refs[key] = dst
    return refs


def synthesize_all_cues(refs: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    pending = [c for c in CUES if force or not (SEGMENTS_DIR / f"{c['id']}.wav").exists()]

    if pending:
        if not is_apple_silicon():
            raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
        from mlx_audio.tts.utils import load_model

        local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} ({len(pending)} pending cues)...")
        model = load_model(str(local_dir))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            spk = str(cue["speaker"])
            ref_p = refs[spk]
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] ({spk}) {cid}...")
            chunks: List[np.ndarray] = []
            sr = TARGET_SAMPLE_RATE
            for res in model.generate(
                text=str(cue["tts_text"]),
                ref_audio=str(ref_p),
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


_SFX_CACHE: Dict[str, np.ndarray] = {}


def load_myinstants_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if filename in _SFX_CACHE:
        return _SFX_CACHE[filename]
    src = ROOT_DIR / "assets/sound_meme" / filename
    if not src.exists():
        raise FileNotFoundError(f"Missing MyInstants SFX asset: {src}")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp_p = Path(tf.name)
    try:
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-t", "1.9", "-ac", "2", "-ar", str(sr), str(tmp_p),
        ])
        wav, _ = sf.read(str(tmp_p), dtype="float32")
    finally:
        tmp_p.unlink(missing_ok=True)
    if wav.ndim == 1:
        wav = np.stack([wav, wav], axis=-1)
    mag = np.max(np.abs(wav), axis=1)
    nz = np.where(mag > 0.004)[0]
    if len(nz) > 0 and nz[0] > 0:
        wav = wav[int(nz[0]):]
    n = len(wav)
    if n > int(0.10 * sr):
        fi = min(n, int(0.005 * sr))
        fo = min(n, int(0.09 * sr))
        wav[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
        wav[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms > 1e-6:
        wav = wav * (0.16 / rms)
    peak = float(np.max(np.abs(wav)) + 1e-8)
    if peak > 0.90:
        wav = wav * (0.90 / peak)
    wav = wav.astype(np.float32)
    _SFX_CACHE[filename] = wav
    return wav


def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def synth_archival_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    88 BPM Cinematic 35mm Documentary Piano, Warm Cello Drone & Soft Felt Pulse:
    - Hopeful prestige progression (Dm9 -> BbMaj7 -> F -> Csus4)
    - Warm string/cello swell + emotional felt piano motif + delicate cinema pulse
    - Normalized to 0.19 RMS for inspiring Season Finale prestige tone
    """
    print(f"[BGM] Synthesizing 88 BPM 35mm Documentary Piano & Cello Score ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 88.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Dm9 -> BbMaj7 -> F -> Csus4
    chords = [
        (146.83, 220.00, 261.63, 329.63),
        (116.54, 174.61, 220.00, 293.66),
        (174.61, 220.00, 261.63, 349.23),
        (130.81, 174.61, 196.00, 293.66),
    ]
    cello_notes = [73.42, 58.27, 87.31, 65.41]
    piano_hooks = [
        [(0.0, 587.33), (1.0, 523.25), (2.0, 440.00), (3.0, 659.25)],
        [(0.0, 587.33), (1.0, 698.46), (2.0, 523.25), (3.5, 440.00)],
        [(0.0, 523.25), (1.0, 659.25), (2.0, 698.46), (3.0, 523.25)],
        [(0.0, 587.33), (1.0, 523.25), (2.0, 392.00), (3.0, 587.33)],
    ]

    rng = np.random.default_rng(20020)
    kn = int(0.18 * sr)
    kt = np.linspace(0, 0.18, kn, dtype=np.float32)
    kick = 0.22 * np.sin(2 * np.pi * (82 * np.exp(-kt * 18) + 42) * kt) * np.exp(-kt * 13)

    hn = int(0.03 * sr)
    ht = np.linspace(0, 0.03, hn, dtype=np.float32)
    brush_h = 0.035 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 62)

    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # Warm cinematic string/pad swell
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.22, 0.35, sr)
        for j, freq in enumerate(chord):
            tone = 0.088 * np.sin(2 * np.pi * freq * t) + 0.022 * np.sin(2 * np.pi * freq * 2.0 * t)
            pan = 0.26 + 0.48 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Deep warm cello drone sustaining per bar
        cf = cello_notes[b % len(cello_notes)]
        c_env = _env(b_len, 0.15, 0.28, sr)
        cello = (0.145 * np.sin(2 * np.pi * cf * t) + 0.042 * np.sin(2 * np.pi * cf * 2.0 * t)) * c_env
        bgm[b0 : b0 + b_len, 0] += cello
        bgm[b0 : b0 + b_len, 1] += cello

        # Emotional felt-piano melody notes
        for step_b, pf in piano_hooks[b % len(piano_hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.85 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            pw = (0.095 * np.sin(2 * np.pi * pf * tm) * np.exp(-tm * 3.8) + 0.028 * np.sin(2 * np.pi * pf * 2.0 * tm) * np.exp(-tm * 7.5)) * _env(ml, 0.008, 0.12, sr)
            bgm[ms0 : ms0 + ml, 0] += pw * 0.47
            bgm[ms0 : ms0 + ml, 1] += pw * 0.53

        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for h_i in range(4):
            hs0 = b0 + int(round((h_i + 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                bgm[hs0 : hs0 + hl, 0] += brush_h[:hl] * 0.9
                bgm[hs0 : hs0 + hl, 1] += brush_h[:hl] * 1.1

    fade_in = min(n, int(0.8 * sr))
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


def build_master_audio(force_tts: bool = False) -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    refs = prepare_reference_voices()
    segs = synthesize_all_cues(refs, force=force_tts)

    cursor = 0.0
    placed: List[Dict[str, Any]] = []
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
            "speaker": str(cue["speaker"]),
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

        sfx = load_myinstants_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.18 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, :] += sfx[: fx1 - fx0, :] * 0.34

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_archival_song(total_sec, TARGET_SAMPLE_RATE)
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

    scenes: List[Dict[str, Any]] = []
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
            le = (
                round(s1 - s0, 3)
                if idx == len(sc["cues"]) - 1
                else max(ls + 0.1, round(sc["cues"][idx + 1]["start"] - s0 - 0.04, 3))
            )
            spoken_end = min(le, max(ls + 0.2, round(c["end"] - s0 + 0.04, 3)))
            tl.append({
                "focus_slot": int(c["focus_slot"]),
                "speaker": str(c["speaker"]),
                "local_start": round(ls, 3),
                "local_end": round(le, 3),
                "spoken_end": round(spoken_end, 3),
                "cue_id": c["id"],
            })
        sc["focus_timeline"] = tl

    report = {
        "topic": "Topic 20 (Season Finale) — Junior ($400) to Senior ($2,000+) Mobile Dev in Cambodia 2027",
        "voices": {k: str(v.relative_to(ROOT_DIR)) for k, v in VOICES.items()},
        "sfx_source": "https://www.myinstants.com/ (assets/sound_meme/)",
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines: List[str] = []
    for idx, item in enumerate(placed, start=1):
        srt_lines.append(str(idx))
        srt_lines.append(f"{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}")
        srt_lines.append(item["subtitle"])
        srt_lines.append("")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    audio_mix, _ = sf.read(str(MASTER_AUDIO_PATH), dtype="float32")
    vo_rms = float(np.sqrt(np.mean(audio_mix[int(placed[0]["start"] * TARGET_SAMPLE_RATE) : int(placed[0]["end"] * TARGET_SAMPLE_RATE)] ** 2) + 1e-12))
    gap_slice = audio_mix[int(max(0, placed[10]["start"] - 0.55) * TARGET_SAMPLE_RATE) : int(max(0, placed[10]["start"] - 0.05) * TARGET_SAMPLE_RATE)]
    gap_rms = float(np.sqrt(np.mean(gap_slice ** 2) + 1e-12))
    print(f"[DONE] Master audio: {MASTER_AUDIO_PATH} ({total_sec:.2f}s / {int(total_sec // 60)}:{int(total_sec % 60):02d})")
    print(f"[AUDIO CHECK] Speech+Song RMS: {20 * math.log10(vo_rms + 1e-9):.1f} dBFS | Pause Song-only RMS: {20 * math.log10(gap_rms + 1e-9):.1f} dBFS")
    print(f"[DONE] Timings: {TIMING_REPORT_PATH} ({len(scenes)} scenes, {len(placed)} cues) | SRT: {SRT_PATH}")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_master_audio(force_tts=args.force_tts)


if __name__ == "__main__":
    main()

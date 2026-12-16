"""
YouTube Season 2 Topic #19 — Hand-Inked True-Story Comic Edition
Freelance vs Tech Job in Cambodia: Pricing Apps ($500 vs $5,000) & Avoiding Scams
- Dual-Host Khmer VO (`Neay_Kroeun_Mad_male.wav` Senior Agency Veteran + `Neay_Kroeun_Pity_male.wav` Junior Freelancer)
  cloned locally via MLX `mlx-community/VoxCPM2-8bit`
- Real MyInstants meme SFX (`assets/sound_meme/*.mp3`) decoded & leveled cleanly via ffmpeg
- Custom 112 BPM Playful Acoustic Gypsy-Jazz & Upright Bass Song (`0.19 RMS`, `0.36` gain, `0.55` ducking)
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
    "senior": ROOT_DIR / "assets/voices/fun/Neay_Kroeun_Mad_male.wav",
    "junior": ROOT_DIR / "assets/voices/fun/Neay_Kroeun_Pity_male.wav",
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
        "id": "01a_cold_scam_story",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: I Coded 2 Months for $500 & Got Ghosted!",
        "visual": "cm_cold_open",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.45,
        "sfx": "violin-sad.mp3",
        "tts_text": "បងអើយ! ខ្ញុំទទួលធ្វើ App ឲ្យភ្ញៀវតម្លៃប្រាំរយដុល្លារ ធ្វើអត់ដេកអត់ពួនពីរខែហើយ ភ្ញៀវថែមមុខងារឥតឈប់ ចុងក្រោយអត់ឲ្យលុយហើយ Block Telegram ចោលបាត់!",
        "subtitle": "រឿងពិត! ទទួលធ្វើ App $500 ធ្វើ 2 ខែថែម Feature ឥតឈប់ — ចុងក្រោយភ្ញៀវ Block Telegram?!",
    },
    {
        "id": "01b_cold_promise",
        "chapter_idx": 0,
        "chapter_label": "01 Cold Open: I Coded 2 Months for $500 & Got Ghosted!",
        "visual": "cm_cold_open",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.35,
        "sfx": "slap-sound.mp3",
        "tts_text": "សមមុខហើយ! គ្មានកុងត្រា គ្មានលុយកក់ ហើយហ៊ានគិតថ្លៃប្រាំរយដុល្លារ! ថ្ងៃនេះយើងនឹងបកស្រាយការពិតរវាងការងារក្រុមហ៊ុន និង Freelance ព្រមទាំងវិធីគិតថ្លៃពីប្រាំរយ ដល់ប្រាំពាន់ដុល្លារ!",
        "subtitle": "ឈប់ធ្វើការងារឲ្យគេបោក! រៀន Freelance vs Tech Job, Pricing $500 vs $5,000 & Contract Shield!",
    },

    # ───────────────────────── SCENE 02: HAND-INKED COMIC TITLE ─────────────────────────
    {
        "id": "02a_title_main",
        "chapter_idx": 1,
        "chapter_label": "02 Hand-Inked Comic: Freelance vs Tech Job in Cambodia",
        "visual": "cm_title_comic",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.55,
        "sfx": "cash-register.mp3",
        "tts_text": "សូមស្វាគមន៍មកកាន់ Season 2 ភាគទី 19៖ ធ្វើ Freelance ឬធ្វើការក្រុមហ៊ុននៅកម្ពុជា?! របៀបគិតថ្លៃធ្វើ App ប្រាំរយដុល្លារ ទល់ប្រាំពាន់ដុល្លារ និងវិធីការពារកុំឲ្យភ្ញៀវបោក!",
        "subtitle": "Season 2 EP 19: Freelance vs Tech Job in Cambodia ($500 vs $5,000) & Scam Protection!",
    },
    {
        "id": "02b_title_pillars",
        "chapter_idx": 1,
        "chapter_label": "02 Hand-Inked Comic: Freelance vs Tech Job in Cambodia",
        "visual": "cm_title_comic",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "មេរៀនសំខាន់ៗរួមមាន ការប្រៀបធៀបប្រាក់ខែទល់ចំណូល Freelance, ទង់ក្រហមភ្ញៀវបោក, កុងត្រាបែងចែកលុយ, Retainer ប្រចាំខែ និងវិធីរកភ្ញៀវតម្លៃខ្ពស់!",
        "subtitle": "Job vs Freelance • $500 Math Trap • Scam Red Flags • 40/30/30 SOW • Monthly Retainers!",
    },

    # ───────────────────────── SCENE 03: TECH JOB VS FREELANCE REALITY ─────────────────────────
    {
        "id": "03a_tech_job_pros",
        "chapter_idx": 2,
        "chapter_label": "03 Reality Check: Full-Time Tech Job vs Freelance",
        "visual": "cm_job_vs_freelance",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "បើអ្នកជា Junior ទើបចាប់ផ្តើម ការងារក្រុមហ៊ុនមិនមែនជាទាសករទេ! អ្នកបានប្រាក់ខែទៀងទាត់រាល់ខែ មាន Senior ជួយ Review Code រៀនប្រព័ន្ធធំ និងគ្មានស្រ្តេសតាមទារលុយភ្ញៀវ!",
        "subtitle": "Tech Job Pros: ប្រាក់ខែទៀងទាត់ • មាន Senior Mentor & Code Review • រៀន Scale Production!",
    },
    {
        "id": "03b_freelance_reality",
        "chapter_idx": 2,
        "chapter_label": "03 Reality Check: Full-Time Tech Job vs Freelance",
        "visual": "cm_job_vs_freelance",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "huh.mp3",
        "tts_text": "តែមិត្តភក្តិខ្ញុំថាធ្វើ Freelance សេរី ដេកនៅផ្ទះរកលុយបានច្រើន? ការពិត Freelance គឺពាក់មួកប្រាំមុខតែម្នាក់ឯង ទាំងរកភ្ញៀវ សរសេរ Code រចនា Design Test App និងទារបំណុល!",
        "subtitle": "Freelance Reality: ពាក់មួក 5 មុខ (Sales + UI + Code + QA + Billing) — អត់ភ្ញៀវ = $0!",
    },
    {
        "id": "03c_hybrid_bridge",
        "chapter_idx": 2,
        "chapter_label": "03 Reality Check: Full-Time Tech Job vs Freelance",
        "visual": "cm_job_vs_freelance",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ផ្លូវឆ្លាតវៃបំផុត៖ ធ្វើការក្រុមហ៊ុនពីរទៅបីឆ្នាំសិន រួចសន្សំលុយទប់ចំណាយប្រាំមួយខែ និងធ្វើ Side Project ថ្ងៃចុងសប្តាហ៍ — កុំទាន់លាឈប់ពេលមិនទាន់មានភ្ញៀវទៀងទាត់!",
        "subtitle": "Smart Bridge: ធ្វើ Tech Job 2-3 ឆ្នាំ + សន្សំ Emergency 6 ខែ មុនលោតចូល Full-Time Freelance!",
    },

    # ───────────────────────── SCENE 04: $500 VS $5,000 APP PRICING ─────────────────────────
    {
        "id": "04a_500_trap_math",
        "chapter_idx": 3,
        "chapter_label": "04 Pricing Math: Why $500 Apps Destroy Your Life ($2.50/hr)",
        "visual": "cm_pricing_500_vs_5k",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "emotional-damage.mp3",
        "tts_text": "គិតលេខមើល! App លក់ទំនិញ និង Payment មួយត្រូវការពេលយ៉ាងតិច 200 ម៉ោង! បើលក់តម្លៃប្រាំរយដុល្លារ មានន័យថាអ្នកកំពុងធ្វើការមួយម៉ោងបានត្រឹម ពីរដុល្លារកន្លះ ថោកជាងអ្នករត់កង់បីទៀត!",
        "subtitle": "$500 Trap Math: 200 ម៉ោងដល់ $500 = $2.50/ម៉ោង! អស់កម្លាំង Burnout & គុណភាព Code ខូច!",
    },
    {
        "id": "04b_5000_scope_breakdown",
        "chapter_idx": 3,
        "chapter_label": "04 Pricing Math: Why $500 Apps Destroy Your Life ($2.50/hr)",
        "visual": "cm_pricing_500_vs_5k",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "cash-register.mp3",
        "tts_text": "អ៊ីចឹងតម្លៃប្រាំពាន់ដុល្លារ គេបំបែកគិតយ៉ាងម៉េចបង? ត្រូវបំបែកជាផ្នែកៗ៖ Design មួយពាន់ដុល្លារ, Mobile App ពីរពាន់, Backend និង KHQR Payment មួយពាន់ប្រាំរយ និង Test Upload ប្រាំរយ!",
        "subtitle": "$5,000 Breakdown: UI/UX $1k + App $2k + API/KHQR $1.5k + QA & Store Publish $500!",
    },
    {
        "id": "04c_value_roi_pricing",
        "chapter_idx": 3,
        "chapter_label": "04 Pricing Math: Why $500 Apps Destroy Your Life ($2.50/hr)",
        "visual": "cm_pricing_500_vs_5k",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ភ្ញៀវមានលុយមិនទិញបន្ទាត់ Code ទេ — គេទិញប្រាក់ចំណេញ និងពេលវេលា! បើ App អ្នកជួយភ្ញៀវរកលុយបានម្ភៃប្រាំពាន់ដុល្លារ តម្លៃប្រាំពាន់ដុល្លារគឺថោកណាស់សម្រាប់គេ!",
        "subtitle": "Value-Based Pricing: ភ្ញៀវទិញ ROI & Revenue — $5,000 ដើម្បីរក $25,000+ គឺជា Deal ល្អ!",
    },

    # ───────────────────────── SCENE 05: 3 SCAMMER RED FLAGS ─────────────────────────
    {
        "id": "05a_clone_grab_300",
        "chapter_idx": 4,
        "chapter_label": "05 Scam Red Flags: Spot Toxic Clients in 60 Seconds",
        "visual": "cm_scam_red_flags",
        "focus_slot": 0,
        "speaker": "junior",
        "gap_before": 0.65,
        "sfx": "vine-boom-meme_cCCpxZG.mp3",
        "tts_text": "ទង់ក្រហមទីមួយ៖ ភ្ញៀវផ្ញើរូប App ដូច Grab ឬ Foodpanda ហើយនិយាយថា ធ្វើដូចអាហ្នឹងបេះបិទ មានតែ 300 ដុល្លារ សុំហើយក្នុងពីរសប្តាហ៍ — រត់ឲ្យលឿនកុំបែរក្រោយ!",
        "subtitle": "Red Flag #1: 'សុំ App ដូច Grab បេះបិទ $300 ហើយក្នុង 2 សប្តាហ៍' -> រត់ឲ្យលឿន!",
    },
    {
        "id": "05b_no_deposit_equity",
        "chapter_idx": 4,
        "chapter_label": "05 Scam Red Flags: Spot Toxic Clients in 60 Seconds",
        "visual": "cm_scam_red_flags",
        "focus_slot": 1,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bruh-sound.mp3",
        "tts_text": "ទីពីរ៖ ភ្ញៀវមិនព្រមបង់លុយកក់មុន ឬបបួលធ្វើហ្វ្រីដូរយកភាគហ៊ុនដប់ភាគរយ ដោយគិតថា Idea គេតម្លៃរាប់លាន — ភាគហ៊ុននៃសូន្យដុល្លារ គឺសូន្យដុល្លារដដែល!",
        "subtitle": "Red Flag #2: '0% Deposit! ធ្វើឲ្យសិនចាំចែកភាគហ៊ុន 10%' -> គ្មានលុយកក់ គឺហាមប៉ះ Keyboard!",
    },
    {
        "id": "05c_scope_creep_trap",
        "chapter_idx": 4,
        "chapter_label": "05 Scam Red Flags: Spot Toxic Clients in 60 Seconds",
        "visual": "cm_scam_red_flags",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "dun-dun-dun-sound.mp3",
        "tts_text": "ទីបីគឺអន្ទាក់ Scope Creep៖ និយាយមាត់ទទេរលើ Telegram គ្មានឯកសារ ហើយភ្ញៀវចេះតែសុំថែមប៊ូតុងនេះបន្តិច Report នោះបន្តិច រហូតដល់អ្នកខាតពេលបីដង!",
        "subtitle": "Red Flag #3 (Scope Creep): គ្មាន Feature List ច្បាស់ = 'ថែមតិចទៀតបង!' ឥតចេះចប់!",
    },

    # ───────────────────────── SCENE 06: IRONCLAD CONTRACT & PAYMENT SHIELD ─────────────────────────
    {
        "id": "06a_milestone_40_30_30",
        "chapter_idx": 5,
        "chapter_label": "06 Protection Shield: Milestones, SOW & Source Code Hold",
        "visual": "cm_contract_shield",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "cash-register.mp3",
        "tts_text": "វិធីការពារទីមួយ៖ ត្រូវប្រើប្រព័ន្ធបង់លុយបួនសិប សាមសិប សាមសិប! យកកក់បួនសិបភាគរយមុនបើក File, សាមសិបភាគរយពេល Test Beta និងសាមសិបភាគរយចុងក្រោយមុនប្រគល់ Code!",
        "subtitle": "Payment Shield: កក់ 40% មុនចាប់ផ្តើម -> 30% Test Beta -> 30% មុនប្រគល់ Code & Store!",
    },
    {
        "id": "06b_one_page_sow",
        "chapter_idx": 5,
        "chapter_label": "06 Protection Shield: Milestones, SOW & Source Code Hold",
        "visual": "cm_contract_shield",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "keyboard.mp3",
        "tts_text": "ត្រូវសរសេរឯកសារ Scope of Work តែមួយទំព័រខ្លីៗ ចុះបញ្ជី Screen និង Feature ច្បាស់លាស់ ព្រមទាំងកំណត់ចំនួនដងកែ UI — បើលើសកំណត់ ត្រូវគិតថ្លៃបន្ថែមតាម Change Order!",
        "subtitle": "1-Page SOW: ចុះ Screen List + Max កែ 2 ដង — ថែម Feature ក្រៅ List = Change Order +$$!",
    },
    {
        "id": "06c_source_code_hold",
        "chapter_idx": 5,
        "chapter_label": "06 Protection Shield: Milestones, SOW & Source Code Hold",
        "visual": "cm_contract_shield",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "និងច្បាប់ដែក៖ អំឡុងពេល Test ផ្ញើតែ Demo APK ឬ TestFlight នៅលើ Server របស់អ្នកសិន! ហាមប្រគល់ Source Code និង Git Repo រហូតទាល់តែលុយកាត់ចូលធនាគារ 100 ភាគរយ!",
        "subtitle": "Golden Lock: បង្ហាញតែ Demo APK / TestFlight — ទូទាត់ 100% រួច ទើបផ្ទេរ Source Code!",
    },

    # ───────────────────────── SCENE 07: MAINTENANCE & RECURRING INCOME ─────────────────────────
    {
        "id": "07a_warranty_30_days",
        "chapter_idx": 6,
        "chapter_label": "07 Smart Extras: 30-Day Bug Warranty & Monthly Retainers",
        "visual": "cm_maintenance_retainer",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "កុំភ្លេចចែងអំពី Bug Warranty! ជួសជុល Bug កំហុស Code ហ្វ្រីត្រឹម 30 ថ្ងៃក្រោយ Launch ប៉ុណ្ណោះ ឯការសុំប្តូរ Layout ឬថែម Feature ថ្មីៗ ត្រូវគិតប្រាក់ជាដាច់ដោយឡែក!",
        "subtitle": "Warranty Rule: ធានា Bug Free 30 ថ្ងៃ (កំហុស Code ចាស់) != ថែម Feature ថ្មីឥតគិតថ្លៃ!",
    },
    {
        "id": "07b_monthly_retainer",
        "chapter_idx": 6,
        "chapter_label": "07 Smart Extras: 30-Day Bug Warranty & Monthly Retainers",
        "visual": "cm_maintenance_retainer",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "លក់កញ្ចប់ Maintenance Retainer បីរយទៅប្រាំរយដុល្លារក្នុងមួយខែ ដើម្បីមើល Server, Firebase, និង Update iOS Android ថ្មី! មានភ្ញៀវដប់នាក់ គឺអ្នកមានចំណូលប្រចាំខែបីពាន់ដុល្លារហើយ!",
        "subtitle": "Recurring Retainer: $300-$500/ខែ សម្រាប់ Server + OS Updates (10 Clients = $3k-$5k/ខែ!)",
    },
    {
        "id": "07c_clean_handover",
        "chapter_idx": 6,
        "chapter_label": "07 Smart Extras: 30-Day Bug Warranty & Monthly Retainers",
        "visual": "cm_maintenance_retainer",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "children-yaysound.mp3",
        "tts_text": "ពេលប្រគល់ការងារ ត្រូវរៀប README, Account Cloud ជារបស់ភ្ញៀវ និងវីដេអូប្រើប្រាស់ 10 នាទី! ភាពស្អាតស្អំនេះហើយដែលធ្វើឲ្យភ្ញៀវណែនាំភ្ញៀវធំៗបន្តទៀត!",
        "subtitle": "Clean Handover: README + ផ្ទេរ Store/Cloud Account + វីដេអូ 10 នាទី = Word-of-Mouth 10x!",
    },

    # ───────────────────────── SCENE 08: LANDING $3K-$5K+ CLIENTS ─────────────────────────
    {
        "id": "08a_niche_portfolio",
        "chapter_idx": 7,
        "chapter_label": "08 Upgrade Your Clients: From $500 Bargains to $5,000+ Deals",
        "visual": "cm_get_high_ticket",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ដើម្បីលក់បានប្រាំពាន់ដុល្លារ កុំប្រាប់គេថា ខ្ញុំចេះធ្វើ App គ្រប់យ៉ាង! ត្រូវជ្រើសរើស Niche ច្បាស់លាស់ ដូចជា App ហាងកាហ្វេ គ្លីនិក ឬ Stock ដឹកជញ្ជូន ជាមួយ Case Study ពិត!",
        "subtitle": "Pick a Profitable Niche: បង្ហាញ Live Case Study (F&B, Clinic, POS, Delivery) មិនមែន Portfolio ទទេ!",
    },
    {
        "id": "08b_local_b2b_global",
        "chapter_idx": 7,
        "chapter_label": "08 Upgrade Your Clients: From $500 Bargains to $5,000+ Deals",
        "visual": "cm_get_high_ticket",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.28,
        "sfx": "okay.mp3",
        "tts_text": "រៀនភាសាអង់គ្លេស និងធ្វើ LinkedIn ឬ GitHub ឲ្យស្អាត! ក្រុមហ៊ុន B2B ក្នុងស្រុក និងភ្ញៀវអន្តរជាតិពីសិង្ហបុរី អូស្រ្តាលី ឬអាមេរិក ហ៊ានចំណាយពីបីពាន់ ដល់មួយម៉ឺនដុល្លារយ៉ាងងាយ!",
        "subtitle": "Target B2B & Global Remote: LinkedIn + English -> $3,000 - $10,000 Projects!",
    },
    {
        "id": "08c_discovery_first",
        "chapter_idx": 7,
        "chapter_label": "08 Upgrade Your Clients: From $500 Bargains to $5,000+ Deals",
        "visual": "cm_get_high_ticket",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.28,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "មុនប្រាប់តម្លៃ កុំផ្ញើ Quotation ភ្លាមៗ! ត្រូវណាត់ជួបសួររកបញ្ហាពិត និង Budget ភ្ញៀវ 20 នាទីសិន — វិធីនេះជួយបង្កើនអត្រាឈ្នះ Deal ទ្វេដង!",
        "subtitle": "Discovery Call First (20 min): ស្តាប់បញ្ហា & ROI មុនចេញ Proposal — ឈ្នះ Deal 2x!",
    },

    # ───────────────────────── SCENE 09: ANTI-SCAM & PRICING CHECKLIST ─────────────────────────
    {
        "id": "09a_chk_1",
        "chapter_idx": 8,
        "chapter_label": "09 4-Rule Anti-Scam & Freelance Checklist",
        "visual": "cm_freelance_checklist",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.65,
        "sfx": "click.mp3",
        "tts_text": "ច្បាប់ការពារខ្លួនទាំងបួនមុនចុះកុងត្រាធ្វើ App! ទីមួយ៖ គណនាម៉ោងធ្វើការ និងតម្លៃ ROI ពិតប្រាកដ កុំលក់ខ្លួនឯងតម្លៃប្រាំរយដុល្លារ!",
        "subtitle": "Shield #01: Price by Hours + Value ROI (Never Undersell Complex Apps at $500!)",
    },
    {
        "id": "09b_chk_2",
        "chapter_idx": 8,
        "chapter_label": "09 4-Rule Anti-Scam & Freelance Checklist",
        "visual": "cm_freelance_checklist",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "bing-bing-bing.mp3",
        "tts_text": "ទីពីរ៖ ត្រូវមានកុងត្រា ឬ SOW មួយទំព័រ កំណត់ចំនួន Screen និងប្រាក់កក់បួនសិបភាគរយមុនប៉ះ Code!",
        "subtitle": "Shield #02: Signed 1-Page SOW + 40% Upfront Deposit Before Opening IDE!",
    },
    {
        "id": "09c_chk_3",
        "chapter_idx": 8,
        "chapter_label": "09 4-Rule Anti-Scam & Freelance Checklist",
        "visual": "cm_freelance_checklist",
        "focus_slot": 2,
        "speaker": "senior",
        "gap_before": 0.26,
        "sfx": "okay.mp3",
        "tts_text": "ទីបី៖ ផ្ញើតែ Demo TestFlight ឬ APK — ហាមប្រគល់ Source Code មុនលុយចុងក្រោយចូលធនាគារ!",
        "subtitle": "Shield #03: Keep Git Repo Locked Until Final 30% Milestone Cleared!",
    },
    {
        "id": "09d_chk_4",
        "chapter_idx": 8,
        "chapter_label": "09 4-Rule Anti-Scam & Freelance Checklist",
        "visual": "cm_freelance_checklist",
        "focus_slot": 3,
        "speaker": "junior",
        "gap_before": 0.26,
        "sfx": "children-yaysound.mp3",
        "tts_text": "និងទីបួន៖ កំណត់ Bug Warranty 30 ថ្ងៃ និងលក់ Monthly Retainer ដើម្បីបង្កើតចំណូលប្រចាំខែ!",
        "subtitle": "Shield #04: 30-Day Bug Warranty + $300-$500/mo Maintenance Retainer!",
    },

    # ───────────────────────── SCENE 10: ORDERED OUTRO -> TOPIC #20 (SEASON FINALE!) ─────────────────────────
    {
        "id": "10a_outro_recap",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Season 2 Finale Preview (EP 20)",
        "visual": "cm_outro_next20",
        "focus_slot": 0,
        "speaker": "senior",
        "gap_before": 0.60,
        "sfx": "children-yaysound.mp3",
        "tts_text": "តម្លៃដឹង កុងត្រាច្បាស់ លុយកក់គ្រប់ និងចេះរកភ្ញៀវល្អៗ! កុំភ្លេច Save និង Share វីដេអូនេះឲ្យមិត្តភក្តិ Dev កុំឲ្យគេបោកទៀត!",
        "subtitle": "Fair Pricing + Ironclad SOW + 40/30/30 Guard! Save & Share Tech Time!",
    },
    {
        "id": "10b_next_topic20",
        "chapter_idx": 9,
        "chapter_label": "10 Summary & Season 2 Finale Preview (EP 20)",
        "visual": "cm_outro_next20",
        "focus_slot": 1,
        "speaker": "junior",
        "gap_before": 0.30,
        "sfx": "anime-wow-sound.mp3",
        "tts_text": "ភាគបន្ទាប់៖ វគ្គផ្តាច់ព្រ័ត្រ Season 2! ផែនទីក្លាយពី Junior 400 ដុល្លារ ទៅ Senior Mobile Dev ជាង 2,000 ដុល្លារនៅកម្ពុជាឆ្នាំ 2027 ក្នុងកំណែ 35mm Archival Film Documentary ជួបគ្នាវគ្គបញ្ចប់!",
        "subtitle": "ភាគបន្ទាប់ EP 20 (Season Finale): Junior $400 -> Senior $2,000+ 2027 Roadmap (35mm Film)!",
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


def synth_comic_song(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """
    112 BPM Acoustic Comic Gypsy-Jazz & Pluck Song:
    - Warm Rhodes/guitar chord strums (Am7 -> Dm7 -> G7 -> CMaj7)
    - Walking upright pizzicato bassline + playful marimba/pluck motif + light brush groove
    - Normalized to 0.19 RMS for upbeat, witty storytelling comic energy
    """
    print(f"[BGM] Synthesizing 112 BPM Playful Acoustic Comic Song ({total_sec:.1f}s)...")
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 112.0
    beat = 60.0 / bpm
    bar_sec = beat * 4.0

    # Am7 -> Dm7 -> G7 -> CMaj7
    chords = [
        (220.00, 261.63, 329.63, 392.00),
        (146.83, 220.00, 261.63, 349.23),
        (196.00, 246.94, 293.66, 349.23),
        (130.81, 196.00, 246.94, 329.63),
    ]
    walk_bass = [
        [(0.0, 110.00), (1.0, 130.81), (2.0, 164.81), (3.0, 146.83)],
        [(0.0, 73.42), (1.0, 110.00), (2.0, 130.81), (3.0, 174.61)],
        [(0.0, 98.00), (1.0, 123.47), (2.0, 146.83), (3.0, 164.81)],
        [(0.0, 65.41), (1.0, 98.00), (2.0, 130.81), (3.0, 110.00)],
    ]
    hooks = [
        [(0.0, 659.25), (0.75, 523.25), (1.5, 587.33), (2.5, 659.25), (3.25, 783.99)],
        [(0.0, 587.33), (0.75, 523.25), (1.5, 440.00), (2.5, 523.25)],
        [(0.0, 698.46), (0.75, 587.33), (1.5, 493.88), (2.5, 587.33), (3.5, 698.46)],
        [(0.0, 523.25), (1.0, 659.25), (2.0, 783.99), (3.0, 659.25)],
    ]

    rng = np.random.default_rng(19019)
    kn = int(0.14 * sr)
    kt = np.linspace(0, 0.14, kn, dtype=np.float32)
    kick = 0.22 * np.sin(2 * np.pi * (96 * np.exp(-kt * 22) + 48) * kt) * np.exp(-kt * 16)

    bn = int(0.06 * sr)
    bt = np.linspace(0, 0.06, bn, dtype=np.float32)
    brush_n = uniform_filter1d(rng.standard_normal(bn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(bn).astype(np.float32), size=12)
    brush = 0.08 * brush_n * np.exp(-bt * 34)

    hn = int(0.024 * sr)
    ht = np.linspace(0, 0.024, hn, dtype=np.float32)
    hat = 0.042 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=4)) * np.exp(-ht * 74)

    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # Warm electric piano / acoustic pad
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.04, 0.20, sr)
        for j, freq in enumerate(chord):
            tone = (0.075 * np.sin(2 * np.pi * freq * t) + 0.022 * np.sin(2 * np.pi * freq * 2.0 * t)) * np.exp(-t * 0.75)
            pan = 0.30 + 0.40 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # La Pompe gypsy guitar chord stabs on beats 1, 2, 3, 4
        for beat_i in range(4):
            c0 = b0 + int(round(beat_i * beat * sr))
            cl = min(n - c0, int(0.16 * sr))
            if cl <= 0:
                continue
            tc = np.arange(cl, dtype=np.float32) / sr
            acc = 1.15 if (beat_i % 2 == 1) else 0.85
            strum = sum(0.036 * acc * np.sin(2 * np.pi * f * tc) for f in chord) * np.exp(-tc * 15.0) * _env(cl, 0.003, 0.03, sr)
            bgm[c0 : c0 + cl, 0] += strum * 0.56
            bgm[c0 : c0 + cl, 1] += strum * 0.44

        # Walking upright pizzicato bassline
        for step_b, bf in walk_bass[b % len(walk_bass)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.42 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn_w = (0.17 * np.sin(2 * np.pi * bf * tb) + 0.05 * np.sin(2 * np.pi * bf * 2.0 * tb)) * np.exp(-tb * 4.2) * _env(bl, 0.006, 0.06, sr)
            bgm[bs0 : bs0 + bl, 0] += bn_w
            bgm[bs0 : bs0 + bl, 1] += bn_w

        # Playful marimba / comedy pizzicato hook
        for step_b, mf in hooks[b % len(hooks)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.38 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            mw = (0.090 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 7.5) + 0.025 * np.sin(2 * np.pi * mf * 4.0 * tm) * np.exp(-tm * 26.0)) * _env(ml, 0.002, 0.05, sr)
            bgm[ms0 : ms0 + ml, 0] += mw * 0.45
            bgm[ms0 : ms0 + ml, 1] += mw * 0.55

        for k_b in (0.0, 2.0):
            ks0 = b0 + int(round(k_b * beat * sr))
            kl = min(n - ks0, kn)
            if kl > 0:
                bgm[ks0 : ks0 + kl, 0] += kick[:kl]
                bgm[ks0 : ks0 + kl, 1] += kick[:kl]
        for s_b in (1.0, 3.0):
            ss0 = b0 + int(round(s_b * beat * sr))
            sl = min(n - ss0, bn)
            if sl > 0:
                bgm[ss0 : ss0 + sl, 0] += brush[:sl] * 0.90
                bgm[ss0 : ss0 + sl, 1] += brush[:sl] * 1.10
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                g = 0.70 if h_i % 2 == 0 else 0.42
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * g * 1.05
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * g * 0.95

    fade_in = min(n, int(0.8 * sr))
    fade_out = min(n, int(2.4 * sr))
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

    bgm = synth_comic_song(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Topic 19 — Freelance vs Tech Job in Cambodia ($500 vs $5,000) & Avoiding Scams",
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

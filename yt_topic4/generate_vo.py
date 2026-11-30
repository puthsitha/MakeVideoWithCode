"""
YouTube Topic 4 — VoxCPM2 Khmer Voiceover + Under-the-Hood Foley SFX + Editorial BGM (-16 LUFS)
Topic: តភ្ជាប់ KHQR / Bank Payment ក្នុង Mobile App — ដំណើរការពិត Under the Hood & កំហុសធំៗ!

- Reference voice: assets/cg_voice_sample.wav (cloned via mlx-community/VoxCPM2-8bit)
- Skill applied:   Rajesh-Royal/under-the-hood (flying packet SFX, -16 LUFS loudness normalization)
- All outputs neatly inside `yt_topic4/output/`:
    yt_topic4/output/vo_segments/<id>.wav
    yt_topic4/output/vo_khmer.wav
    yt_topic4/output/audio_master.wav   (-16 LUFS normalized master)
    yt_topic4/output/timings.json
    yt_topic4/output/subtitles.srt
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

HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLE_PATH = ROOT_DIR / "assets/cg_voice_sample.wav"
REF_MONO_PATH = OUT_DIR / "ref_cg_voice_mono.wav"
SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 28 crisp, authoritative Khmer narration segments (~5:45–7:00 natural 1.0x narration).
# Every segment maps to its own dedicated hand-inked under-the-hood scene with flying packets & SFX!
SEGMENTS: List[Dict[str, object]] = [
    # ───────────────────────── CHAPTER 0: COLD OPEN HOOK ─────────────────────────
    {
        "id": "00a_hook_horror",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_payment_disaster",
        "gap_before": 0.40,
        "sfx": "glitch_buzz",
        "tts_text": "ស្រមៃមើលរឿងគួរឲ្យភ័យខ្លាចបំផុតសម្រាប់អ្នកសរសេរ Mobile App នៅខ្មែរ! ភ្ញៀវស្កេនបង់ប្រាក់តាម KHQR... ធនាគារកាត់លុយម្ភៃប្រាំដុល្លារបាត់ហើយ តែពេលត្រឡប់មកកម្មវិធីយើងវិញ បែរជានៅជាប់ពាក្យ Pending ឬកាត់លុយពីរដង!",
        "subtitle": "ធនាគារកាត់លុយ $25.00 បាត់ហើយ តែ App យើងនៅ Pending ឬកាត់ជាន់គ្នា 2 ដង?! 😱",
    },
    {
        "id": "00b_hook_why",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_3worlds_overview",
        "gap_before": 0.35,
        "sfx": "whoosh_pkt",
        "tts_text": "ហេតុអ្វី? ព្រោះការបង់ប្រាក់មិនមែនគ្រាន់តែបង្ហាញរូប QR មួយសន្លឹកទេ! នៅខាងក្រោយផ្ទាំងអេក្រង់ មានពិភពបីកំពុងនិយាយគ្នា គឺកម្មវិធីយើង កម្មវិធីធនាគារ និង Server ខាងក្រោយ!",
        "subtitle": "Under the Hood: ពិភព 3 កំពុងនិយាយគ្នា — Mobile App ↔ Bank App ↔ Backend Server!",
    },
    {
        "id": "00c_hook_title",
        "chapter_idx": 0,
        "chapter_label": "01 Hook",
        "visual": "hook_title_blueprint",
        "gap_before": 0.40,
        "sfx": "chime_open",
        "tts_text": "ថ្ងៃនេះ យើងនឹងបើកមើលដំណើរការពិត Under the Hood នៃការតភ្ជាប់ KHQR Payment ក្នុង Flutter, React Native, iOS និង Android ព្រមទាំងវិធីការពារកំហុសធំៗទាំងអស់។ តោះ ចាប់ផ្តើម!",
        "subtitle": "Under the Hood: KHQR Payment Flow ក្នុង Flutter, React Native, iOS & Android!",
    },

    # ───────────────────────── CHAPTER 1: SERVER-FIRST KHQR FLOW ─────────────────────────
    {
        "id": "01a_never_client",
        "chapter_idx": 1,
        "chapter_label": "02 Server Flow",
        "visual": "flow_never_client_qr",
        "gap_before": 1.05,
        "sfx": "chime_open",
        "tts_text": "ច្បាប់មាសទីមួយ៖ កុំបង្កើតកូដ KHQR ឬទុក Secret Key នៅក្នុង Mobile App ឲ្យសោះ! បើទុកតម្លៃទំនិញលើទូរស័ព្ទ អ្នកប្រើអាចកែតម្លៃពីម្ភៃប្រាំដុល្លារ មកសល់តែមួយសេនបានយ៉ាងងាយ!",
        "subtitle": "ច្បាប់ទី 1: ហាមបង្កើត KHQR ឬទុក Secret Key ក្នុង Mobile App! (ងាយ Hack កែតម្លៃ $25 → $0.01)",
    },
    {
        "id": "01b_post_order",
        "chapter_idx": 1,
        "chapter_label": "02 Server Flow",
        "visual": "flow_req_create_order",
        "gap_before": 0.35,
        "sfx": "whoosh_pkt",
        "tts_text": "ដំណើរការត្រឹមត្រូវចាប់ផ្តើមដោយ Mobile App ផ្ញើតែលេខកូដទំនិញ និង Idempotency Key ទៅ Backend Server តាមរយៈ POST orders ប៉ុណ្ណោះ។",
        "subtitle": "Step 1: Mobile App → POST /orders { itemId, idempotencyKey } → Backend Server",
    },
    {
        "id": "01c_backend_gen",
        "chapter_idx": 1,
        "chapter_label": "02 Server Flow",
        "visual": "flow_backend_bakong",
        "gap_before": 0.35,
        "sfx": "thunk_arrive",
        "tts_text": "បន្ទាប់មក Backend ទាញតម្លៃពិតពី Database រក្សាទុក Order ជាស្ថានភាព PENDING រួចបង្កើត EMVCo KHQR String ដែលមានលេខយោង tran id និងកំណត់ម៉ោងផុតកំណត់!",
        "subtitle": "Step 2: Backend គណនាតម្លៃពិត → Save PENDING → Generate EMVCo KHQR + tran_id + TTL",
    },
    {
        "id": "01d_return_qr",
        "chapter_idx": 1,
        "chapter_label": "02 Server Flow",
        "visual": "flow_resp_qr_deeplink",
        "gap_before": 0.35,
        "sfx": "pop_ui",
        "tts_text": "រួច Server ផ្ញើកញ្ចប់ព័ត៌មានត្រឡប់មក Mobile App វិញ ដោយភ្ជាប់មកនូវ KHQR String លេខ Order និង Deep Link ដើម្បីបើកកម្មវិធីធនាគារភ្លាមៗ!",
        "subtitle": "Step 3: Backend → 200 OK { orderId, khqrString, deeplink, expiresAt } → Mobile App",
    },

    # ───────────────────────── CHAPTER 2: DEEP LINKING & FALLBACKS ─────────────────────────
    {
        "id": "02a_deeplink_magic",
        "chapter_idx": 2,
        "chapter_label": "03 Deep Links",
        "visual": "deeplink_app_switch",
        "gap_before": 1.05,
        "sfx": "chime_open",
        "tts_text": "ឥឡូវចូលដល់ចំណុចសំខាន់ទីពីរ៖ ការបើក App ធនាគារដោយស្វ័យប្រវត្តិតាម Deep Link ដោយមិនបាច់ឲ្យភ្ញៀវថតអេក្រង់ស្កេនឡើយ!",
        "subtitle": "Step 4: បើក Bank App ស្វ័យប្រវត្តិតាម Deep Link (មិនបាច់ Screenshot ស្កេន!)",
    },
    {
        "id": "02b_scheme_vs_universal",
        "chapter_idx": 2,
        "chapter_label": "03 Deep Links",
        "visual": "deeplink_schemes_universal",
        "gap_before": 0.35,
        "sfx": "whoosh_pkt",
        "tts_text": "សម្រាប់ការត្រឡប់មក App យើងវិញ កុំពឹងតែលើ Custom URL Scheme ធម្មតាទេ ព្រោះ App ផ្សេងអាចដាក់ឈ្មោះជាន់គ្នាបាន។ ត្រូវប្រើ iOS Universal Links និង Android App Links ដែលផ្ទៀងផ្ទាត់ Domain តាម HTTPS!",
        "subtitle": "ប្រើ iOS Universal Links (AASA) & Android App Links (assetlinks.json) សុវត្ថិភាពជាង Custom Scheme!",
    },
    {
        "id": "02c_android11_gotcha",
        "chapter_idx": 2,
        "chapter_label": "03 Deep Links",
        "visual": "deeplink_manifest_code",
        "gap_before": 0.35,
        "sfx": "key_type",
        "tts_text": "អន្ទាក់ដ៏ល្បីដែល Junior ឧស្សាហ៍ជាប់៖ លើ Android ១១ ឡើងទៅ បើភ្លេចប្រកាស queries ក្នុង AndroidManifest ហើយលើ iOS ភ្លេចដាក់ LSApplicationQueriesSchemes ក្នុង Info plist មុខងារ canLaunchUrl នឹងចេញ false រហូត!",
        "subtitle": "Gotcha: ត្រូវដាក់ <queries> ក្នុង AndroidManifest.xml & LSApplicationQueriesSchemes ក្នុង Info.plist!",
    },
    {
        "id": "02d_fallback_qr",
        "chapter_idx": 2,
        "chapter_label": "03 Deep Links",
        "visual": "deeplink_fallback_qr",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "ហើយកុំភ្លេច Fallback ជានិច្ច! បើភ្ញៀវអត់មាន App ធនាគារនោះលើទូរស័ព្ទទេ ត្រូវបង្ហាញរូប KHQR ធំច្បាស់ ជាមួយប៊ូតុង Save QR ទុកឲ្យភ្ញៀវស្កេនពីទូរស័ព្ទផ្សេងបាន!",
        "subtitle": "Pro Fallback: បើអត់មាន Bank App → បង្ហាញ KHQR + ប៊ូតុង Save Image ឲ្យស្កេនបានគ្រប់ធនាគារ!",
    },

    # ───────────────────────── CHAPTER 3: EDGE CASE #1 — OS KILLS YOUR APP! ─────────────────────────
    {
        "id": "03a_os_kill_drama",
        "chapter_idx": 3,
        "chapter_label": "04 OS Kill Bug",
        "visual": "edge1_os_kill_scene",
        "gap_before": 1.05,
        "sfx": "glitch_buzz",
        "tts_text": "ឥឡូវមកមើល Edge Case ទីមួយដែលកើតញឹកញាប់បំផុតលើ Android RAM តូចនៅខ្មែរ! ពេលភ្ញៀវចុចបើក App ធនាគារ... ប្រព័ន្ធ Android ខ្វះ RAM ក៏សម្លាប់ App របស់យើងចោលនៅ Background ភ្លាម!",
        "subtitle": "Edge Case #1: Android RAM 3GB សម្លាប់ App យើងចោលពេលភ្ញៀវបើក Bank App!",
    },
    {
        "id": "03b_lost_state",
        "chapter_idx": 3,
        "chapter_label": "04 OS Kill Bug",
        "visual": "edge1_lost_order_state",
        "gap_before": 0.35,
        "sfx": "error_pop",
        "tts_text": "ដល់ពេលភ្ញៀវបង់លុយចប់ហើយត្រឡប់មកវិញ App យើងបើកឡើងថ្មីពីទំព័រដើម ហើយអថេរ currentOrderId ក្នុង RAM រលាយបាត់អស់! ភ្ញៀវភ័យស្មានថាបង់លុយបាត់ហើយ!",
        "subtitle": "App Cold-Start ឡើងវិញ → currentOrderId ក្នុង RAM រលាយបាត់ → ភ្ញៀវភ័យស្មានថាបាត់លុយ!",
    },
    {
        "id": "03c_persist_fix",
        "chapter_idx": 3,
        "chapter_label": "04 OS Kill Bug",
        "visual": "edge1_persist_resume_code",
        "gap_before": 0.35,
        "sfx": "key_type",
        "tts_text": "វិធីកែដូច Senior៖ មុននឹងបើក Bank App ត្រូវរក្សាទុក pendingOrderId ចូល Storage លើទូរស័ព្ទសិន ដូចជា SharedPreferences ឬ MMKV។ ពេល App បើកវិញ ឬចូល AppLifecycleState resumed ភ្លាម ត្រូវសួរ Status ទៅ Server ដោយស្វ័យប្រវត្តិ!",
        "subtitle": "Fix: Save pendingOrderId ទៅ Disk មុនបើក Bank App → Check Status វិញពេល App Resumed / Cold Start!",
    },

    # ───────────────────────── CHAPTER 4: EDGE CASE #2 — WEBHOOK VS POLLING ─────────────────────────
    {
        "id": "04a_never_trust_callback",
        "chapter_idx": 4,
        "chapter_label": "05 Webhook vs Poll",
        "visual": "edge2_fake_callback_danger",
        "gap_before": 1.05,
        "sfx": "chime_open",
        "tts_text": "Edge Case ទីពីរ៖ កំហុសធ្ងន់ធ្ងរបំផុតគឺការជឿ Deep Link Callback ថា status ស្មើ success ពីទូរស័ព្ទផ្ទាល់! ទីមួយ Hacker អាចបើក Link ក្លែងក្លាយយកទំនិញហ្វ្រី។ ទីពីរ ភ្ញៀវខ្លះបង់រួចបិទ App ធនាគារចោលមុនវា Redirect មកវិញ!",
        "subtitle": "Edge Case #2: ហាមជឿ myapp://pay?status=success! (ងាយ Hack + ភ្ញៀវអាចបិទ App មុន Redirect!)",
    },
    {
        "id": "04b_webhook_truth",
        "chapter_idx": 4,
        "chapter_label": "05 Webhook vs Poll",
        "visual": "edge2_webhook_hmac_flow",
        "gap_before": 0.35,
        "sfx": "whoosh_pkt",
        "tts_text": "ប្រភពការពិតតែមួយគត់ គឺ Server to Server Webhook ពីធនាគារផ្ទាល់មក Backend របស់យើង! ហើយ Backend ត្រូវផ្ទៀងផ្ទាត់ហត្ថលេខា HMAC SHA ២៥៦ មុននឹងប្តូរស្ថានភាព Order ទៅជា PAID!",
        "subtitle": "Source of Truth = Bank Webhook → Backend ផ្ទៀងផ្ទាត់ HMAC-SHA256 → Update DB = PAID ✅!",
    },
    {
        "id": "04c_polling_ux",
        "chapter_idx": 4,
        "chapter_label": "05 Webhook vs Poll",
        "visual": "edge2_polling_backoff_code",
        "gap_before": 0.35,
        "sfx": "key_type",
        "tts_text": "ចុះធ្វើម៉េចឲ្យអេក្រង់ Mobile ដឹងភ្លាមពេល Backend ទទួល Webhook? យើងប្រើ WebSocket ឬ Bounded Polling សួរ GET order status រៀងរាល់ពីរ ទៅបីវិនាទី ដោយមាន Timeout ច្បាស់លាស់ កុំឲ្យបាញ់ Loop អស់ថ្មទូរស័ព្ទ!",
        "subtitle": "Mobile UX: WebSocket ឬ Bounded Polling (2s → 3s → 5s + Timeout) សួរ Backend GET /status!",
    },

    # ───────────────────────── CHAPTER 5: EDGE CASE #3 — IDEMPOTENCY & DOUBLE CHARGE ─────────────────────────
    {
        "id": "05a_double_tap_horror",
        "chapter_idx": 5,
        "chapter_label": "06 Idempotency",
        "visual": "edge3_double_charge_race",
        "gap_before": 1.05,
        "sfx": "glitch_buzz",
        "tts_text": "Edge Case ទីបី៖ បញ្ហាកាត់លុយជាន់គ្នា ឬបញ្ចូលទឹកប្រាក់ពីរដង! ពេលសេវា 4G យឺត ភ្ញៀវចុចប៊ូតុងបង់ប្រាក់ពីរដងជាប់គ្នា ឬធនាគារផ្ញើ Webhook ដដែលមកពីរដងដោយសារ Network Timeout!",
        "subtitle": "Edge Case #3: ភ្ញៀវចុច Pay 2 ដង ឬ Bank ផ្ញើ Webhook ស្ទួន → កាត់លុយ / បញ្ចូល Wallet 2 ដង!",
    },
    {
        "id": "05b_idempotency_key",
        "chapter_idx": 5,
        "chapter_label": "06 Idempotency",
        "visual": "edge3_idempotency_code",
        "gap_before": 0.35,
        "sfx": "key_type",
        "tts_text": "ដំណោះស្រាយស្តង់ដារធនាគារគឺ Idempotency! ទីមួយ Mobile បិទប៊ូតុងភ្លាមពេលកំពុង Loading ហើយផ្ញើ UUID Idempotency Key តែមួយសម្រាប់ការបញ្ជាទិញនីមួយៗ។",
        "subtitle": "Client Fix: Disable Pay Button ភ្លាម + ផ្ញើ UUID Idempotency-Key តែ 1 ក្នុង 1 Checkout!",
    },
    {
        "id": "05c_atomic_db",
        "chapter_idx": 5,
        "chapter_label": "06 Idempotency",
        "visual": "edge3_atomic_state_machine",
        "gap_before": 0.35,
        "sfx": "success_ding",
        "tts_text": "ទីពីរ លើ Database ត្រូវដាក់ UNIQUE constraint លើ tran id ហើយ Update ដោយ Atomic Query ថា ប្តូរទៅ PAID លុះត្រាតែស្ថានភាពចាស់ជា PENDING ប៉ុណ្ណោះ! បើ Webhook ដដែលមកម្តងទៀត គ្រាន់តែឆ្លើយ 200 OK ដោយមិនបូកលុយម្តងទៀតទេ!",
        "subtitle": "DB Fix: UNIQUE(tran_id) + UPDATE ... WHERE status = 'PENDING' (Ignore duplicate webhooks -> 200 OK!)",
    },

    # ───────────────────────── CHAPTER 6: 5-POINT CHECKLIST & OUTRO ─────────────────────────
    {
        "id": "06a_full_blueprint",
        "chapter_idx": 6,
        "chapter_label": "07 Blueprint",
        "visual": "summary_full_sequence",
        "gap_before": 1.05,
        "sfx": "chime_open",
        "tts_text": "ឥឡូវមើលរូបភាពធំទាំងមូល! ពី Mobile App ស្នើ Order ទៅ Backend បង្កើត KHQR បើក Bank App តាម Deep Link ធនាគារផ្ញើ Webhook មក Server ផ្ទៀងផ្ទាត់ HMAC រួច Mobile ទទួលស្ថានភាព PAID យ៉ាងមានសុវត្ថិភាព!",
        "subtitle": "Full Under-the-Hood Flow: App → Backend KHQR → Bank App → HMAC Webhook → PAID ✅!",
    },
    {
        "id": "06b_checklist_5",
        "chapter_idx": 6,
        "chapter_label": "07 Blueprint",
        "visual": "outro_khqr_checklist",
        "gap_before": 0.35,
        "sfx": "pop_ui",
        "tts_text": "អ្នកអាចថតអេក្រង់ Checklist ទាំងប្រាំនេះទុកប្រើបាន៖ មួយ បង្កើត KHQR លើ Server ជានិច្ច។ ពីរ ដាក់ queries និង Fallback QR។ បី រក្សាទុក Order ID ក្នុង Disk ការពារ OS Kill។ បួន ជឿតែ HMAC Webhook មិនជឿ Client Callback។ ប្រាំ ប្រើ Idempotency និង Atomic Update!",
        "subtitle": "5-Point KHQR Production Checklist — Pause & Screenshot!",
    },
    {
        "id": "06c_outro_cta",
        "chapter_idx": 6,
        "chapter_label": "07 Blueprint",
        "visual": "outro_cta_vote",
        "gap_before": 0.40,
        "sfx": "outro_swell",
        "tts_text": "បើវីដេអូ Under the Hood នេះជួយឲ្យអ្នកយល់ច្បាស់ពី KHQR Payment Architecture កុំភ្លេចចុច Like, Share និង Subscribe ផង! Comment ប្រាប់ខ្ញុំផង វីដេអូក្រោយចង់មើល ប្រាំកំហុសធ្លាក់ Interview ឬប្រាំពីរមូលហេតុ Play Store Reject App? ជួបគ្នាវីដេអូក្រោយ សូមអរគុណ!",
        "subtitle": "Like, Share & Comment! វីដេអូក្រោយចង់មើល 5 កំហុស Interview ឬ 7 មូលហេតុ Play Store Reject?",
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
    # Trim clean first 16s of cg_voice_sample.wav @ 48kHz mono for stable fast VoxCPM2 cloning
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(VOICE_SAMPLE_PATH),
        "-t", "16", "-ac", "1", "-ar", str(TARGET_SAMPLE_RATE),
        str(REF_MONO_PATH),
    ]
    subprocess.check_call(cmd)
    print(f"[VOICE] Prepared cg_voice_sample reference -> {REF_MONO_PATH}")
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
    ref_wav = prepare_reference_voice()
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
            print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} cloning 'cg_voice_sample.wav' ({len(need_synth)} segments)...")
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

    # Guarantee >= 306s (5m06s) per YouTube Long Video spec while preserving natural 1.0x speech
    outro_tail = 4.2
    raw_total = sum(float(s["gap_before"]) for s in SEGMENTS) + sum(len(w) / TARGET_SAMPLE_RATE for w in loaded_wavs) + outro_tail
    extra_gap_per_seg = 0.0
    if raw_total < 306.0:
        extra_gap_per_seg = (306.0 - raw_total) / len(SEGMENTS)
        print(f"[PACE] Natural total={raw_total:.1f}s -> adding +{extra_gap_per_seg:.2f}s visual breathing pause per segment to hit >= 5:06.")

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

    for idx, t in enumerate(timings):
        t["scene_start"] = 0.0 if idx == 0 else timings[idx - 1]["end"]
        t["scene_end"] = round(total_sec, 3) if idx == len(timings) - 1 else t["end"]

    peak = float(np.max(np.abs(timeline))) if timeline.size else 0.0
    if peak > 0.89:
        timeline *= 0.89 / peak

    sf.write(str(VO_TIMELINE_PATH), timeline, samplerate=TARGET_SAMPLE_RATE, subtype="PCM_16")
    print(f"[VO] Saved cg_voice_sample Khmer VO -> {VO_TIMELINE_PATH} ({total_sec:.1f}s = {int(total_sec//60)}m {int(total_sec%60):02d}s)")
    return timings, total_sec


# ───────────────────────── UNDER-THE-HOOD FOLEY SFX & WARM EDITORIAL BGM ─────────────────────────
def _adsr(n: int, sr: int, atk: float = 0.01, rel: float = 0.08) -> np.ndarray:
    env = np.ones(n, dtype=np.float32)
    na = min(int(atk * sr), n // 2)
    nr = min(int(rel * sr), n // 2)
    if na > 0:
        env[:na] = np.linspace(0.0, 1.0, na, dtype=np.float32)
    if nr > 0:
        env[-nr:] = np.linspace(1.0, 0.0, nr, dtype=np.float32)
    return env


def make_under_the_hood_sfx(kind: str, sr: int) -> np.ndarray:
    """Foley SFX modeled after the `under-the-hood` skill: whoosh_pkt, thunk_arrive, pop_ui, key_type, chime_open."""
    def st(m: np.ndarray) -> np.ndarray:
        return np.stack([m, m], axis=1).astype(np.float32)

    if kind == "whoosh_pkt":
        n = int(0.42 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(14)
        noise = uniform_filter1d(rng.normal(0, 1, n).astype(np.float32), size=14)
        sweep = np.sin(2 * np.pi * (340 + 480 * (t / 0.42)) * t) * 0.14
        env = np.sin(np.pi * t / 0.42) ** 2
        return st((noise * 0.24 + sweep) * env)

    if kind == "thunk_arrive":
        n = int(0.22 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * np.pi * (145 * np.exp(-t * 14) + 55) * t) * np.exp(-t * 16) * 0.48
        return st(sig)

    if kind == "pop_ui":
        n = int(0.14 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * np.pi * (520 + 520 * (1 - np.exp(-t * 32))) * t) * np.exp(-t * 25) * 0.34
        return st(sig)

    if kind == "key_type":
        n = int(0.36 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i in range(4):
            s0 = int(i * 0.075 * sr)
            kn = min(int(0.045 * sr), n - s0)
            kt = np.arange(kn, dtype=np.float32) / sr
            out[s0 : s0 + kn] += np.sin(2 * np.pi * (1100 + i * 90) * kt) * np.exp(-kt * 65) * 0.24
        return st(out)

    if kind == "chime_open":
        n = int(0.75 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([523.25, 659.25, 783.99, 987.77]):
            s0 = int(i * 0.06 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += (np.sin(2 * np.pi * freq * tt) + 0.18 * np.sin(3 * np.pi * freq * tt)) * np.exp(-tt * 6.2) * 0.16
        return st(out)

    if kind == "glitch_buzz":
        n = int(0.45 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(77)
        sig = (np.sign(np.sin(2 * np.pi * 130 * t)) * 0.24 + rng.normal(0, 0.20, n)) * np.exp(-t * 5.0)
        return st(sig.astype(np.float32) * 0.40)

    if kind == "error_pop":
        n = int(0.32 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([300.0, 225.0]):
            s0 = int(i * 0.11 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 14.0) * 0.26
        return st(out)

    if kind == "success_ding":
        n = int(0.55 * sr)
        out = np.zeros(n, dtype=np.float32)
        for i, freq in enumerate([659.25, 987.77, 1318.51]):
            s0 = int(i * 0.07 * sr)
            rem = n - s0
            tt = np.arange(rem, dtype=np.float32) / sr
            out[s0:] += np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 7.5) * 0.20
        return st(out)

    if kind == "outro_swell":
        n = int(1.60 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        chord = sum(np.sin(2 * np.pi * f * t) for f in [261.63, 329.63, 392.00, 493.88, 587.33]) / 5.0
        return st(chord * _adsr(n, sr, 0.35, 0.70) * 0.28)

    return np.zeros((int(0.1 * sr), 2), dtype=np.float32)


def generate_editorial_marimba_bgm(duration_sec: float, sr: int) -> np.ndarray:
    """Warm Vox / under-the-hood editorial marimba + upright-bass explainer groove (104 BPM)."""
    bpm = 104.0
    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s
    loop_bars = 8
    n_loop = int(round(loop_bars * bar_s * sr))

    left = np.zeros(n_loop, dtype=np.float32)
    right = np.zeros(n_loop, dtype=np.float32)

    # Warm Fmaj7 -> G6 -> Em7 -> Am9 editorial progression
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [220.00, 261.63, 329.63, 392.00],  # Am7
    ]
    bass_roots = [87.31, 98.00, 82.41, 110.00]

    for ci, freqs in enumerate(chords):
        s0 = int(round(ci * 2 * bar_s * sr))
        s1 = min(int(round((ci + 1) * 2 * bar_s * sr)), n_loop)
        seg_n = s1 - s0
        tt = np.arange(seg_n, dtype=np.float32) / sr
        env = _adsr(seg_n, sr, atk=0.14, rel=0.28)
        pad = sum(np.sin(2 * np.pi * f * tt) for f in freqs) * 0.042
        # Soft warm pizzicato upright bass on beats 1 & 3
        bass = np.zeros(seg_n, dtype=np.float32)
        bf = bass_roots[ci]
        for b in [0, 2, 4, 6]:
            b0 = int(round(b * beat_s * sr))
            bn = min(int(0.45 * sr), seg_n - b0)
            if bn > 16:
                bt = np.arange(bn, dtype=np.float32) / sr
                bass[b0 : b0 + bn] += (np.sin(2 * np.pi * bf * bt) + 0.25 * np.sin(4 * np.pi * bf * bt)) * np.exp(-bt * 5.5) * 0.16
        left[s0:s1] += (pad + bass) * env
        right[s0:s1] += (pad + bass) * env

        # Crisp wooden marimba eighth-note curiosity pattern
        step_s = beat_s / 2.0
        for st_i in range(16):
            if st_i in (2, 5, 10, 14):
                continue
            nf = freqs[st_i % len(freqs)] * 2.0
            p0 = s0 + int(round(st_i * step_s * sr))
            pn = min(int(0.28 * sr), n_loop - p0)
            if pn <= 16:
                continue
            nt = np.arange(pn, dtype=np.float32) / sr
            mar = (np.sin(2 * np.pi * nf * nt) + 0.12 * np.sin(8 * np.pi * nf * nt)) * np.exp(-nt * 12.0) * 0.055
            pan = 0.40 if st_i % 2 == 0 else -0.40
            left[p0 : p0 + pn] += mar * (1.0 - pan * 0.35)
            right[p0 : p0 + pn] += mar * (1.0 + pan * 0.35)

    loop_st = np.stack([left, right], axis=1)
    total_n = int(math.ceil(duration_sec * sr))
    bgm = np.tile(loop_st, (int(math.ceil(total_n / n_loop)), 1))[:total_n].copy()
    fi = min(int(1.0 * sr), total_n // 4)
    fo = min(int(2.8 * sr), total_n // 4)
    bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return bgm


def mix_master_audio_lufs16(timings: List[Dict[str, object]], total_sec: float) -> None:
    """Mix VO + ducked editorial BGM + synced SFX, then normalize to -16 LUFS per under-the-hood spec!"""
    vo_mono, sr = sf.read(str(VO_TIMELINE_PATH), dtype="float32")
    vo_mono = vo_mono.flatten() if vo_mono.ndim == 1 else np.mean(vo_mono, axis=1)
    total_n = len(vo_mono)

    print(f"[BGM] Synthesizing warm editorial marimba BGM ({total_sec:.1f}s @ {sr}Hz)...")
    bgm = generate_editorial_marimba_bgm(total_n / sr, sr)[:total_n]

    sfx_track = np.zeros((total_n, 2), dtype=np.float32)
    for t in timings:
        kind = str(t.get("sfx", ""))
        if not kind:
            continue
        clip = make_under_the_hood_sfx(kind, sr)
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

    sf.write(str(MASTER_RAW_PATH), mixed.astype(np.float32), samplerate=sr, subtype="PCM_16")

    # Apply broadcast -16 LUFS loudnorm via ffmpeg (per under-the-hood SKILL.md Step 8)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(MASTER_RAW_PATH),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(sr), "-ac", "2",
        str(MASTER_AUDIO_PATH),
    ]
    subprocess.check_call(cmd)
    MASTER_RAW_PATH.unlink(missing_ok=True)
    print(f"[MASTER] Mixed & normalized to -16 LUFS -> {MASTER_AUDIO_PATH}")


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h = ms // 3_600_000
    m = (ms % 3_600_000) // 60_000
    s = (ms % 60_000) // 1000
    rem = ms % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def write_outputs(timings: List[Dict[str, object]], total_sec: float) -> None:
    meta = {
        "title": "តភ្ជាប់ KHQR / Bank Payment ក្នុង Mobile App — ដំណើរការពិត Under the Hood!",
        "skill": "Rajesh-Royal/under-the-hood",
        "resolution": "1920x1080",
        "fps": 30,
        "sample_rate": TARGET_SAMPLE_RATE,
        "voice_sample": VOICE_SAMPLE_PATH.name,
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
    ap = argparse.ArgumentParser(description="Generate VoxCPM2 Khmer VO (cg_voice_sample.wav) + Under-the-Hood BGM/SFX")
    ap.add_argument("--force", action="store_true", help="Re-synthesize all VO segments ignoring cache")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    timings, total_sec = synthesize_all_segments(force=args.force)
    mix_master_audio_lufs16(timings, total_sec)
    write_outputs(timings, total_sec)
    print(f"\n[ALL DONE] Topic 4 audio master (-16 LUFS) ready! Duration: {int(total_sec//60)}:{int(total_sec%60):02d}")


if __name__ == "__main__":
    main()

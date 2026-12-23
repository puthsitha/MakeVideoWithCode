"""
Personal YouTube Season 3 — Topic 28 (Bubu & Dudu Edition):
Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav [Bubu] + khunneary_female.wav [Dudu])
+ Layered Sound Effects:
    * Selective BubuDudu SFX (bubu_duriduri.wav, dudu.wav)
    * Selective cozy/couple SFX (blush-rizz-sound.mp3, huh.mp3, click.mp3)
    * Procedural UI SFX (whoosh_page, paper_note, stamp_soft, tea_chime, sparkle_ding, warm_chord)
+ Original 86 BPM Rosewood Tea Table Lo-Fi Groove (-16 LUFS)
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

TOPIC_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOPIC_DIR.parents[3] if len(TOPIC_DIR.parents) >= 4 else TOPIC_DIR
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
HF_CUDA_REPO_ID = "openbmb/VoxCPM2"
TARGET_SAMPLE_RATE = 48000

VOICE_SAMPLES: Dict[str, Path] = {
    "bubu": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
    "dudu": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
}
REF_MONO_PATHS: Dict[str, Path] = {
    "bubu": OUT_DIR / "ref_bubu_chavchet_mono.wav",
    "dudu": OUT_DIR / "ref_dudu_khunneary_mono.wav",
}

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

CUES: List[Dict[str, object]] = [
    # SCENE 1: COLD OPEN
    {
        "id": "00a_cold_vent", "voice": "dudu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_listen", "focus_slot": 0, "gap_before": 0.40,
        "sfx": "whoosh_page", "extra_sfx": "huh.mp3",
        "tts_text": "ដៃគូកំពុងរៀបរាប់រឿងពិបាកចិត្ត តែអ្នកបែរជាប្រញាប់កាត់ស្តី?",
        "subtitle": "ពិបាកចិត្ត តែគេប្រញាប់កាត់ស្តី?",
    },
    {
        "id": "00b_cold_fix", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_listen", "focus_slot": 1, "gap_before": 0.30,
        "sfx": "paper_note",
        "tts_text": "គិតថាចង់ជួយដោះស្រាយ តែស្តាប់ទៅបែរជាដូចការបន្ទោសទៅវិញ!",
        "subtitle": "ចង់ជួយ → ស្តាប់ទៅដូចបន្ទោស!",
    },
    {
        "id": "00c_cold_truth", "voice": "dudu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_listen", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ស្តាប់ដើម្បីយល់ មុននឹងនិយាយតប ទើបជាការស្រឡាញ់ពិតប្រាកដ!",
        "subtitle": "ស្តាប់ដើម្បីយល់ មុននឹងតប!",
    },

    # SCENE 2: TITLE COVER
    {
        "id": "01a_title_welcome", "voice": "bubu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "tea_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ Season បី ភាគទីម្ភៃប្រាំបី៖ ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប!",
        "subtitle": "Season 3 • EP 28៖ ស្តាប់ដើម្បីយល់!",
    },
    {
        "id": "01b_title_roadmap", "voice": "dudu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ប៊ូប៊ូ និងឌូឌូ នឹងបង្ហាញពី វដ្តស្តាប់បីជំហាន ក្រាហ្វសុវត្ថិភាព និងតារាងប្តូរទម្លាប់!",
        "subtitle": "៣ ឧបករណ៍៖ វដ្ត 3 • ក្រាហ្វ • តារាង!",
    },

    # SCENE 3: LISTEN LOOP
    {
        "id": "02a_loop_pause", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 3-Step Loop",
        "visual": "yt_listen_loop", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "tea_chime",
        "tts_text": "ជំហានទីមួយ៖ ផ្អាកការដោះស្រាយមួយភ្លែត ហើយស្តាប់ដោយភ្នែក និងបេះដូងពេញលេញ!",
        "subtitle": "១. ផ្អាក & ស្តាប់ដោយបេះដូង!",
    },
    {
        "id": "02b_loop_val", "voice": "dudu", "chapter_idx": 2, "chapter_label": "03 3-Step Loop",
        "visual": "yt_listen_loop", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ជំហានទីពីរ៖ ទទួលស្គាល់អារម្មណ៍គាត់ ប្រាប់ថា បងយល់ អូនហត់ណាស់ហើយ!",
        "subtitle": "២. ទទួលស្គាល់អារម្មណ៍!",
    },
    {
        "id": "02c_loop_hug", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 3-Step Loop",
        "visual": "yt_listen_loop", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord", "extra_sfx": "bubu_duriduri.wav",
        "tts_text": "ជំហានទីបី៖ ឱបកក់ក្តៅ រួចសួរថា ចង់ឲ្យស្តាប់សិន ឬចង់ឲ្យជួយដោះស្រាយ!",
        "subtitle": "៣. ឱប & សួរមុនជួយ!",
    },

    # SCENE 4: FIX-IT TRAP
    {
        "id": "03a_trap_cut", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Fix-It Trap",
        "visual": "yt_fix_it_trap", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "stamp_soft",
        "tts_text": "ទីមួយ៖ ប្រញាប់កាត់ស្តីទាំងដៃគូមិនទាន់និយាយចប់ផង!",
        "subtitle": "១. កាត់ស្តីមុនស្តាប់ចប់!",
    },
    {
        "id": "03b_trap_blame", "voice": "bubu", "chapter_idx": 3, "chapter_label": "04 Fix-It Trap",
        "visual": "yt_fix_it_trap", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីពីរ៖ ប្រាប់ថា មកពីអូនធ្វើអ៊ីចឹងខ្លួនឯង គួរតែធ្វើបែបនេះវិញ!",
        "subtitle": "២. ស្តាប់ទៅដូចជាការបន្ទោស!",
    },
    {
        "id": "03c_trap_shut", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Fix-It Trap",
        "visual": "yt_fix_it_trap", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "stamp_soft", "extra_sfx": "dudu.wav",
        "tts_text": "ទីបី៖ ចុងក្រោយ គាត់ក៏លែងចង់និយាយ ព្រោះគ្មានអ្នកយល់ពីអារម្មណ៍ខ្លួន!",
        "subtitle": "៣. ចុងក្រោយ លែងចង់និយាយ!",
    },

    # SCENE 5: SAFETY CURVE
    {
        "id": "04a_curve_drop", "voice": "dudu", "chapter_idx": 4, "chapter_label": "05 Safety Curve",
        "visual": "yt_safety_curve", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "បន្ទាត់ក្រហម៖ ពេលកាត់ស្តី និងបន្ទោស ភាពកក់ក្តៅធ្លាក់ចុះភ្លាម!",
        "subtitle": "កាត់ស្តី → បិទបេះដូង!",
    },
    {
        "id": "04b_curve_safe", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 Safety Curve",
        "visual": "yt_safety_curve", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "បន្ទាត់បៃតង៖ ពេលស្តាប់ និងឱបកក់ក្តៅ គាត់ធូរចិត្ត និងទុកចិត្តអ្នក!",
        "subtitle": "ស្តាប់ & ឱប → កក់ក្តៅ & ទុកចិត្ត!",
    },
    {
        "id": "04c_curve_bond", "voice": "dudu", "chapter_idx": 4, "chapter_label": "05 Safety Curve",
        "visual": "yt_safety_curve", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពេលអារម្មណ៍ធូរស្រាលហើយ គាត់នឹងត្រឡប់មកដោះស្រាយបញ្ហាជាមួយអ្នកយ៉ាងស្ងប់!",
        "subtitle": "ដោះស្រាយរួមគ្នាយ៉ាងស្ងប់!",
    },

    # SCENE 6: MAGIC QUESTION
    {
        "id": "05a_q_opt_a", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Magic Question",
        "visual": "yt_magic_question", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "tea_chime",
        "tts_text": "បើគាត់ចង់ឲ្យស្តាប់សិន គ្រាន់តែអង្គុយស្តាប់ដោយស្ងប់ មិនកាត់ស្តី និងឱបកក់ក្តៅ!",
        "subtitle": "ជម្រើស A៖ ស្តាប់ឲ្យធូរចិត្តសិន!",
    },
    {
        "id": "05b_q_opt_b", "voice": "dudu", "chapter_idx": 5, "chapter_label": "06 Magic Question",
        "visual": "yt_magic_question", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding", "extra_sfx": "click.mp3",
        "tts_text": "បើគាត់ចង់ឲ្យជួយគិត ទើបយើងពិភាក្សាដំណោះស្រាយរួមគ្នាដោយសុភាព!",
        "subtitle": "ជម្រើស B៖ ជួយគិតដំណោះស្រាយ!",
    },
    {
        "id": "05c_q_quote", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Magic Question",
        "visual": "yt_magic_question", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord", "extra_sfx": "blush-rizz-sound.mp3",
        "tts_text": "សួរថា អូនចង់ឲ្យបងអង្គុយស្តាប់ឲ្យធូរចិត្តសិន ឬចង់ឲ្យជួយគិតដំណោះស្រាយ!",
        "subtitle": "សួរមុនជួយ = យល់ចិត្ត 100%!",
    },

    # SCENE 7: LISTEN MATRIX
    {
        "id": "06a_mat_pause", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Habit Matrix",
        "visual": "yt_listen_matrix", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ប្តូរទម្លាប់ទីមួយ៖ ឈប់ប្រញាប់កាត់ស្តី។ ស្តាប់ដោយភ្នែក និងបេះដូង!",
        "subtitle": "ប្តូរ #1៖ ស្តាប់ដោយបេះដូង!",
    },
    {
        "id": "06b_mat_ask", "voice": "dudu", "chapter_idx": 6, "chapter_label": "07 Habit Matrix",
        "visual": "yt_listen_matrix", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ប្តូរទម្លាប់ទីពីរ៖ ឈប់ទេសនាភ្លាមៗ។ សួរមុនថា ស្តាប់ ឬដោះស្រាយ!",
        "subtitle": "ប្តូរ #2៖ សួរ «ស្តាប់ ឬដោះស្រាយ?»",
    },
    {
        "id": "06c_mat_hug", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Habit Matrix",
        "visual": "yt_listen_matrix", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ប្តូរទម្លាប់ទីបី៖ ឈប់វិនិច្ឆ័យ។ ឱប និងប្រាប់ថា បងយល់ អូនធ្វើល្អណាស់!",
        "subtitle": "ប្តូរ #3៖ ឱប & យល់ចិត្ត!",
    },

    # SCENE 8: SAFE SPACE
    {
        "id": "07a_safe_hug", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Safe Space",
        "visual": "yt_safe_space", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "tea_chime",
        "tts_text": "ទុកទូរស័ព្ទចុះ មើលភ្នែក និងឱបកក់ក្តៅ ឲ្យគាត់ដឹងថាគាត់មិនឯកាទេ!",
        "subtitle": "ឱបមុន → គាត់មិនឯកា!",
    },
    {
        "id": "07b_safe_calm", "voice": "bubu", "chapter_idx": 7, "chapter_label": "08 Safe Space",
        "visual": "yt_safe_space", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ពេលគាត់ស្ងប់ចិត្តហើយ គាត់នឹងសុំយោបល់ដោយខ្លួនឯង!",
        "subtitle": "ស្ងប់ចិត្ត → ដោះស្រាយរួមគ្នា!",
    },
    {
        "id": "07c_safe_quote", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Safe Space",
        "visual": "yt_safe_space", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មនុស្សដែលស្តាប់ដោយមិនវិនិច្ឆ័យ គឺជាកន្លែងសុវត្ថិភាពដ៏មានតម្លៃបំផុត!",
        "subtitle": "កន្លែងសុវត្ថិភាពក្នុងជីវិត!",
    },

    # SCENE 9: OUTRO
    {
        "id": "08a_out_pause", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Outro",
        "visual": "yt_outro_s3_ep28", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "tea_chime",
        "tts_text": "សង្ខេបងាយៗ៖ ផ្អាកកាត់ស្តី ស្តាប់ដោយបេះដូង និងសួរមុនជួយ!",
        "subtitle": "១. ផ្អាក & ស្តាប់ • ២. សួរមុនជួយ!",
    },
    {
        "id": "08b_out_hug", "voice": "dudu", "chapter_idx": 8, "chapter_label": "09 Outro",
        "visual": "yt_outro_s3_ep28", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "និងកុំភ្លេចឱបកក់ក្តៅ ប្រាប់ថា បងយល់ អូនធ្វើល្អណាស់ហើយ!",
        "subtitle": "៣. ឱប & យល់ចិត្ត!",
    },
    {
        "id": "08c_out_next", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Outro",
        "visual": "yt_outro_s3_ep28", "focus_slot": 2, "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ជួបគ្នាភាគទីម្ភៃប្រាំបួន៖ ទិញទ្រព្យ ឬទិញបន្ទុក សំណួរមួយមុនចាយលុយធំ! កុំភ្លេច Comment Like និង Subscribe ណា!",
        "subtitle": "ភាគ #29៖ ទ្រព្យ ឬបន្ទុក?",
    },
]


def _resample_audio(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr:
        return wav.astype(np.float32)
    ratio = float(dst_sr) / float(src_sr)
    n_out = max(1, int(round(len(wav) * ratio)))
    xp = np.linspace(0.0, 1.0, len(wav), endpoint=False)
    xq = np.linspace(0.0, 1.0, n_out, endpoint=False)
    return np.interp(xq, xp, wav).astype(np.float32)


def _trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012, pad_ms: float = 70.0) -> np.ndarray:
    abs_w = np.abs(wav)
    idx = np.where(abs_w > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(sr * pad_ms / 1000.0)
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(len(wav), int(idx[-1]) + pad)
    return wav[s0:s1]


def _normalize_rms(wav: np.ndarray, target_rms: float = 0.14) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms < 1e-6:
        return wav
    out = wav * (target_rms / rms)
    peak = float(np.max(np.abs(out)) + 1e-8)
    if peak > 0.90:
        out *= 0.90 / peak
    return out.astype(np.float32)


def prepare_reference_voices() -> Dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for role, ref_mono in REF_MONO_PATHS.items():
        if ref_mono.exists():
            continue
        src = VOICE_SAMPLES[role]
        if not src.exists():
            raise FileNotFoundError(f"Missing voice reference: {src}")
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(ref_mono),
        ])
    return REF_MONO_PATHS


def _use_cuda_voxcpm() -> bool:
    try:
        import torch
        return bool(torch.cuda.is_available())
    except Exception:
        return False


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    cached: Dict[str, Tuple[np.ndarray, int]] = {}
    missing = []
    for cue in CUES:
        cid = str(cue["id"])
        p = SEGMENTS_DIR / f"{cid}.wav"
        if p.exists() and not force:
            wav, sr = sf.read(str(p), dtype="float32")
            if wav.ndim > 1:
                wav = wav.mean(axis=1)
            cached[cid] = (wav, sr)
        else:
            missing.append(cue)

    if not missing:
        print(f"[VO] All {len(CUES)} cues cached.")
        return cached

    if _use_cuda_voxcpm():
        print(f"[VO][CUDA] Loading {HF_CUDA_REPO_ID} on GPU for {len(missing)} cues...", flush=True)
        from voxcpm import VoxCPM
        model = VoxCPM.from_pretrained(HF_CUDA_REPO_ID)
        sr_out = int(model.tts_model.sample_rate)
        for idx, cue in enumerate(missing, 1):
            cid = str(cue["id"])
            role = str(cue["voice"])
            ref_wav = str(ref_paths[role])
            txt = str(cue["tts_text"])
            print(f"  [{idx:02d}/{len(missing)}] {cid} ({role}) -> {txt[:48]}...", flush=True)
            wav = model.generate(
                text=txt,
                reference_wav_path=ref_wav,
                prompt_wav_path=None,
                prompt_text=None,
                cfg_value=2.0,
                inference_timesteps=10,
                normalize=False,
                denoise=False,
            )
            arr = np.asarray(wav, dtype=np.float32).squeeze()
            arr = _resample_audio(arr, sr_out, TARGET_SAMPLE_RATE)
            arr = _trim_silence(arr, TARGET_SAMPLE_RATE)
            arr = _normalize_rms(arr, 0.145)
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            sf.write(str(out_p), arr, TARGET_SAMPLE_RATE)
            cached[cid] = (arr, TARGET_SAMPLE_RATE)
    else:
        print(f"[VO][MLX] Loading {HF_MLX_REPO_ID} on {platform.machine()} for {len(missing)} cues...", flush=True)
        from mlx_audio.tts.utils import load_model
        model = load_model(HF_MLX_REPO_ID)
        for idx, cue in enumerate(missing, 1):
            cid = str(cue["id"])
            role = str(cue["voice"])
            ref_wav = str(ref_paths[role])
            txt = str(cue["tts_text"])
            print(f"  [{idx:02d}/{len(missing)}] {cid} ({role}) -> {txt[:48]}...", flush=True)
            res = next(model.generate(text=txt, ref_audio=ref_wav))
            arr = np.asarray(res.audio, dtype=np.float32).squeeze()
            arr = _resample_audio(arr, int(res.sample_rate), TARGET_SAMPLE_RATE)
            arr = _trim_silence(arr, TARGET_SAMPLE_RATE)
            arr = _normalize_rms(arr, 0.145)
            out_p = SEGMENTS_DIR / f"{cid}.wav"
            sf.write(str(out_p), arr, TARGET_SAMPLE_RATE)
            cached[cid] = (arr, TARGET_SAMPLE_RATE)

    return cached


def make_tea_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind == "whoosh_page":
        d = 0.24
        t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
        env = np.sin(np.pi * t / d) ** 1.4
        noise = rng.normal(0, 1, len(t)).astype(np.float32)
        return (uniform_filter1d(noise, size=24) * env * 0.28).astype(np.float32)
    if kind == "paper_note":
        d = 0.16
        t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 320.0))
        sig = 0.16 * np.sin(2 * np.pi * (420 + 260 * t) * t) + 0.08 * uniform_filter1d(rng.normal(0, 1, len(t)).astype(np.float32), size=12)
        return (sig * env).astype(np.float32)
    if kind == "stamp_soft":
        d = 0.18
        t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
        env = np.exp(-t * 22.0) * (1.0 - np.exp(-t * 300.0))
        return (0.26 * np.sin(2 * np.pi * (150 * np.exp(-t * 8.0) + 52) * t) * env).astype(np.float32)
    if kind == "sparkle_ding":
        d = 0.44
        t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
        env = np.exp(-t * 7.2) * (1.0 - np.exp(-t * 200.0))
        sig = 0.11 * np.sin(2 * np.pi * 880.0 * t) + 0.07 * np.sin(2 * np.pi * 1318.5 * t)
        return (sig * env).astype(np.float32)
    if kind == "tea_chime":
        d = 0.68
        t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
        sig = np.zeros_like(t)
        for off, f in ((0.0, 277.18), (0.09, 329.63), (0.18, 440.00), (0.27, 554.37)):
            m = t >= off
            dt = t[m] - off
            sig[m] += 0.08 * np.sin(2 * np.pi * f * dt) * np.exp(-dt * 5.4) * (1.0 - np.exp(-dt * 190.0))
        return sig.astype(np.float32)
    # warm_chord
    d = 0.76
    t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
    env = np.exp(-t * 4.0) * (1.0 - np.exp(-t * 85.0))
    sig = (
        0.07 * np.sin(2 * np.pi * 220.00 * t)
        + 0.06 * np.sin(2 * np.pi * 277.18 * t)
        + 0.06 * np.sin(2 * np.pi * 329.63 * t)
        + 0.05 * np.sin(2 * np.pi * 415.30 * t)
    )
    return (sig * env).astype(np.float32)


def load_extra_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray | None:
    candidates = [
        TOPIC_DIR / "sfx_assets" / name,
        ROOT_DIR / "assets/voices/bubududu" / name,
        ROOT_DIR / "assets/sound_meme" / name,
    ]
    for p in candidates:
        if p.exists():
            tmp_wav = OUT_DIR / f"_tmp_{p.stem}.wav"
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(p), "-ac", "1", "-ar", str(sr), "-t", "2.6", str(tmp_wav),
            ])
            wav, r = sf.read(str(tmp_wav), dtype="float32")
            try:
                tmp_wav.unlink()
            except Exception:
                pass
            if wav.ndim > 1:
                wav = wav.mean(axis=1)
            wav = _trim_silence(wav, r, thresh=0.008, pad_ms=40.0)
            wav = _normalize_rms(wav, 0.080)
            fade = min(len(wav), int(0.18 * sr))
            if fade > 8:
                wav[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
            return wav.astype(np.float32)
    return None


def synth_rosewood_lofi(total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 86 BPM Rosewood Tea Table Lo-Fi Groove (Amaj7 -> F#m7 -> Dmaj7 -> E6)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 86.0
    beat = 60.0 / bpm
    bar = beat * 4.0

    chords = [
        ([220.00, 277.18, 329.63, 415.30], 110.00),  # Amaj7
        ([185.00, 220.00, 277.18, 329.63], 92.50),   # F#m7
        ([146.83, 185.00, 220.00, 277.18], 73.42),   # Dmaj7
        ([164.81, 207.65, 246.94, 277.18], 82.41),   # E6
    ]
    n_bars = int(math.ceil(total_sec / bar))
    for b_idx in range(n_bars):
        c_freqs, bass_f = chords[b_idx % len(chords)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b1 <= b0:
            break
        t = np.arange(b1 - b0, dtype=np.float32) / float(sr)
        env = np.minimum(1.0, t / 0.20) * np.minimum(1.0, (t[-1] - t + 1e-4) / 0.32)
        pl = np.zeros_like(t)
        pr = np.zeros_like(t)
        for ci, f in enumerate(c_freqs):
            tone = 0.048 * np.sin(2 * np.pi * f * t + ci * 0.35) + 0.010 * np.sin(2 * np.pi * f * 2.0 * t)
            if ci % 2 == 0:
                pl += tone
                pr += tone * 0.72
            else:
                pr += tone
                pl += tone * 0.72
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env

        for bh in (0.0, 2.5):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.3 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.3) * (1.0 - np.exp(-bt * 70.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        for hi, hpos in enumerate((0.0, 1.0, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.0 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.038 * np.sin(2 * np.pi * f * pt) + 0.010 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 5.6) * (1.0 - np.exp(-pt * 190.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.86 if hi % 2 == 0 else 0.52)
            bgm[s0 : s0 + ln, 1] += pluck * (0.52 if hi % 2 == 0 else 0.86)

    fade_in = min(n, int(1.1 * sr))
    fade_out = min(n, int(2.7 * sr))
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
            "extra_sfx": str(cue.get("extra_sfx", "")),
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

        sfx = make_tea_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.42
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.42

        if item["extra_sfx"]:
            esfx = load_extra_sfx(item["extra_sfx"], TARGET_SAMPLE_RATE)
            if esfx is not None:
                ex0 = max(0, s0 - int(0.16 * TARGET_SAMPLE_RATE))
                ex1 = min(n_total, ex0 + len(esfx))
                sfx_track[ex0:ex1, 0] += esfx[: ex1 - ex0] * 0.45
                sfx_track[ex0:ex1, 1] += esfx[: ex1 - ex0] * 0.45

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_rosewood_lofi(total_sec, TARGET_SAMPLE_RATE)
    win = int(0.22 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.50 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)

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
        tl = []
        for idx, c in enumerate(sc["cues"]):
            ls = 0.0 if idx == 0 else max(0.0, round(c["start"] - s0 - 0.04, 3))
            le = round(c["end"] - s0, 3)
            tl.append({"local_start": ls, "local_end": le, "focus_slot": c["focus_slot"], "voice": c["voice"]})
        sc["focus_timeline"] = tl

    report = {
        "total_duration_sec": round(total_sec, 3),
        "sample_rate": TARGET_SAMPLE_RATE,
        "cue_count": len(placed),
        "scenes": scenes,
        "cues": placed,
    }
    TIMING_REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines = []
    for i, c in enumerate(placed, 1):
        srt_lines.append(str(i))
        srt_lines.append(f"{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}")
        srt_lines.append(c["subtitle"])
        srt_lines.append("")
    SRT_PATH.write_text("\n".join(srt_lines), encoding="utf-8")

    print(f"[DONE] Master audio {MASTER_AUDIO_PATH} ({total_sec:.2f}s) | {len(scenes)} scenes | {len(placed)} cues")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_master_audio(force_tts=args.force_tts)


if __name__ == "__main__":
    main()

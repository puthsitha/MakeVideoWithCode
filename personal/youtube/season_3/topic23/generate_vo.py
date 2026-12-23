"""
Personal YouTube Season 3 — Topic 23 (Bubu & Dudu Edition):
Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav [Bubu] + khunneary_female.wav [Dudu])
+ Richer Layered Sound Effects:
    * Selective BubuDudu SFX (dudu_ringtone.wav, bubu_ataaata.wav)
    * Selective meme/morning SFX (snore-mimimimimimi.mp3, bing-bing-bing.mp3, click.mp3)
    * Procedural UI SFX (whoosh_page, paper_note, stamp_soft, morning_chime, sparkle_ding, warm_chord)
+ Original 98 BPM Bright Acoustic Sunrise Lo-Fi Groove (-16 LUFS)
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
        "id": "00a_cold_alarm", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_morning", "focus_slot": 0, "gap_before": 0.40,
        "sfx": "whoosh_page", "extra_sfx": "dudu_ringtone.wav",
        "tts_text": "បើកភ្នែកពេលព្រឹកឡើង ចាប់ទូរស័ព្ទមើលភ្លាម... ប្រយ័ត្នខូចអារម្មណ៍ និងថាមពលពេញមួយថ្ងៃ!",
        "subtitle": "បើកភ្នែកចាប់ទូរស័ព្ទ → ខូចអារម្មណ៍មួយថ្ងៃ?",
    },
    {
        "id": "00b_cold_snooze", "voice": "dudu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_morning", "focus_slot": 1, "gap_before": 0.30,
        "sfx": "paper_note", "extra_sfx": "snore-mimimimimimi.mp3",
        "tts_text": "ម៉ោងរោទ៍ក៏ចុចពន្យារម្តងដប់នាទី ហើយដៃចាប់អូសមើលព័ត៌មានតានតឹង ទាំងមិនទាន់លាងមុខផង!",
        "subtitle": "ពន្យារម៉ោង & អូសមើលរឿងតានតឹង!",
    },
    {
        "id": "00c_cold_truth", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_morning", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "របៀបដែលអ្នកចាប់ផ្តើមពេលព្រឹក គឺជារបៀបដែលអ្នកនឹងរស់នៅពេញមួយថ្ងៃ!",
        "subtitle": "ឈ្នះពេលព្រឹក = ឈ្នះពេញមួយថ្ងៃ!",
    },

    # SCENE 2: TITLE COVER
    {
        "id": "01a_title_welcome", "voice": "dudu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "morning_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ Season បី ភាគទីម្ភៃបី៖ សាមសិបនាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ!",
        "subtitle": "Season 3 • EP 23៖ ៣០ នាទីដំបូងពេលព្រឹក!",
    },
    {
        "id": "01b_title_roadmap", "voice": "bubu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ប៊ូប៊ូ និងឌូឌូ នឹងបង្ហាញពី ក្បួនបីជំហានងាយៗ ក្រាហ្វថាមពលពេញមួយថ្ងៃ និងតារាងប្តូរទម្លាប់!",
        "subtitle": "៣ ឧបករណ៍៖ ក្បួន 3 ជំហាន • ក្រាហ្វ • តារាង!",
    },

    # SCENE 3: 30-MIN TIMELINE WIDGET
    {
        "id": "02a_time_water", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 30-Min Reset",
        "visual": "yt_morning_timeline", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "sparkle_ding",
        "tts_text": "ដប់នាទីដំបូង៖ ផឹកទឹកមួយកែវឲ្យស្រស់ស្រាយ ហើយកុំទាន់ប៉ះទូរស័ព្ទឲ្យសោះ!",
        "subtitle": "0–10 នាទី៖ ទឹកមួយកែវ & កុំប៉ះទូរស័ព្ទ!",
    },
    {
        "id": "02b_time_sun", "voice": "dudu", "chapter_idx": 2, "chapter_label": "03 30-Min Reset",
        "visual": "yt_morning_timeline", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "morning_chime",
        "tts_text": "ដប់នាទីទីពីរ៖ បើកបង្អួចទទួលពន្លឺថ្ងៃព្រឹកប្រាំនាទី ពត់ខ្លួនតិចៗ និងដកដង្ហើមវែងៗ!",
        "subtitle": "10–20 នាទី៖ ពន្លឺថ្ងៃព្រឹក & ពត់ខ្លួន!",
    },
    {
        "id": "02c_time_top1", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 30-Min Reset",
        "visual": "yt_morning_timeline", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ដប់នាទីចុងក្រោយ៖ សរសេររឿងសំខាន់បំផុតតែមួយ ដែលត្រូវធ្វើឲ្យចប់នៅថ្ងៃនេះ មុនបើកមើលសារការងារ!",
        "subtitle": "20–30 នាទី៖ រឿងសំខាន់បំផុត ១!",
    },

    # SCENE 4: WHY SCROLLING HURTS
    {
        "id": "03a_why_snooze", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Brain Hijacked",
        "visual": "yt_why_scroll_hurts", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "stamp_soft", "extra_sfx": "bubu_ataaata.wav",
        "tts_text": "ទីមួយ៖ ចុចពន្យារម៉ោងរោទ៍ម្តងដប់នាទី ធ្វើឲ្យខួរក្បាលកាន់តែវិលមុខ និងងើបឡើងទាំងប្រញាប់!",
        "subtitle": "១. ពន្យារម៉ោង → ខួរក្បាលកាន់តែវិលមុខ!",
    },
    {
        "id": "03b_why_comp", "voice": "bubu", "chapter_idx": 3, "chapter_label": "04 Brain Hijacked",
        "visual": "yt_why_scroll_hurts", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ទីពីរ៖ សាមសិបនាទីដំបូង ខួរក្បាលងាយទទួលឥទ្ធិពលបំផុត! អូសឃើញរឿងតានតឹង អារម្មណ៍ក៏ធ្លាក់ចុះភ្លាម!",
        "subtitle": "២. អូសឃើញរឿងតានតឹង → អារម្មណ៍ធ្លាក់!",
    },
    {
        "id": "03c_why_rush", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Brain Hijacked",
        "visual": "yt_why_scroll_hurts", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ទីបី៖ ភ្លេចញ៉ាំបាយព្រឹក ហើយទៅដល់កន្លែងធ្វើការទាំងមួម៉ៅ និងអស់កម្លាំងតាំងពីម៉ោងប្រាំបួន!",
        "subtitle": "៣. ភ្លេចបាយព្រឹក → អស់កម្លាំងម៉ោង 9 AM!",
    },

    # SCENE 5: ENERGY CURVE
    {
        "id": "04a_cur_crash", "voice": "dudu", "chapter_idx": 4, "chapter_label": "05 Energy Curve",
        "visual": "yt_energy_curve", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វថាមពលនេះ៖ អ្នកដែលអូសទូរស័ព្ទភ្លាមពេលព្រឹក ថាមពលធ្លាក់ចុះយ៉ាងលឿនតាំងពីម៉ោងប្រាំបួន!",
        "subtitle": "អូសទូរស័ព្ទ → ថាមពលធ្លាក់តាំងពី 9 AM!",
    },
    {
        "id": "04b_cur_high", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 Energy Curve",
        "visual": "yt_energy_curve", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding", "extra_sfx": "bing-bing-bing.mp3",
        "tts_text": "ចំណែកអ្នកអនុវត្តក្បួនសាមសិបនាទី ថាមពល និងការផ្តោតអារម្មណ៍រឹងមាំពេញមួយថ្ងៃ!",
        "subtitle": "ក្បួន 30 នាទី → ថាមពលខ្ពស់ពេញថ្ងៃ!",
    },
    {
        "id": "04c_cur_win", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 Energy Curve",
        "visual": "yt_energy_curve", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ដើរចេញពីផ្ទះដោយស្នាមញញឹម ផ្តោតអារម្មណ៍ល្អ និងធ្វើការលឿនជាងមុនពីរដង!",
        "subtitle": "ស្នាមញញឹម • ផ្តោតល្អ • លឿនជាងមុន!",
    },

    # SCENE 6: SUNLIGHT & BREAKFAST
    {
        "id": "05a_sun_body", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Body & Mind",
        "visual": "yt_sunlight_stretch", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "morning_chime",
        "tts_text": "ទទួលពន្លឺថ្ងៃប្រាំនាទី ពត់ខ្លួនតិចៗ និងដកដង្ហើមវែងៗ — ថាមពលរាងកាយនឹងភ្ញាក់ឡើងវិញយ៉ាងស្រស់ស្រាយ!",
        "subtitle": "ពន្លឺថ្ងៃ 5 នាទី + ពត់ខ្លួន!",
    },
    {
        "id": "05b_sun_food", "voice": "dudu", "chapter_idx": 5, "chapter_label": "06 Body & Mind",
        "visual": "yt_sunlight_stretch", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "អង្គុយញ៉ាំអាហារពេលព្រឹកស្ងប់ៗ រួចសរសេរកិច្ចការសំខាន់បំផុតតែមួយ មុនបើកមើលសារការងារ!",
        "subtitle": "បាយព្រឹកស្ងប់ៗ + កិច្ចការសំខាន់ ១!",
    },
    {
        "id": "05c_sun_ready", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Body & Mind",
        "visual": "yt_sunlight_stretch", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ពេលរាងកាយ និងខួរក្បាលរួចរាល់ ពេញមួយថ្ងៃរបស់អ្នកនឹងស្រាលស្រួល និងមានក្តីសុខ!",
        "subtitle": "រាងកាយ & ខួរក្បាលរួចរាល់ = ថ្ងៃស្រាលស្រួល!",
    },

    # SCENE 7: HABIT SWAP MATRIX
    {
        "id": "06a_mat_phone", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_morning_matrix", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "paper_note", "extra_sfx": "click.mp3",
        "tts_text": "ប្តូរទីមួយ៖ ពីចុចពន្យារម៉ោង និងអូសទូរស័ព្ទ ទៅជាផឹកទឹកមួយកែវ និងទទួលពន្លឺថ្ងៃ!",
        "subtitle": "១. អូសទូរស័ព្ទ → ទឹកមួយកែវ & ពន្លឺថ្ងៃ!",
    },
    {
        "id": "06b_mat_calm", "voice": "dudu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_morning_matrix", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "stamp_soft", "extra_sfx": "click.mp3",
        "tts_text": "ប្តូរទីពីរ៖ ពីងើបយឺតប្រញាប់ប្រញាល់ ទៅជាញ៉ាំបាយព្រឹកស្ងប់ៗ និងពត់ខ្លួន!",
        "subtitle": "២. ប្រញាប់ភ្លេចបាយ → បាយព្រឹកស្ងប់ៗ!",
    },
    {
        "id": "06c_mat_focus", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_morning_matrix", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ប្តូរទីបី៖ ពីរវល់តាមសារអ្នកដទៃ ទៅជាសរសេររឿងសំខាន់បំផុតតែមួយ ធ្វើឲ្យចប់មុនគេ!",
        "subtitle": "៣. រវល់តាមគេ → រឿងសំខាន់បំផុត ១!",
    },

    # SCENE 8: HIGH ENERGY
    {
        "id": "07a_win_sharp", "voice": "bubu", "chapter_idx": 7, "chapter_label": "08 Win The Day",
        "visual": "yt_high_energy", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "sparkle_ding",
        "tts_text": "ពេលខួរក្បាលភ្លឺស្វាង អ្នកនឹងបញ្ចប់កិច្ចការធំៗបានតាំងពីមុនថ្ងៃត្រង់!",
        "subtitle": "បញ្ចប់កិច្ចការធំមុនថ្ងៃត្រង់!",
    },
    {
        "id": "07b_win_smile", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Win The Day",
        "visual": "yt_high_energy", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "morning_chime",
        "tts_text": "ហើយអារម្មណ៍ល្អតាំងពីដើមថ្ងៃ ក៏ធ្វើឲ្យទំនាក់ទំនងជាមួយមិត្តរួមការងារកាន់តែកក់ក្តៅ!",
        "subtitle": "អារម្មណ៍ល្អ → ទំនាក់ទំនងកាន់តែកក់ក្តៅ!",
    },
    {
        "id": "07c_win_quote", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Win The Day",
        "visual": "yt_high_energy", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ចាំទុកណា... របៀបដែលអ្នកចាប់ផ្តើមពេលព្រឹក គឺជារបៀបដែលអ្នកនឹងរស់នៅពេញមួយថ្ងៃ!",
        "subtitle": "ចាប់ផ្តើមព្រឹកល្អ = ពេញមួយថ្ងៃល្អ!",
    },

    # SCENE 9: OUTRO
    {
        "id": "08a_out_12", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep23", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "សង្ខេបខ្លីៗ៖ មួយ ផឹកទឹកមួយកែវ និងកុំប៉ះទូរស័ព្ទ។ ពីរ ទទួលពន្លឺថ្ងៃព្រឹកប្រាំនាទី និងពត់ខ្លួន!",
        "subtitle": "១–២៖ ទឹក • គ្មានទូរស័ព្ទ • ពន្លឺថ្ងៃ!",
    },
    {
        "id": "08b_out_3", "voice": "dudu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep23", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "morning_chime",
        "tts_text": "បី សរសេររឿងសំខាន់បំផុតតែមួយ! ប៊ូប៊ូ និងឌូឌូ សូមជូនពរឲ្យព្រឹកស្អែករបស់អ្នកស្រស់ស្រាយ!",
        "subtitle": "៣. រឿងសំខាន់បំផុត ១!",
    },
    {
        "id": "08c_out_cta", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep23", "focus_slot": 2, "gap_before": 0.30,
        "sfx": "warm_chord",
        "tts_text": "ស្អែកព្រឹកអ្នកចង់ចាប់ផ្តើមទម្លាប់អ្វីមុនគេ? Comment ប្រាប់ផង ហើយ Subscribe តាមដានភាគទីម្ភៃបួន!",
        "subtitle": "ភាគបន្ទាប់ EP 24៖ កុំខ្លាចសួរ រៀនលឿន 2x!",
    },
]


def prepare_reference_voices() -> Dict[str, Path]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, Path] = {}
    for key, dst in REF_MONO_PATHS.items():
        if dst.exists() and dst.stat().st_size > 1000:
            out[key] = dst
            continue
        src = VOICE_SAMPLES[key]
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample: {src}")
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(dst),
        ])
        out[key] = dst
    return out


def resample_linear(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or wav.size == 0:
        return wav.astype(np.float32)
    n_out = max(1, int(round(len(wav) * float(dst_sr) / float(src_sr))))
    x_old = np.linspace(0.0, 1.0, len(wav), dtype=np.float64)
    x_new = np.linspace(0.0, 1.0, n_out, dtype=np.float64)
    return np.interp(x_new, x_old, wav).astype(np.float32)


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012, pad_sec: float = 0.06) -> np.ndarray:
    if wav.size == 0:
        return wav
    env = maximum_filter1d(np.abs(wav), size=max(1, int(0.02 * sr)))
    idx = np.where(env > thresh)[0]
    if idx.size == 0:
        return wav
    pad = int(pad_sec * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def _has_cuda() -> bool:
    try:
        import torch
        return bool(torch.cuda.is_available())
    except Exception:
        return False


def synthesize_all_cues(ref_paths: Dict[str, Path], force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    SEGMENTS_DIR.mkdir(parents=True, exist_ok=True)
    results: Dict[str, Tuple[np.ndarray, int]] = {}
    todo: List[Dict[str, object]] = []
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

    if _has_cuda():
        print(f"[TTS-CUDA] Loading {HF_CUDA_REPO_ID} on CUDA T4 GPU for {len(todo)}/{len(CUES)} cues...")
        from voxcpm import VoxCPM

        model = VoxCPM.from_pretrained(HF_CUDA_REPO_ID, load_denoiser=False)
        sr_model = int(getattr(model.tts_model, "sample_rate", 48000))
        for cue in todo:
            cid = str(cue["id"])
            voice_key = str(cue["voice"])
            ref_path = str(ref_paths[voice_key])
            text = str(cue["tts_text"])
            print(f"  [TTS-CUDA:{voice_key.upper()}] {cid}...", flush=True)
            wav = model.generate(
                text=text, reference_wav_path=ref_path,
                cfg_value=2.0, inference_timesteps=10, normalize=False,
            )
            wav = np.asarray(wav, dtype=np.float32).squeeze()
            wav = trim_silence(wav, sr_model)
            peak = float(np.max(np.abs(wav)) + 1e-8)
            wav = (wav / peak) * 0.88
            sf.write(str(SEGMENTS_DIR / f"{cid}.wav"), wav, sr_model)
            wav48 = resample_linear(wav, sr_model, TARGET_SAMPLE_RATE)
            results[cid] = (wav48, TARGET_SAMPLE_RATE)
            print(f"    -> {len(wav48) / TARGET_SAMPLE_RATE:.2f}s", flush=True)
        return results

    assert platform.machine() == "arm64", "No CUDA GPU found and not Apple Silicon arm64!"
    from mlx_audio.tts.utils import load_model

    model = load_model(HF_MLX_REPO_ID)
    for cue in todo:
        cid = str(cue["id"])
        voice_key = str(cue["voice"])
        ref_path = str(ref_paths[voice_key])
        chunks = []
        sr_out = 24000
        for res in model.generate(text=str(cue["tts_text"]), ref_audio=ref_path, cfg_value=2.0, inference_timesteps=10):
            audio = np.asarray(res.audio, dtype=np.float32).squeeze()
            if audio.size:
                chunks.append(audio)
            if getattr(res, "sample_rate", None):
                sr_out = int(res.sample_rate)
        wav = np.concatenate(chunks) if chunks else np.zeros(int(0.5 * sr_out), dtype=np.float32)
        wav = trim_silence(wav, sr_out)
        peak = float(np.max(np.abs(wav)) + 1e-8)
        wav = (wav / peak) * 0.88
        sf.write(str(SEGMENTS_DIR / f"{cid}.wav"), wav, sr_out)
        results[cid] = (resample_linear(wav, sr_out, TARGET_SAMPLE_RATE), TARGET_SAMPLE_RATE)
    return results


def make_morning_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2301)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.24
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2302)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * 0.18 + 0.09 * np.sin(2 * np.pi * 587.33 * t)) * env
    if name == "morning_chime":
        n = int(0.75 * sr)
        t = np.linspace(0.0, 0.75, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 4.8) * (1.0 - np.exp(-t * 95.0))
        return (0.14 * np.sin(2 * np.pi * 587.33 * t) + 0.10 * np.sin(2 * np.pi * 880.00 * t) + 0.07 * np.sin(2 * np.pi * 1174.66 * t)) * env
    if name == "sparkle_ding":
        n = int(0.65 * sr)
        t = np.linspace(0.0, 0.65, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 5.6) * (1.0 - np.exp(-t * 110.0))
        return (0.14 * np.sin(2 * np.pi * 783.99 * t) + 0.10 * np.sin(2 * np.pi * 1174.66 * t) + 0.07 * np.sin(2 * np.pi * 1567.98 * t)) * env
    if name == "stamp_soft":
        n = int(0.22 * sr)
        t = np.linspace(0.0, 0.22, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 25.0)
        return (0.28 * np.sin(2 * np.pi * 196.0 * t) + 0.08 * np.sin(2 * np.pi * 392.0 * t)) * env
    # warm_chord (Gmaj9 sunrise)
    n = int(0.95 * sr)
    t = np.linspace(0.0, 0.95, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 50.0))
    freqs = [196.00, 246.94, 293.66, 369.99, 440.00]
    sig = sum(0.056 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def load_extra_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray | None:
    candidates = [
        TOPIC_DIR / "sfx_assets" / filename,
        ROOT_DIR / "assets/voices/bubududu" / filename,
        ROOT_DIR / "assets/sound_meme" / filename,
    ]
    for p in candidates:
        if not p.exists():
            continue
        tmp_wav = OUT_DIR / f"_tmp_sfx_{p.stem}.wav"
        try:
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(p), "-ac", "1", "-ar", str(sr), "-t", "1.4", str(tmp_wav),
            ])
            w, _ = sf.read(str(tmp_wav), dtype="float32")
            tmp_wav.unlink(missing_ok=True)
            if w.ndim > 1:
                w = np.mean(w, axis=1)
            if len(w) > int(0.2 * sr):
                fade = int(0.14 * sr)
                w[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
            pk = float(np.max(np.abs(w)) + 1e-8)
            return (w / pk) * 0.44
        except Exception:
            if tmp_wav.exists():
                tmp_wav.unlink(missing_ok=True)
    return None


def synth_sunrise_lofi(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 98 BPM Bright Acoustic Sunrise Lo-Fi Groove (Gmaj7 -> Em7 -> Cmaj7 -> D6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 98.0
    bar = 4.0 * beat
    chords = [
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [164.81, 196.00, 246.94, 293.66],  # Em7
        [130.81, 164.81, 196.00, 246.94],  # Cmaj7
        [146.83, 185.00, 220.00, 246.94],  # D6
    ]
    basses = [49.00, 41.20, 65.41, 73.42]
    n_bars = int(math.ceil(duration_sec / bar))

    for b_idx in range(n_bars):
        c_freqs = chords[b_idx % len(chords)]
        bass_f = basses[b_idx % len(basses)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b0 >= n:
            break
        lt = np.arange(b1 - b0, dtype=np.float32) / float(sr)

        env = np.maximum(0.0, np.sin(np.pi * np.clip(lt / bar, 0.0, 1.0))) ** 0.55
        pl = np.zeros_like(lt)
        pr = np.zeros_like(lt)
        for fi, f in enumerate(c_freqs):
            tone = 0.038 * np.sin(2 * np.pi * f * lt)
            if fi % 2 == 0:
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
            b_sig = 0.11 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.5) * (1.0 - np.exp(-bt * 75.0))
            bgm[s0 : s0 + ln, 0] += b_sig
            bgm[s0 : s0 + ln, 1] += b_sig

        for hi, hpos in enumerate((0.0, 0.5, 1.5, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(0.95 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.044 * np.sin(2 * np.pi * f * pt) + 0.012 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 6.4) * (1.0 - np.exp(-pt * 210.0))
            bgm[s0 : s0 + ln, 0] += pluck * (0.86 if hi % 2 == 0 else 0.52)
            bgm[s0 : s0 + ln, 1] += pluck * (0.52 if hi % 2 == 0 else 0.86)

    fade_in = min(n, int(1.0 * sr))
    fade_out = min(n, int(2.6 * sr))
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

        sfx = make_morning_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.42
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.42

        if item["extra_sfx"]:
            esfx = load_extra_sfx(item["extra_sfx"], TARGET_SAMPLE_RATE)
            if esfx is not None:
                ex0 = max(0, s0 - int(0.16 * TARGET_SAMPLE_RATE))
                ex1 = min(n_total, ex0 + len(esfx))
                sfx_track[ex0:ex1, 0] += esfx[: ex1 - ex0] * 0.48
                sfx_track[ex0:ex1, 1] += esfx[: ex1 - ex0] * 0.48

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_sunrise_lofi(total_sec, TARGET_SAMPLE_RATE)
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
        s1 = float(sc["scene_end"])
        tl = []
        for idx, c in enumerate(sc["cues"]):
            ls = 0.0 if idx == 0 else max(0.0, round(c["start"] - s0 - 0.04, 3))
            le = round(s1 - s0, 3) if idx == len(sc["cues"]) - 1 else max(ls + 0.1, round(sc["cues"][idx + 1]["start"] - s0 - 0.04, 3))
            tl.append({"focus_slot": int(c["focus_slot"]), "local_start": ls, "local_end": le, "cue_id": c["id"], "voice": c["voice"]})
        sc["focus_timeline"] = tl

    report = {
        "topic": "Personal YouTube Season 3 Topic 23 (Bubu & Dudu) — ៣០ នាទីដំបូងពេលព្រឹក",
        "voice_samples": {k: str(v.relative_to(ROOT_DIR)) if v.is_relative_to(ROOT_DIR) else str(v) for k, v in VOICE_SAMPLES.items()},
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

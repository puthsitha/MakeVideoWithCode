"""
Personal YouTube Season 3 — Topic 22 (Bubu & Dudu Edition):
Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav [Bubu] + khunneary_female.wav [Dudu])
+ Richer Layered Sound Effects:
    * Selective BubuDudu reaction SFX (bubu_duriduri.wav, dudu.wav)
    * Selective cozy/reaction meme SFX (huh.mp3, blush-rizz-sound.mp3, click.mp3)
    * Procedural UI SFX (whoosh_page, heart_pop, paper_note, stamp_soft, sparkle_ding, soft_chime, warm_chord)
+ Original 92 BPM Blush Peach Cozy Cafe Lo-Fi Groove (-16 LUFS)
Runs on Google Colab CUDA T4 (`openbmb/VoxCPM2`) OR local Apple Silicon (`mlx-audio`).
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
        "id": "00a_cold_fine", "voice": "dudu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_read_mind", "focus_slot": 0, "gap_before": 0.40,
        "sfx": "whoosh_page", "extra_sfx": "dudu.wav",
        "tts_text": "មាត់ប្រាប់ថាអត់អីទេ តែក្នុងចិត្តសង្ឃឹមថាដៃគូនឹងយល់ដោយខ្លួនឯង... ធ្លាប់ធ្វើបែបនេះអត់?",
        "subtitle": "មាត់ថា «អត់អីទេ» តែចិត្តចង់ឲ្យគេដឹង?",
    },
    {
        "id": "00b_cold_guess", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_read_mind", "focus_slot": 1, "gap_before": 0.30,
        "sfx": "paper_note", "extra_sfx": "huh.mp3",
        "tts_text": "ពេលឌូឌូខឹង តែប្រាប់ថា «អូនអត់អីទេ»... ប៊ូប៊ូក៏ចាប់ផ្តើមភ័យ ព្រោះមិនដឹងថាខ្លួនឯងខុសត្រង់ណា!",
        "subtitle": "ប៊ូប៊ូភ័យ មិនដឹងថាខុសត្រង់ណា!",
    },
    {
        "id": "00c_cold_truth", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_read_mind", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ការពិតគឺ គ្មានអ្នកណាអាចអានចិត្តអ្នកដទៃបានឡើយ! និយាយត្រង់ៗដោយទន់ភ្លន់ ទើបស្រឡាញ់គ្នាបានយូរ!",
        "subtitle": "គ្មានអ្នកណាអានចិត្តគេបានឡើយ!",
    },

    # SCENE 2: TITLE COVER
    {
        "id": "01a_title_welcome", "voice": "dudu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "sparkle_ding",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ Season បី ភាគទីម្ភៃពីរ៖ កុំរំពឹងឲ្យដៃគូ «អានចិត្ត» អ្នក!",
        "subtitle": "Season 3 • EP 22៖ កុំរំពឹងឲ្យដៃគូ «អានចិត្ត»!",
    },
    {
        "id": "01b_title_roadmap", "voice": "bubu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ប៊ូប៊ូ និងឌូឌូ នឹងបង្ហាញពី វដ្តទាយចិត្តខុស ក្រាហ្វភាពជិតស្និទ្ធ និងប្រយោគនិយាយត្រង់បីបែប!",
        "subtitle": "៣ ឧបករណ៍៖ វដ្តទាយខុស • ក្រាហ្វ • ប្រយោគ 3 បែប!",
    },

    # SCENE 3: MIND-READING LOOP WIDGET
    {
        "id": "02a_loop_hint", "voice": "dudu", "chapter_idx": 2, "chapter_label": "03 Guessing Trap",
        "visual": "yt_mind_read_loop", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "stamp_soft",
        "tts_text": "ជំហានទីមួយ៖ ពេលតូចចិត្ត តែឆ្លើយថា «អូនអត់អីទេ» ហើយរំពឹងឲ្យប៊ូប៊ូដឹងដោយខ្លួនឯង!",
        "subtitle": "១. «អត់អីទេ» តែចិត្តកំពុងតូចចិត្ត!",
    },
    {
        "id": "02b_loop_miss", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 Guessing Trap",
        "visual": "yt_mind_read_loop", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "paper_note", "extra_sfx": "bubu_duriduri.wav",
        "tts_text": "ជំហានទីពីរ៖ ប៊ូប៊ូខំទិញកាហ្វេមកលួង ខំនិយាយលេងឲ្យសើច — តែទាយមិនចំចំណុច កាន់តែធ្វើឲ្យធុញ!",
        "subtitle": "២. ទិញកាហ្វេទាយខុស → កាន់តែធុញថប់!",
    },
    {
        "id": "02c_loop_wall", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 Guessing Trap",
        "visual": "yt_mind_read_loop", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ជំហានទីបី៖ ការស្មានខុសច្រើនដង បង្កើតជាជញ្ជាំងមើលមិនឃើញ ធ្វើឲ្យទាំងពីរនាក់ហត់ចិត្ត!",
        "subtitle": "៣. កើតជញ្ជាំងមើលមិនឃើញ → ហត់ចិត្តទាំង ២!",
    },

    # SCENE 4: INVISIBLE WALL
    {
        "id": "03a_wall_a", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Two Sides",
        "visual": "yt_invisible_wall", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "paper_note",
        "tts_text": "ម្ខាងគិតថា «បើស្រឡាញ់ពិត ត្រូវតែដឹងចិត្តខ្ញុំ!» តែក្តីស្រឡាញ់ មិនមែនជាវេទមន្តអានគំនិតទេ!",
        "subtitle": "ម្ខាង៖ «បើស្រឡាញ់ ត្រូវតែដឹងចិត្ត!»",
    },
    {
        "id": "03b_wall_b", "voice": "bubu", "chapter_idx": 3, "chapter_label": "04 Two Sides",
        "visual": "yt_invisible_wall", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "stamp_soft",
        "tts_text": "ឯម្ខាងទៀតគិតថា «បើមិនប្រាប់ តើឲ្យដឹងយ៉ាងម៉េច?» ដល់ទាយខុសច្រើនដង ក៏លែងហ៊ាននិយាយ!",
        "subtitle": "ម្ខាងទៀត៖ «បើមិនប្រាប់ ដឹងយ៉ាងម៉េច?»",
    },
    {
        "id": "03c_wall_fix", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Two Sides",
        "visual": "yt_invisible_wall", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "heart_pop",
        "tts_text": "ដំណោះស្រាយងាយបំផុត គឺបំបែកជញ្ជាំងនេះដោយពាក្យត្រង់ៗ និងសំឡេងទន់ភ្លន់!",
        "subtitle": "បំបែកជញ្ជាំងដោយពាក្យត្រង់ & ទន់ភ្លន់!",
    },

    # SCENE 5: CLOSENESS CURVE
    {
        "id": "04a_cur_drift", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 Closeness Curve",
        "visual": "yt_closeness_curve", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "មើលក្រាហ្វនេះ៖ បើទុកឲ្យទាយចិត្តគ្នារហូត ដល់ពេលឈ្លោះគ្នាលើកទីដប់ ភាពជិតស្និទ្ធធ្លាក់ចុះជិតសូន្យ!",
        "subtitle": "ទាយចិត្តរហូត → កាន់តែឆ្ងាយពីគ្នា!",
    },
    {
        "id": "04b_cur_close", "voice": "dudu", "chapter_idx": 4, "chapter_label": "05 Closeness Curve",
        "visual": "yt_closeness_curve", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ផ្ទុយទៅវិញ បើប្រាប់ត្រង់ៗដោយកក់ក្តៅ រាល់ការយល់ច្រឡំ នឹងក្លាយជាឱកាសឲ្យកាន់តែជិតស្និទ្ធ!",
        "subtitle": "និយាយត្រង់ → កាន់តែជិតស្និទ្ធ!",
    },
    {
        "id": "04c_cur_peace", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 Closeness Curve",
        "visual": "yt_closeness_curve", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "មិនបាច់ឈ្លោះរឿងតូចៗ ព្រោះអ្នកទាំងពីរដឹងច្បាស់ពីរបៀបមើលថែចិត្តគ្នា!",
        "subtitle": "ឈប់ឈ្លោះរឿងតូចៗ — យល់ចិត្តគ្នា!",
    },

    # SCENE 6: SPEAK KINDLY EXAMPLES
    {
        "id": "05a_ex_hug", "voice": "dudu", "chapter_idx": 5, "chapter_label": "06 Speak Kindly",
        "visual": "yt_speak_kindly", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "heart_pop",
        "tts_text": "ឧទាហរណ៍ទីមួយ៖ «ថ្ងៃនេះអូនហត់ណាស់ សុំឱបមួយភ្លែតបានអត់?» ខ្លី ទន់ភ្លន់ តែចំបេះដូង!",
        "subtitle": "«ថ្ងៃនេះអូនហត់ណាស់ សុំឱបមួយភ្លែតបានអត់?»",
    },
    {
        "id": "05b_ex_text", "voice": "dudu", "chapter_idx": 5, "chapter_label": "06 Speak Kindly",
        "visual": "yt_speak_kindly", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "ទីពីរ៖ «ពេលបងរវល់ សុំឆ្លើយសារមួយម៉ាត់ផង កុំឲ្យអូនបារម្ភ!» ច្បាស់លាស់ និងគ្មានការស្តីបន្ទោស!",
        "subtitle": "«ពេលបងរវល់ សុំឆ្លើយសារមួយម៉ាត់ផង!»",
    },
    {
        "id": "05c_ex_win", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Speak Kindly",
        "visual": "yt_speak_kindly", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ប៊ូប៊ូលឺបែបនេះភ្លាម នឹងសប្បាយចិត្តធ្វើតាមដោយគ្មានសម្ពាធ និងដឹងច្បាស់ថាកំពុងធ្វើឲ្យឌូឌូញញឹម!",
        "subtitle": "ប្រាប់ច្បាស់ → ដៃគូរីករាយធ្វើតាមភ្លាម!",
    },

    # SCENE 7: DIRECT SPEAK SWAP MATRIX
    {
        "id": "06a_mat_hug", "voice": "dudu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_direct_matrix", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "paper_note", "extra_sfx": "click.mp3",
        "tts_text": "ប្តូរទីមួយ៖ ពី «អូនអត់អីទេ» ទៅជា «អូនហត់ សុំឱបបន្តិច!» ដើម្បីបំបាត់អារម្មណ៍តានតឹងភ្លាម!",
        "subtitle": "១. «អត់អីទេ» → «អូនហត់ សុំឱបបន្តិច!»",
    },
    {
        "id": "06b_mat_text", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_direct_matrix", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "stamp_soft", "extra_sfx": "click.mp3",
        "tts_text": "ប្តូរទីពីរ៖ ពីងរស្ងៀម ទៅជាប្រាប់មុនពេលរវល់ ដើម្បីឲ្យដៃគូស្ងប់ចិត្ត!",
        "subtitle": "២. ងរស្ងៀម → ប្រាប់មុនពេលរវល់!",
    },
    {
        "id": "06c_mat_kind", "voice": "dudu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_direct_matrix", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "ប្តូរទីបី៖ ពីរំពឹងគេអានចិត្ត ទៅជាប្រាប់ត្រង់ដោយភាពកក់ក្តៅ និងក្តីស្រឡាញ់!",
        "subtitle": "៣. រំពឹងអានចិត្ត → ប្រាប់ត្រង់ដោយកក់ក្តៅ!",
    },

    # SCENE 8: INSTANT HUG
    {
        "id": "07a_hug_safe", "voice": "bubu", "chapter_idx": 7, "chapter_label": "08 Instant Hug",
        "visual": "yt_instant_hug", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "heart_pop", "extra_sfx": "blush-rizz-sound.mp3",
        "tts_text": "ពេលនិយាយច្បាស់ដោយក្តីស្រឡាញ់ គូស្នេហ៍មិនបាច់ឈ្លោះគ្នារឿងទាយខុសទៀតទេ — ឱបមួយភ្លែត ក្តីខឹងរលាយបាត់!",
        "subtitle": "និយាយច្បាស់ → ឱបមួយភ្លែត បាត់ខឹង!",
    },
    {
        "id": "07b_hug_habit", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Instant Hug",
        "visual": "yt_instant_hug", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "soft_chime",
        "tts_text": "សាកសួរគ្នារាល់ល្ងាចថា «ថ្ងៃនេះហត់អត់? មានអ្វីឲ្យខ្ញុំជួយបានទេ?» — ក្តីស្រឡាញ់នឹងកើនឡើងរាល់ថ្ងៃ!",
        "subtitle": "ទម្លាប់ល្ងាច៖ «ថ្ងៃនេះហត់អត់?»",
    },
    {
        "id": "07c_hug_quote", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Instant Hug",
        "visual": "yt_instant_hug", "focus_slot": 2, "gap_before": 0.28,
        "sfx": "warm_chord",
        "tts_text": "ស្នេហាដែលមានក្តីសុខ គឺស្នេហាដែលយើងមិនបាច់លេងល្បែងទាយចិត្តគ្នា តែហ៊ានប្រាប់ការពិតដោយភាពកក់ក្តៅ!",
        "subtitle": "ស្នេហាកក់ក្តៅ = មិនបាច់លេងល្បែងទាយចិត្ត!",
    },

    # SCENE 9: OUTRO
    {
        "id": "08a_out_12", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep22", "focus_slot": 0, "gap_before": 0.36,
        "sfx": "whoosh_page",
        "tts_text": "សង្ខេបខ្លីៗ៖ មួយ ឈប់ថា «អត់អីទេ» ទាំងកំពុងខឹង។ ពីរ ប្រាប់តម្រូវការឲ្យច្បាស់ និងខ្លី!",
        "subtitle": "១–២៖ ឈប់ថា «អត់អីទេ» • ប្រាប់ឲ្យច្បាស់!",
    },
    {
        "id": "08b_out_3", "voice": "dudu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep22", "focus_slot": 1, "gap_before": 0.28,
        "sfx": "sparkle_ding",
        "tts_text": "បី និយាយត្រង់ដោយសំឡេងទន់ភ្លន់! ប៊ូប៊ូ និងឌូឌូ សូមជូនពរឲ្យស្នេហារបស់អ្នកផ្អែមល្ហែមជារៀងរាល់ថ្ងៃ!",
        "subtitle": "៣. និយាយត្រង់ដោយទន់ភ្លន់!",
    },
    {
        "id": "08c_out_cta", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep22", "focus_slot": 2, "gap_before": 0.30,
        "sfx": "warm_chord", "extra_sfx": "dudu.wav",
        "tts_text": "តើអ្នកធ្លាប់និយាយថា «អត់អីទេ» ទាំងកំពុងខឹងអត់? Comment ប្រាប់ផង ហើយ Subscribe តាមដានភាគទីម្ភៃបី!",
        "subtitle": "ភាគបន្ទាប់ EP 23៖ ៣០ នាទីដំបូងពេលព្រឹក!",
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
    print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} for {len(todo)}/{len(CUES)} cues...")
    from mlx_audio.tts.utils import load_model

    model = load_model(HF_MLX_REPO_ID)
    for cue in todo:
        cid = str(cue["id"])
        voice_key = str(cue["voice"])
        ref_path = str(ref_paths[voice_key])
        text = str(cue["tts_text"])
        chunks = []
        sr_out = 24000
        for res in model.generate(text=text, ref_audio=ref_path, cfg_value=2.0, inference_timesteps=10):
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
        wav48 = resample_linear(wav, sr_out, TARGET_SAMPLE_RATE)
        results[cid] = (wav48, TARGET_SAMPLE_RATE)
    return results


def make_cafe_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2201)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.24
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2202)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * 0.18 + 0.09 * np.sin(2 * np.pi * 523.25 * t)) * env
    if name == "heart_pop":
        n = int(0.28 * sr)
        t = np.linspace(0.0, 0.28, n, endpoint=False, dtype=np.float32)
        freq = 440.0 + 360.0 * np.exp(-t * 16.0)
        env = np.exp(-t * 16.0) * (1.0 - np.exp(-t * 200.0))
        return (0.28 * np.sin(2 * np.pi * freq * t) + 0.10 * np.sin(2 * np.pi * 880.0 * t)) * env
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
    if name == "soft_chime":
        n = int(0.55 * sr)
        t = np.linspace(0.0, 0.55, n, endpoint=False, dtype=np.float32)
        env = np.exp(-t * 6.5) * (1.0 - np.exp(-t * 80.0))
        return (0.16 * np.sin(2 * np.pi * 659.25 * t) + 0.10 * np.sin(2 * np.pi * 987.77 * t)) * env
    # warm_chord (Cmaj9 cozy cafe)
    n = int(0.95 * sr)
    t = np.linspace(0.0, 0.95, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 50.0))
    freqs = [130.81, 196.00, 246.94, 293.66, 329.63]
    sig = sum(0.058 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def load_extra_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray | None:
    """Load bundled BubuDudu WAV or meme MP3 SFX cleanly via ffmpeg to 48kHz mono float32."""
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


def synth_blush_cafe_lofi(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 92 BPM Blush Peach Cozy Cafe Lo-Fi Groove (Cmaj7 -> Am7 -> Fmaj7 -> G6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 92.0
    bar = 4.0 * beat
    chords = [
        [130.81, 164.81, 196.00, 246.94],  # Cmaj7
        [110.00, 130.81, 164.81, 196.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 329.63],  # G6
    ]
    basses = [65.41, 55.00, 87.31, 98.00]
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

        for hi, hpos in enumerate((0.0, 1.0, 2.0, 3.0)):
            s0 = b0 + int(hpos * beat * sr)
            ln = min(n - s0, int(1.0 * beat * sr))
            if ln <= 0:
                continue
            pt = np.arange(ln, dtype=np.float32) / float(sr)
            f = c_freqs[(hi + b_idx) % len(c_freqs)] * 2.0
            pluck = (0.044 * np.sin(2 * np.pi * f * pt) + 0.012 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 6.0) * (1.0 - np.exp(-pt * 195.0))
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

        sfx = make_cafe_sfx(item["sfx"], TARGET_SAMPLE_RATE)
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

    bgm = synth_blush_cafe_lofi(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 3 Topic 22 (Bubu & Dudu) — កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក",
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

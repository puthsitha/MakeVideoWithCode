"""
Personal YouTube Season 3 — Topic 21 (Bubu & Dudu Edition):
Dual-Voice Cue-Exact Khmer VO (chavchet_male.wav [Bubu] + khunneary_female.wav [Dudu])
+ Selective BubuDudu Reaction SFX (bubu_ataaata.wav, dudu.wav)
+ Original 96 BPM Warm Matcha Boba Lo-Fi Groove (-16 LUFS)

Works on BOTH:
  - Google Colab CUDA T4 GPU (`voxcpm` PyTorch/CUDA)
  - Apple Silicon macOS (`mlx-audio` VoxCPM2-8bit)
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
BUBUDUDU_SFX_DIR = ROOT_DIR / "assets/voices/bubududu"

SEGMENTS_DIR = OUT_DIR / "vo_segments"
VO_TIMELINE_PATH = OUT_DIR / "vo_khmer.wav"
MASTER_RAW_PATH = OUT_DIR / "audio_master_raw.wav"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
TIMING_REPORT_PATH = OUT_DIR / "timings.json"
SRT_PATH = OUT_DIR / "subtitles.srt"

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# 26 cue-exact Khmer cues across 9 Bubu & Dudu scenes (numbers spelled out in Khmer words in tts_text)
CUES: List[Dict[str, object]] = [
    # SCENE 1: COLD OPEN
    {
        "id": "00a_cold_raise", "voice": "dudu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bubu", "focus_slot": 0, "gap_before": 0.40, "sfx": "whoosh_page",
        "bubududu_sfx": "dudu.wav",
        "tts_text": "ប្រាក់ខែឡើងច្រើនជាងមុនហើយ! ដូរកាហ្វេថ្លៃ ដូរផ្ទះជួល និងដូរទូរស័ព្ទថ្មី ដើម្បីឲ្យរង្វាន់ខ្លួនឯង!",
        "subtitle": "ប្រាក់ខែឡើង → ដូរកាហ្វេ & ទូរស័ព្ទថ្មីភ្លាម!",
    },
    {
        "id": "00b_cold_trap", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bubu", "focus_slot": 1, "gap_before": 0.30, "sfx": "paper_note",
        "bubududu_sfx": "bubu_ataaata.wav",
        "tts_text": "តែហេតុអ្វីចុងខែមកដល់ លុយក្នុងកាបូបនៅតែសូន្យដដែល? ព្រោះចំណាយប្រចាំថ្ងៃក៏លួចឡើងតាមដែរ!",
        "subtitle": "ចុងខែនៅតែសូន្យ — ចំណាយលួចឡើងតាម!",
    },
    {
        "id": "00c_cold_truth", "voice": "bubu", "chapter_idx": 0, "chapter_label": "01 Cold Open",
        "visual": "yt_cold_open_bubu", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "កុំប្រញាប់ដំឡើងចំណាយ មុនដំឡើងទ្រព្យសម្បត្តិ! នេះហើយជាអន្ទាក់ Lifestyle Inflation!",
        "subtitle": "កុំដំឡើងចំណាយ មុនដំឡើងទ្រព្យពិត!",
    },

    # SCENE 2: TITLE COVER
    {
        "id": "01a_title_welcome", "voice": "dudu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 0, "gap_before": 0.36, "sfx": "soft_chime",
        "tts_text": "សួស្តី! ស្វាគមន៍មកកាន់ Season បី ភាគទីម្ភៃមួយ Bubu និង Dudu Edition៖ ប្រាក់ខែឡើង តែលុយសល់សូន្យ?",
        "subtitle": "Season 3 • EP 21៖ ប្រាក់ខែឡើង តែលុយសល់សូន្យ?",
    },
    {
        "id": "01b_title_roadmap", "voice": "bubu", "chapter_idx": 1, "chapter_label": "02 Title Cover",
        "visual": "yt_title_cover", "focus_slot": 1, "gap_before": 0.28, "sfx": "paper_note",
        "tts_text": "ថ្ងៃនេះ ប៊ូប៊ូ និងឌូឌូ នឹងបង្ហាញពីក្រាហ្វប្រាក់ខែ ខ្សែកោងសាមសិបថ្ងៃ និងក្បួនបែងចែកហាសិប ហាសិប!",
        "subtitle": "៣ ឧបករណ៍៖ ក្រាហ្វ • 30 ថ្ងៃ • ក្បួន 50/50!",
    },

    # SCENE 3: INFLATION BARS WIDGET
    {
        "id": "02a_bar_500", "voice": "dudu", "chapter_idx": 2, "chapter_label": "03 Trap Math",
        "visual": "yt_inflation_bars", "focus_slot": 0, "gap_before": 0.36, "sfx": "stamp_soft",
        "tts_text": "កាលប្រាក់ខែប្រាំរយដុល្លារ ឌូឌូចំណាយបួនរយកៅសិប — ចុងខែសល់តែដប់ដុល្លារប៉ុណ្ណោះ!",
        "subtitle": "ប្រាក់ខែ $500 → ចំណាយ $490 → សល់ $10!",
    },
    {
        "id": "02b_bar_800", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 Trap Math",
        "visual": "yt_inflation_bars", "focus_slot": 1, "gap_before": 0.28, "sfx": "paper_note",
        "tts_text": "ដល់ប្រាក់ខែឡើងប្រាំបីរយដុល្លារ ចំណាយក៏លួចឡើងប្រាំពីររយកៅសិប — ចុងខែនៅតែសល់ដប់ដុល្លារដដែល!",
        "subtitle": "ប្រាក់ខែ $800 → ចំណាយ $790 → នៅសល់ $10!",
    },
    {
        "id": "02c_bar_1200", "voice": "bubu", "chapter_idx": 2, "chapter_label": "03 Trap Math",
        "visual": "yt_inflation_bars", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "តែបើប្រាក់ខែឡើងមួយពាន់ពីររយ ហើយរក្សាចំណាយប្រាំរយហាសិប អ្នកនឹងសល់ប្រាំមួយរយហាសិបដុល្លាររាល់ខែ!",
        "subtitle": "ប្រាក់ខែ $1,200 → រក្សា $550 → សល់ $650!",
    },

    # SCENE 4: 3 CREEP HABITS
    {
        "id": "03a_creep_coffee", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Silent Creep",
        "visual": "yt_three_creep_habits", "focus_slot": 0, "gap_before": 0.36, "sfx": "paper_note",
        "tts_text": "ទម្លាប់ទីមួយ គឺដូរកាហ្វេ និងម្ហូបថ្លៃជាងមុនរាល់ថ្ងៃ! មើលទៅតិចតួច តែមួយខែលួចអស់ជិតមួយរយដុល្លារ!",
        "subtitle": "១. កាហ្វេ & ម្ហូបថ្លៃ លួចអស់ជិត $100/ខែ!",
    },
    {
        "id": "03b_creep_rent", "voice": "bubu", "chapter_idx": 3, "chapter_label": "04 Silent Creep",
        "visual": "yt_three_creep_habits", "focus_slot": 1, "gap_before": 0.28, "sfx": "stamp_soft",
        "tts_text": "ទីពីរ គឺដូរផ្ទះជួល ឬឡានថ្លៃភ្លាមៗពេលឡើងប្រាក់ខែ! ចំណាយថេរឡើងខ្ពស់ ពិបាកកាត់ចុះវិញណាស់!",
        "subtitle": "២. ដូរផ្ទះ/ឡានថ្លៃភ្លាម — ចំណាយថេរពិបាកកាត់!",
    },
    {
        "id": "03c_creep_bnpl", "voice": "dudu", "chapter_idx": 3, "chapter_label": "04 Silent Creep",
        "visual": "yt_three_creep_habits", "focus_slot": 2, "gap_before": 0.28, "sfx": "soft_chime",
        "tts_text": "ទីបី គឺបង់រំលស់ទូរស័ព្ទ និងរបស់ប្រ៊េនមិនចាំបាច់! ឡើងប្រាក់ខែភ្លាម បន្ថែមបំណុលថ្មីភ្លាម!",
        "subtitle": "៣. បង់រំលស់របស់មិនចាំបាច់ = បន្ទុកថ្មី!",
    },

    # SCENE 5: 30-DAY CURVE
    {
        "id": "04a_cur_broke", "voice": "dudu", "chapter_idx": 4, "chapter_label": "05 30-Day Curve",
        "visual": "yt_month_end_curve", "focus_slot": 0, "gap_before": 0.36, "sfx": "whoosh_page",
        "bubududu_sfx": "bubu_ataaata.wav",
        "tts_text": "មើលខ្សែកោងសាមសិបថ្ងៃនេះ៖ កាលប្រាក់ខែតិច អស់ត្រឹមថ្ងៃម្ភៃ។ ដល់ប្រាក់ខែឡើងខ្ពស់ ក៏នៅតែអស់ត្រឹមថ្ងៃម្ភៃដដែល!",
        "subtitle": "ដំឡើងចំណាយ → អស់លុយត្រឹមថ្ងៃ 20 ដដែល!",
    },
    {
        "id": "04b_cur_bubu", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 30-Day Curve",
        "visual": "yt_month_end_curve", "focus_slot": 1, "gap_before": 0.28, "sfx": "soft_chime",
        "tts_text": "ចំណែកអ្នកអនុវត្តក្បួនប៊ូប៊ូ លុយក្នុងកែវសន្សំនៅពេញហៀររហូតដល់ចុងខែ ដោយមិនបាច់ភ័យស្លន់ឡើយ!",
        "subtitle": "ក្បួនប៊ូប៊ូ → លុយសល់ពេញកែវរហូតចុងខែ!",
    },
    {
        "id": "04c_cur_peace", "voice": "bubu", "chapter_idx": 4, "chapter_label": "05 30-Day Curve",
        "visual": "yt_month_end_curve", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "អ្នកហត់ធ្វើការជាងមុន គួរតែមានសេរីភាពជាងមុន — មិនមែនមានបន្ទុកធ្ងន់ជាងមុនទេ!",
        "subtitle": "ហត់ជាងមុន គួរតែសល់លុយ & មានសេរីភាព!",
    },

    # SCENE 6: BUBU'S SECRET
    {
        "id": "05a_sec_freeze", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Bubu's Secret",
        "visual": "yt_bubu_secret", "focus_slot": 0, "gap_before": 0.36, "sfx": "paper_note",
        "tts_text": "ក្បួនសាមញ្ញរបស់ប៊ូប៊ូគឺ៖ ពេលប្រាក់ខែឡើង សាករក្សារបៀបរស់នៅដូចកាលប្រាក់ខែមុនយ៉ាងតិចប្រាំមួយខែសិន!",
        "subtitle": "១. រក្សាកម្រិតរស់នៅចាស់យ៉ាងតិច 6 ខែសិន!",
    },
    {
        "id": "05b_sec_split", "voice": "dudu", "chapter_idx": 5, "chapter_label": "06 Bubu's Secret",
        "visual": "yt_bubu_secret", "focus_slot": 1, "gap_before": 0.28, "sfx": "soft_chime",
        "tts_text": "បន្ទាប់មក ដកពាក់កណ្តាលនៃប្រាក់ដែលឡើងទុកវិនិយោគភ្លាម ហើយពាក់កណ្តាលទៀតទើបយកមកលើកទឹកចិត្តខ្លួនឯង!",
        "subtitle": "២. ចែក 50/50៖ 50% សន្សំ • 50% រង្វាន់ខ្លួន!",
    },
    {
        "id": "05c_sec_gap", "voice": "bubu", "chapter_idx": 5, "chapter_label": "06 Bubu's Secret",
        "visual": "yt_bubu_secret", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "គម្លាតរវាងលុយដែលរកបាន និងលុយដែលអ្នកចាយ នោះហើយជាលុយដែលនឹងក្លាយជាទ្រព្យសម្បត្តិពិតរបស់អ្នក!",
        "subtitle": "គម្លាតចំណូល − ចំណាយ = ទ្រព្យសម្បត្តិពិត!",
    },

    # SCENE 7: RAISE SPLIT MATRIX
    {
        "id": "06a_mat_wait", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_raise_matrix", "focus_slot": 0, "gap_before": 0.36, "sfx": "paper_note",
        "tts_text": "ប្តូរទីមួយ៖ ផ្អាកដូរកាហ្វេ និងទូរស័ព្ទថ្មីប្រាំមួយខែ ដើម្បីឲ្យខួរក្បាលស្គាល់ភាពស្ងប់ចិត្តពេលឃើញលុយកើន!",
        "subtitle": "១. ផ្អាកដំឡើង 6 ខែ → ឃើញលុយកើន!",
    },
    {
        "id": "06b_mat_auto", "voice": "dudu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_raise_matrix", "focus_slot": 1, "gap_before": 0.28, "sfx": "stamp_soft",
        "tts_text": "ប្តូរទីពីរ៖ កាត់ប្រាក់ហាសិបភាគរយនៃប្រាក់ឡើងចូលគណនីសន្សំភ្លាម នៅថ្ងៃបើកប្រាក់ខែ!",
        "subtitle": "២. កាត់ 50% ចូលសន្សំភ្លាមថ្ងៃបើកប្រាក់ខែ!",
    },
    {
        "id": "06c_mat_free", "voice": "bubu", "chapter_idx": 6, "chapter_label": "07 Swap Matrix",
        "visual": "yt_raise_matrix", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "ប្តូរទីបី៖ ប្រើលុយឡើងដើម្បីទិញសេរីភាព និងជម្រើសជីវិត — មិនមែនទិញរបស់ដើម្បីអួតអ្នកដទៃទេ!",
        "subtitle": "៣. ទិញសេរីភាព ជំនួសការទិញអួតគេ!",
    },

    # SCENE 8: REAL FREEDOM
    {
        "id": "07a_free_fake", "voice": "dudu", "chapter_idx": 7, "chapter_label": "08 Real Freedom",
        "visual": "yt_real_freedom", "focus_slot": 0, "gap_before": 0.36, "sfx": "paper_note",
        "tts_text": "អ្នកមើលទៅមានដោយរបស់ប្រ៊េន តែបង់រំលស់ពេញខ្លួន — បើបាត់ការងារតែមួយខែ នឹងភ័យស្លន់ភ្លាម!",
        "subtitle": "សម្បកក្រៅ៖ របស់ថ្លៃតែភ័យពេលបាត់ការងារ!",
    },
    {
        "id": "07b_free_real", "voice": "bubu", "chapter_idx": 7, "chapter_label": "08 Real Freedom",
        "visual": "yt_real_freedom", "focus_slot": 1, "gap_before": 0.28, "sfx": "soft_chime",
        "tts_text": "ចំណែកភាពមានបានពិត គឺមានមូលនិធិបម្រុង គ្មានបំណុលឥតប្រយោជន៍ និងគេងលក់ស្រួលរាល់យប់!",
        "subtitle": "សេរីភាពពិត៖ មានបម្រុង & គេងលក់ស្រួល!",
    },
    {
        "id": "07c_free_quote", "voice": "bubu", "chapter_idx": 7, "chapter_label": "08 Real Freedom",
        "visual": "yt_real_freedom", "focus_slot": 2, "gap_before": 0.28, "sfx": "warm_chord",
        "tts_text": "ចាំទុកណា! ភាពមានបានពិត មិនមែនវាស់ដោយរបស់ថ្លៃដែលអ្នកទិញទេ — តែវាស់ដោយសេរីភាពដែលអ្នកសន្សំទុក!",
        "subtitle": "ភាពមានបានពិត = សេរីភាពដែលអ្នកសន្សំទុក!",
    },

    # SCENE 9: OUTRO
    {
        "id": "08a_out_12", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep21", "focus_slot": 0, "gap_before": 0.36, "sfx": "whoosh_page",
        "tts_text": "សង្ខេបខ្លីៗ៖ មួយ រក្សាកម្រិតរស់នៅចាស់ប្រាំមួយខែ។ ពីរ ដកហាសិបភាគរយនៃប្រាក់ឡើងទុកវិនិយោគភ្លាម!",
        "subtitle": "១–២៖ រក្សា 6 ខែ • ដក 50% វិនិយោគភ្លាម!",
    },
    {
        "id": "08b_out_3", "voice": "dudu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep21", "focus_slot": 1, "gap_before": 0.28, "sfx": "soft_chime",
        "tts_text": "បី ប្រើលុយទិញសេរីភាពជំនួសរបស់ថ្លៃ! ប៊ូប៊ូ និងឌូឌូ សូមជូនពរឲ្យអ្នកសល់លុយ និងញញឹមរាល់ចុងខែ!",
        "subtitle": "៣. ទិញសេរីភាព & ញញឹមរាល់ចុងខែ!",
    },
    {
        "id": "08c_out_cta", "voice": "bubu", "chapter_idx": 8, "chapter_label": "09 Summary & Outro",
        "visual": "yt_outro_s3_ep21", "focus_slot": 2, "gap_before": 0.30, "sfx": "warm_chord",
        "bubududu_sfx": "dudu.wav",
        "tts_text": "ពេលឡើងប្រាក់ខែ អ្នកសន្សំមុន ឬដំឡើងចំណាយមុន? Comment ប្រាប់ផង ហើយ Subscribe តាមដានភាគទីម្ភៃពីរ!",
        "subtitle": "ភាគបន្ទាប់ EP 22៖ កុំរំពឹងឲ្យដៃគូ «អានចិត្ត»!",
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
            print(f"  [TTS-CUDA:{voice_key.upper()}] {cid}...")
            wav = model.generate(
                text=text,
                reference_wav_path=ref_path,
                cfg_value=2.0,
                inference_timesteps=10,
                normalize=False,
            )
            wav = np.asarray(wav, dtype=np.float32).squeeze()
            wav = trim_silence(wav, sr_model)
            peak = float(np.max(np.abs(wav)) + 1e-8)
            wav = (wav / peak) * 0.88
            seg_path = SEGMENTS_DIR / f"{cid}.wav"
            sf.write(str(seg_path), wav, sr_model)
            wav48 = resample_linear(wav, sr_model, TARGET_SAMPLE_RATE)
            results[cid] = (wav48, TARGET_SAMPLE_RATE)
            print(f"    -> {len(wav48) / TARGET_SAMPLE_RATE:.2f}s")
        return results

    assert platform.machine() == "arm64", "No CUDA GPU found and not Apple Silicon arm64!"
    print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} to synthesize {len(todo)}/{len(CUES)} Khmer cues...")
    from mlx_audio.tts.utils import load_model

    model = load_model(HF_MLX_REPO_ID)
    for cue in todo:
        cid = str(cue["id"])
        voice_key = str(cue["voice"])
        ref_path = str(ref_paths[voice_key])
        text = str(cue["tts_text"])
        print(f"  [TTS-MLX:{voice_key.upper()}] {cid}...")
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
        seg_path = SEGMENTS_DIR / f"{cid}.wav"
        sf.write(str(seg_path), wav, sr_out)
        wav48 = resample_linear(wav, sr_out, TARGET_SAMPLE_RATE)
        results[cid] = (wav48, TARGET_SAMPLE_RATE)
        print(f"    -> {len(wav48) / TARGET_SAMPLE_RATE:.2f}s")
    return results


def make_boba_sfx(name: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    if name == "whoosh_page":
        n = int(0.32 * sr)
        t = np.linspace(0.0, 0.32, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2101)
        env = np.maximum(0.0, np.sin(np.pi * t / 0.32)) ** 1.5
        return uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=26) * env * 0.24
    if name == "paper_note":
        n = int(0.18 * sr)
        t = np.linspace(0.0, 0.18, n, endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(2102)
        env = np.exp(-t * 28.0) * (1.0 - np.exp(-t * 140.0))
        return (uniform_filter1d(rng.standard_normal(n).astype(np.float32), size=10) * 0.18 + 0.09 * np.sin(2 * np.pi * 523.25 * t)) * env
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
    # warm_chord (Fmaj9 cozy)
    n = int(0.95 * sr)
    t = np.linspace(0.0, 0.95, n, endpoint=False, dtype=np.float32)
    env = np.exp(-t * 3.4) * (1.0 - np.exp(-t * 50.0))
    freqs = [174.61, 220.00, 261.63, 329.63, 392.00]
    sig = sum(0.058 * np.sin(2 * np.pi * f * t) for f in freqs)
    return (sig * env).astype(np.float32)


def load_bubududu_sfx(filename: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray | None:
    for p in (TOPIC_DIR / "bubududu_sfx" / filename, BUBUDUDU_SFX_DIR / filename):
        if p.exists():
            w, s_sr = sf.read(str(p), dtype="float32")
            if w.ndim > 1:
                w = np.mean(w, axis=1)
            w = resample_linear(w, s_sr, sr)
            max_len = int(1.6 * sr)
            if len(w) > max_len:
                w = w[:max_len]
                fade = int(0.18 * sr)
                w[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
            pk = float(np.max(np.abs(w)) + 1e-8)
            return (w / pk) * 0.42
    return None


def synth_matcha_lofi(duration_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Original 96 BPM Warm Matcha Boba Lo-Fi Groove (Fmaj7 -> Dm7 -> Bbmaj7 -> C6)."""
    n = int(math.ceil(duration_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)

    beat = 60.0 / 96.0
    bar = 4.0 * beat
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 174.61, 220.00, 261.63],  # Dm7
        [116.54, 146.83, 174.61, 220.00],  # Bbmaj7
        [130.81, 164.81, 196.00, 220.00],  # C6
    ]
    basses = [87.31, 73.42, 58.27, 65.41]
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
            pluck = (0.044 * np.sin(2 * np.pi * f * pt) + 0.012 * np.sin(2 * np.pi * f * 2.0 * pt)) * np.exp(-pt * 6.2) * (1.0 - np.exp(-pt * 200.0))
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
            "bubududu_sfx": str(cue.get("bubududu_sfx", "")),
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

        sfx = make_boba_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.08 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

        if item["bubududu_sfx"]:
            bsfx = load_bubududu_sfx(item["bubududu_sfx"], TARGET_SAMPLE_RATE)
            if bsfx is not None:
                bx0 = max(0, s0 - int(0.18 * TARGET_SAMPLE_RATE))
                bx1 = min(n_total, bx0 + len(bsfx))
                sfx_track[bx0:bx1, 0] += bsfx[: bx1 - bx0] * 0.50
                sfx_track[bx0:bx1, 1] += bsfx[: bx1 - bx0] * 0.50

    sf.write(str(VO_TIMELINE_PATH), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_matcha_lofi(total_sec, TARGET_SAMPLE_RATE)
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
        "topic": "Personal YouTube Season 3 Topic 21 (Bubu & Dudu) — ប្រាក់ខែឡើង តែលុយសល់សូន្យ?",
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

"""
404 Channel Dual-Host Khmer Reaction Audio Engine
Location: 404_channel/reaction/_core/reaction_audio.py

Synthesizes natural-paced dual-host Khmer commentary (Reaksa/Alex & Sitha)
with zero-shot MLX VoxCPM2-8bit voice cloning, extracts and levels the
official MV audio slices, applies smooth speech-reactive ducking, subtle
studio transitions & warm lo-fi room bed, masters to -16 LUFS, and outputs:
  - output/<ep_id>_audio_master.wav
  - output/resolved_timeline.json (exact timestamps + 30fps RMS envelopes)
  - output/<ep_id>_subtitles.srt
"""

from __future__ import annotations

import json
import math
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parents[3]
CHANNEL_DIR = Path(__file__).resolve().parents[2]
if str(CHANNEL_DIR) not in sys.path:
    sys.path.insert(0, str(CHANNEL_DIR))

from voice_tunes import TUNE_PROFILES, get_tune_profile, resolve_tune_key

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

SR = 48000
FPS = 30
HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine() == "arm64"


def ensure_voxcpm2_local(repo_id: str) -> Path:
    from huggingface_hub import snapshot_download
    from huggingface_hub.utils import LocalEntryNotFoundError

    try:
        local_dir = snapshot_download(repo_id=repo_id, local_files_only=True)
        print(f"[OK] Found local VoxCPM2 cache at: {local_dir}")
        return Path(local_dir)
    except LocalEntryNotFoundError:
        print(f"[DOWNLOAD] Downloading {repo_id} from Hugging Face...")
        local_dir = snapshot_download(repo_id=repo_id, local_files_only=False)
        return Path(local_dir)


def prepare_reference_voice(role: str, src_path: Path, ref_dir: Path) -> Path:
    if not src_path.exists():
        raise FileNotFoundError(f"Voice sample not found: {src_path}")
    ref_dir.mkdir(parents=True, exist_ok=True)
    out_ref = ref_dir / f"ref_{role}_{src_path.stem}_mono.wav"
    subprocess.check_call([
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src_path), "-t", "14.0", "-ac", "1", "-ar", str(SR),
        str(out_ref),
    ])
    print(f"[VOICE:{role.upper()}] Prepared mono 48kHz reference from {src_path.name}")
    return out_ref


def normalize_segment_rms(wav: np.ndarray, target_dbfs: float = -16.5) -> np.ndarray:
    if wav.size == 0:
        return wav
    active = wav[np.abs(wav) > 0.01]
    rms = float(np.sqrt(np.mean(active * active))) if active.size > 100 else float(np.sqrt(np.mean(wav * wav)))
    if rms < 1e-6:
        return wav
    gain = float(np.clip((10 ** (target_dbfs / 20.0)) / rms, 0.25, 4.0))
    out = wav * gain
    peak = float(np.max(np.abs(out)))
    if peak > 0.89:
        out = out * (0.89 / peak)
    return out.astype(np.float32)


def _equalize_voice_loudness(wav: np.ndarray, sr: int, target_dbfs: float = -14.2) -> np.ndarray:
    """Broadcast voice leveler: tames transient spikes & matches active RMS symmetrically."""
    if wav.size == 0:
        return wav
    with tempfile.TemporaryDirectory() as td:
        in_p = Path(td) / "in.wav"
        out_p = Path(td) / "out.wav"
        sf.write(str(in_p), wav, samplerate=sr, subtype="PCM_16")
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(in_p),
            "-af", "acompressor=threshold=-20dB:ratio=3.5:attack=3:release=50:makeup=2",
            "-ar", str(sr), "-ac", "1", str(out_p),
        ])
        comp, _ = sf.read(str(out_p), dtype="float32")
    out = comp.flatten().astype(np.float32)

    for _ in range(2):
        active = out[np.abs(out) > 0.015]
        rms = float(np.sqrt(np.mean(active * active))) if active.size > 100 else float(np.sqrt(np.mean(out * out)))
        if rms < 1e-6:
            break
        gain = float(np.clip((10 ** (target_dbfs / 20.0)) / rms, 0.25, 4.0))
        out = out * gain
        # Soft ceiling only above 0.86 so high-crest voices aren't dragged down by linear peak scaling
        over = np.abs(out) > 0.86
        if np.any(over):
            out = np.where(over, np.sign(out) * (0.86 + 0.08 * np.tanh((np.abs(out) - 0.86) / 0.14)), out)
    return np.clip(out, -0.95, 0.95).astype(np.float32)


def _trim_raw_voice(wav: np.ndarray, sr: int) -> np.ndarray:
    """Trim silence edges and normalize level lightly without overwriting pitch/tempo tune."""
    if wav.size == 0:
        return np.zeros(int(0.25 * sr), dtype=np.float32)
    nz = np.where(np.abs(wav) > 0.008)[0]
    if len(nz) > 0:
        start_i = max(0, int(nz[0]) - int(0.04 * sr))
        end_i = min(len(wav), int(nz[-1]) + int(0.10 * sr))
        wav = wav[start_i:end_i]
    wav = _equalize_voice_loudness(wav, sr, target_dbfs=-14.2)
    fade_n = min(int(0.020 * sr), len(wav) // 4)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        wav[:fade_n] *= ramp
        wav[-fade_n:] *= ramp[::-1]
    return wav.astype(np.float32)


def _apply_vocal_tune(
    wav: np.ndarray,
    sr: int,
    tune: str = "normal",
    is_unison: bool = False,
    rate_override: Optional[float] = None,
) -> np.ndarray:
    """Apply subtle expressive pitch/tempo/EQ character tune, then re-lock active RMS."""
    if wav.size == 0:
        return np.zeros(int(0.25 * sr), dtype=np.float32)

    prof = get_tune_profile(tune)
    semitones = float(prof.get("semitones", 0.0))
    rate = float(rate_override) if rate_override is not None else float(prof.get("rate", 1.00))
    eq = str(prof.get("eq", "")).strip()

    filters: List[str] = []
    if abs(semitones) > 1e-3 or abs(rate - 1.0) > 1e-3:
        pitch_factor = 2.0 ** (semitones / 12.0)
        tempo_comp = float(np.clip(rate / pitch_factor, 0.75, 1.35))
        scaled_sr = max(16000, int(round(sr * pitch_factor)))
        filters.extend([
            f"asetrate={scaled_sr}",
            f"aresample={sr}",
            f"atempo={tempo_comp:.5f}",
        ])
    if eq:
        filters.append(eq)
    if is_unison:
        filters.append("aecho=0.8:0.88:28:0.16")

    if filters:
        af_chain = ",".join(filters)
        with tempfile.TemporaryDirectory() as td:
            in_p = Path(td) / "in.wav"
            out_p = Path(td) / "out.wav"
            sf.write(str(in_p), wav, samplerate=sr, subtype="PCM_16")
            subprocess.check_call([
                FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
                "-i", str(in_p),
                "-af", af_chain,
                "-ar", str(sr), "-ac", "1", str(out_p),
            ])
            tuned, _ = sf.read(str(out_p), dtype="float32")
        out = tuned.flatten().astype(np.float32)
    else:
        out = wav.flatten().astype(np.float32)

    out = _equalize_voice_loudness(out, sr, target_dbfs=-14.2)
    fade_n = min(int(0.020 * sr), len(out) // 4)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        out[:fade_n] *= ramp
        out[-fade_n:] *= ramp[::-1]
    return out.astype(np.float32)


def _resample_mono(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or wav.size == 0:
        return wav.astype(np.float32)
    with tempfile.TemporaryDirectory() as td:
        in_p = Path(td) / "in.wav"
        out_p = Path(td) / "out.wav"
        sf.write(str(in_p), wav, samplerate=src_sr, subtype="PCM_16")
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(in_p), "-ar", str(dst_sr), "-ac", "1", str(out_p),
        ])
        res, _ = sf.read(str(out_p), dtype="float32")
    return res.flatten().astype(np.float32)


def extract_mv_audio_slice(mv_path: Path, mv_start: float, mv_end: float) -> np.ndarray:
    dur = max(0.05, float(mv_end - mv_start))
    n_samples = int(round(dur * SR))
    raw = subprocess.check_output([
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{mv_start:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(mv_path),
        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1",
    ])
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    if audio.size % 2 != 0:
        audio = audio[:-1]
    stereo = audio.reshape(-1, 2) if audio.size else np.zeros((0, 2), dtype=np.float32)
    if len(stereo) < n_samples:
        stereo = np.vstack([stereo, np.zeros((n_samples - len(stereo), 2), dtype=np.float32)])
    stereo = stereo[:n_samples]

    # Gentle RMS leveling for consistent music playback volume
    mono_sq = np.mean(stereo * stereo, axis=1)
    active = mono_sq[mono_sq > (10 ** (-45 / 10))]
    rms = float(np.sqrt(np.mean(active))) if active.size > SR * 0.1 else float(np.sqrt(np.mean(mono_sq)))
    if rms > 1e-6:
        gain = float(np.clip((10 ** (-20.0 / 20.0)) / rms, 0.30, 2.4))
        stereo = stereo * gain
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > 0.89:
        stereo = stereo * (0.89 / peak)

    fade_n = min(int(0.06 * SR), len(stereo) // 4)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)[:, None]
        stereo[:fade_n] *= ramp
        stereo[-fade_n:] *= ramp[::-1]
    return stereo.astype(np.float32)


def _load_sfx_clip(
    rel_path: str,
    max_dur: float = 2.0,
    gain: float = 0.65,
    fade_out: float = 0.14,
) -> np.ndarray:
    """Load an MP3/WAV SFX clip relative to ROOT_DIR as 48kHz stereo float32."""
    sfx_path = ROOT_DIR / rel_path
    if not sfx_path.exists():
        print(f"[WARN] SFX file not found: {sfx_path}")
        return np.zeros((0, 2), dtype=np.float32)

    raw = subprocess.check_output([
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", str(sfx_path),
        "-t", f"{max_dur:.3f}",
        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1",
    ])
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    if audio.size % 2 != 0:
        audio = audio[:-1]
    stereo = audio.reshape(-1, 2) if audio.size else np.zeros((0, 2), dtype=np.float32)
    if len(stereo) == 0:
        return stereo

    mono_sq = np.mean(stereo * stereo, axis=1)
    active = mono_sq[mono_sq > (10 ** (-42 / 10))]
    rms = float(np.sqrt(np.mean(active))) if active.size > SR * 0.03 else float(np.sqrt(np.mean(mono_sq)))
    if rms > 1e-6:
        norm_gain = float(np.clip((10 ** (-18.5 / 20.0)) / rms, 0.2, 3.5))
        stereo = stereo * norm_gain
    stereo = stereo * float(gain)

    fade_in_n = min(int(0.020 * SR), len(stereo) // 4)
    fade_out_n = min(int(fade_out * SR), len(stereo) // 2)
    if fade_in_n > 0:
        stereo[:fade_in_n] *= np.linspace(0.0, 1.0, fade_in_n, dtype=np.float32)[:, None]
    if fade_out_n > 0:
        stereo[-fade_out_n:] *= np.linspace(1.0, 0.0, fade_out_n, dtype=np.float32)[:, None]

    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > 0.88:
        stereo = stereo * (0.88 / peak)
    return stereo.astype(np.float32)


def _synth_click_sfx(kind: str = "pause") -> np.ndarray:
    """Short subtle studio pause/resume/pop/skip SFX at 48kHz stereo."""
    dur = 0.28 if kind == "skip" else (0.22 if kind == "pop" else 0.14)
    t = np.linspace(0.0, dur, int(round(dur * SR)), dtype=np.float32)
    if kind == "pause":
        f = np.linspace(540.0, 220.0, len(t), dtype=np.float32)
        env = np.exp(-t * 34.0)
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env * 0.16
    elif kind == "resume":
        f = np.linspace(260.0, 620.0, len(t), dtype=np.float32)
        env = np.exp(-t * 32.0)
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env * 0.15
    elif kind == "skip":
        # Crisp double-whoosh speed-skip zip (2 quick upward chirps)
        sig = np.zeros_like(t)
        for offset in (0.0, 0.10):
            m = t >= offset
            lt = t[m] - offset
            f = np.linspace(480.0, 1280.0, len(lt), dtype=np.float32)
            env = np.exp(-lt * 26.0) * np.clip(lt / 0.012, 0.0, 1.0)
            sig[m] += np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env * 0.14
    else:  # pop
        f = np.linspace(440.0, 880.0, len(t), dtype=np.float32)
        env = np.exp(-t * 22.0)
        sig = (np.sin(2.0 * np.pi * f * t) + 0.35 * np.sin(4.0 * np.pi * f * t)) * env * 0.18
    return np.stack([sig, sig], axis=1).astype(np.float32)


def _synth_mood_studio_bed(n_samples: int, mood: str = "chill") -> np.ndarray:
    """Mood-adaptive instrumental studio loop normalized to -23.5 dBFS RMS (no vocals)."""
    if n_samples <= 0:
        return np.zeros((0, 2), dtype=np.float32)

    mood_key = mood if mood in {"greeting", "wow", "comedy", "chill", "byebye", "hype"} else "chill"
    if mood_key == "hype":
        mood_key = "byebye"

    configs: Dict[str, Dict[str, Any]] = {
        "greeting": {
            "bpm": 94.0,
            "seed": 4041,
            "chords": [
                (130.81, (261.63, 329.63, 392.00, 493.88, 587.33)),  # C2 + Cmaj9
                (110.00, (220.00, 261.63, 329.63, 392.00, 493.88)),  # A1 + Am9
                (87.31,  (174.61, 220.00, 261.63, 329.63, 440.00)),  # F1 + Fmaj7
                (98.00,  (196.00, 246.94, 293.66, 329.63, 440.00)),  # G1 + G13/6
            ],
        },
        "wow": {
            "bpm": 88.0,
            "seed": 4042,
            "chords": [
                (146.83, (220.00, 261.63, 329.63, 440.00, 523.25)),  # D2 + Dm9
                (116.54, (233.08, 293.66, 349.23, 440.00, 587.33)),  # Bb1 + Bbmaj7
                (98.00,  (196.00, 233.08, 293.66, 349.23, 440.00)),  # G1 + Gm9
                (110.00, (220.00, 293.66, 329.63, 392.00, 493.88)),  # A1 + A7sus4
            ],
        },
        "comedy": {
            "bpm": 102.0,
            "seed": 4043,
            "chords": [
                (98.00,  (196.00, 246.94, 293.66, 349.23, 440.00)),  # G1 + G7
                (130.81, (196.00, 233.08, 293.66, 329.63, 392.00)),  # C2 + C9
                (110.00, (220.00, 277.18, 329.63, 392.00, 493.88)),  # A1 + A7
                (146.83, (220.00, 261.63, 329.63, 370.00, 440.00)),  # D2 + D9
            ],
        },
        "chill": {
            "bpm": 84.0,
            "seed": 404,
            "chords": [
                (110.00, (220.00, 261.63, 329.63, 392.00, 493.88)),  # A1 + Am9
                (87.31,  (174.61, 220.00, 261.63, 329.63, 440.00)),  # F1 + Fmaj7
                (130.81, (196.00, 246.94, 293.66, 329.63, 392.00)),  # C2 + Cmaj7/9
                (98.00,  (196.00, 246.94, 293.66, 329.63, 440.00)),  # G1 + G6
            ],
        },
        "byebye": {
            "bpm": 96.0,
            "seed": 4044,
            "chords": [
                (87.31,  (174.61, 220.00, 261.63, 329.63, 440.00)),  # F1 + Fmaj7
                (98.00,  (196.00, 246.94, 293.66, 329.63, 440.00)),  # G1 + G6
                (164.81, (246.94, 293.66, 329.63, 392.00, 493.88)),  # E2 + Em7
                (110.00, (220.00, 261.63, 329.63, 392.00, 493.88)),  # A1 + Am9
            ],
        },
    }
    cfg = configs[mood_key]
    bpm = float(cfg["bpm"])
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0
    chords = cfg["chords"]
    loop_bars = len(chords)
    loop_s = bar_s * loop_bars
    loop_n = int(round(loop_s * SR))
    t = np.arange(loop_n, dtype=np.float32) / SR

    sig_l = np.zeros(loop_n, dtype=np.float32)
    sig_r = np.zeros(loop_n, dtype=np.float32)
    rng = np.random.default_rng(int(cfg["seed"]))

    for b_idx, (bass_f, notes) in enumerate(chords):
        i0 = int(round(b_idx * bar_s * SR))
        i1 = loop_n if b_idx == loop_bars - 1 else int(round((b_idx + 1) * bar_s * SR))
        lt = t[i0:i1] - b_idx * bar_s

        if mood_key == "comedy":
            # Staccato pizzicato plucks on beats 1, 2.5, 4
            env_ep = np.zeros_like(lt)
            for hit_beat in (0.0, 1.5, 2.5, 3.5):
                hl = lt - hit_beat * beat_s
                m = hl >= 0.0
                if np.any(m):
                    env_ep[m] += np.clip(hl[m] / 0.012, 0.0, 1.0) * np.exp(-hl[m] * 5.2)
            ep_wave = np.zeros_like(lt)
            for ni, f in enumerate(notes):
                ep_wave += (np.sin(2.0 * np.pi * f * lt) + 0.25 * np.sin(4.0 * np.pi * f * lt)) * (0.34 / (1.0 + 0.16 * ni))
            # Bouncy walking bass on beats 1, 2, 3, 4
            bass_wave = np.zeros_like(lt)
            for bi, mult in enumerate((1.0, 1.25, 1.5, 1.125)):
                bl = lt - bi * beat_s
                bm = bl >= 0.0
                if np.any(bm):
                    benv = np.clip(bl[bm] / 0.015, 0.0, 1.0) * np.exp(-bl[bm] * 3.8)
                    bass_wave[bm] += np.sin(2.0 * np.pi * bass_f * mult * bl[bm]) * benv * 0.42
        elif mood_key == "wow":
            # Lush atmospheric pad + sparkling eighth-note arpeggio pulse
            atk = np.clip(lt / 0.14, 0.0, 1.0)
            dec = np.exp(-lt * 0.42)
            env_ep = atk * dec * (0.88 + 0.12 * np.sin(2.0 * np.pi * 1.8 * lt))
            ep_wave = np.zeros_like(lt)
            for ni, f in enumerate(notes):
                ep_wave += (np.sin(2.0 * np.pi * f * lt) + 0.12 * np.sin(6.0 * np.pi * f * lt) * np.exp(-lt * 1.5)) * (0.30 / (1.0 + 0.15 * ni))
            # Gentle shimmering arpeggio notes across the bar
            for ai, af in enumerate(notes[:4]):
                al = lt - (ai * 0.8 + 0.2) * beat_s
                am = al >= 0.0
                if np.any(am):
                    aenv = np.clip(al[am] / 0.02, 0.0, 1.0) * np.exp(-al[am] * 2.8)
                    ep_wave[am] += np.sin(2.0 * np.pi * af * 2.0 * al[am]) * aenv * 0.18
            bass_env = np.clip(lt / 0.04, 0.0, 1.0) * np.exp(-lt * 0.90)
            bass_wave = np.sin(2.0 * np.pi * bass_f * lt) * bass_env * 0.42
        else:
            # Rhodes chord voice (greeting / chill / byebye)
            atk = np.clip(lt / 0.030, 0.0, 1.0)
            dec = np.exp(-lt * (0.82 if mood_key in ("greeting", "byebye") else 0.72))
            env_ep = atk * dec * (0.85 + 0.15 * np.sin(2.0 * np.pi * 2.2 * lt))
            ep_wave = np.zeros_like(lt)
            for ni, f in enumerate(notes):
                ep_wave += (np.sin(2.0 * np.pi * f * lt) + 0.18 * np.sin(4.0 * np.pi * f * lt) * np.exp(-lt * 2.4)) * (0.36 / (1.0 + 0.15 * ni))
            if mood_key in ("greeting", "byebye"):
                # Cheerful top bell shimmer on beat 2 & beat 4
                for bb, mult in ((1.0, 2.0), (2.5, 2.0)):
                    bl = lt - bb * beat_s
                    bm = bl >= 0.0
                    if np.any(bm):
                        b_env = np.clip(bl[bm] / 0.015, 0.0, 1.0) * np.exp(-bl[bm] * 3.4)
                        ep_wave[bm] += np.sin(2.0 * np.pi * notes[-1] * mult * bl[bm]) * b_env * 0.14
            bass_env = np.clip(lt / 0.025, 0.0, 1.0) * np.exp(-lt * 1.15)
            lt2 = np.maximum(0.0, lt - 2.5 * beat_s)
            bass_env2 = (lt >= 2.5 * beat_s).astype(np.float32) * np.clip(lt2 / 0.02, 0.0, 1.0) * np.exp(-lt2 * 1.6)
            bass_wave = np.sin(2.0 * np.pi * bass_f * lt) * (bass_env * 0.44 + bass_env2 * 0.30)

        sig_l[i0:i1] += ep_wave * env_ep + bass_wave
        sig_r[i0:i1] += ep_wave * env_ep * 0.94 + bass_wave

    # Percussion groove adapted per mood
    drum_mono = np.zeros(loop_n, dtype=np.float32)
    step_s = beat_s * 0.5
    total_steps = loop_bars * 8
    kick_steps = (0, 2, 4, 6) if mood_key in ("greeting", "byebye") else ((0, 4) if mood_key == "comedy" else (0, 5))
    snare_steps = (2, 6) if mood_key != "wow" else (4,)
    for s in range(total_steps):
        pos = int(round(s * step_s * SR))
        step_in_bar = s % 8
        if step_in_bar in kick_steps:
            klen = min(loop_n - pos, int(0.18 * SR))
            if klen > 0:
                kt = np.arange(klen, dtype=np.float32) / SR
                kf = 48.0 + 75.0 * np.exp(-kt * 28.0)
                kgain = 0.32 if mood_key == "wow" else 0.42
                drum_mono[pos : pos + klen] += np.sin(2.0 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 16.0) * kgain
        if step_in_bar in snare_steps:
            slen = min(loop_n - pos, int(0.11 * SR))
            if slen > 0:
                st = np.arange(slen, dtype=np.float32) / SR
                noise = uniform_filter1d(rng.normal(0.0, 1.0, slen).astype(np.float32), size=5)
                body = np.sin(2.0 * np.pi * (240.0 if mood_key == "comedy" else 210.0) * st) * np.exp(-st * 42.0)
                drum_mono[pos : pos + slen] += (noise * np.exp(-st * 30.0) * 0.16 + body * 0.20)
        hlen = min(loop_n - pos, int(0.045 * SR))
        if hlen > 0:
            ht = np.arange(hlen, dtype=np.float32) / SR
            hnoise = rng.normal(0.0, 1.0, hlen).astype(np.float32)
            hnoise = hnoise - uniform_filter1d(hnoise, size=4)
            accent = 0.068 if (mood_key in ("greeting", "comedy", "byebye") and step_in_bar % 2 == 0) else (0.055 if step_in_bar % 2 == 0 else 0.032)
            drum_mono[pos : pos + hlen] += hnoise * np.exp(-ht * 65.0) * accent

    loop_st = np.stack([sig_l + drum_mono, sig_r + drum_mono], axis=1)
    rms = float(np.sqrt(np.mean(loop_st ** 2)))
    if rms > 1e-6:
        loop_st = loop_st * ((10 ** (-23.5 / 20.0)) / rms)

    reps = (n_samples // loop_n) + 1
    return np.tile(loop_st, (reps, 1))[:n_samples].astype(np.float32)


def _synth_warm_studio_bed(n_samples: int) -> np.ndarray:
    """Backward-compatible wrapper for default chill studio bed."""
    return _synth_mood_studio_bed(n_samples, mood="chill")


def _probe_audio_duration(src_path: Path) -> float:
    """Return audio duration in seconds via ffprobe, or 0.0 on failure."""
    try:
        ffprobe = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
        out = subprocess.check_output(
            [
                ffprobe, "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(src_path),
            ],
            text=True,
        ).strip()
        return float(out)
    except Exception:
        return 0.0


def _load_bgm_instrument_loop(
    src_path: Path,
    n_samples: int,
    start_sec: float = 0.0,
    target_dbfs: float = -24.5,
) -> np.ndarray:
    """Load real instrumental audio loop at 48kHz stereo with speech-pocket EQ."""
    if n_samples <= 0:
        return np.zeros((0, 2), dtype=np.float32)
    dur_sec = n_samples / float(SR)
    src_dur = _probe_audio_duration(src_path)
    eff_start = (float(start_sec) % src_dur) if src_dur > 1.0 else max(0.0, float(start_sec))
    raw = subprocess.check_output([
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-stream_loop", "-1",
        "-i", str(src_path),
        "-ss", f"{eff_start:.3f}",
        "-t", f"{dur_sec:.3f}",
        "-vn",
        "-af", "highpass=f=40,equalizer=f=2200:t=q:w=1.0:g=-2.5",
        "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1",
    ])
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    if audio.size % 2 != 0:
        audio = audio[:-1]
    stereo = audio.reshape(-1, 2) if audio.size else np.zeros((0, 2), dtype=np.float32)
    if len(stereo) == 0:
        return np.zeros((n_samples, 2), dtype=np.float32)
    if len(stereo) < n_samples:
        reps = (n_samples // len(stereo)) + 1
        stereo = np.tile(stereo, (reps, 1))
    stereo = stereo[:n_samples]

    mono_sq = np.mean(stereo * stereo, axis=1)
    active = mono_sq[mono_sq > (10 ** (-45 / 10))]
    rms = float(np.sqrt(np.mean(active))) if active.size > SR * 0.1 else float(np.sqrt(np.mean(mono_sq)))
    if rms > 1e-6:
        gain = float(np.clip((10 ** (target_dbfs / 20.0)) / rms, 0.05, 4.0))
        stereo = stereo * gain
    peak = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if peak > 0.85:
        stereo = stereo * (0.85 / peak)
    return stereo.astype(np.float32)


def _synth_mood_stinger(tune: str) -> np.ndarray:
    """Subtle musical mood stinger (~-22 dBFS) tailored per expression cue."""
    if tune == "greeting":
        notes = [(523.25, 0.00, 0.22), (659.25, 0.11, 0.24), (783.99, 0.22, 0.28)]  # C5->E5->G5
        dur = 0.48
    elif tune == "wow":
        notes = [(587.33, 0.00, 0.26), (880.00, 0.12, 0.28), (1174.66, 0.24, 0.30)]  # D5->A5->D6
        dur = 0.52
    elif tune == "comedy":
        notes = [(392.00, 0.00, 0.14), (587.33, 0.10, 0.16)]  # G4->D5 bouncy pluck
        dur = 0.28
    elif tune == "byebye":
        notes = [(783.99, 0.00, 0.25), (659.25, 0.15, 0.28), (1046.50, 0.30, 0.42)]  # G5->E5->C6
        dur = 0.68
    else:
        return np.zeros((0, 2), dtype=np.float32)

    n = int(round(dur * SR))
    t = np.arange(n, dtype=np.float32) / SR
    sig = np.zeros(n, dtype=np.float32)
    for freq, start_s, decay_s in notes:
        lt = t - start_s
        m = lt >= 0.0
        if np.any(m):
            env = np.clip(lt[m] / 0.012, 0.0, 1.0) * np.exp(-lt[m] / max(0.05, decay_s * 0.45))
            sig[m] += (np.sin(2.0 * np.pi * freq * lt[m]) + 0.28 * np.sin(4.0 * np.pi * freq * lt[m]) * np.exp(-lt[m] * 9.0)) * env

    fade_n = min(int(0.05 * SR), max(1, n // 4))
    sig[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    rms = float(np.sqrt(np.mean(sig ** 2)))
    if rms > 1e-6:
        sig = sig * ((10 ** (-22.0 / 20.0)) / rms)
    st = np.stack([sig, sig * 0.96], axis=1)
    return np.clip(st, -0.35, 0.35).astype(np.float32)


def _compute_fps_rms(signal: np.ndarray, total_frames: int) -> List[float]:
    if signal.ndim > 1:
        mono = np.mean(np.abs(signal), axis=1)
    else:
        mono = np.abs(signal)
    hop = SR / float(FPS)
    out: List[float] = []
    for f in range(total_frames):
        i0 = int(round(f * hop))
        i1 = min(len(mono), int(round((f + 1) * hop)))
        if i1 <= i0:
            out.append(0.0)
        else:
            rms = float(np.sqrt(np.mean(mono[i0:i1] ** 2)))
            out.append(round(min(1.0, rms * 5.0), 4))
    return out


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _split_khmer_sentences(text: str) -> List[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    parts = [p.strip() for p in re.split(r"(?<=[។!?])\s+", cleaned) if p.strip()]
    if len(parts) <= 1:
        return [cleaned]
    merged: List[str] = []
    for p in parts:
        if merged and len(merged[-1]) < 22:
            merged[-1] = f"{merged[-1]} {p}"
        else:
            merged.append(p)
    return merged


def _load_tts_model():
    use_mlx = is_apple_silicon()
    if use_mlx:
        from mlx_audio.tts.utils import load_model

        model_path = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID}...")
        model = load_model(str(model_path))
        sr = int(getattr(model, "sample_rate", SR))
        return ("mlx", model, sr)
    else:
        from voxcpm import VoxCPM

        model_path = ensure_voxcpm2_local(HF_TORCH_REPO_ID)
        model = VoxCPM.from_pretrained(str(model_path), load_denoiser=False)
        sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", SR))
        return ("torch", model, sr)


def _synthesize_line(
    tts_bundle: Tuple[str, Any, int],
    text: str,
    ref_wav: Path,
    tune: str = "normal",
) -> np.ndarray:
    backend, model, model_sr = tts_bundle
    prof = get_tune_profile(tune)
    cfg_val = float(prof.get("cfg_value", 2.0))
    instruct = prof.get("instruct")
    if backend == "mlx":
        gen_kwargs: Dict[str, Any] = {
            "text": text,
            "ref_audio": str(ref_wav),
            "cfg_value": cfg_val,
            "inference_timesteps": 10,
        }
        if instruct:
            gen_kwargs["instruct"] = str(instruct)
        chunks = [
            np.asarray(res.audio, dtype=np.float32).flatten()
            for res in model.generate(**gen_kwargs)
        ]
        wav = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
    else:
        wav = np.asarray(
            model.generate(text=text, reference_wav_path=str(ref_wav), cfg_value=cfg_val, inference_timesteps=10),
            dtype=np.float32,
        ).flatten()
    if model_sr != SR:
        wav = _resample_mono(wav, model_sr, SR)
    return _trim_raw_voice(wav, SR)


def build_episode_audio(ep_dir: Path, reuse_vo: bool = False) -> Dict[str, Any]:
    ep_path = ep_dir / "episode.json"
    if not ep_path.exists():
        raise FileNotFoundError(f"episode.json not found: {ep_path}")
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = str(ep["episode_id"])

    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    mv_path = out_dir / "source_mv.mp4"
    if not mv_path.exists():
        raise FileNotFoundError(f"Source MV missing: {mv_path}. Run download_mv.py first.")

    vo_seg_dir = out_dir / "vo_segments"
    vo_seg_dir.mkdir(parents=True, exist_ok=True)
    ref_dir = out_dir / "ref_voices"

    voice_samples = {role: (ROOT_DIR / rel) for role, rel in ep["voice_samples"].items()}
    ref_map = {role: prepare_reference_voice(role, p, ref_dir) for role, p in voice_samples.items()}

    tts_bundle: Optional[Tuple[str, Any, int]] = None

    def get_voice_line(
        cache_key: str,
        speaker: str,
        text: str,
        tune: str = "normal",
        is_unison: bool = False,
        rate_override: Optional[float] = None,
    ) -> np.ndarray:
        nonlocal tts_bundle
        tune_key = resolve_tune_key(tune)
        raw_p = vo_seg_dir / f"{cache_key}_{speaker}_raw.wav"
        wav_p = vo_seg_dir / f"{cache_key}_{speaker}.wav"
        if reuse_vo and (raw_p.exists() or wav_p.exists()):
            src_p = raw_p if raw_p.exists() else wav_p
            data, sr_file = sf.read(str(src_p), dtype="float32")
            if sr_file != SR:
                data = _resample_mono(data.flatten(), sr_file, SR)
            raw_wav = data.flatten().astype(np.float32)
            if not raw_p.exists():
                sf.write(str(raw_p), raw_wav, samplerate=SR, subtype="PCM_16")
        else:
            if tts_bundle is None:
                tts_bundle = _load_tts_model()
            print(f"[TTS:{speaker.upper()}] {cache_key} [tune={tune_key}] -> {text}")
            raw_wav = _synthesize_line(tts_bundle, text, ref_map[speaker], tune=tune_key)
            if len(text.strip()) <= 20 and (len(raw_wav) / float(SR)) > 3.2:
                best_wav = raw_wav
                for _ in range(2):
                    cand = _synthesize_line(tts_bundle, text, ref_map[speaker], tune=tune_key)
                    if 0.45 * SR <= len(cand) < len(best_wav):
                        best_wav = cand
                    if (len(best_wav) / float(SR)) <= 2.6:
                        break
                raw_wav = best_wav
                if (len(raw_wav) / float(SR)) > 3.2:
                    abs_w = np.abs(raw_wav)
                    thr = max(0.015, float(np.max(abs_w)) * 0.08)
                    idx_hi = np.where(abs_w > thr)[0]
                    i_start = int(idx_hi[0]) if len(idx_hi) > 0 else 0
                    win = int(0.35 * SR)
                    cut_i = min(len(raw_wav), i_start + int(2.2 * SR))
                    for p in range(i_start + int(0.45 * SR), cut_i - win, int(0.05 * SR)):
                        if float(np.mean(abs_w[p : p + win])) < thr * 0.45:
                            cut_i = p + int(0.08 * SR)
                            break
                    raw_wav = raw_wav[:cut_i].copy()
                    fo = min(int(0.08 * SR), len(raw_wav) // 3)
                    if fo > 0:
                        raw_wav[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
            sf.write(str(raw_p), raw_wav, samplerate=SR, subtype="PCM_16")

        tuned_wav = _apply_vocal_tune(raw_wav, SR, tune=tune_key, is_unison=is_unison, rate_override=rate_override)
        sf.write(str(wav_p), tuned_wav, samplerate=SR, subtype="PCM_16")
        return tuned_wav

    # First pass: synthesize/measure all lines & build exact segment timeline
    resolved_segments: List[dict] = []
    cur_t = 0.0
    lead_pad = 0.35
    turn_gap = 0.28
    tail_pad = 0.45

    n_segments = len(ep["segments"])
    for seg_idx, seg in enumerate(ep["segments"]):
        sid = str(seg["id"])
        stype = str(seg["type"])
        seg_start = cur_t
        is_last_seg = seg_idx == n_segments - 1

        if stype == "watch":
            clips = seg.get("clips")
            if not clips:
                clips = [{"mv_start": float(seg["mv_start"]), "mv_end": float(seg["mv_end"])}]
            resolved_clips = []
            local_t = 0.0
            for c in clips:
                ms = float(c["mv_start"])
                me = float(c["mv_end"])
                cdur = max(0.2, me - ms)
                resolved_clips.append({
                    "mv_start": ms,
                    "mv_end": me,
                    "local_start": round(local_t, 4),
                    "local_end": round(local_t + cdur, 4),
                    "duration": round(cdur, 4),
                })
                local_t += cdur

            seg_dur = local_t
            over_turns = []
            for idx, ov in enumerate(seg.get("over_lines", [])):
                spk = str(ov["speaker"])
                txt = str(ov["text"])
                tune_key = str(ov.get("tune", "normal"))
                rate_ovr = float(ov["rate"]) if ov.get("rate") is not None else None
                wav = get_voice_line(f"{sid}_ov{idx:02d}", spk, txt, tune=tune_key, is_unison=False, rate_override=rate_ovr)
                at_s = float(ov.get("at_sec", 0.5))
                dur_s = len(wav) / float(SR)
                over_turns.append({
                    "speaker": spk,
                    "tune": tune_key,
                    "emotion": str(ov.get("emotion", "happy")),
                    "react_emotion": str(ov.get("react_emotion", "happy")),
                    "text": txt,
                    "caption": str(ov.get("caption", txt)),
                    "wav_file": str(vo_seg_dir / f"{sid}_ov{idx:02d}_{spk}.wav"),
                    "start": round(seg_start + at_s, 4),
                    "end": round(min(seg_start + seg_dur, seg_start + at_s + dur_s), 4),
                    "duration": round(dur_s, 4),
                    "sfx": ov.get("sfx"),
                })

            resolved_segments.append({
                "id": sid,
                "type": "watch",
                "section_label": str(seg.get("section_label", "")),
                "start": round(seg_start, 4),
                "end": round(seg_start + seg_dur, 4),
                "duration": round(seg_dur, 4),
                "clips": resolved_clips,
                "emotion_cues": seg.get("emotion_cues", []),
                "sfx_cues": seg.get("sfx_cues", []),
                "turns": over_turns,
                "banner_text": str(seg.get("banner_text", "")),
            })
            cur_t = seg_start + seg_dur

        elif stype == "comment":
            turns = []
            local_t = lead_pad
            for idx, d in enumerate(seg.get("dialogue", [])):
                spk = str(d["speaker"])
                txt = str(d["text"])
                tune_key = str(d.get("tune", seg.get("bgm_mood", "normal")))
                rate_ovr = float(d["rate"]) if d.get("rate") is not None else None
                if spk == "both":
                    wav_r = get_voice_line(f"{sid}_d{idx:02d}", "reaksa", txt, tune=tune_key, is_unison=True, rate_override=rate_ovr)
                    wav_s = get_voice_line(f"{sid}_d{idx:02d}", "sitha", txt, tune=tune_key, is_unison=True, rate_override=rate_ovr)
                    dur_s = max(len(wav_r), len(wav_s)) / float(SR)
                    t_start = seg_start + local_t
                    t_end = t_start + dur_s
                    turns.append({
                        "speaker": "both",
                        "tune": tune_key,
                        "emotion": str(d.get("emotion", "laugh")),
                        "react_emotion": str(d.get("react_emotion", "laugh")),
                        "text": txt,
                        "caption": str(d.get("caption", txt)),
                        "wav_files": {
                            "reaksa": str(vo_seg_dir / f"{sid}_d{idx:02d}_reaksa.wav"),
                            "sitha": str(vo_seg_dir / f"{sid}_d{idx:02d}_sitha.wav"),
                        },
                        "start": round(t_start, 4),
                        "end": round(t_end, 4),
                        "duration": round(dur_s, 4),
                        "sfx": d.get("sfx"),
                    })
                else:
                    wav = get_voice_line(f"{sid}_d{idx:02d}", spk, txt, tune=tune_key, is_unison=False, rate_override=rate_ovr)
                    dur_s = len(wav) / float(SR)
                    t_start = seg_start + local_t
                    t_end = t_start + dur_s
                    turns.append({
                        "speaker": spk,
                        "tune": tune_key,
                        "emotion": str(d.get("emotion", "normal")),
                        "react_emotion": str(d.get("react_emotion", "happy")),
                        "text": txt,
                        "caption": str(d.get("caption", txt)),
                        "wav_file": str(vo_seg_dir / f"{sid}_d{idx:02d}_{spk}.wav"),
                        "start": round(t_start, 4),
                        "end": round(t_end, 4),
                        "duration": round(dur_s, 4),
                        "sfx": d.get("sfx"),
                    })
                local_t += dur_s + turn_gap

            seg_tail = 2.8 if is_last_seg else tail_pad
            seg_dur = max(2.0, local_t - turn_gap + seg_tail)
            resolved_segments.append({
                "id": sid,
                "type": "comment",
                "bgm_mood": str(seg.get("bgm_mood", "chill")),
                "bgm_start_sec": seg.get("bgm_start_sec"),
                "section_label": str(seg.get("section_label", "404 TALK")),
                "mv_frame_sec": float(seg.get("mv_frame_sec", 0.0)),
                "is_rating": bool(seg.get("is_rating", False)),
                "rating_card": seg.get("rating_card"),
                "subscribe_overlay": seg.get("subscribe_overlay"),
                "sfx_cues": seg.get("sfx_cues", []),
                "start": round(seg_start, 4),
                "end": round(seg_start + seg_dur, 4),
                "duration": round(seg_dur, 4),
                "turns": turns,
            })
            cur_t = seg_start + seg_dur
        else:
            raise ValueError(f"Unknown segment type: {stype}")

    total_dur = cur_t
    total_samples = int(round(total_dur * SR))
    total_frames = int(math.ceil(total_dur * FPS))

    # Second pass: assemble full 48kHz audio stems
    reaksa_mono = np.zeros(total_samples, dtype=np.float32)
    sitha_mono = np.zeros(total_samples, dtype=np.float32)
    mv_stereo = np.zeros((total_samples, 2), dtype=np.float32)
    bed_mask = np.zeros(total_samples, dtype=np.float32)
    sfx_stereo = np.zeros((total_samples, 2), dtype=np.float32)

    click_pause = _load_sfx_clip("assets/sound_meme/dj-stop.mp3", max_dur=0.72, gain=0.52)
    if len(click_pause) == 0:
        click_pause = _synth_click_sfx("pause")
    click_resume = _load_sfx_clip("assets/sound_meme/click.mp3", max_dur=0.35, gain=0.45)
    if len(click_resume) == 0:
        click_resume = _synth_click_sfx("resume")
    skip_sfx = _synth_click_sfx("skip")
    pop_sfx = _synth_click_sfx("pop")

    def add_sfx(at_sec: float, sfx: np.ndarray) -> None:
        if len(sfx) == 0:
            return
        i0 = max(0, int(round(at_sec * SR)))
        i1 = min(total_samples, i0 + len(sfx))
        if i1 > i0:
            sfx_stereo[i0:i1] += sfx[: i1 - i0]

    prev_type: Optional[str] = None
    watch_count = 0
    for seg in resolved_segments:
        s0 = int(round(seg["start"] * SR))
        if seg["type"] == "watch":
            if prev_type == "comment":
                if watch_count == 0:
                    # Sync click.mp3 directly to the intro Play-button cursor click (t_intro_end - 0.80)
                    add_sfx(max(0.0, seg["start"] - 0.80), click_resume)
                else:
                    add_sfx(seg["start"], skip_sfx)
            for c_idx, c in enumerate(seg["clips"]):
                if c_idx > 0:
                    add_sfx(seg["start"] + c["local_start"], skip_sfx)
                c_pcm = extract_mv_audio_slice(mv_path, c["mv_start"], c["mv_end"])
                c0 = int(round((seg["start"] + c["local_start"]) * SR))
                c1 = min(total_samples, c0 + len(c_pcm))
                if c1 > c0:
                    mv_stereo[c0:c1] += c_pcm[: c1 - c0]
            watch_count += 1
        else:
            if prev_type == "watch":
                add_sfx(seg["start"], click_pause)
            if seg.get("is_rating"):
                add_sfx(seg["start"] + 0.25, pop_sfx)
            s1 = min(total_samples, int(round(seg["end"] * SR)))
            if s1 > s0:
                bed_mask[s0:s1] = 1.0

        for sfx_cue in seg.get("sfx_cues", []):
            cue_file = str(sfx_cue.get("file", ""))
            if cue_file:
                clip = _load_sfx_clip(
                    cue_file,
                    max_dur=float(sfx_cue.get("max_dur", 2.0)),
                    gain=float(sfx_cue.get("gain", 0.55)),
                )
                add_sfx(seg["start"] + float(sfx_cue.get("at_sec", 0.0)), clip)
                print(f"  [SFX:SEG] {seg['id']} +{float(sfx_cue.get('at_sec', 0.0)):.2f}s -> {Path(cue_file).name}")

        # Optional subscribe green-screen audio + Like / Subscribe / Bell SFX hits
        sub_ov = seg.get("subscribe_overlay")
        if isinstance(sub_ov, dict) and sub_ov.get("video"):
            t_idx = int(sub_ov.get("at_turn_idx", 0))
            if 0 <= t_idx < len(seg["turns"]):
                ov_start = float(seg["turns"][t_idx]["start"]) + float(sub_ov.get("offset_sec", 0.35))
                ov_clip = _load_sfx_clip(str(sub_ov["video"]), max_dur=4.0, gain=0.40, fade_out=0.20)
                add_sfx(ov_start, ov_clip)
                print(f"  [SFX:SUB-CLIP] {seg['id']} @{ov_start:.2f}s -> {Path(str(sub_ov['video'])).name}")
                for hit in sub_ov.get("sfx_hits", []):
                    hf = str(hit.get("file", ""))
                    if hf:
                        h_clip = _load_sfx_clip(hf, max_dur=float(hit.get("max_dur", 1.2)), gain=float(hit.get("gain", 0.62)))
                        add_sfx(ov_start + float(hit.get("at_sec", 0.0)), h_clip)
                        print(f"  [SFX:SUB-HIT] +{float(hit.get('at_sec', 0.0)):.2f}s -> {Path(hf).name}")

        stinger_placed_greeting = False
        for t_idx, turn in enumerate(seg["turns"]):
            if turn["speaker"] == "both":
                for role in ("reaksa", "sitha"):
                    w, _ = sf.read(turn["wav_files"][role], dtype="float32")
                    w = w.flatten()
                    i0 = int(round(turn["start"] * SR))
                    i1 = min(total_samples, i0 + len(w))
                    if i1 > i0:
                        if role == "reaksa":
                            reaksa_mono[i0:i1] += w[: i1 - i0]
                        else:
                            sitha_mono[i0:i1] += w[: i1 - i0]
            else:
                wav, _ = sf.read(turn["wav_file"], dtype="float32")
                wav = wav.flatten()
                i0 = int(round(turn["start"] * SR))
                i1 = min(total_samples, i0 + len(wav))
                if i1 > i0:
                    if turn["speaker"] == "reaksa":
                        reaksa_mono[i0:i1] += wav[: i1 - i0]
                    else:
                        sitha_mono[i0:i1] += wav[: i1 - i0]

            t_sfx = turn.get("sfx")
            sfx_list = t_sfx if isinstance(t_sfx, list) else ([t_sfx] if isinstance(t_sfx, dict) else [])

            turn_tune = str(turn.get("tune", "normal"))
            if turn_tune == "greeting" and not stinger_placed_greeting and t_idx == 0:
                add_sfx(float(turn["start"]), _synth_mood_stinger("greeting"))
                stinger_placed_greeting = True
                print(f"  [STINGER:GREETING] {seg['id']} @{float(turn['start']):.2f}s")
            elif turn_tune == "wow":
                has_wow_sfx = any("wow" in str(x.get("file", "")).lower() for x in sfx_list if isinstance(x, dict))
                if not has_wow_sfx:
                    add_sfx(float(turn["start"]), _synth_mood_stinger("wow"))
                    print(f"  [STINGER:WOW] {seg['id']} @{float(turn['start']):.2f}s")
            elif turn_tune == "comedy":
                add_sfx(float(turn["start"]), _synth_mood_stinger("comedy"))
                print(f"  [STINGER:COMEDY] {seg['id']} @{float(turn['start']):.2f}s")
            elif turn_tune == "byebye" and turn["speaker"] == "both":
                add_sfx(float(turn["start"]), _synth_mood_stinger("byebye"))
                print(f"  [STINGER:BYEBYE] {seg['id']} @{float(turn['start']):.2f}s")

            for sfx_item in sfx_list:
                if isinstance(sfx_item, dict) and sfx_item.get("file"):
                    clip = _load_sfx_clip(
                        str(sfx_item["file"]),
                        max_dur=float(sfx_item.get("max_dur", 2.0)),
                        gain=float(sfx_item.get("gain", 0.55)),
                    )
                    anchor = float(turn["end"]) if sfx_item.get("at_end") else float(turn["start"])
                    add_sfx(anchor + float(sfx_item.get("offset_sec", 0.0)), clip)
                    tag_pos = "end" if sfx_item.get("at_end") else "start"
                    print(f"  [SFX:TURN] {seg['id']} {turn['speaker']} {tag_pos}{float(sfx_item.get('offset_sec', 0.0)):+.2f}s -> {Path(str(sfx_item['file'])).name}")

        prev_type = seg["type"]

    # Mood-adaptive studio BGM (or real extracted instrumental track) per comment segment with 0.35s smooth crossfades
    bgm_inst_raw = ep.get("bgm_instrument")
    bgm_path: Optional[Path] = None
    if bgm_inst_raw:
        cand_ep = ep_dir / str(bgm_inst_raw)
        cand_root = ROOT_DIR / str(bgm_inst_raw)
        if Path(str(bgm_inst_raw)).is_absolute() and Path(str(bgm_inst_raw)).exists():
            bgm_path = Path(str(bgm_inst_raw))
        elif cand_ep.exists():
            bgm_path = cand_ep
        elif cand_root.exists():
            bgm_path = cand_root
        else:
            print(f"[WARN] bgm_instrument not found ({bgm_inst_raw}); falling back to synth studio bed.")
    use_real_bgm = bgm_path is not None
    if use_real_bgm:
        print(f"[BGM] Using real instrumental track -> {bgm_path}")
    bgm_target_dbfs = float(ep.get("bgm_target_dbfs", -24.5))
    default_bgm_offset = 12.0

    studio_bed_raw = np.zeros((total_samples, 2), dtype=np.float32)
    bed_weight = np.zeros(total_samples, dtype=np.float32)
    xfade_n = int(0.35 * SR)
    for seg in resolved_segments:
        if seg["type"] != "comment":
            continue
        s0_b = max(0, int(round(seg["start"] * SR)) - xfade_n // 2)
        s1_b = min(total_samples, int(round(seg["end"] * SR)) + xfade_n // 2)
        seg_n = s1_b - s0_b
        if seg_n <= 0:
            continue
        mood = str(seg.get("bgm_mood", "chill"))
        if use_real_bgm and bgm_path is not None:
            seg_start_s = float(seg["bgm_start_sec"]) if seg.get("bgm_start_sec") is not None else default_bgm_offset
            seg_bed = _load_bgm_instrument_loop(bgm_path, seg_n, start_sec=seg_start_s, target_dbfs=bgm_target_dbfs)
            default_bgm_offset += 35.0
        else:
            seg_bed = _synth_mood_studio_bed(seg_n, mood=mood)
        win = np.ones(seg_n, dtype=np.float32)
        edge = min(xfade_n, seg_n // 3)
        if edge > 0:
            ramp = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, edge, dtype=np.float32)))
            win[:edge] = ramp
            win[-edge:] = ramp[::-1]
        studio_bed_raw[s0_b:s1_b] += seg_bed * win[:, None]
        bed_weight[s0_b:s1_b] += win
    norm_w = np.maximum(bed_weight, 1.0)[:, None]
    studio_bed_raw = studio_bed_raw / norm_w

    # Smooth bed mask transitions
    bed_mask = uniform_filter1d(bed_mask, size=int(0.25 * SR))
    studio_bed = studio_bed_raw * bed_mask[:, None]

    # Voice-synced ducking on MV music & ducking on instrumental talk BGM
    vo_mono = reaksa_mono + sitha_mono
    vo_env = maximum_filter1d(np.abs(vo_mono), size=int(0.24 * SR))
    vo_env = uniform_filter1d(vo_env, size=int(0.28 * SR))
    duck = np.clip(vo_env / 0.025, 0.0, 1.0)
    mv_gain = 1.0 - 0.80 * duck   # -14 dB duck during over-talk
    bed_gain = 1.0 - (0.42 if use_real_bgm else 0.30) * duck

    vo_stereo = np.stack([vo_mono, vo_mono], axis=1)
    mixed = vo_stereo * 1.32 + mv_stereo * mv_gain[:, None] + studio_bed * bed_gain[:, None] + sfx_stereo

    # Smooth 2.6s outro audio fade-out matching the long video fade-to-black
    outro_fade_n = min(total_samples, int(round(2.6 * SR)))
    if outro_fade_n > 0:
        fade_curve = (np.linspace(1.0, 0.0, outro_fade_n, dtype=np.float32) ** 1.5)[:, None]
        mixed[-outro_fade_n:] *= fade_curve

    peak = float(np.max(np.abs(mixed))) if mixed.size else 0.0
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.15) * 0.912 / np.tanh(1.15)

    raw_mix_wav = out_dir / f"{ep_id}_audio_raw.wav"
    master_wav = out_dir / f"{ep_id}_audio_master.wav"
    sf.write(str(raw_mix_wav), mixed, samplerate=SR, subtype="PCM_16")

    # Master to -16 LUFS broadcast/social loudness standard
    subprocess.check_call([
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(raw_mix_wav),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        str(master_wav),
    ])

    timeline = {
        "episode_id": ep_id,
        "title": ep["title"],
        "mv_url": ep["mv_url"],
        "fps": FPS,
        "sample_rate": SR,
        "duration_sec": round(total_dur, 4),
        "total_frames": total_frames,
        "segments": resolved_segments,
        "envelopes": {
            "reaksa_rms": _compute_fps_rms(reaksa_mono, total_frames),
            "sitha_rms": _compute_fps_rms(sitha_mono, total_frames),
            "mv_rms": _compute_fps_rms(mv_stereo, total_frames),
        },
    }
    timeline_path = out_dir / "resolved_timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export subtitles.srt
    srt_path = out_dir / f"{ep_id}_subtitles.srt"
    blocks: List[str] = []
    cue_idx = 1
    for seg in resolved_segments:
        for turn in seg["turns"]:
            spk_label = "Alex & ស៊ីថា" if turn["speaker"] == "both" else ("Alex" if turn["speaker"] == "reaksa" else "ស៊ីថា")
            sents = _split_khmer_sentences(turn["text"])
            if not sents:
                continue
            if len(sents) == 1:
                blocks.append(f"{cue_idx}\n{_fmt_srt_time(turn['start'])} --> {_fmt_srt_time(turn['end'])}\n[{spk_label}] {sents[0]}\n")
                cue_idx += 1
            else:
                tot_c = sum(max(1, len(x)) for x in sents)
                cur_s = float(turn["start"])
                dur_t = max(0.3, float(turn["end"]) - cur_s)
                for i, sent in enumerate(sents):
                    sd = dur_t * (max(1, len(sent)) / tot_c)
                    nxt_s = float(turn["end"]) if i == len(sents) - 1 else min(float(turn["end"]), cur_s + sd)
                    blocks.append(f"{cue_idx}\n{_fmt_srt_time(cur_s)} --> {_fmt_srt_time(nxt_s)}\n[{spk_label}] {sent}\n")
                    cue_idx += 1
                    cur_s = nxt_s
    srt_path.write_text("\n".join(blocks), encoding="utf-8")

    print(f"[AUDIO DONE] {ep_id} -> {master_wav.name} ({total_dur:.2f}s, {total_frames} frames @ {FPS}fps)")
    print(f"[TIMELINE] Saved -> {timeline_path}")
    print(f"[SUBTITLES] Saved -> {srt_path} ({cue_idx - 1} cues)")
    return timeline

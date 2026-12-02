"""
Shared Audio Pipeline for Tech Season 1 Vertical Reels:
- Zero-shot Khmer Voice Cloning (MLX `mlx-community/VoxCPM2-8bit`) supporting single & dual voices
- 6 genre-matched procedural BGM songs (normalized to 0.19 RMS, 0.36 mix gain, 0.55 ducking floor)
- Cue-synced Foley SFX + EBU R128 `-16 LUFS` broadcast loudness mastering
- Exact `timings.json` (with `focus_timeline`) & `subtitles.srt` export
"""

from __future__ import annotations

import json
import math
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from themes import ReelTheme

ROOT_DIR = Path(__file__).resolve().parents[4]
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
TARGET_SAMPLE_RATE = 48000
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def is_apple_silicon() -> bool:
    return platform.system() == "Darwin" and platform.machine().lower() in ("arm64", "aarch64")


def ensure_voxcpm2_local(repo_id: str = HF_MLX_REPO_ID) -> Path:
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(repo_id=repo_id))


def load_shared_tts_model() -> Any:
    if not is_apple_silicon():
        raise RuntimeError("This pipeline expects Apple Silicon MLX VoxCPM2.")
    from mlx_audio.tts.utils import load_model

    local_dir = ensure_voxcpm2_local(HF_MLX_REPO_ID)
    print(f"[TTS-MLX] Loading shared model {HF_MLX_REPO_ID}...")
    return load_model(str(local_dir))


def trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.008, pad_sec: float = 0.06) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(pad_sec * sr)
    s0 = max(0, int(idx[0]) - pad)
    s1 = min(len(wav), int(idx[-1]) + pad)
    return wav[s0:s1]


def normalize_segment(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms > 1e-6:
        wav = wav * (target_rms / rms)
    peak = float(np.max(np.abs(wav)) + 1e-8)
    if peak > 0.92:
        wav = wav * (0.92 / peak)
    return wav.astype(np.float32)


def prepare_reference_voices(voices: Dict[str, str], out_dir: Path) -> Dict[str, Path]:
    ref_dir = out_dir / "ref_voices"
    ref_dir.mkdir(parents=True, exist_ok=True)
    prepared: Dict[str, Path] = {}
    for key, rel_path in voices.items():
        src = ROOT_DIR / rel_path
        if not src.exists():
            raise FileNotFoundError(f"Missing reference voice '{key}': {src}")
        dst = ref_dir / f"ref_{key}_mono.wav"
        if not dst.exists():
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-t", "12", "-ac", "1", "-ar", "24000", str(dst),
            ])
        prepared[key] = dst
    return prepared


def synthesize_all_cues(
    cues: List[Dict[str, Any]],
    ref_paths: Dict[str, Path],
    out_dir: Path,
    force: bool = False,
    tts_model: Any = None,
) -> Dict[str, Tuple[np.ndarray, int]]:
    seg_dir = out_dir / "vo_segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    pending = [c for c in cues if force or not (seg_dir / f"{c['id']}.wav").exists()]

    if pending:
        model = tts_model if tts_model is not None else load_shared_tts_model()
        default_key = next(iter(ref_paths.keys()))
        for idx, cue in enumerate(pending, start=1):
            cid = str(cue["id"])
            spk = str(cue.get("speaker", default_key))
            ref_p = ref_paths.get(spk, ref_paths[default_key])
            out_p = seg_dir / f"{cid}.wav"
            print(f"[TTS-KM {idx:02d}/{len(pending):02d}] ({spk}) Synthesizing {cid}...")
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

    results: Dict[str, Tuple[np.ndarray, int]] = {}
    for cue in cues:
        cid = str(cue["id"])
        wav, sr = sf.read(str(seg_dir / f"{cid}.wav"), dtype="float32")
        if wav.ndim > 1:
            wav = wav.mean(axis=-1)
        results[cid] = (wav, int(sr))
    return results


def _env(n: int, attack: float = 0.01, release: float = 0.2, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    e = np.ones(n, dtype=np.float32)
    a = min(n, max(1, int(attack * sr)))
    r = min(n, max(1, int(release * sr)))
    e[:a] = np.linspace(0.0, 1.0, a, dtype=np.float32)
    e[-r:] *= np.linspace(1.0, 0.0, r, dtype=np.float32)
    return e


def make_reel_sfx(kind: str, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    rng = np.random.default_rng(abs(hash(kind)) % (2 ** 31))
    if kind in ("whoosh", "swipe", "boot"):
        n = int(0.30 * sr)
        t = np.linspace(0, 0.30, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        band = uniform_filter1d(noise, size=7) - uniform_filter1d(noise, size=42)
        sub = 0.20 * np.sin(2 * np.pi * np.linspace(180, 82, n) * t) * np.exp(-t * 8.0)
        return (0.32 * band + sub) * _env(n, 0.02, 0.12, sr)
    if kind in ("glitch", "reject", "shock"):
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, dtype=np.float32)
        sq = 0.22 * np.tanh(2.8 * np.sin(2 * np.pi * np.where(t < 0.13, 300.0, 200.0) * t)) * np.exp(-t * 9.0)
        return sq * _env(n, 0.004, 0.05, sr)
    if kind in ("check", "chime", "unblur"):
        n = int(0.32 * sr)
        t = np.linspace(0, 0.32, n, dtype=np.float32)
        c1 = 0.20 * np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 11.0)
        c2 = 0.24 * np.sin(2 * np.pi * 987.77 * np.maximum(0, t - 0.07)) * np.exp(-np.maximum(0, t - 0.07) * 9.5) * (t >= 0.07)
        return (c1 + c2) * _env(n, 0.004, 0.08, sr)
    if kind == "pop":
        n = int(0.18 * sr)
        t = np.linspace(0, 0.18, n, dtype=np.float32)
        p = 0.26 * np.sin(2 * np.pi * np.linspace(420, 880, n) * t) * np.exp(-t * 16.0)
        return p * _env(n, 0.003, 0.04, sr)
    # finale / outro
    n = int(0.95 * sr)
    t = np.linspace(0, 0.95, n, dtype=np.float32)
    ch = (
        0.16 * np.sin(2 * np.pi * 261.63 * t)
        + 0.14 * np.sin(2 * np.pi * 329.63 * t)
        + 0.14 * np.sin(2 * np.pi * 392.00 * t)
        + 0.12 * np.sin(2 * np.pi * 523.25 * t)
    )
    return ch * _env(n, 0.08, 0.42, sr)


def synth_themed_bgm(theme: ReelTheme, total_sec: float, sr: int = TARGET_SAMPLE_RATE) -> np.ndarray:
    """Synthesize a custom musical BGM song tailored to the episode theme (0.19 RMS)."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = theme.bgm_bpm
    beat = 60.0 / bpm
    bar_sec = beat * 4.0
    rng = np.random.default_rng(theme.bgm_seed)

    # Progression presets by style
    if theme.bgm_style == "cyber_lofi":
        chords = [(220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (261.63, 329.63, 392.0, 493.88), (196.0, 246.94, 293.66, 392.0)]
        bass = [110.0, 87.31, 130.81, 98.0]
        mel = [[(0.0, 523.25), (1.0, 493.88), (2.0, 440.0), (3.0, 392.0)], [(0.0, 659.25), (1.5, 587.33), (2.5, 523.25)]]
    elif theme.bgm_style == "tech_pulse":
        chords = [(146.83, 174.61, 220.0, 261.63), (116.54, 146.83, 174.61, 220.0), (130.81, 164.81, 196.0, 246.94), (110.0, 146.83, 174.61, 220.0)]
        bass = [73.42, 58.27, 65.41, 55.0]
        mel = [[(0.0, 587.33), (0.75, 523.25), (1.5, 440.0), (2.5, 523.25)], [(0.0, 440.0), (1.0, 523.25), (2.0, 587.33), (3.0, 659.25)]]
    elif theme.bgm_style == "acoustic_groove":
        chords = [(261.63, 329.63, 392.0, 493.88), (220.0, 261.63, 329.63, 392.0), (174.61, 220.0, 261.63, 329.63), (196.0, 246.94, 293.66, 392.0)]
        bass = [130.81, 110.0, 87.31, 98.0]
        mel = [[(0.0, 523.25), (0.5, 659.25), (1.5, 587.33), (2.5, 523.25)], [(0.0, 659.25), (1.0, 783.99), (2.0, 659.25), (3.0, 587.33)]]
    elif theme.bgm_style == "editorial_jazz":
        chords = [(196.0, 246.94, 293.66, 349.23), (164.81, 196.0, 246.94, 293.66), (220.0, 261.63, 329.63, 392.0), (146.83, 185.0, 220.0, 261.63)]
        bass = [98.0, 82.41, 110.0, 73.42]
        mel = [[(0.0, 587.33), (1.0, 523.25), (2.0, 493.88), (3.25, 440.0)], [(0.0, 493.88), (1.25, 587.33), (2.5, 659.25)]]
    elif theme.bgm_style == "indie_pop":
        chords = [(261.63, 329.63, 392.0), (196.0, 246.94, 293.66), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63)]
        bass = [130.81, 98.0, 110.0, 87.31]
        mel = [[(0.0, 659.25), (0.5, 783.99), (1.5, 659.25), (2.0, 587.33), (3.0, 523.25)], [(0.0, 523.25), (1.0, 587.33), (2.0, 659.25), (3.0, 783.99)]]
    else:  # mystery_synth
        chords = [(174.61, 207.65, 261.63, 311.13), (138.59, 174.61, 207.65, 261.63), (207.65, 261.63, 311.13, 392.0), (155.56, 196.0, 233.08, 261.63)]
        bass = [87.31, 69.30, 103.83, 77.78]
        mel = [[(0.0, 523.25), (0.75, 466.16), (1.5, 415.30), (2.5, 392.0)], [(0.0, 622.25), (1.0, 523.25), (2.0, 466.16), (3.0, 415.30)]]

    kn = int(0.16 * sr)
    kt = np.linspace(0, 0.16, kn, dtype=np.float32)
    kick = 0.25 * np.sin(2 * np.pi * (102 * np.exp(-kt * 24) + 44) * kt) * np.exp(-kt * 14)

    sn = int(0.08 * sr)
    st = np.linspace(0, 0.08, sn, dtype=np.float32)
    sn_n = uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=3) - uniform_filter1d(rng.standard_normal(sn).astype(np.float32), size=18)
    snare = (0.14 * sn_n + 0.10 * np.sin(2 * np.pi * 240 * st)) * np.exp(-st * 28)

    hn = int(0.032 * sr)
    ht = np.linspace(0, 0.032, hn, dtype=np.float32)
    hat = 0.045 * (rng.standard_normal(hn).astype(np.float32) - uniform_filter1d(rng.standard_normal(hn).astype(np.float32), size=5)) * np.exp(-ht * 68)

    n_bars = int(math.ceil(total_sec / bar_sec))
    for b in range(n_bars):
        b0 = int(round(b * bar_sec * sr))
        if b0 >= n:
            break
        b_len = min(n - b0, int(round(bar_sec * sr)))
        t = np.arange(b_len, dtype=np.float32) / sr
        chord = chords[b % len(chords)]

        # Warm electric piano / pad chords
        pad_l = np.zeros(b_len, dtype=np.float32)
        pad_r = np.zeros(b_len, dtype=np.float32)
        pad_env = _env(b_len, 0.04, 0.20, sr)
        for j, freq in enumerate(chord):
            tone = 0.090 * np.sin(2 * np.pi * freq * t) + 0.030 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 1.4)
            pan = 0.30 + 0.40 * (j / max(1, len(chord) - 1))
            pad_l += tone * (1.0 - pan) * pad_env
            pad_r += tone * pan * pad_env
        bgm[b0 : b0 + b_len, 0] += pad_l
        bgm[b0 : b0 + b_len, 1] += pad_r

        # Rhythmic 8th-note pluck / arpeggio
        for step_i in range(8):
            p0 = b0 + int(round((step_i * 0.5) * beat * sr))
            pl = min(n - p0, int(0.24 * sr))
            if pl <= 0:
                continue
            tp = np.arange(pl, dtype=np.float32) / sr
            pf = chord[step_i % len(chord)] * (2.0 if step_i % 4 == 3 else 1.0)
            arp = (0.055 * np.sin(2 * np.pi * pf * tp) + 0.018 * np.sin(2 * np.pi * pf * 2.0 * tp)) * np.exp(-tp * 10.5) * _env(pl, 0.004, 0.04, sr)
            pan_a = 0.35 if step_i % 2 == 0 else 0.65
            bgm[p0 : p0 + pl, 0] += arp * (1.0 - pan_a)
            bgm[p0 : p0 + pl, 1] += arp * pan_a

        # Bassline
        bf = bass[b % len(bass)]
        for step_b, mult in [(0.0, 1.0), (2.0, 1.0), (3.5, 1.122)]:
            bs0 = b0 + int(round(step_b * beat * sr))
            bl = min(n - bs0, int(0.75 * sr))
            if bl <= 0:
                continue
            tb = np.arange(bl, dtype=np.float32) / sr
            bn = (0.16 * np.sin(2 * np.pi * bf * mult * tb) + 0.04 * np.sin(2 * np.pi * bf * mult * 2 * tb)) * np.exp(-tb * 2.4) * _env(bl, 0.01, 0.10, sr)
            bgm[bs0 : bs0 + bl, 0] += bn
            bgm[bs0 : bs0 + bl, 1] += bn

        # Lead melody hook
        for step_b, mf in mel[b % len(mel)]:
            ms0 = b0 + int(round(step_b * beat * sr))
            ml = min(n - ms0, int(0.55 * sr))
            if ml <= 0:
                continue
            tm = np.arange(ml, dtype=np.float32) / sr
            m_wave = (0.088 * np.sin(2 * np.pi * mf * tm) * np.exp(-tm * 4.5) + 0.025 * np.sin(2 * np.pi * mf * 2.0 * tm) * np.exp(-tm * 12.0)) * _env(ml, 0.005, 0.08, sr)
            bgm[ms0 : ms0 + ml, 0] += m_wave * 0.46
            bgm[ms0 : ms0 + ml, 1] += m_wave * 0.54

        # Percussion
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
                bgm[ss0 : ss0 + sl, 0] += snare[:sl] * 0.90
                bgm[ss0 : ss0 + sl, 1] += snare[:sl] * 1.10
        for h_i in range(8):
            hs0 = b0 + int(round((h_i * 0.5) * beat * sr))
            hl = min(n - hs0, hn)
            if hl > 0:
                g = 0.72 if h_i % 2 == 0 else 0.42
                bgm[hs0 : hs0 + hl, 0] += hat[:hl] * g * 1.06
                bgm[hs0 : hs0 + hl, 1] += hat[:hl] * g * 0.94

    fade_in = min(n, int(0.6 * sr))
    fade_out = min(n, int(1.6 * sr))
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


def build_reel_audio(
    episode: Dict[str, Any],
    theme: ReelTheme,
    out_dir: Path,
    force_tts: bool = False,
    tts_model: Any = None,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    cues: List[Dict[str, Any]] = episode["cues"]
    ref_paths = prepare_reference_voices(episode["voices"], out_dir)
    segs = synthesize_all_cues(cues, ref_paths, out_dir, force=force_tts, tts_model=tts_model)

    cursor = 0.0
    placed: List[Dict[str, Any]] = []
    for cue in cues:
        cid = str(cue["id"])
        wav, _ = segs[cid]
        dur = len(wav) / TARGET_SAMPLE_RATE
        cursor += float(cue.get("gap_before", 0.25))
        start = cursor
        end = start + dur
        placed.append({
            "id": cid,
            "scene_id": str(cue["scene_id"]),
            "focus_slot": int(cue["focus_slot"]),
            "speaker": str(cue.get("speaker", "default")),
            "sfx": str(cue.get("sfx", "unblur")),
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": round(dur, 3),
            "subtitle": str(cue["subtitle"]),
        })
        cursor = end

    total_sec = cursor + 1.4
    n_total = int(math.ceil(total_sec * TARGET_SAMPLE_RATE))

    vo_track = np.zeros(n_total, dtype=np.float32)
    sfx_track = np.zeros((n_total, 2), dtype=np.float32)
    for item in placed:
        wav, _ = segs[item["id"]]
        s0 = int(round(item["start"] * TARGET_SAMPLE_RATE))
        s1 = min(n_total, s0 + len(wav))
        vo_track[s0:s1] += wav[: s1 - s0]

        sfx = make_reel_sfx(item["sfx"], TARGET_SAMPLE_RATE)
        fx0 = max(0, s0 - int(0.06 * TARGET_SAMPLE_RATE))
        fx1 = min(n_total, fx0 + len(sfx))
        sfx_track[fx0:fx1, 0] += sfx[: fx1 - fx0] * 0.34
        sfx_track[fx0:fx1, 1] += sfx[: fx1 - fx0] * 0.34

    sf.write(str(out_dir / "vo_khmer.wav"), vo_track, TARGET_SAMPLE_RATE)

    bgm = synth_themed_bgm(theme, total_sec, TARGET_SAMPLE_RATE)
    win = int(0.18 * TARGET_SAMPLE_RATE)
    vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
    duck = np.clip(1.0 - 0.45 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.55, 1.0).astype(np.float32)

    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo_track * 0.96 + bgm[:n_total, 0] * 0.36 * duck + sfx_track[:, 0]
    master[:, 1] = vo_track * 0.96 + bgm[:n_total, 1] * 0.36 * duck + sfx_track[:, 1]
    peak = float(np.max(np.abs(master)) + 1e-8)
    if peak > 0.94:
        master *= 0.94 / peak

    raw_p = out_dir / "audio_master_raw.wav"
    master_p = out_dir / "audio_master.wav"
    sf.write(str(raw_p), master, TARGET_SAMPLE_RATE)

    subprocess.check_call([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(raw_p),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(TARGET_SAMPLE_RATE), "-ac", "2",
        str(master_p),
    ])

    # Group placed cues by scene_id preserving order
    scenes_out: List[Dict[str, Any]] = []
    for item in placed:
        if not scenes_out or scenes_out[-1]["scene_id"] != item["scene_id"]:
            scenes_out.append({
                "scene_id": item["scene_id"],
                "scene_start": 0.0 if not scenes_out else round(max(0.0, item["start"] - 0.25), 3),
                "scene_end": item["end"],
                "cues": [item],
            })
        else:
            scenes_out[-1]["cues"].append(item)
            scenes_out[-1]["scene_end"] = item["end"]

    for i, sc in enumerate(scenes_out):
        if i + 1 < len(scenes_out):
            sc["scene_end"] = scenes_out[i + 1]["scene_start"]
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
            # Also store exact spoken end relative to scene_start so checklist completion triggers right when narration of that item ends!
            spoken_end = min(le, max(ls + 0.2, round(c["end"] - s0 + 0.04, 3)))
            tl.append({
                "focus_slot": int(c["focus_slot"]),
                "local_start": ls,
                "local_end": le,
                "spoken_end": spoken_end,
                "cue_id": c["id"],
            })
        sc["focus_timeline"] = tl

    report = {
        "topic_id": episode["topic_id"],
        "title": episode["title_en"],
        "voices": episode["voices"],
        "total_duration_sec": round(total_sec, 3),
        "scenes": scenes_out,
    }
    (out_dir / "timings.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    srt_lines = [
        f"{idx}\n{fmt_srt_time(item['start'])} --> {fmt_srt_time(item['end'])}\n{item['subtitle']}\n"
        for idx, item in enumerate(placed, start=1)
    ]
    (out_dir / "subtitles.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    m_wav, _ = sf.read(str(master_p), dtype="float32")
    m_mono = m_wav.mean(axis=1)
    speech_mask = vo_env > 0.015
    pause_mask = (vo_env < 0.002) & (np.arange(len(m_mono)) > TARGET_SAMPLE_RATE * 1.2) & (np.arange(len(m_mono)) < len(m_mono) - TARGET_SAMPLE_RATE * 1.6)
    s_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[speech_mask] ** 2) + 1e-12))) if speech_mask.any() else -99.0
    p_db = 20 * math.log10(float(np.sqrt(np.mean(m_mono[pause_mask] ** 2) + 1e-12))) if pause_mask.any() else -99.0
    print(f"[AUDIO DONE] {episode['topic_id']} -> {master_p.name} ({total_sec:.2f}s) | Speech+Song: {s_db:.1f} dBFS | Pause BGM: {p_db:.1f} dBFS")
    return report

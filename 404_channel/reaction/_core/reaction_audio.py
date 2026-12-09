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
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ROOT_DIR = Path(__file__).resolve().parents[3]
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


def _trim_and_fade_voice(wav: np.ndarray, sr: int) -> np.ndarray:
    if wav.size == 0:
        return np.zeros(int(0.25 * sr), dtype=np.float32)
    nz = np.where(np.abs(wav) > 0.008)[0]
    if len(nz) > 0:
        start_i = max(0, int(nz[0]) - int(0.04 * sr))
        end_i = min(len(wav), int(nz[-1]) + int(0.10 * sr))
        wav = wav[start_i:end_i]
    wav = normalize_segment_rms(wav, target_dbfs=-13.5)
    fade_n = min(int(0.020 * sr), len(wav) // 4)
    if fade_n > 0:
        ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        wav[:fade_n] *= ramp
        wav[-fade_n:] *= ramp[::-1]
    return wav.astype(np.float32)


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


def _synth_click_sfx(kind: str = "pause") -> np.ndarray:
    """Short subtle studio pause/resume/pop SFX at 48kHz stereo."""
    dur = 0.14 if kind != "pop" else 0.22
    t = np.linspace(0.0, dur, int(round(dur * SR)), dtype=np.float32)
    if kind == "pause":
        f = np.linspace(540.0, 220.0, len(t), dtype=np.float32)
        env = np.exp(-t * 34.0)
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env * 0.16
    elif kind == "resume":
        f = np.linspace(260.0, 620.0, len(t), dtype=np.float32)
        env = np.exp(-t * 32.0)
        sig = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * env * 0.15
    else:  # pop
        f = np.linspace(440.0, 880.0, len(t), dtype=np.float32)
        env = np.exp(-t * 22.0)
        sig = (np.sin(2.0 * np.pi * f * t) + 0.35 * np.sin(4.0 * np.pi * f * t)) * env * 0.18
    return np.stack([sig, sig], axis=1).astype(np.float32)


def _synth_warm_studio_bed(n_samples: int) -> np.ndarray:
    """Chill ~84 BPM Lo-Fi R&B instrumental loop (Rhodes + sub-bass + soft beat, no vocals)."""
    if n_samples <= 0:
        return np.zeros((0, 2), dtype=np.float32)

    bpm = 84.0
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0  # 4/4 bar (~2.857s)
    loop_bars = 4
    loop_s = bar_s * loop_bars
    loop_n = int(round(loop_s * SR))
    t = np.arange(loop_n, dtype=np.float32) / SR

    # Am9 -> Fmaj7 -> Cmaj7 -> G6 progression
    chords = [
        (110.00, (220.00, 261.63, 329.63, 392.00, 493.88)),  # A1 + Am9
        (87.31,  (174.61, 220.00, 261.63, 329.63, 440.00)),  # F1 + Fmaj7
        (130.81, (196.00, 246.94, 293.66, 329.63, 392.00)),  # C2 + Cmaj7/9
        (98.00,  (196.00, 246.94, 293.66, 329.63, 440.00)),  # G1 + G6
    ]

    sig_l = np.zeros(loop_n, dtype=np.float32)
    sig_r = np.zeros(loop_n, dtype=np.float32)
    rng = np.random.default_rng(404)

    for b_idx, (bass_f, notes) in enumerate(chords):
        i0 = int(round(b_idx * bar_s * SR))
        i1 = loop_n if b_idx == loop_bars - 1 else int(round((b_idx + 1) * bar_s * SR))
        lt = t[i0:i1] - b_idx * bar_s

        # Soft electric piano chord strike on beat 1 & gentle re-voicing on beat 3
        atk = np.clip(lt / 0.035, 0.0, 1.0)
        dec = np.exp(-lt * 0.72)
        env_ep = atk * dec * (0.85 + 0.15 * np.sin(2.0 * np.pi * 2.2 * lt))
        ep_wave = np.zeros_like(lt)
        for ni, f in enumerate(notes):
            ep_wave += (np.sin(2.0 * np.pi * f * lt) + 0.18 * np.sin(4.0 * np.pi * f * lt) * np.exp(-lt * 2.4)) * (0.36 / (1.0 + 0.15 * ni))

        # Warm sub-bass with soft envelope on beat 1 and beat 2.5
        bass_env = np.clip(lt / 0.025, 0.0, 1.0) * np.exp(-lt * 1.15)
        lt2 = np.maximum(0.0, lt - 2.5 * beat_s)
        bass_env2 = (lt >= 2.5 * beat_s).astype(np.float32) * np.clip(lt2 / 0.02, 0.0, 1.0) * np.exp(-lt2 * 1.6)
        bass_wave = np.sin(2.0 * np.pi * bass_f * lt) * (bass_env * 0.44 + bass_env2 * 0.30)

        sig_l[i0:i1] += ep_wave * env_ep + bass_wave
        sig_r[i0:i1] += ep_wave * env_ep * 0.94 + bass_wave

    # Soft Lo-Fi Drum Groove across all 4 bars (eighth-note grid)
    drum_mono = np.zeros(loop_n, dtype=np.float32)
    step_s = beat_s * 0.5
    total_steps = loop_bars * 8
    for s in range(total_steps):
        pos = int(round(s * step_s * SR))
        step_in_bar = s % 8
        # Kick on 0 (beat 1) and 5 (and-of-3) and 4 occasionally
        if step_in_bar in (0, 5):
            klen = min(loop_n - pos, int(0.18 * SR))
            if klen > 0:
                kt = np.arange(klen, dtype=np.float32) / SR
                kf = 48.0 + 75.0 * np.exp(-kt * 28.0)
                drum_mono[pos : pos + klen] += np.sin(2.0 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 16.0) * 0.42
        # Soft brushed rim/snare on beats 2 & 4 (steps 2, 6)
        if step_in_bar in (2, 6):
            slen = min(loop_n - pos, int(0.11 * SR))
            if slen > 0:
                st = np.arange(slen, dtype=np.float32) / SR
                noise = rng.normal(0.0, 1.0, slen).astype(np.float32)
                noise = uniform_filter1d(noise, size=5)
                body = np.sin(2.0 * np.pi * 210.0 * st) * np.exp(-st * 42.0)
                drum_mono[pos : pos + slen] += (noise * np.exp(-st * 30.0) * 0.16 + body * 0.20)
        # Subtle soft closed hi-hat on all eighth notes
        hlen = min(loop_n - pos, int(0.045 * SR))
        if hlen > 0:
            ht = np.arange(hlen, dtype=np.float32) / SR
            hnoise = rng.normal(0.0, 1.0, hlen).astype(np.float32)
            # Gentle high-pass by subtracting smoothed noise
            hnoise = hnoise - uniform_filter1d(hnoise, size=4)
            accent = 0.055 if step_in_bar % 2 == 0 else 0.032
            drum_mono[pos : pos + hlen] += hnoise * np.exp(-ht * 65.0) * accent

    loop_st = np.stack([sig_l + drum_mono, sig_r + drum_mono], axis=1)
    # Normalize loop cleanly to -23.5 dBFS RMS
    rms = float(np.sqrt(np.mean(loop_st ** 2)))
    if rms > 1e-6:
        loop_st = loop_st * ((10 ** (-23.5 / 20.0)) / rms)

    reps = (n_samples // loop_n) + 1
    return np.tile(loop_st, (reps, 1))[:n_samples].astype(np.float32)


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


def _synthesize_line(tts_bundle: Tuple[str, Any, int], text: str, ref_wav: Path) -> np.ndarray:
    backend, model, model_sr = tts_bundle
    if backend == "mlx":
        chunks = [
            np.asarray(res.audio, dtype=np.float32).flatten()
            for res in model.generate(text=text, ref_audio=str(ref_wav), cfg_value=2.0, inference_timesteps=10)
        ]
        wav = np.concatenate(chunks) if chunks else np.zeros(1, dtype=np.float32)
    else:
        wav = np.asarray(
            model.generate(text=text, reference_wav_path=str(ref_wav), cfg_value=2.0, inference_timesteps=10),
            dtype=np.float32,
        ).flatten()
    if model_sr != SR:
        wav = _resample_mono(wav, model_sr, SR)
    return _trim_and_fade_voice(wav, SR)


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

    def get_voice_line(cache_key: str, speaker: str, text: str) -> np.ndarray:
        nonlocal tts_bundle
        wav_p = vo_seg_dir / f"{cache_key}_{speaker}.wav"
        if reuse_vo and wav_p.exists():
            data, sr_file = sf.read(str(wav_p), dtype="float32")
            if sr_file != SR:
                data = _resample_mono(data.flatten(), sr_file, SR)
            return data.flatten().astype(np.float32)
        if tts_bundle is None:
            tts_bundle = _load_tts_model()
        print(f"[TTS:{speaker.upper()}] {cache_key} -> {text}")
        wav = _synthesize_line(tts_bundle, text, ref_map[speaker])
        sf.write(str(wav_p), wav, samplerate=SR, subtype="PCM_16")
        return wav

    # First pass: synthesize/measure all lines & build exact segment timeline
    resolved_segments: List[dict] = []
    cur_t = 0.0
    lead_pad = 0.35
    turn_gap = 0.28
    tail_pad = 0.45

    for seg in ep["segments"]:
        sid = str(seg["id"])
        stype = str(seg["type"])
        seg_start = cur_t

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
                wav = get_voice_line(f"{sid}_ov{idx:02d}", spk, txt)
                at_s = float(ov.get("at_sec", 0.5))
                dur_s = len(wav) / float(SR)
                over_turns.append({
                    "speaker": spk,
                    "emotion": str(ov.get("emotion", "happy")),
                    "react_emotion": str(ov.get("react_emotion", "happy")),
                    "text": txt,
                    "caption": str(ov.get("caption", txt)),
                    "wav_file": str(vo_seg_dir / f"{sid}_ov{idx:02d}_{spk}.wav"),
                    "start": round(seg_start + at_s, 4),
                    "end": round(min(seg_start + seg_dur, seg_start + at_s + dur_s), 4),
                    "duration": round(dur_s, 4),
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
                wav = get_voice_line(f"{sid}_d{idx:02d}", spk, txt)
                dur_s = len(wav) / float(SR)
                t_start = seg_start + local_t
                t_end = t_start + dur_s
                turns.append({
                    "speaker": spk,
                    "emotion": str(d.get("emotion", "normal")),
                    "react_emotion": str(d.get("react_emotion", "happy")),
                    "text": txt,
                    "caption": str(d.get("caption", txt)),
                    "wav_file": str(vo_seg_dir / f"{sid}_d{idx:02d}_{spk}.wav"),
                    "start": round(t_start, 4),
                    "end": round(t_end, 4),
                    "duration": round(dur_s, 4),
                })
                local_t += dur_s + turn_gap

            seg_dur = max(2.0, local_t - turn_gap + tail_pad)
            resolved_segments.append({
                "id": sid,
                "type": "comment",
                "section_label": str(seg.get("section_label", "404 TALK")),
                "mv_frame_sec": float(seg.get("mv_frame_sec", 0.0)),
                "is_rating": bool(seg.get("is_rating", False)),
                "rating_card": seg.get("rating_card"),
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

    click_pause = _synth_click_sfx("pause")
    click_resume = _synth_click_sfx("resume")
    pop_sfx = _synth_click_sfx("pop")

    def add_sfx(at_sec: float, sfx: np.ndarray) -> None:
        i0 = max(0, int(round(at_sec * SR)))
        i1 = min(total_samples, i0 + len(sfx))
        if i1 > i0:
            sfx_stereo[i0:i1] += sfx[: i1 - i0]

    prev_type: Optional[str] = None
    for seg in resolved_segments:
        s0 = int(round(seg["start"] * SR))
        if seg["type"] == "watch":
            if prev_type == "comment":
                add_sfx(seg["start"], click_resume)
            for c in seg["clips"]:
                c_pcm = extract_mv_audio_slice(mv_path, c["mv_start"], c["mv_end"])
                c0 = int(round((seg["start"] + c["local_start"]) * SR))
                c1 = min(total_samples, c0 + len(c_pcm))
                if c1 > c0:
                    mv_stereo[c0:c1] += c_pcm[: c1 - c0]
        else:
            if prev_type == "watch":
                add_sfx(seg["start"], click_pause)
            if seg.get("is_rating"):
                add_sfx(seg["start"] + 0.25, pop_sfx)
            s1 = min(total_samples, int(round(seg["end"] * SR)))
            if s1 > s0:
                bed_mask[s0:s1] = 1.0

        for turn in seg["turns"]:
            wav, _ = sf.read(turn["wav_file"], dtype="float32")
            wav = wav.flatten()
            i0 = int(round(turn["start"] * SR))
            i1 = min(total_samples, i0 + len(wav))
            if i1 > i0:
                if turn["speaker"] == "reaksa":
                    reaksa_mono[i0:i1] += wav[: i1 - i0]
                else:
                    sitha_mono[i0:i1] += wav[: i1 - i0]

        prev_type = seg["type"]

    # Smooth bed mask transitions
    bed_mask = uniform_filter1d(bed_mask, size=int(0.25 * SR))
    studio_bed = _synth_warm_studio_bed(total_samples) * bed_mask[:, None]

    # Voice-synced ducking on MV music & subtle ducking on instrumental talk BGM
    vo_mono = reaksa_mono + sitha_mono
    vo_env = maximum_filter1d(np.abs(vo_mono), size=int(0.24 * SR))
    vo_env = uniform_filter1d(vo_env, size=int(0.28 * SR))
    duck = np.clip(vo_env / 0.025, 0.0, 1.0)
    mv_gain = 1.0 - 0.80 * duck   # -14 dB duck during over-talk
    bed_gain = 1.0 - 0.30 * duck  # -3 dB gentle dip under active speech so BGM stays audible

    vo_stereo = np.stack([vo_mono, vo_mono], axis=1)
    mixed = vo_stereo * 1.32 + mv_stereo * mv_gain[:, None] + studio_bed * bed_gain[:, None] + sfx_stereo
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
            spk_label = "រក្សា" if turn["speaker"] == "reaksa" else "ស៊ីថា"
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

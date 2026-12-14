"""
Shared Personal Reels Season 3 Engine — Bubu & Dudu Edition (Topics 21-30)
Location: personal/reels/season_3/_core/season3_engine.py

Resolves workspace paths via ROOT_DIR = Path(__file__).resolve().parents[4]
so scripts work from ANY working directory (workspace root or episode folder).
Writes all generated audio stems, caption PNG caches, and final 1080x1920 MP4
reels inside each episode's local `output/` directory (`personal/reels/season_3/topicN/output/`).
"""

from __future__ import annotations

import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter1d, uniform_filter1d

W, H = 1080, 1920
FPS = 24
SR = 48000
HF_TORCH_REPO_ID = "openbmb/VoxCPM2"
HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"

SEASON_DIR = Path(__file__).resolve().parents[1]   # personal/reels/season_3
ROOT_DIR = Path(__file__).resolve().parents[4]     # VideoCode workspace root
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark
KHMER_RENDER_BIN = ROOT_DIR / "bin" / "khmer_text_render"
KHMER_RENDER_FLEX_BIN = ROOT_DIR / "bin" / "khmer_text_render_flex"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def topic_dir(topic_num: int) -> Path:
    return SEASON_DIR / f"topic{topic_num}"


def load_manifest(topic_num: int) -> dict:
    manifest_path = topic_dir(topic_num) / f"topic{topic_num}_scenes" / f"topic{topic_num}_prompts.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


# ==================== VOICEOVER SYNTHESIS (VOXCPM2 MLX) ====================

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


def prepare_reference_voice(role: str, src_path: Path, out_dir: Path) -> Path:
    if not src_path.exists():
        raise FileNotFoundError(f"Voice sample not found: {src_path}")
    out_ref = out_dir / f"ref_{role}_{src_path.stem}_mono.wav"
    out_ref.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(src_path), "-t", "14.0", "-ac", "1", "-ar", str(SR),
        str(out_ref),
    ])
    print(f"[VOICE:{role.upper()}] Prepared mono 48kHz reference from {src_path.name} -> {out_ref}")
    return out_ref


def time_stretch_ffmpeg(wav: np.ndarray, sr: int, speed_factor: float) -> np.ndarray:
    if speed_factor <= 1.005:
        return wav
    filters: List[str] = []
    rem = speed_factor
    while rem > 2.0:
        filters.append("atempo=2.0")
        rem /= 2.0
    filters.append(f"atempo={rem:.4f}")
    with tempfile.TemporaryDirectory() as td:
        in_p, out_p = Path(td) / "in.wav", Path(td) / "out.wav"
        sf.write(str(in_p), wav, samplerate=sr, subtype="PCM_16")
        subprocess.check_call([
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(in_p), "-af", ",".join(filters), "-ar", str(sr), "-ac", "1",
            str(out_p),
        ])
        stretched, _ = sf.read(str(out_p), dtype="float32")
    return stretched.flatten()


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


def generate_topic_vo(
    topic_num: int,
    regen_scene_ids: Sequence[str] | None = None,
    preloaded_model=None,
) -> int:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    manifest = load_manifest(topic_num)
    scenes = manifest["scenes"]
    total_dur = float(manifest["duration_sec"])
    regen_set = set(regen_scene_ids) if regen_scene_ids is not None else None

    voice_samples: Dict[str, Path] = {k: (ROOT_DIR / v) for k, v in manifest["voice_samples"].items()}
    ref_map = {role: prepare_reference_voice(role, path, out_dir) for role, path in voice_samples.items()}

    segments_dir = out_dir / f"topic{topic_num}_vo_segments_km"
    vo_timeline_path = out_dir / f"topic{topic_num}_vo_khmer.wav"
    timing_report_path = out_dir / f"topic{topic_num}_vo_timings.json"
    segments_dir.mkdir(parents=True, exist_ok=True)

    use_mlx = is_apple_silicon()
    if preloaded_model is not None:
        model = preloaded_model
        sr = int(getattr(model, "sample_rate", SR)) if use_mlx else int(getattr(getattr(model, "tts_model", None), "sample_rate", SR))
    elif use_mlx:
        from mlx_audio.tts.utils import load_model

        model_path = ensure_voxcpm2_local(HF_MLX_REPO_ID)
        print(f"[TTS-MLX] Loading {HF_MLX_REPO_ID} for Topic {topic_num} narration...")
        model = load_model(str(model_path))
        sr = int(getattr(model, "sample_rate", SR))
    else:
        from voxcpm import VoxCPM

        model_path = ensure_voxcpm2_local(HF_TORCH_REPO_ID)
        model = VoxCPM.from_pretrained(str(model_path), load_denoiser=False)
        sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", SR))

    timeline = np.zeros(int(round(total_dur * sr)), dtype=np.float32)
    timings = []
    default_role = next(iter(ref_map.keys()))

    for idx, s in enumerate(scenes):
        sid = str(s["id"])
        role = str(s.get("vo_voice", default_role))
        ref_wav = ref_map[role]
        start_s, end_s = float(s["start"]), float(s["end"])
        lead_in = float(s.get("vo_lead_in", 0.20))
        slot_s = end_s - start_s
        text = str(s["vo_text"])
        raw_path = segments_dir / f"{sid}_{role}_raw.wav"

        if regen_set is not None and sid not in regen_set and raw_path.exists():
            wav, file_sr = sf.read(str(raw_path), dtype="float32")
            wav = np.asarray(wav, dtype=np.float32).flatten()
            assert file_sr == sr, f"Sample rate mismatch for {raw_path}: {file_sr} != {sr}"
            print(f"[TTS-CACHE:{role.upper()}] Reusing cached T{topic_num} {sid} ({raw_path.name})")
        else:
            print(f"[TTS-KM:{role.upper()}] Synthesizing T{topic_num} {sid} ({start_s:.1f}s - {end_s:.1f}s)...")
            if use_mlx:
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

            nz = np.where(np.abs(wav) > 0.008)[0]
            if len(nz) > 0:
                wav = wav[max(0, int(nz[0]) - int(0.04 * sr)) : min(len(wav), int(nz[-1]) + int(0.12 * sr))]

            wav = normalize_segment_rms(wav)
            sf.write(str(raw_path), wav, samplerate=sr, subtype="PCM_16")

        raw_dur = len(wav) / sr

        is_last = idx == len(scenes) - 1
        tail_pad = 0.85 if is_last else 0.15
        avail_s = max(0.5, slot_s - lead_in - tail_pad)
        speed = 1.0
        if raw_dur > avail_s:
            if lead_in > 0.15 and raw_dur <= (slot_s - 0.10 - tail_pad):
                lead_in = max(0.05, slot_s - tail_pad - raw_dur)
                avail_s = slot_s - lead_in - tail_pad
            if raw_dur > avail_s:
                speed = raw_dur / avail_s
                wav = time_stretch_ffmpeg(wav, sr, speed)

        fade_n = min(int(0.025 * sr), len(wav) // 4)
        if fade_n > 0:
            ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            wav[:fade_n] *= ramp
            wav[-fade_n:] *= ramp[::-1]

        max_samples = int(round((slot_s - lead_in) * sr))
        wav = wav[:max_samples]
        place_idx = int(round((start_s + lead_in) * sr))
        end_idx = min(place_idx + len(wav), len(timeline))
        timeline[place_idx:end_idx] += wav[: end_idx - place_idx]

        fit_dur = len(wav) / sr
        timings.append(
            {
                "id": sid,
                "voice": role,
                "sample": voice_samples[role].name,
                "slot_start": start_s,
                "slot_end": end_s,
                "lead_in": round(lead_in, 2),
                "raw_sec": round(raw_dur, 2),
                "fitted_sec": round(fit_dur, 2),
                "speed_factor": round(speed, 2),
                "text": text,
            }
        )
        print(f"  -> {sid} [{role}]: raw={raw_dur:.2f}s, fit={fit_dur:.2f}s (slot={slot_s:.1f}s, speed={speed:.2f}x)")

    peak = float(np.max(np.abs(timeline))) if timeline.size else 0.0
    if peak > 0.89:
        timeline = timeline * (0.89 / peak)

    sf.write(str(vo_timeline_path), timeline, samplerate=sr, subtype="PCM_16")
    timing_report_path.write_text(json.dumps(timings, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[DONE] Topic {topic_num} Khmer VO saved -> {vo_timeline_path} ({total_dur:.1f}s @ {sr}Hz)")
    generate_topic_subtitles(topic_num)
    return sr


# ==================== VIDEO & AUDIO REEL ASSEMBLER ====================

def render_khmer_badge(
    text: str,
    cache_dir: Path,
    cache_name: str,
    font_size: int = 50,
    hex_color: str = "FFFFFF",
    bg_rgba: Tuple[int, int, int, int] = (30, 28, 38, 215),
    max_width: int = 1010,
) -> Image.Image:
    cache_dir.mkdir(parents=True, exist_ok=True)
    raw_png = cache_dir / f"{cache_name}.png"
    subprocess.check_call(
        [str(KHMER_RENDER_BIN), text, str(font_size), str(max_width), hex_color, str(raw_png)],
        stdout=subprocess.DEVNULL,
    )
    txt_im = Image.open(raw_png).convert("RGBA")
    pad_x, pad_y = 26, 8
    bw, bh = txt_im.width + pad_x * 2, txt_im.height + pad_y * 2
    badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)
    draw.rounded_rectangle(
        [0, 0, bw - 1, bh - 1],
        radius=24,
        fill=bg_rgba,
        outline=(255, 255, 255, 75),
        width=3,
    )
    badge.alpha_composite(txt_im, (pad_x, pad_y))
    return badge


def alpha_composite_np(
    frame_rgb: np.ndarray,
    badge_rgba: Image.Image,
    cx: int,
    cy: int,
    scale: float = 1.0,
    opacity: float = 1.0,
) -> None:
    if opacity <= 0.01 or scale <= 0.05:
        return
    b = (
        badge_rgba.resize(
            (max(4, int(round(badge_rgba.width * scale))), max(4, int(round(badge_rgba.height * scale)))),
            Image.Resampling.LANCZOS,
        )
        if abs(scale - 1.0) > 0.005
        else badge_rgba
    )
    arr = np.asarray(b, dtype=np.float32)
    bh, bw = arr.shape[:2]
    x0, y0 = cx - bw // 2, cy - bh // 2
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W, x0 + bw), min(H, y0 + bh)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    bx0, by0 = fx0 - x0, fy0 - y0
    src_rgb = arr[by0 : by0 + (fy1 - fy0), bx0 : bx0 + (fx1 - fx0), :3]
    alpha = (arr[by0 : by0 + (fy1 - fy0), bx0 : bx0 + (fx1 - fx0), 3:4] / 255.0) * opacity
    dst = frame_rgb[fy0:fy1, fx0:fx1].astype(np.float32)
    frame_rgb[fy0:fy1, fx0:fx1] = np.clip(src_rgb * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def render_animated_still_fallback(img_path: Path, target_frames: int, seed: int = 42) -> List[np.ndarray]:
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        raise RuntimeError(f"Could not read fallback still: {img_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sh, sw = rgb.shape[:2]
    overscan = 1.08
    ow, oh = int(round(W * overscan)), int(round(H * overscan))
    sc = max(ow / sw, oh / sh)
    base = cv2.resize(rgb, (int(round(sw * sc)), int(round(sh * sc))), interpolation=cv2.INTER_LANCZOS4)
    bx0, by0 = (base.shape[1] - ow) // 2, (base.shape[0] - oh) // 2
    base = base[by0 : by0 + oh, bx0 : bx0 + ow]

    rng = np.random.default_rng(seed)
    n_sparks = 16
    sx = rng.uniform(W * 0.15, W * 0.85, n_sparks)
    sy = rng.uniform(H * 0.36, H * 0.65, n_sparks)
    sv = rng.uniform(14.0, 30.0, n_sparks)
    sp = rng.uniform(0.0, 2.0 * np.pi, n_sparks)
    sr_px = rng.uniform(3.0, 6.0, n_sparks)

    frames: List[np.ndarray] = []
    for f in range(target_frames):
        u = f / max(1, target_frames - 1)
        zoom = 1.0 + 0.045 * (0.5 - 0.5 * np.cos(np.pi * u))
        cw, ch = int(round(W * overscan / zoom)), int(round(H * overscan / zoom))
        x0, y0 = (ow - cw) // 2, (oh - ch) // 2
        frame = cv2.resize(base[y0 : y0 + ch, x0 : x0 + cw], (W, H), interpolation=cv2.INTER_LANCZOS4)
        t_s = f / FPS
        overlay = frame.copy()
        for i in range(n_sparks):
            px = int(round(sx[i] + 10.0 * np.sin(t_s * 1.3 + sp[i])))
            py = int(round(sy[i] - sv[i] * t_s))
            if py < int(H * 0.12):
                py += int(H * 0.45)
            r = max(2, int(round(sr_px[i] * (0.65 + 0.5 * (0.5 + 0.5 * np.sin(t_s * 3.8 + sp[i]))))))
            cv2.circle(overlay, (px, py), r + 3, (255, 226, 150), -1, cv2.LINE_AA)
            cv2.circle(overlay, (px, py), max(1, r - 1), (255, 252, 230), -1, cv2.LINE_AA)
        frames.append(cv2.addWeighted(overlay, 0.30, frame, 0.70, 0.0))
    return frames


def read_clip_frames_native(clip_path: Path, fallback_img: Path, target_frames: int, seed: int = 42) -> List[np.ndarray]:
    if not clip_path.exists():
        print(f"  [FALLBACK] {clip_path.name} missing -> animating {fallback_img.name} smoothly ({target_frames} frames)")
        return render_animated_still_fallback(fallback_img, target_frames, seed=seed)
    cap = cv2.VideoCapture(str(clip_path))
    frames: List[np.ndarray] = []
    while len(frames) < target_frames:
        ok, bgr = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        sh, sw = rgb.shape[:2]
        if sw != W or sh != H:
            sc = max(W / sw, H / sh)
            nw, nh = int(round(sw * sc)), int(round(sh * sc))
            rgb = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
            x0, y0 = (nw - W) // 2, (nh - H) // 2
            rgb = rgb[y0 : y0 + H, x0 : x0 + W]
        frames.append(rgb)
    cap.release()
    if not frames:
        raise RuntimeError(f"Could not read frames from {clip_path}")
    while len(frames) < target_frames:
        frames.append(frames[-1].copy())
    return frames[:target_frames]


def extract_clip_pcm(clip_path: Path, dur_sec: float) -> np.ndarray:
    n_samples = int(round(dur_sec * SR))
    raw = subprocess.check_output([
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", str(clip_path), "-t", f"{dur_sec:.6f}",
        "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1",
    ])
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    if audio.size % 2 != 0:
        audio = audio[:-1]
    stereo = audio.reshape(-1, 2) if audio.size else np.zeros((0, 2), dtype=np.float32)
    if len(stereo) < n_samples:
        stereo = np.vstack([stereo, np.zeros((n_samples - len(stereo), 2), dtype=np.float32)])
    return stereo[:n_samples]


def level_clip_audio(stereo: np.ndarray) -> np.ndarray:
    if stereo.size == 0:
        return stereo
    mono_sq = np.mean(stereo * stereo, axis=1)
    active = mono_sq[mono_sq > (10 ** (-45 / 10))]
    rms = float(np.sqrt(np.mean(active))) if active.size > SR * 0.1 else float(np.sqrt(np.mean(mono_sq)))
    if rms < 1e-6:
        return stereo
    gain = float(np.clip((10 ** (-18.5 / 20.0)) / rms, 10 ** (-6.0 / 20.0), 10 ** (9.0 / 20.0)))
    leveled = stereo * gain
    peak = float(np.max(np.abs(leveled)))
    if peak > 0.891:
        leveled = np.tanh(leveled * (0.95 / peak) * 1.15) * 0.891 / np.tanh(1.15)
    return leveled.astype(np.float32)


def _load_bubududu_sfx(sample_rel: str, max_dur: float) -> np.ndarray:
    """Load and gently normalize a Bubu/Dudu reaction SFX sample as 48kHz stereo float32."""
    sfx_path = ROOT_DIR / sample_rel
    if not sfx_path.exists():
        print(f"  [WARN] BubuDudu SFX not found: {sfx_path}")
        return np.zeros((0, 2), dtype=np.float32)
    raw = subprocess.check_output([
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", str(sfx_path), "-t", f"{max_dur:.3f}",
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
    rms = float(np.sqrt(np.mean(active))) if active.size > SR * 0.05 else float(np.sqrt(np.mean(mono_sq)))
    if rms > 1e-6:
        gain = float(np.clip((10 ** (-18.0 / 20.0)) / rms, 0.2, 3.0))
        stereo = stereo * gain
    fade_sfx = min(int(0.035 * SR), len(stereo) // 4)
    if fade_sfx > 0:
        ramp = np.linspace(0.0, 1.0, fade_sfx, dtype=np.float32)[:, None]
        stereo[:fade_sfx] *= ramp
        stereo[-fade_sfx:] *= ramp[::-1]
    return stereo.astype(np.float32)


def build_final_audio(
    scenes: Sequence[dict],
    clips_dir: Path,
    vo_path: Path,
    hard_cuts: Sequence[str],
    out_wav: Path,
) -> None:
    segments: List[np.ndarray] = []
    fade_n = int(0.035 * SR)

    for idx, s in enumerate(scenes):
        sid = str(s["id"])
        dur = float(s["end"] - s["start"])
        n_samples = int(round(dur * SR))
        clip_path = clips_dir / f"scene_{sid}.mp4"
        if clip_path.exists():
            seg = level_clip_audio(extract_clip_pcm(clip_path, dur))
        elif segments:
            prev = segments[-1]
            tail = prev[-min(len(prev), int(4.0 * SR)) :].copy()
            bed = np.vstack([tail, tail[::-1].copy()])
            seg = np.vstack([bed] * ((n_samples // len(bed)) + 2))[:n_samples] * 0.72
            print(f"  [AUDIO FALLBACK] Extended warm music bed for missing {clip_path.name}")
        else:
            seg = np.zeros((n_samples, 2), dtype=np.float32)

        if idx > 0 and sid not in hard_cuts and len(seg) > fade_n * 2:
            seg[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)[:, None]
        next_sid = str(scenes[idx + 1]["id"]) if idx + 1 < len(scenes) else None
        if next_sid is not None and next_sid not in hard_cuts and len(seg) > fade_n * 2:
            seg[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
        if idx == len(scenes) - 1:
            end_fade = min(len(seg), int(1.6 * SR))
            seg[-end_fade:] *= np.linspace(1.0, 0.0, end_fade, dtype=np.float32)[:, None]
        segments.append(seg)

    bg_st = np.vstack(segments)
    sfx_track = np.zeros_like(bg_st)
    sfx_env_mono = np.zeros(len(bg_st), dtype=np.float32)
    for s in scenes:
        sfx_cfg = s.get("bubududu_sfx")
        if not isinstance(sfx_cfg, dict) or not sfx_cfg.get("sample"):
            continue
        max_dur = float(sfx_cfg.get("max_dur", 1.6))
        at_sec = float(sfx_cfg.get("at_sec", 0.0))
        sfx_gain = float(sfx_cfg.get("gain", 0.68))
        sfx_st = _load_bubududu_sfx(str(sfx_cfg["sample"]), max_dur) * sfx_gain
        if len(sfx_st) == 0:
            continue
        place_i = max(0, int(round((float(s["start"]) + at_sec) * SR)))
        end_i = min(len(sfx_track), place_i + len(sfx_st))
        if end_i > place_i:
            chunk = sfx_st[: end_i - place_i]
            sfx_track[place_i:end_i] += chunk
            sfx_env_mono[place_i:end_i] = np.maximum(sfx_env_mono[place_i:end_i], np.max(np.abs(chunk), axis=1))
            print(f"  [BUBUDUDU SFX] {s['id']} +{at_sec:.2f}s -> {sfx_cfg['sample']} ({(end_i - place_i) / SR:.2f}s)")

    if vo_path.exists():
        vo, sr_vo = sf.read(str(vo_path), dtype="float32")
        if sr_vo != SR:
            with tempfile.TemporaryDirectory() as td:
                res_p = Path(td) / "vo_48k.wav"
                subprocess.check_call([
                    FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
                    "-i", str(vo_path), "-ar", str(SR), "-ac", "1", str(res_p),
                ])
                vo, _ = sf.read(str(res_p), dtype="float32")
        vo_mono = vo if vo.ndim == 1 else np.mean(vo, axis=1)
        n = min(len(bg_st), len(vo_mono))
        bg_st, vo_mono, sfx_track, sfx_env_mono = bg_st[:n], vo_mono[:n], sfx_track[:n], sfx_env_mono[:n]
        vo_st = np.stack([vo_mono, vo_mono], axis=1)

        duck_src = np.maximum(np.abs(vo_mono), sfx_env_mono * 0.85)
        env = maximum_filter1d(duck_src, size=int(0.28 * SR))
        env = uniform_filter1d(env, size=int(0.32 * SR))
        duck = np.clip(env / 0.030, 0.0, 1.0)
        bg_gain = 0.78 - 0.54 * duck
        mixed = vo_st * 1.02 + sfx_track + bg_st * bg_gain[:, None]
    else:
        mixed = bg_st + sfx_track

    peak = float(np.max(np.abs(mixed)))
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.15) * 0.912 / np.tanh(1.15)
    sf.write(str(out_wav), mixed, samplerate=SR, subtype="PCM_16")


def render_topic_reel(topic_num: int) -> None:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    scene_dir = ep_dir / f"topic{topic_num}_scenes"
    clips_dir = scene_dir / "clips"
    if not clips_dir.exists() or not any(clips_dir.glob("*.mp4")):
        alt_clips_dir = ep_dir / "clips"
        if alt_clips_dir.exists() and any(alt_clips_dir.glob("*.mp4")):
            clips_dir = alt_clips_dir
    text_cache_dir = out_dir / f"topic{topic_num}_text_pngs"
    vo_path = out_dir / f"topic{topic_num}_vo_khmer.wav"
    out_video = out_dir / f"topic{topic_num}_reel_final.mp4"

    manifest = load_manifest(topic_num)
    scenes = manifest["scenes"]
    missing_both = [
        s["id"]
        for s in scenes
        if not (clips_dir / f"scene_{s['id']}.mp4").exists()
        and not (scene_dir / s["file"]).exists()
    ]
    if missing_both:
        raise FileNotFoundError(f"Missing both MP4 clip and fallback still for Topic {topic_num}: {missing_both}")

    theme = manifest.get("badge_theme", {})
    default_bg = tuple(theme.get("default_bg", [30, 28, 38, 215]))
    warm_bg = tuple(theme.get("warm_bg", [22, 72, 54, 215]))
    alert_bg = tuple(theme.get("alert_bg", [180, 38, 32, 220]))
    warm_scenes = set(theme.get("warm_scenes", []))
    alert_scenes = set(theme.get("alert_scenes", []))
    hard_cuts = list(manifest.get("hard_cut_scenes", []))

    scene_badges: Dict[str, List[Image.Image]] = {}
    for s in scenes:
        sid = str(s["id"])
        badges: List[Image.Image] = []
        lines = s.get("khmer_text", [])
        for idx, line in enumerate(lines):
            if sid in alert_scenes:
                bg, fg = alert_bg, "FFE854"
            elif sid in warm_scenes:
                bg, fg = warm_bg, "FFFFFF"
            else:
                bg, fg = default_bg, "FFFFFF"
            fsize = 42 if len(line) > 42 or (sid.endswith("outro") and idx == 1) else 48
            badges.append(render_khmer_badge(line, text_cache_dir, f"{sid}_{idx}", font_size=fsize, hex_color=fg, bg_rgba=bg))
        scene_badges[sid] = badges

    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        audio_wav = Path(td) / f"topic{topic_num}_mix.wav"
        build_final_audio(scenes, clips_dir, vo_path, hard_cuts, audio_wav)

        cmd = [
            FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", str(audio_wav),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
            "-movflags", "+faststart", "-shortest",
            str(out_video),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None

        prev_last: np.ndarray | None = None
        trans_frames = 4
        watermark = prepare_watermark(W, H, is_bgr=False)

        for s in scenes:
            sid = str(s["id"])
            dur = float(s["end"] - s["start"])
            n_frames = int(round(dur * FPS))
            frames = read_clip_frames_native(clips_dir / f"scene_{sid}.mp4", scene_dir / s["file"], n_frames, seed=topic_num * 10 + len(sid))
            badges = scene_badges[sid]
            custom_pos = s.get("badge_positions")

            for f, raw in enumerate(frames):
                t_local = f / FPS
                frame = raw.copy()
                if prev_last is not None and f < trans_frames and sid not in hard_cuts:
                    a = (f + 1) / (trans_frames + 1)
                    frame = cv2.addWeighted(frame, a, prev_last, 1.0 - a, 0.0)

                if badges:
                    if custom_pos and len(custom_pos) == len(badges):
                        positions = [(int(p[0]), int(p[1])) for p in custom_pos]
                    elif sid.endswith("outro") and len(badges) == 2:
                        positions = [(W // 2, 360), (W // 2, 540)]
                    elif len(badges) == 2:
                        positions = [(W // 2, 230), (W // 2, 1680)]
                    else:
                        positions = [(W // 2, 240)]

                    delays = [0.15 + idx * (2.0 if sid.endswith("outro") else 1.25) for idx in range(len(badges))]
                    for b_img, (bx, by), d_sec in zip(badges, positions, delays):
                        if t_local >= d_sec:
                            u_in = min(1.0, (t_local - d_sec) / 0.28)
                            sc = 0.65 + 0.35 * ease_out_back(u_in)
                            op = min(1.0, (t_local - d_sec) / 0.14)
                            alpha_composite_np(frame, b_img, bx, by, scale=sc, opacity=op)

                if f == n_frames - 1:
                    prev_last = frame.copy()
                apply_watermark(frame, watermark)
                proc.stdin.write(frame.tobytes())

        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed during Topic {topic_num} reel render")

    print(f"[DONE] Combined all {len(scenes)} Topic {topic_num} clips into: {out_video}")
    generate_topic_publishing_kit(topic_num)


# ==================== PUBLISHING KIT (THUMBNAIL, SUBTITLES, METADATA) ====================

def _split_title_km_en(raw_title: str) -> Tuple[str, str]:
    m = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", raw_title.strip())
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return raw_title.strip(), ""


def _fmt_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hrs, rem = divmod(ms_total, 3_600_000)
    mins, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def _fmt_mmss(seconds: float) -> str:
    sec_i = max(0, int(round(seconds)))
    return f"{sec_i // 60:02d}:{sec_i % 60:02d}"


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


def generate_topic_subtitles(topic_num: int) -> Path:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    srt_path = out_dir / f"topic{topic_num}_subtitles.srt"
    timing_report_path = out_dir / f"topic{topic_num}_vo_timings.json"

    cues: List[Tuple[float, float, str]] = []
    if timing_report_path.exists():
        timings = json.loads(timing_report_path.read_text(encoding="utf-8"))
        for t in timings:
            start_s = float(t["slot_start"]) + float(t.get("lead_in", 0.0))
            end_s = min(float(t["slot_end"]), start_s + float(t["fitted_sec"]))
            if end_s <= start_s:
                end_s = float(t["slot_end"])
            cues.append((start_s, end_s, str(t["text"])))
    else:
        manifest = load_manifest(topic_num)
        for s in manifest["scenes"]:
            start_s = float(s["start"]) + float(s.get("vo_lead_in", 0.15))
            end_s = max(start_s + 0.5, float(s["end"]) - 0.15)
            cues.append((start_s, end_s, str(s.get("vo_text", ""))))

    blocks: List[str] = []
    cue_idx = 1
    for start_s, end_s, text in cues:
        sents = _split_khmer_sentences(text)
        if not sents:
            continue
        if len(sents) == 1:
            blocks.append(f"{cue_idx}\n{_fmt_srt_time(start_s)} --> {_fmt_srt_time(end_s)}\n{sents[0]}\n")
            cue_idx += 1
        else:
            total_chars = sum(max(1, len(x)) for x in sents)
            dur = max(0.4, end_s - start_s)
            cur = start_s
            for i, sent in enumerate(sents):
                seg_dur = dur * (max(1, len(sent)) / total_chars)
                nxt = end_s if i == len(sents) - 1 else min(end_s, cur + seg_dur)
                blocks.append(f"{cue_idx}\n{_fmt_srt_time(cur)} --> {_fmt_srt_time(nxt)}\n{sent}\n")
                cue_idx += 1
                cur = nxt

    srt_path.write_text("\n".join(blocks), encoding="utf-8")
    print(f"[DONE] Topic {topic_num} subtitles saved -> {srt_path} ({cue_idx - 1} cues)")
    return srt_path


def _render_khmer_flex(
    text: str,
    cache_dir: Path,
    cache_name: str,
    font_size: int = 54,
    max_width: int = 960,
    hex_color: str = "FFFFFF",
    align: str = "center",
    shadow: int = 1,
    font_name: str = "Battambang-Black",
    stroke_width: float = 0.0,
    stroke_hex: str = "14161E",
) -> Image.Image:
    cache_dir.mkdir(parents=True, exist_ok=True)
    out_png = cache_dir / f"{cache_name}.png"
    if KHMER_RENDER_FLEX_BIN.exists():
        cmd = [
            str(KHMER_RENDER_FLEX_BIN),
            text,
            str(font_size),
            str(max_width),
            hex_color.lstrip("#"),
            str(out_png),
            align,
            str(shadow),
            font_name,
        ]
        if stroke_width > 0:
            cmd.extend([f"{stroke_width:.1f}", stroke_hex.lstrip("#")])
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL)
    else:
        subprocess.check_call(
            [str(KHMER_RENDER_BIN), text, str(font_size), str(max_width), hex_color.lstrip("#"), str(out_png)],
            stdout=subprocess.DEVNULL,
        )
    im = Image.open(out_png).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 6
        x0 = max(0, bbox[0] - pad)
        y0 = max(0, bbox[1] - pad)
        x1 = min(im.width, bbox[2] + pad)
        y1 = min(im.height, bbox[3] + pad)
        im = im.crop((x0, y0, x1, y1))
    return im


def _category_khmer_label(category: str) -> str:
    low = category.lower()
    if "financ" in low or "money" in low:
        return "ហិរញ្ញវត្ថុ"
    if "couple" in low or "relation" in low or "love" in low:
        return "ទំនាក់ទំនង"
    if "career" in low or "work" in low or "job" in low:
        return "ការងារ និងអាជីព"
    if "family" in low or "filial" in low:
        return "គ្រួសារ និងជីវិត"
    return "អភិវឌ្ឍខ្លួន"


def generate_topic_thumbnail(topic_num: int) -> Path:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    scene_dir = ep_dir / f"topic{topic_num}_scenes"
    cache_dir = out_dir / f"topic{topic_num}_thumb_cache"
    out_thumb = out_dir / f"topic{topic_num}_thumbnail.png"
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = load_manifest(topic_num)
    scenes = manifest["scenes"]
    hook_scene = scenes[0]
    hook_img_path = scene_dir / hook_scene["file"]
    if not hook_img_path.exists():
        raise FileNotFoundError(f"Hook artwork not found for thumbnail: {hook_img_path}")

    bgr = cv2.imread(str(hook_img_path))
    if bgr is None:
        raise RuntimeError(f"Could not read hook image: {hook_img_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sh, sw = rgb.shape[:2]
    sc = max(W / sw, H / sh)
    nw, nh = int(round(sw * sc)), int(round(sh * sc))
    resized = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (nw - W) // 2, (nh - H) // 2
    base_rgb = resized[y0 : y0 + H, x0 : x0 + W].astype(np.float32)

    # Subtle top & bottom dark scrims for strong cover readability
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    top_scrim = np.clip((0.18 - yy) / 0.18, 0.0, 1.0) ** 1.4 * 0.48
    bot_scrim = np.clip((yy - 0.80) / 0.20, 0.0, 1.0) ** 1.4 * 0.62
    darken = np.clip(top_scrim + bot_scrim, 0.0, 0.70)
    base_rgb = base_rgb * (1.0 - darken)
    canvas = Image.fromarray(np.clip(base_rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    theme = manifest.get("badge_theme", {})
    default_bg = tuple(int(c) for c in theme.get("default_bg", [24, 24, 34, 235]))
    warm_bg = tuple(int(c) for c in theme.get("warm_bg", [22, 92, 66, 240]))
    pill_bg = (default_bg[0], default_bg[1], default_bg[2], 238)
    cat_bg = (warm_bg[0], warm_bg[1], warm_bg[2], 242)

    title_km, title_en = _split_title_km_en(str(manifest.get("title", f"Topic {topic_num}")))
    cat_km = _category_khmer_label(str(manifest.get("category", "")))

    # Top episode & category pills
    ep_txt = _render_khmer_flex(
        f"SEASON 3 • EP {topic_num:02d}",
        cache_dir,
        "pill_ep",
        font_size=28,
        max_width=460,
        hex_color="FFE854",
        shadow=0,
        font_name="Battambang-Black",
    )
    cat_txt = _render_khmer_flex(
        cat_km,
        cache_dir,
        "pill_cat",
        font_size=28,
        max_width=420,
        hex_color="FFFFFF",
        shadow=0,
        font_name="Battambang-Bold",
    )

    pad_x, pad_y = 32, 16
    ew, eh = ep_txt.width + pad_x * 2, ep_txt.height + pad_y * 2
    cw, ch = cat_txt.width + pad_x * 2, max(eh, cat_txt.height + pad_y * 2)
    eh = ch
    gap = 18
    total_w = ew + gap + cw
    px0 = (W - total_w) // 2

    is_horizontal_split = "horizontal split-screen" in str(hook_scene.get("image_prompt", "")).lower()
    py0 = 44 if is_horizontal_split else 64

    draw.rounded_rectangle([px0, py0, px0 + ew, py0 + eh], radius=eh // 2, fill=pill_bg, outline=(255, 232, 84, 240), width=3)
    canvas.alpha_composite(ep_txt, (px0 + (ew - ep_txt.width) // 2, py0 + (eh - ep_txt.height) // 2))
    cx0 = px0 + ew + gap
    draw.rounded_rectangle([cx0, py0, cx0 + cw, py0 + ch], radius=ch // 2, fill=cat_bg, outline=(255, 255, 255, 190), width=3)
    canvas.alpha_composite(cat_txt, (cx0 + (cw - cat_txt.width) // 2, py0 + (ch - cat_txt.height) // 2))

    # Headline layout: compact center banner on split-screen divider, or top-safe hero card on full-frame scenes
    if is_horizontal_split and " vs " in title_km.lower():
        parts = re.split(r"\s+vs\s+", title_km, maxsplit=1, flags=re.IGNORECASE)
        line1_txt = parts[0].strip()
        line2_txt = f"VS {parts[1].strip()}"
        im1 = _render_khmer_flex(
            line1_txt,
            cache_dir,
            "title_l1",
            font_size=56,
            max_width=920,
            hex_color="FFE854",
            shadow=1,
            font_name="Battambang-Black",
        )
        im2 = _render_khmer_flex(
            line2_txt,
            cache_dir,
            "title_l2",
            font_size=54,
            max_width=920,
            hex_color="FFFFFF",
            shadow=1,
            font_name="Battambang-Black",
        )
        line_gap = 12
        pad_bx, pad_by = 48, 22
        card_w = min(W - 64, max(im1.width, im2.width) + pad_bx * 2)
        card_h = im1.height + im2.height + line_gap + pad_by * 2
        bx0 = (W - card_w) // 2
        # Anchor right across the split seam (~Y=925) so neither top nor bottom character's face is covered
        by0 = 925 - (card_h // 2)
        draw.rounded_rectangle([bx0 + 6, by0 + 10, bx0 + card_w + 6, by0 + card_h + 10], radius=30, fill=(8, 8, 16, 175))
        draw.rounded_rectangle([bx0, by0, bx0 + card_w, by0 + card_h], radius=30, fill=(22, 22, 34, 242), outline=(255, 232, 84, 255), width=5)
        canvas.alpha_composite(im1, ((W - im1.width) // 2, by0 + pad_by))
        canvas.alpha_composite(im2, ((W - im2.width) // 2, by0 + pad_by + im1.height + line_gap))
    else:
        im_title = _render_khmer_flex(
            title_km,
            cache_dir,
            "title_main",
            font_size=56 if len(title_km) <= 28 else 46,
            max_width=900,
            hex_color="FFE854",
            shadow=1,
            font_name="Battambang-Black",
        )
        card_w = min(W - 72, im_title.width + 80)
        card_h = im_title.height + 36
        bx0 = (W - card_w) // 2
        by0 = (925 - card_h // 2) if is_horizontal_split else (py0 + eh + 18)
        draw.rounded_rectangle([bx0 + 6, by0 + 10, bx0 + card_w + 6, by0 + card_h + 10], radius=30, fill=(8, 8, 16, 165))
        draw.rounded_rectangle([bx0, by0, bx0 + card_w, by0 + card_h], radius=30, fill=(22, 22, 34, 238), outline=(255, 232, 84, 250), width=5)
        canvas.alpha_composite(im_title, ((W - im_title.width) // 2, by0 + (card_h - im_title.height) // 2))

    # Bottom clean subtitle / English hook strip
    footer_label = title_en if title_en else (hook_scene.get("khmer_text", [""])[-1] or "")
    if footer_label:
        foot_im = _render_khmer_flex(
            footer_label,
            cache_dir,
            "thumb_footer",
            font_size=34 if len(footer_label) <= 38 else 28,
            max_width=920,
            hex_color="FFFFFF",
            shadow=1,
            font_name="Battambang-Bold",
        )
        fw, fh = min(W - 88, foot_im.width + 64), foot_im.height + 28
        fx0 = (W - fw) // 2
        fy0 = 1790 if is_horizontal_split else 1660
        draw.rounded_rectangle([fx0, fy0, fx0 + fw, fy0 + fh], radius=fh // 2, fill=(20, 22, 32, 230), outline=(255, 255, 255, 140), width=3)
        canvas.alpha_composite(foot_im, ((W - foot_im.width) // 2, fy0 + (fh - foot_im.height) // 2))

    canvas.convert("RGB").save(str(out_thumb), format="PNG", optimize=True)
    print(f"[DONE] Topic {topic_num} thumbnail saved -> {out_thumb} ({W}x{H})")
    return out_thumb


def _default_tags_for_category(category: str, title_km: str, title_en: str) -> Tuple[List[str], List[str]]:
    low = category.lower()
    if "financ" in low or "money" in low:
        hashtags = [
            "#ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន",
            "#គ្រប់គ្រងប្រាក់ខែ",
            "#សន្សំលុយ",
            "#គ្រប់គ្រងលុយ",
            "#គំនិតអភិវឌ្ឍខ្លួន",
            "#BubuDudu",
            "#KhmerReels",
            "#PersonalFinanceKhmer",
            "#FinancialMindset",
        ]
        tags = [
            title_km,
            title_en,
            "ហិរញ្ញវត្ថុផ្ទាល់ខ្លួន",
            "វិធីសន្សំលុយ",
            "គ្រប់គ្រងប្រាក់ខែ",
            "ផែនការហិរញ្ញវត្ថុ",
            "គំនិតអ្នកមាន",
            "អប់រំហិរញ្ញវត្ថុ",
            "Bubu and Dudu",
            "Khmer Personal Finance",
            "Khmer Motivation Reels",
            "Cambodia Finance Tips",
        ]
    elif "couple" in low or "relation" in low or "love" in low:
        hashtags = [
            "#ទំនាក់ទំនងគូស្នេហ៍",
            "#ស្នេហាពិត",
            "#ជីវិតគូ",
            "#ការយោគយល់គ្នា",
            "#គំនិតជីវិត",
            "#BubuDudu",
            "#KhmerReels",
            "#RelationshipAdviceKhmer",
            "#HealthyLove",
        ]
        tags = [
            title_km,
            title_en,
            "ទំនាក់ទំនងគូស្នេហ៍",
            "ជីវិតគូ",
            "ស្នេហាពិត",
            "ការយោគយល់គ្នា",
            "ដំណោះស្រាយគូស្នេហ៍",
            "Bubu and Dudu",
            "Khmer Relationship Advice",
            "Khmer Motivation Reels",
            "Cambodia Life Lessons",
        ]
    elif "career" in low or "work" in low or "job" in low:
        hashtags = [
            "#អាជីពការងារ",
            "#អភិវឌ្ឍជំនាញ",
            "#ប្រាក់ខែ",
            "#ជីវិតអ្នកធ្វើការ",
            "#គំនិតជីវិត",
            "#BubuDudu",
            "#KhmerReels",
            "#KhmerCareer",
            "#WorkSmartCambodia",
        ]
        tags = [
            title_km,
            title_en,
            "អាជីពការងារ",
            "អភិវឌ្ឍជំនាញ",
            "តម្លើងប្រាក់ខែ",
            "ជីវិតអ្នកធ្វើការ",
            "ការងារនៅកម្ពុជា",
            "Bubu and Dudu",
            "Khmer Career Advice",
            "Khmer Motivation Reels",
            "Cambodia Workplace Tips",
        ]
    elif "family" in low or "filial" in low:
        hashtags = [
            "#គ្រួសារ",
            "#កូនឆ្ងាយផ្ទះ",
            "#កតញ្ញូ",
            "#ជីវិតអ្នកធ្វើការ",
            "#គំនិតជីវិត",
            "#BubuDudu",
            "#KhmerReels",
            "#KhmerFamily",
            "#LifeInCambodia",
        ]
        tags = [
            title_km,
            title_en,
            "គ្រួសារ",
            "កូនឆ្ងាយផ្ទះ",
            "ជីវិតអ្នកធ្វើការ",
            "ក្តីស្រឡាញ់គ្រួសារ",
            "Bubu and Dudu",
            "Khmer Family Story",
            "Khmer Motivation Reels",
            "Cambodia Life Lessons",
        ]
    else:
        hashtags = [
            "#អភិវឌ្ឍខ្លួន",
            "#គំនិតជីវិត",
            "#លើកទឹកចិត្ត",
            "#ជីវិតប្រចាំថ្ងៃ",
            "#ផ្លាស់ប្តូរខ្លួនឯង",
            "#BubuDudu",
            "#KhmerReels",
            "#SelfImprovementKhmer",
            "#MindsetCambodia",
        ]
        tags = [
            title_km,
            title_en,
            "អភិវឌ្ឍខ្លួន",
            "គំនិតជីវិត",
            "ការលើកទឹកចិត្ត",
            "ទម្លាប់ល្អ",
            "Bubu and Dudu",
            "Khmer Self Improvement",
            "Khmer Motivation Reels",
            "Cambodia Mindset",
        ]
    dedup_tags = [t.strip() for t in dict.fromkeys(tags) if t and t.strip()]
    return hashtags, dedup_tags


def generate_topic_metadata(topic_num: int) -> Path:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"topic{topic_num}_metadata.md"

    manifest = load_manifest(topic_num)
    meta = manifest.get("metadata", {})
    raw_title = str(manifest.get("title", f"Topic {topic_num}"))
    title_km, title_en = _split_title_km_en(raw_title)
    category = str(manifest.get("category", "Self-Improvement"))
    dur_s = int(round(float(manifest.get("duration_sec", 0))))
    scenes = manifest["scenes"]

    hook_vo = str(scenes[0].get("vo_text", "")).strip()
    outro_vo = str(scenes[-1].get("vo_text", "")).strip()
    outro_badges = scenes[-1].get("khmer_text", [])
    cta_line = str(outro_badges[-1]).strip() if outro_badges else outro_vo
    takeaway_line = str(outro_badges[0]).strip() if outro_badges else title_km

    # Key insight sentences from middle & closing scenes
    mid_summary_parts = [
        str(s.get("vo_text", "")).strip()
        for s in scenes[1:-1]
        if str(s.get("vo_text", "")).strip()
    ]
    story_summary = " ".join(mid_summary_parts[:2])
    closing_lesson = mid_summary_parts[-1] if len(mid_summary_parts) >= 3 else ""

    default_hashtags, default_tags = _default_tags_for_category(category, title_km, title_en)
    hashtags: List[str] = list(meta.get("hashtags", default_hashtags))
    tags: List[str] = list(meta.get("tags", default_tags))

    title_options: List[str] = list(
        meta.get(
            "title_options",
            [
                f"{title_km} 💡",
                f"{takeaway_line}",
                f"{title_km} | {title_en}" if title_en else title_km,
            ],
        )
    )

    chapter_lines: List[str] = []
    for s in scenes:
        ts = _fmt_mmss(float(s["start"]))
        badge_list = s.get("khmer_text", [])
        label = " ".join(str(x).strip() for x in badge_list if str(x).strip()) or str(s["id"])
        chapter_lines.append(f"{ts} {label}")

    custom_desc = meta.get("description")
    if custom_desc:
        description_block = str(custom_desc).strip()
    else:
        paragraphs = [
            f"{hook_vo}",
            "",
            f"{story_summary}",
        ]
        if closing_lesson:
            paragraphs.extend(["", f"✨ {closing_lesson}"])
        paragraphs.extend(
            [
                "",
                "📌 ខ្លឹមសារសង្ខេបតាមវិនាទី (Highlights):",
                *chapter_lines,
                "",
                f"💬 {cta_line}",
                f"❤️ កុំភ្លេចចុច Like, Save ទុកមើល និង Follow My Experience | បទពិសោធន៍ខ្ញុំ ដើម្បីតាមដានភាគបន្ទាប់ក្នុង Season 3!",
                "",
                " ".join(hashtags),
            ]
        )
        description_block = "\n".join(paragraphs)

    lines = [
        f"# Personal Reels Season 3 — Topic #{topic_num} Publishing Metadata",
        "",
        "## Topic",
        f"- **Episode:** Season 3 • Topic #{topic_num}",
        f"- **Khmer Title:** {title_km}",
        f"- **English Title:** {title_en or 'N/A'}",
        f"- **Category:** {category}",
        f"- **Format:** `1080×1920` (`9:16`, `24fps`, `{_fmt_mmss(dur_s)}`)",
        "",
        "### Title Options (Copy-Paste)",
        *[f"{i}. `{opt}`" for i, opt in enumerate(title_options, start=1)],
        "",
        "---",
        "",
        "## Description (Copy-Paste)",
        "",
        "```text",
        description_block,
        "```",
        "",
        "---",
        "",
        "## Hashtags",
        "",
        "```text",
        " ".join(hashtags),
        "```",
        "",
        "---",
        "",
        "## Tags (YouTube Shorts / Reels / TikTok)",
        "",
        "```text",
        ", ".join(tags),
        "```",
        "",
    ]

    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[DONE] Topic {topic_num} metadata saved -> {md_path}")
    return md_path


def generate_topic_publishing_kit(topic_num: int) -> Dict[str, Path]:
    return {
        "thumbnail": generate_topic_thumbnail(topic_num),
        "subtitles": generate_topic_subtitles(topic_num),
        "metadata": generate_topic_metadata(topic_num),
    }

"""
Shared Personal Reels Season 1 Engine (Topics 6-10)
Location: personal/reels/season_1/_core/season1_engine.py

Resolves workspace paths via ROOT_DIR = Path(__file__).resolve().parents[4]
so scripts work from ANY working directory (workspace root or episode folder).
Writes all generated audio stems, caption PNG caches, and final 1080x1920 MP4
reels inside each episode's local `output/` directory (`personal/reels/season_1/topicN/output/`).
"""

from __future__ import annotations

import json
import platform
import shutil
import subprocess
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

SEASON_DIR = Path(__file__).resolve().parents[1]   # personal/reels/season_1
ROOT_DIR = Path(__file__).resolve().parents[4]     # VideoCode workspace root
KHMER_RENDER_BIN = ROOT_DIR / "bin" / "khmer_text_render"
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


def generate_topic_vo(topic_num: int) -> int:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    manifest = load_manifest(topic_num)
    scenes = manifest["scenes"]
    total_dur = float(manifest["duration_sec"])

    voice_samples: Dict[str, Path] = {k: (ROOT_DIR / v) for k, v in manifest["voice_samples"].items()}
    ref_map = {role: prepare_reference_voice(role, path, out_dir) for role, path in voice_samples.items()}

    segments_dir = out_dir / f"topic{topic_num}_vo_segments_km"
    vo_timeline_path = out_dir / f"topic{topic_num}_vo_khmer.wav"
    timing_report_path = out_dir / f"topic{topic_num}_vo_timings.json"
    segments_dir.mkdir(parents=True, exist_ok=True)

    use_mlx = is_apple_silicon()
    if use_mlx:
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
        raw_dur = len(wav) / sr
        sf.write(str(segments_dir / f"{sid}_{role}_raw.wav"), wav, samplerate=sr, subtype="PCM_16")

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
        bg_st, vo_mono = bg_st[:n], vo_mono[:n]
        vo_st = np.stack([vo_mono, vo_mono], axis=1)

        env = maximum_filter1d(np.abs(vo_mono), size=int(0.28 * SR))
        env = uniform_filter1d(env, size=int(0.32 * SR))
        duck = np.clip(env / 0.030, 0.0, 1.0)
        bg_gain = 0.78 - 0.54 * duck
        mixed = vo_st * 1.02 + bg_st * bg_gain[:, None]
    else:
        mixed = bg_st

    peak = float(np.max(np.abs(mixed)))
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.15) * 0.912 / np.tanh(1.15)
    sf.write(str(out_wav), mixed, samplerate=SR, subtype="PCM_16")


def render_topic_reel(topic_num: int) -> None:
    ep_dir = topic_dir(topic_num)
    out_dir = ep_dir / "output"
    scene_dir = ep_dir / f"topic{topic_num}_scenes"
    clips_dir = scene_dir / "clips"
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

                proc.stdin.write(frame.tobytes())
                if f == n_frames - 1:
                    prev_last = frame

        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed during Topic {topic_num} reel render")

    print(f"[DONE] Combined all {len(scenes)} Topic {topic_num} clips into: {out_video}")

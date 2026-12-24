"""
Shared Personal Season 4 — 4 Standalone Micro-Reels Engine (Topics 31–40)
Location: personal/youtube/season_4/_core/season4_reel_engine.py

Builds 4 broadcast-grade 1080x1920 (9:16, 24fps, H.264 yuv420p bt709, AAC 256k 48kHz, -16 LUFS)
standalone Micro-Reels per Season 4 topic using:
  - Animated video clips from topic{N}/clips/scene_<id>.mp4 (fallback: scene_<id>.jpg)
  - Zero-shot Khmer voice cloning via Apple Silicon MLX `mlx-community/VoxCPM2-8bit`
  - Native macOS CoreText Khmer pills/captions inside vertical Safe Area (X: 84..948, Y: 216..1580)
  - Top-right transparent channel watermark (tools/watermark.py)
  - Subtle ambient tension bed + speech-synced ducking + transition whooshes
  - Per-Reel SRT subtitles & 1080x1920 vertical cover thumbnails
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from scipy.ndimage import maximum_filter1d, uniform_filter1d

W, H = 1080, 1920
FPS = 24
SR = 48000

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"

SEASON_DIR = Path(__file__).resolve().parents[1]   # personal/youtube/season_4
ROOT_DIR = Path(__file__).resolve().parents[4]     # VideoCode workspace root
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark

KHMER_FLEX_BIN = ROOT_DIR / "bin" / "khmer_text_render_flex"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"

# Obsidian-Emerald Tactical Palette (RGB)
OBS_BG = (14, 22, 20)
EMERALD = (44, 196, 134)
EMERALD_DARK = (18, 62, 46)
AMBER = (242, 186, 72)
WHITE = (255, 255, 255)


def topic_dir(topic_num: int) -> Path:
    return SEASON_DIR / f"topic{topic_num}"


def load_manifest(topic_num: int) -> dict:
    p = topic_dir(topic_num) / f"topic{topic_num}_scenes" / f"topic{topic_num}_prompts.json"
    if not p.exists():
        raise FileNotFoundError(f"Manifest not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


# ==================== TEXT RENDERING (CORETEXT) ====================

def render_khmer_png(
    text: str,
    cache_dir: Path,
    font_size: int = 34,
    max_width: int = 860,
    hex_color: str = "FFFFFF",
    align: str = "center",
    shadow: int = 1,
    font_name: str = "Battambang-Bold",
) -> Image.Image:
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"s4r|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}".encode("utf-8")
    ).hexdigest()[:16]
    out_p = cache_dir / f"km_{key}.png"
    if not out_p.exists():
        subprocess.check_call(
            [
                str(KHMER_FLEX_BIN), text, str(int(font_size)), str(int(max_width)),
                hex_color, str(out_p), align, str(int(shadow)), font_name, "0.0", "000000",
            ],
            stdout=subprocess.DEVNULL,
        )
    im = Image.open(out_p).convert("RGBA")
    bbox = im.getbbox()
    if bbox is not None:
        pad = 4
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad),
            min(im.height, bbox[3] + pad),
        ))
    return im


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    return arr[:, :, [2, 1, 0, 3]].copy()


def blend_bgra(dst: np.ndarray, src: np.ndarray, x: int, y: int, alpha_mul: float = 1.0) -> None:
    if alpha_mul <= 0.004:
        return
    sh, sw = src.shape[:2]
    dh, dw = dst.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dw, x + sw), min(dh, y + sh)
    if x0 >= x1 or y0 >= y1:
        return
    sx0, sy0 = x0 - x, y0 - y
    patch = src[sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
    a = (patch[:, :, 3:4].astype(np.float32) / 255.0) * float(alpha_mul)
    roi = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(roi * (1.0 - a) + patch[:, :, :3].astype(np.float32) * a, 0, 255).astype(np.uint8)


# ==================== AUDIO / VOXCPM2 MLX ====================

def _resample(wav: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr:
        return wav.astype(np.float32)
    n_out = max(1, int(round(len(wav) * float(dst_sr) / float(src_sr))))
    xp = np.linspace(0.0, 1.0, len(wav), endpoint=False)
    xq = np.linspace(0.0, 1.0, n_out, endpoint=False)
    return np.interp(xq, xp, wav).astype(np.float32)


def _trim_silence(wav: np.ndarray, sr: int, thresh: float = 0.012, pad_ms: float = 65.0) -> np.ndarray:
    idx = np.where(np.abs(wav) > thresh)[0]
    if len(idx) == 0:
        return wav
    pad = int(sr * pad_ms / 1000.0)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def _normalize_rms(wav: np.ndarray, target_rms: float = 0.145) -> np.ndarray:
    rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
    if rms < 1e-6:
        return wav
    out = wav * (target_rms / rms)
    peak = float(np.max(np.abs(out)) + 1e-8)
    if peak > 0.90:
        out *= 0.90 / peak
    return out.astype(np.float32)


def prepare_ref_voices(manifest: dict, out_dir: Path) -> Dict[str, Path]:
    refs: Dict[str, Path] = {}
    ref_dir = out_dir / "refs"
    ref_dir.mkdir(parents=True, exist_ok=True)
    for role, rel in manifest["voice_samples"].items():
        src = ROOT_DIR / rel
        if not src.exists():
            raise FileNotFoundError(f"Missing voice sample: {src}")
        dst = ref_dir / f"ref_{role}_{src.stem}.wav"
        if not dst.exists():
            subprocess.check_call([
                FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(dst),
            ])
        refs[role] = dst
    return refs


def synthesize_topic_vo(topic_num: int, force: bool = False) -> Dict[str, Tuple[np.ndarray, int]]:
    manifest = load_manifest(topic_num)
    out_dir = topic_dir(topic_num) / "output"
    seg_dir = out_dir / "vo_segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    refs = prepare_ref_voices(manifest, out_dir)

    all_scenes = []
    for r in manifest["reels"]:
        for sc in r["scenes"]:
            all_scenes.append(sc)

    cached: Dict[str, Tuple[np.ndarray, int]] = {}
    missing = []
    for sc in all_scenes:
        sid = sc["id"]
        p = seg_dir / f"scene_{sid}.wav"
        if p.exists() and not force:
            w, r = sf.read(str(p), dtype="float32")
            if w.ndim > 1:
                w = w.mean(axis=1)
            cached[sid] = (w, r)
        else:
            missing.append(sc)

    if not missing:
        print(f"[VO] All {len(all_scenes)} Topic #{topic_num} VO segments already cached.")
        return cached

    print(f"[VO][MLX] Loading {HF_MLX_REPO_ID} for {len(missing)}/{len(all_scenes)} segments...", flush=True)
    from mlx_audio.tts.utils import load_model
    model = load_model(HF_MLX_REPO_ID)

    for idx, sc in enumerate(missing, 1):
        sid = sc["id"]
        role = sc["vo_voice"]
        txt = sc["vo_text"]
        ref_p = str(refs[role])
        print(f"  [{idx:02d}/{len(missing)}] {sid} ({role}) -> {txt[:44]}...", flush=True)
        res = next(model.generate(text=txt, ref_audio=ref_p))
        arr = np.asarray(res.audio, dtype=np.float32).squeeze()
        arr = _resample(arr, int(res.sample_rate), SR)
        arr = _trim_silence(arr, SR)
        arr = _normalize_rms(arr, 0.145)
        out_p = seg_dir / f"scene_{sid}.wav"
        sf.write(str(out_p), arr, SR)
        cached[sid] = (arr, SR)

    print(f"[VO] Finished synthesizing all {len(all_scenes)} segments for Topic #{topic_num}.")
    return cached


def _make_whoosh(sr: int = SR) -> np.ndarray:
    rng = np.random.default_rng(3131)
    d = 0.22
    t = np.linspace(0, d, int(sr * d), endpoint=False, dtype=np.float32)
    env = np.sin(np.pi * t / d) ** 1.5
    n = rng.normal(0, 1, len(t)).astype(np.float32)
    return (uniform_filter1d(n, size=22) * env * 0.22).astype(np.float32)


def _synth_warroom_bed(total_sec: float, sr: int = SR, seed_idx: int = 0) -> np.ndarray:
    """Subtle atmospheric obsidian-emerald tactical pulse bed."""
    n = int(math.ceil(total_sec * sr))
    bgm = np.zeros((n, 2), dtype=np.float32)
    bpm = 96.0
    beat = 60.0 / bpm
    bar = beat * 4.0

    # Minor strategic progression (Em -> Cmaj7 -> Am7 -> Bsus4)
    chords = [
        ([164.81, 196.00, 246.94], 82.41),
        ([130.81, 164.81, 196.00, 246.94], 65.41),
        ([110.00, 130.81, 164.81, 196.00], 55.00),
        ([123.47, 164.81, 185.00], 61.74),
    ]
    n_bars = int(math.ceil(total_sec / bar))
    for b_idx in range(n_bars):
        c_freqs, bass_f = chords[(b_idx + seed_idx) % len(chords)]
        b0 = int(b_idx * bar * sr)
        b1 = min(n, int((b_idx + 1) * bar * sr))
        if b1 <= b0:
            break
        t = np.arange(b1 - b0, dtype=np.float32) / float(sr)
        env = np.minimum(1.0, t / 0.22) * np.minimum(1.0, (t[-1] - t + 1e-4) / 0.30)
        pad_l = np.zeros_like(t)
        pad_r = np.zeros_like(t)
        for ci, f in enumerate(c_freqs):
            sig = 0.040 * np.sin(2 * np.pi * f * t + ci * 0.4)
            if ci % 2 == 0:
                pad_l += sig
                pad_r += sig * 0.72
            else:
                pad_r += sig
                pad_l += sig * 0.72
        bgm[b0:b1, 0] += pad_l * env
        bgm[b0:b1, 1] += pad_r * env

        for bh in (0.0, 2.0):
            s0 = b0 + int(bh * beat * sr)
            ln = min(n - s0, int(1.4 * beat * sr))
            if ln <= 0:
                continue
            bt = np.arange(ln, dtype=np.float32) / float(sr)
            pulse = 0.085 * np.sin(2 * np.pi * bass_f * bt) * np.exp(-bt * 2.8) * (1.0 - np.exp(-bt * 80.0))
            bgm[s0 : s0 + ln, 0] += pulse
            bgm[s0 : s0 + ln, 1] += pulse

    fade_in = min(n, int(0.8 * sr))
    fade_out = min(n, int(1.8 * sr))
    bgm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    bgm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    if rms > 1e-6:
        bgm *= 0.14 / rms
    return np.clip(bgm, -0.92, 0.92)


def _extract_clip_ambient(clip_path: Path, dur_sec: float, sr: int = SR) -> Optional[np.ndarray]:
    if not clip_path.exists():
        return None
    try:
        with tempfile.TemporaryDirectory() as td:
            wav_p = Path(td) / "amb.wav"
            subprocess.check_call(
                [
                    FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(clip_path), "-vn", "-ac", "2", "-ar", str(sr),
                    "-t", f"{dur_sec:.3f}", str(wav_p),
                ],
                stderr=subprocess.DEVNULL,
            )
            arr, _ = sf.read(str(wav_p), dtype="float32")
            if arr.ndim == 1:
                arr = np.stack([arr, arr], axis=1)
            return arr
    except Exception:
        return None


def _fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000.0))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


# ==================== OVERLAY BUILDERS ====================

def _make_top_badge(topic_num: int, part_letter: str, cache_dir: Path) -> np.ndarray:
    label = f"SEASON 4 • EP {topic_num} • PART {part_letter}"
    txt_im = render_khmer_png(label, cache_dir, font_size=24, max_width=700, hex_color="FFFFFF", align="center", shadow=0)
    pw = txt_im.width + 48
    ph = txt_im.height + 20
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=ph // 2, fill=(14, 24, 21, 224), outline=(*EMERALD, 235), width=3)
    im.alpha_composite(txt_im, ((pw - txt_im.width) // 2, (ph - txt_im.height) // 2))
    return pil_to_bgra(im)


def _make_caption_pill(text: str, cache_dir: Path) -> np.ndarray:
    txt_im = render_khmer_png(text, cache_dir, font_size=34, max_width=820, hex_color="FFFFFF", align="center", shadow=1)
    pw = min(900, txt_im.width + 56)
    ph = txt_im.height + 34
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=24, fill=(14, 22, 20, 218), outline=(*EMERALD, 210), width=3)
    im.alpha_composite(txt_im, ((pw - txt_im.width) // 2, (ph - txt_im.height) // 2))
    return pil_to_bgra(im)


def _load_video_frames_scaled(clip_path: Path, n_needed: int) -> List[np.ndarray]:
    """Read clip frames upscaled cleanly to 1080x1920; hold last frame if shorter than n_needed."""
    cap = cv2.VideoCapture(str(clip_path))
    frames: List[np.ndarray] = []
    while len(frames) < n_needed:
        ok, fr = cap.read()
        if not ok:
            break
        if fr.shape[1] != W or fr.shape[0] != H:
            fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_CUBIC)
        frames.append(fr)
    cap.release()
    if not frames:
        raise RuntimeError(f"Could not read frames from {clip_path}")
    while len(frames) < n_needed:
        frames.append(frames[-1].copy())
    return frames


def _build_reel_thumbnail(
    topic_num: int,
    part_letter: str,
    reel_title: str,
    first_scene: dict,
    scenes_dir: Path,
    out_thumb: Path,
    cache_dir: Path,
) -> None:
    img_p = scenes_dir / first_scene["file"]
    bg = cv2.imread(str(img_p), cv2.IMREAD_COLOR)
    if bg is None:
        return
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_CUBIC)
    canvas = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).convert("RGBA")

    # Subtle bottom gradient vignette for clean readability
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(1220, H):
        a = int(205 * ((y - 1220) / float(H - 1220)) ** 1.3)
        od.line([(0, y), (W, y)], fill=(12, 20, 18, a))
    canvas = Image.alpha_composite(canvas, ov)
    d = ImageDraw.Draw(canvas)

    # Top badge
    b_im = render_khmer_png(f"SEASON 4 • EP {topic_num} • PART {part_letter}", cache_dir, font_size=30, max_width=860, hex_color="FFFFFF")
    bw, bh = b_im.width + 60, b_im.height + 28
    bx0, by0 = (W - bw) // 2, 165
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=bh // 2, fill=(18, 62, 46, 240), outline=(*EMERALD, 255), width=4)
    canvas.alpha_composite(b_im, ((W - b_im.width) // 2, by0 + (bh - b_im.height) // 2))

    # Bottom title pill
    t_im = render_khmer_png(reel_title, cache_dir, font_size=46, max_width=880, hex_color="FFFFFF", align="center", shadow=2)
    tw, th = min(940, t_im.width + 72), t_im.height + 44
    tx0, ty0 = (W - tw) // 2, 1520
    d.rounded_rectangle([tx0, ty0, tx0 + tw, ty0 + th], radius=28, fill=(14, 22, 20, 232), outline=(*AMBER, 245), width=4)
    canvas.alpha_composite(t_im, ((W - t_im.width) // 2, ty0 + (th - t_im.height) // 2))

    canvas.convert("RGB").save(str(out_thumb), format="PNG", optimize=True)


def render_topic_reels(topic_num: int, force_vo: bool = False) -> List[Path]:
    manifest = load_manifest(topic_num)
    tdir = topic_dir(topic_num)
    scenes_dir = tdir / f"topic{topic_num}_scenes"
    clips_dir = tdir / "clips"
    out_dir = tdir / "output"
    cache_dir = out_dir / "text_cache"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    # 1. Synthesize (or load cached) VO segments
    vo_segs = synthesize_topic_vo(topic_num, force=force_vo)

    # 2. Prepare shared watermark once
    wm_layer = prepare_watermark(W, H, position="top-right", is_bgr=True, channel="personal")

    outputs: List[Path] = []
    whoosh = _make_whoosh(SR)

    for r_idx, reel in enumerate(manifest["reels"]):
        reel_id = reel["reel_id"]  # reel_a, reel_b, reel_c, reel_d
        part_letter = reel_id.split("_")[-1].upper()
        reel_title = reel["title"]
        scenes = reel["scenes"]
        print(f"\n[REEL] Building Topic #{topic_num} {reel_id.upper()} — {reel_title}", flush=True)

        # Compute exact VO-synced scene timeline
        timeline = []
        cursor = 0.0
        for sc in scenes:
            sid = sc["id"]
            wav, _ = vo_segs[sid]
            vo_dur = len(wav) / float(SR)
            lead_in = float(sc.get("vo_lead_in", 0.16))
            tail = 0.42
            sc_dur = max(3.6, lead_in + vo_dur + tail)
            n_frames = max(1, int(round(sc_dur * FPS)))
            sc_dur_exact = n_frames / float(FPS)
            timeline.append({
                "sc": sc,
                "sid": sid,
                "start": cursor,
                "end": cursor + sc_dur_exact,
                "dur": sc_dur_exact,
                "n_frames": n_frames,
                "vo_start": cursor + lead_in,
                "vo_end": cursor + lead_in + vo_dur,
                "wav": wav,
            })
            cursor += sc_dur_exact

        total_sec = cursor
        n_audio = int(math.ceil(total_sec * SR))

        # Mix audio tracks
        vo_track = np.zeros(n_audio, dtype=np.float32)
        amb_track = np.zeros((n_audio, 2), dtype=np.float32)
        sfx_track = np.zeros((n_audio, 2), dtype=np.float32)
        srt_lines = []

        for si, item in enumerate(timeline):
            s0 = int(round(item["vo_start"] * SR))
            w = item["wav"]
            s1 = min(n_audio, s0 + len(w))
            vo_track[s0:s1] += w[: s1 - s0]

            # Subtle ambient audio from generated clip
            clip_p = clips_dir / f"scene_{item['sid']}.mp4"
            amb = _extract_clip_ambient(clip_p, item["dur"], SR)
            if amb is not None and len(amb) > 0:
                a0 = int(round(item["start"] * SR))
                a1 = min(n_audio, a0 + len(amb))
                amb_track[a0:a1] += amb[: a1 - a0] * 0.16

            # Transition whoosh on cuts
            if si > 0:
                fx0 = max(0, int(round(item["start"] * SR)) - int(0.08 * SR))
                fx1 = min(n_audio, fx0 + len(whoosh))
                sfx_track[fx0:fx1, 0] += whoosh[: fx1 - fx0] * 0.35
                sfx_track[fx0:fx1, 1] += whoosh[: fx1 - fx0] * 0.35

            srt_lines.append(str(si + 1))
            srt_lines.append(f"{_fmt_srt(item['vo_start'])} --> {_fmt_srt(item['vo_end'])}")
            srt_lines.append(item["sc"]["vo_text"])
            srt_lines.append("")

        bed = _synth_warroom_bed(total_sec, SR, seed_idx=r_idx)
        win = int(0.20 * SR)
        vo_env = uniform_filter1d(maximum_filter1d(np.abs(vo_track), size=win), size=win)
        duck = np.clip(1.0 - 0.52 * np.clip(vo_env * 8.0, 0.0, 1.0), 0.48, 1.0).astype(np.float32)

        master = np.zeros((n_audio, 2), dtype=np.float32)
        master[:, 0] = vo_track * 0.98 + (bed[:n_audio, 0] * 0.34 + amb_track[:, 0]) * duck + sfx_track[:, 0]
        master[:, 1] = vo_track * 0.98 + (bed[:n_audio, 1] * 0.34 + amb_track[:, 1]) * duck + sfx_track[:, 1]
        peak = float(np.max(np.abs(master)) + 1e-8)
        if peak > 0.94:
            master *= 0.94 / peak

        raw_wav = out_dir / f"_{reel_id}_raw.wav"
        norm_wav = out_dir / f"audio_{reel_id}_master.wav"
        sf.write(str(raw_wav), master, SR)
        subprocess.check_call([
            FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", str(SR), "-ac", "2", str(norm_wav),
        ])
        raw_wav.unlink(missing_ok=True)

        # Save SRT & vertical thumbnail
        srt_p = out_dir / f"subtitles_{reel_id}.srt"
        srt_p.write_text("\n".join(srt_lines), encoding="utf-8")
        thumb_p = out_dir / f"thumbnail_{reel_id}_1080x1920.png"
        _build_reel_thumbnail(topic_num, part_letter, reel_title, scenes[0], scenes_dir, thumb_p, cache_dir)

        # Prepare top badge + per-scene caption pills
        top_badge = _make_top_badge(topic_num, part_letter, cache_dir)
        cap_pills = [_make_caption_pill(it["sc"]["vo_text"], cache_dir) for it in timeline]

        # Encode final 1080x1920 MP4
        out_mp4 = out_dir / f"topic{topic_num}_{reel_id}_1080x1920.mp4"
        cmd = [
            FFMPEG, "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", str(norm_wav),
            "-t", f"{total_sec:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", "-shortest",
            str(out_mp4),
        ]
        t0 = time.time()
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
        assert proc.stdin is not None
        try:
            for si, item in enumerate(timeline):
                clip_p = clips_dir / f"scene_{item['sid']}.mp4"
                frames = _load_video_frames_scaled(clip_p, item["n_frames"])
                pill = cap_pills[si]
                px = (W - pill.shape[1]) // 2
                py = 1480 - pill.shape[0] // 2
                bx = 84
                by = 224
                for fi, fr in enumerate(frames):
                    # Subtle bottom gradient so white Khmer text pops sharply
                    blend_bgra(fr, top_badge, bx, by, alpha_mul=0.96)
                    # Gentle fade-in on caption pill
                    a_cap = min(1.0, (fi + 1) / 5.0)
                    blend_bgra(fr, pill, px, py, alpha_mul=a_cap)
                    if wm_layer is not None:
                        apply_watermark(fr, wm_layer)
                    proc.stdin.write(fr.tobytes())
        finally:
            proc.stdin.close()
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"FFmpeg failed with code {rc} on {out_mp4}")

        mb = out_mp4.stat().st_size / (1024 * 1024)
        print(f"  [DONE] {out_mp4.name} | {total_sec:.2f}s | {mb:.1f} MB | {time.time() - t0:.1f}s", flush=True)
        outputs.append(out_mp4)

    return outputs

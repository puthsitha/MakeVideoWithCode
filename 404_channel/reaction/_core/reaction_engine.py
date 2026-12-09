"""
404 Channel 4:5 Dual-Host Music Reaction Video Renderer
Location: 404_channel/reaction/_core/reaction_engine.py

Renders 1080x1350 (4:5, 30fps) videos compatible with both Facebook/IG Reels
and YouTube, featuring:
  - Textured dark studio background from assets/background/
  - Circular 404_channel_profile watermark in the top-right corner
  - Main 16:9 MV playback stage (1008x567) with audio-reactive border & status pill
  - CoreText-rendered Khmer reaction caption / punchline strip
  - Dual animated cartoon hosts (Reaksa/Alex & Sitha) with expression switching,
    speech-reactive bounce/tilt/glow, and beat-synced head-nod during MV clips
  - 404 Score Card overlay on rating finale
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
ROOT_DIR = CHANNEL_DIR.parent

if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from character_sprites import load_character_sprites
from watermark import apply_watermark, prepare_watermark

W, H = 1080, 1350
FPS = 30
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
KHMER_RENDER_FLEX_BIN = ROOT_DIR / "bin" / "khmer_text_render_flex"
KHMER_RENDER_BIN = ROOT_DIR / "bin" / "khmer_text_render"

# MV stage geometry (exact 16:9 inside 4:5)
MV_X0, MV_Y0 = 36, 146
MV_W, MV_H = 1008, 567
MV_X1, MV_Y1 = MV_X0 + MV_W, MV_Y0 + MV_H

REAKSA_COLOR = (255, 90, 31)   # Coral-orange
SITHA_COLOR = (34, 184, 207)   # Studio cyan


def render_khmer_flex(
    text: str,
    cache_dir: Path,
    cache_name: str,
    font_size: int = 38,
    max_width: int = 920,
    hex_color: str = "FFFFFF",
    align: str = "center",
    shadow: int = 1,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "10121A",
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
        pad = 4
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad),
            min(im.height, bbox[3] + pad),
        ))
    return im


def _pil_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        str(ROOT_DIR / "assets" / "fonts" / ("Battambang-Black.ttf" if bold else "Battambang-Regular.ttf")),
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _build_studio_backdrop(bg_path: Path, track_title: str, cache_dir: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (textured_base_f32, chrome_premul_f32, chrome_inv_alpha_f32) for animated gradient compositing."""
    if bg_path.exists():
        bgr = cv2.imread(str(bg_path))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        sh, sw = rgb.shape[:2]
        sc = max(W / sw, H / sh)
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
        x0, y0 = (nw - W) // 2, (nh - H) // 2
        tex = res[y0 : y0 + H, x0 : x0 + W].astype(np.float32)
    else:
        tex = np.full((H, W, 3), 24.0, dtype=np.float32)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)
    vignette = np.clip(1.0 - 0.35 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2), 0.55, 1.0)
    tex_base = (tex * 0.34 * vignette[..., None]).astype(np.float32)

    # Transparent UI chrome overlay (header, MV shadow, host pods, shoulders, nameplates)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Header left: 404 REACTION pill + track title
    f_badge = _pil_font(24, bold=True)
    f_track = _pil_font(24, bold=True)
    draw.rounded_rectangle([36, 36, 252, 82], radius=23, fill=(255, 90, 31, 255))
    draw.text((54, 46), "404 REACTION", font=f_badge, fill=(255, 255, 255, 255))

    # Track title next to / below pill (leaving right side completely clear for circular watermark)
    title_im = render_khmer_flex(
        track_title,
        cache_dir,
        "header_track",
        font_size=26,
        max_width=850,
        hex_color="E8ECF5",
        align="left",
        shadow=1,
        font_name="Battambang-Bold",
    )
    canvas.alpha_composite(title_im, (36, 92))

    # MV stage drop shadow backing
    draw.rounded_rectangle([MV_X0 - 4, MV_Y0 - 4, MV_X1 + 4, MV_Y1 + 8], radius=24, fill=(4, 5, 10, 220))

    # Dual host studio cards (Y: 874..1322)
    pod_y0, pod_y1 = 874, 1322
    pods = [
        (46, 504, REAKSA_COLOR, "REAKSA (ALEX)"),
        (576, 1034, SITHA_COLOR, "SITHA"),
    ]
    f_name = _pil_font(24, bold=True)
    for px0, px1, col, label in pods:
        # Card shadow & glass body
        draw.rounded_rectangle([px0 + 4, pod_y0 + 6, px1 + 4, pod_y1 + 6], radius=28, fill=(5, 6, 12, 180))
        draw.rounded_rectangle([px0, pod_y0, px1, pod_y1], radius=28, fill=(22, 26, 38, 225), outline=(72, 80, 106, 170), width=2)

        # Subtle stylized hoodie/streetwear shoulders inside bottom of card
        cx = (px0 + px1) // 2
        shoulder_top = pod_y1 - 118
        body_col = (34, 38, 52, 255) if col == REAKSA_COLOR else (32, 42, 56, 255)
        accent_col = (col[0], col[1], col[2], 210)
        # Shoulders silhouette
        draw.pieslice([cx - 148, shoulder_top, cx + 148, pod_y1 + 95], start=180, end=360, fill=body_col, outline=(255, 255, 255, 45), width=2)
        # Collar accent V-trim
        draw.polygon([(cx - 42, shoulder_top + 10), (cx, shoulder_top + 56), (cx + 42, shoulder_top + 10)], fill=(18, 21, 30, 255), outline=accent_col)
        # Neck bridge
        draw.rounded_rectangle([cx - 26, shoulder_top - 22, cx + 26, shoulder_top + 22], radius=14, fill=(214, 158, 120, 255))

        # Bottom nameplate pill
        pill_w = 274
        pill_h = 44
        bx0 = cx - pill_w // 2
        by0 = pod_y1 - pill_h - 14
        draw.rounded_rectangle([bx0, by0, bx0 + pill_w, by0 + pill_h], radius=22, fill=(14, 17, 26, 245), outline=(col[0], col[1], col[2], 230), width=3)
        tb = draw.textbbox((0, 0), label, font=f_name)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        draw.text((cx - tw // 2, by0 + (pill_h - th) // 2 - 2), label, font=f_name, fill=(255, 255, 255, 255))

    arr = np.asarray(canvas, dtype=np.float32)
    chrome_a = arr[..., 3:4] / 255.0
    chrome_premul = arr[..., :3] * chrome_a
    chrome_inv_a = 1.0 - chrome_a
    return tex_base, chrome_premul, chrome_inv_a


_GRAD_NY, _GRAD_NX = np.mgrid[0:68, 0:54].astype(np.float32)
_GRAD_NX = _GRAD_NX / 53.0 - 0.5
_GRAD_NY = _GRAD_NY / 67.0 - 0.5
_GRAD_PALETTE = np.array([
    [255, 90, 31],   # Coral-Orange
    [214, 51, 108],  # Magenta-Rose
    [76, 110, 245],  # Electric Indigo
    [34, 184, 207],  # Studio Cyan
], dtype=np.float32)


def _render_animated_bg_frame(
    tex_base: np.ndarray,
    chrome_premul: np.ndarray,
    chrome_inv_a: np.ndarray,
    t: float,
) -> np.ndarray:
    """Blend textured assets/background/ with a smooth animated multi-stop gradient."""
    ang = t * 0.32
    ca, sa = math.cos(ang), math.sin(ang)
    # Rotating normalized coordinate u in [0, 1] across the frame
    u = (_GRAD_NX * ca + _GRAD_NY * sa) + 0.5 + 0.14 * math.sin(t * 0.45)
    v = (-_GRAD_NX * sa + _GRAD_NY * ca) + 0.5
    phase = (u * 1.4 + v * 0.4 + t * 0.08) % 1.0

    # Smooth cyclic interpolation over 4 studio colors
    scaled = phase * 4.0
    idx0 = np.floor(scaled).astype(np.int32) % 4
    idx1 = (idx0 + 1) % 4
    frac = (scaled - np.floor(scaled))[..., None]
    # Smoothstep for silky transitions
    frac = frac * frac * (3.0 - 2.0 * frac)
    grad_small = _GRAD_PALETTE[idx0] * (1.0 - frac) + _GRAD_PALETTE[idx1] * frac
    grad_full = cv2.resize(grad_small, (W, H), interpolation=cv2.INTER_LINEAR)

    # Combine textured paper/grunge with animated gradient wash + UI chrome
    bg = tex_base * (0.48 + 0.52 * (grad_full / 255.0)) + grad_full * 0.24
    out = bg * chrome_inv_a + chrome_premul
    return np.clip(out, 0, 255).astype(np.uint8)


def _build_rounded_mask(w: int, h: int, radius: int) -> np.ndarray:
    ss = 4
    m = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=radius * ss, fill=255)
    m = m.resize((w, h), Image.Resampling.LANCZOS)
    return (np.asarray(m, dtype=np.float32) / 255.0)[..., None]


def _decode_mv_clip_frames(mv_path: Path, mv_start: float, mv_end: float, n_frames: int) -> List[np.ndarray]:
    dur = max(0.05, mv_end - mv_start)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{mv_start:.4f}",
        "-t", f"{dur:.4f}",
        "-i", str(mv_path),
        "-vf", f"scale={MV_W}:{MV_H}:force_original_aspect_ratio=increase,crop={MV_W}:{MV_H},fps={FPS}",
        "-frames:v", str(n_frames),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = MV_W * MV_H * 3
    count = len(raw) // frame_bytes
    frames: List[np.ndarray] = []
    for i in range(count):
        arr = np.frombuffer(raw[i * frame_bytes : (i + 1) * frame_bytes], dtype=np.uint8).reshape((MV_H, MV_W, 3)).copy()
        frames.append(arr)
    if not frames:
        frames.append(np.zeros((MV_H, MV_W, 3), dtype=np.uint8))
    while len(frames) < n_frames:
        frames.append(frames[-1].copy())
    return frames[:n_frames]


def _extract_mv_paused_frame(mv_path: Path, sec: float) -> np.ndarray:
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{sec:.4f}",
        "-i", str(mv_path),
        "-vf", f"scale={MV_W}:{MV_H}:force_original_aspect_ratio=increase,crop={MV_W}:{MV_H}",
        "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = MV_W * MV_H * 3
    if len(raw) < frame_bytes:
        return np.zeros((MV_H, MV_W, 3), dtype=np.uint8)
    arr = np.frombuffer(raw[:frame_bytes], dtype=np.uint8).reshape((MV_H, MV_W, 3)).astype(np.float32)
    # Soft studio pause tint so hosts & score cards pop cleanly
    arr = arr * 0.62 + np.array([12.0, 14.0, 22.0], dtype=np.float32)[None, None, :] * 0.38
    return np.clip(arr, 0, 255).astype(np.uint8)


def _alpha_composite_rgb(dst_rgb: np.ndarray, overlay_rgba: Image.Image, x0: int, y0: int, opacity: float = 1.0) -> None:
    if opacity <= 0.01:
        return
    arr = np.asarray(overlay_rgba, dtype=np.float32)
    oh, ow = arr.shape[:2]
    fh, fw = dst_rgb.shape[:2]
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(fw, x0 + ow), min(fh, y0 + oh)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    ox0, oy0 = fx0 - x0, fy0 - y0
    ox1, oy1 = ox0 + (fx1 - fx0), oy0 + (fy1 - fy0)
    src = arr[oy0:oy1, ox0:ox1, :3]
    alpha = (arr[oy0:oy1, ox0:ox1, 3:4] / 255.0) * opacity
    dst = dst_rgb[fy0:fy1, fx0:fx1].astype(np.float32)
    dst_rgb[fy0:fy1, fx0:fx1] = np.clip(src * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)


def _render_caption_card(text: str, speaker: Optional[str], cache_dir: Path, key: str) -> Image.Image:
    if speaker == "reaksa":
        accent = REAKSA_COLOR + (245,)
        tag = "REAKSA"
    elif speaker == "sitha":
        accent = SITHA_COLOR + (245,)
        tag = "SITHA"
    else:
        accent = (255, 212, 59, 220)
        tag = "NOW PLAYING"

    fsize = 34 if len(text) <= 58 else 29
    txt_im = render_khmer_flex(
        text,
        cache_dir,
        key,
        font_size=fsize,
        max_width=860,
        hex_color="FFFFFF",
        align="center",
        shadow=1,
        font_name="Battambang-Bold",
    )
    card_w = min(W - 72, max(440, txt_im.width + 64))
    card_h = max(72, txt_im.height + 24)
    card = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=22, fill=(16, 19, 29, 238), outline=accent, width=3)

    # Small corner speaker pill
    f_tag = _pil_font(15, bold=True)
    tb = d.textbbox((0, 0), tag, font=f_tag)
    tw = tb[2] - tb[0] + 18
    d.rounded_rectangle([14, -1, 14 + tw, 20], radius=8, fill=accent)
    d.text((23, 2), tag, font=f_tag, fill=(12, 14, 20, 255))

    card.alpha_composite(txt_im, ((card_w - txt_im.width) // 2, (card_h - txt_im.height) // 2 + 2))
    return card


def _render_rating_overlay(rating_card: dict, cache_dir: Path) -> Image.Image:
    card = Image.new("RGBA", (MV_W, MV_H), (10, 12, 20, 205))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([46, 36, MV_W - 46, MV_H - 36], radius=28, fill=(20, 24, 38, 242), outline=(255, 195, 55, 255), width=4)

    hdr = render_khmer_flex(
        str(rating_card.get("heading", "404 SCORE CARD")),
        cache_dir,
        "rating_hdr",
        font_size=36,
        max_width=800,
        hex_color="FFD43B",
        align="center",
        shadow=1,
        font_name="Battambang-Black",
    )
    card.alpha_composite(hdr, ((MV_W - hdr.width) // 2, 58))

    rows = rating_card.get("rows", [])
    ry = 148
    for idx, r in enumerate(rows):
        lbl_im = render_khmer_flex(
            str(r["label"]),
            cache_dir,
            f"rating_lbl_{idx}",
            font_size=28,
            max_width=560,
            hex_color="E8ECF5",
            align="left",
            shadow=0,
            font_name="Battambang-Bold",
        )
        sc_im = render_khmer_flex(
            str(r["score"]),
            cache_dir,
            f"rating_sc_{idx}",
            font_size=30,
            max_width=240,
            hex_color="FF7A38",
            align="right",
            shadow=0,
            font_name="Battambang-Black",
        )
        d.rounded_rectangle([88, ry, MV_W - 88, ry + 64], radius=16, fill=(32, 37, 56, 230), outline=(76, 86, 120, 180), width=2)
        card.alpha_composite(lbl_im, (112, ry + (64 - lbl_im.height) // 2))
        card.alpha_composite(sc_im, (MV_W - 112 - sc_im.width, ry + (64 - sc_im.height) // 2))
        ry += 78

    overall = str(rating_card.get("overall", "9.5 / 10"))
    ov_im = render_khmer_flex(
        overall,
        cache_dir,
        "rating_overall",
        font_size=44,
        max_width=840,
        hex_color="FFFFFF",
        align="center",
        shadow=1,
        font_name="Battambang-Black",
    )
    d.rounded_rectangle([120, MV_H - 144, MV_W - 120, MV_H - 58], radius=24, fill=(255, 90, 31, 245), outline=(255, 232, 120, 255), width=3)
    card.alpha_composite(ov_im, ((MV_W - ov_im.width) // 2, MV_H - 144 + (86 - ov_im.height) // 2))
    return card


def _draw_host_sprite(
    frame_rgb: np.ndarray,
    sprite: Image.Image,
    cx: int,
    cy: int,
    scale: float,
    angle_deg: float,
    halo_color: Tuple[int, int, int],
    halo_strength: float,
    brightness: float,
) -> None:
    # Draw glowing halo behind head
    if halo_strength > 0.05:
        r_outer = int(round(132 + 16 * halo_strength))
        halo_sz = r_outer * 2 + 8
        halo = Image.new("RGBA", (halo_sz, halo_sz), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hcx = halo_sz // 2
        hd.ellipse([6, 6, halo_sz - 6, halo_sz - 6], fill=(halo_color[0], halo_color[1], halo_color[2], int(52 * halo_strength)), outline=(halo_color[0], halo_color[1], halo_color[2], int(235 * halo_strength)), width=5)
        _alpha_composite_rgb(frame_rgb, halo, cx - hcx, cy - hcx)

    nw = max(16, int(round(sprite.width * scale)))
    nh = max(16, int(round(sprite.height * scale)))
    im = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
    if abs(angle_deg) > 0.15:
        im = im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    if brightness < 0.99:
        arr = np.asarray(im, dtype=np.float32)
        arr[..., :3] *= brightness
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")
    _alpha_composite_rgb(frame_rgb, im, cx - im.width // 2, cy - im.height // 2)


def _draw_eq_bars(frame_rgb: np.ndarray, x0: int, y_mid: int, rms: float, color: Tuple[int, int, int], t: float) -> None:
    if rms < 0.03:
        return
    for b in range(4):
        phase = math.sin(t * 14.0 + b * 1.4) * 0.5 + 0.5
        bh = int(round(6 + (16 * rms + 8) * phase))
        bx = x0 + b * 8
        cv2.rectangle(frame_rgb, (bx, y_mid - bh), (bx + 4, y_mid + bh), color, -1)


def render_reaction_video(ep_dir: Path) -> Path:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    ep_id = str(ep["episode_id"])
    out_dir = ep_dir / "output"
    timeline_path = out_dir / "resolved_timeline.json"
    if not timeline_path.exists():
        raise FileNotFoundError(f"resolved_timeline.json not found: {timeline_path}. Run generate_vo.py first.")
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    mv_path = out_dir / "source_mv.mp4"
    audio_master = out_dir / f"{ep_id}_audio_master.wav"
    out_video = out_dir / f"{ep_id}_4x5_1080p.mp4"
    cache_dir = out_dir / "render_text_cache"

    bg_rel = str(ep.get("background_image", "assets/background/img034.jpg"))
    bg_path = ROOT_DIR / bg_rel
    tex_base, chrome_premul, chrome_inv_a = _build_studio_backdrop(bg_path, str(ep["track_display"]), cache_dir)
    mv_mask = _build_rounded_mask(MV_W, MV_H, radius=22)

    reaksa_sprites = load_character_sprites("reaksa")
    sitha_sprites = load_character_sprites("sitha")
    watermark = prepare_watermark(
        W, H,
        width=112,
        margin_x=34,
        margin_y=24,
        opacity=0.94,
        position="top-right",
        is_bgr=False,
        channel="404",
        circular=True,
        ring_width=3,
    )

    reaksa_rms = timeline["envelopes"]["reaksa_rms"]
    sitha_rms = timeline["envelopes"]["sitha_rms"]
    mv_rms = timeline["envelopes"]["mv_rms"]
    total_frames = int(timeline["total_frames"])
    segments = timeline["segments"]

    # Pre-render caption cards and rating card
    caption_cards: Dict[str, Image.Image] = {}
    rating_overlay: Optional[Image.Image] = None
    for s_idx, seg in enumerate(segments):
        if seg["type"] == "watch" and seg.get("banner_text"):
            caption_cards[f"banner_{s_idx}"] = _render_caption_card(seg["banner_text"], None, cache_dir, f"banner_{s_idx}")
        if seg.get("is_rating") and seg.get("rating_card"):
            rating_overlay = _render_rating_overlay(seg["rating_card"], cache_dir)
        for t_idx, turn in enumerate(seg["turns"]):
            ck = f"turn_{s_idx}_{t_idx}"
            caption_cards[ck] = _render_caption_card(turn["caption"], turn["speaker"], cache_dir, ck)

    # Pre-load MV segment visuals (decoded clip frames for watch, single frame for comment)
    seg_mv_frames: List[Any] = []
    for seg in segments:
        if seg["type"] == "watch":
            clip_frames: List[np.ndarray] = []
            for c in seg["clips"]:
                nf = max(1, int(round(c["duration"] * FPS)))
                clip_frames.extend(_decode_mv_clip_frames(mv_path, c["mv_start"], c["mv_end"], nf))
            seg_mv_frames.append(("watch", clip_frames))
        else:
            paused = _extract_mv_paused_frame(mv_path, seg["mv_frame_sec"])
            seg_mv_frames.append(("comment", paused))

    f_pill = _pil_font(17, bold=True)

    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_master),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart", "-shortest",
        str(out_video),
    ]
    print(f"[RENDER] Encoding {total_frames} frames ({total_frames / FPS:.1f}s) -> {out_video.name}")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    total_mv_dur = max(1.0, float(ep.get("mv_duration_sec", 238.9)))

    for f_idx in range(total_frames):
        t = f_idx / float(FPS)
        frame = _render_animated_bg_frame(tex_base, chrome_premul, chrome_inv_a, t)

        # Locate active segment
        seg_idx = len(segments) - 1
        for i, s in enumerate(segments):
            if s["start"] <= t < s["end"]:
                seg_idx = i
                break
        seg = segments[seg_idx]
        t_local = max(0.0, t - seg["start"])

        # 1. MV Stage
        kind, mv_data = seg_mv_frames[seg_idx]
        if kind == "watch":
            local_f = min(len(mv_data) - 1, int(round(t_local * FPS)))
            mv_frame = mv_data[local_f]
            # Estimate source MV timestamp for progress bar
            cur_mv_sec = seg["clips"][0]["mv_start"] + t_local
            for c in seg["clips"]:
                if c["local_start"] <= t_local <= c["local_end"]:
                    cur_mv_sec = c["mv_start"] + (t_local - c["local_start"])
                    break
        else:
            mv_frame = mv_data
            cur_mv_sec = seg["mv_frame_sec"]

        # Blend MV frame with rounded mask
        roi = frame[MV_Y0:MV_Y1, MV_X0:MV_X1].astype(np.float32)
        blended_mv = mv_frame.astype(np.float32) * mv_mask + roi * (1.0 - mv_mask)
        frame[MV_Y0:MV_Y1, MV_X0:MV_X1] = np.clip(blended_mv, 0, 255).astype(np.uint8)

        # Optional 404 Rating Card overlay on finale
        if seg.get("is_rating") and rating_overlay is not None:
            _alpha_composite_rgb(frame, rating_overlay, MV_X0, MV_Y0, opacity=min(1.0, t_local / 0.35))

        # Audio-reactive MV border & status HUD
        m_rms = mv_rms[f_idx] if f_idx < len(mv_rms) else 0.0
        border_col = REAKSA_COLOR if kind == "watch" else (245, 175, 45)
        border_boost = int(round(40 * m_rms)) if kind == "watch" else 0
        b_rgb = (
            min(255, border_col[0] + border_boost),
            min(255, border_col[1] + border_boost),
            min(255, border_col[2] + border_boost),
        )
        cv2.rectangle(frame, (MV_X0, MV_Y0), (MV_X1, MV_Y1), b_rgb, 3, cv2.LINE_AA)

        # Status badge inside MV top-left
        hud_im = Image.new("RGBA", (320, 40), (0, 0, 0, 0))
        hd = ImageDraw.Draw(hud_im)
        if kind == "watch":
            hd.rounded_rectangle([0, 0, 140, 34], radius=17, fill=(14, 16, 24, 215), outline=(255, 90, 31, 220), width=2)
            dot_a = 255 if int(t * 2) % 2 == 0 else 120
            hd.ellipse([12, 10, 24, 22], fill=(255, 65, 54, dot_a))
            hd.text((32, 7), "PLAYING", font=f_pill, fill=(255, 255, 255, 255))
        else:
            hd.rounded_rectangle([0, 0, 215, 34], radius=17, fill=(14, 16, 24, 225), outline=(245, 175, 45, 230), width=2)
            hd.text((14, 7), "PAUSED  |  404 TALK", font=f_pill, fill=(255, 218, 100, 255))
        _alpha_composite_rgb(frame, hud_im, MV_X0 + 14, MV_Y0 + 14)

        # Section badge inside MV top-right
        sec_lbl = str(seg.get("section_label", "")).upper()
        if sec_lbl:
            sb = Image.new("RGBA", (300, 36), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sb)
            tb = sd.textbbox((0, 0), sec_lbl, font=f_pill)
            sw_px = tb[2] - tb[0] + 28
            sd.rounded_rectangle([300 - sw_px, 0, 299, 32], radius=16, fill=(14, 16, 24, 205), outline=(255, 255, 255, 90), width=2)
            sd.text((300 - sw_px + 14, 7), sec_lbl, font=f_pill, fill=(235, 240, 250, 255))
            _alpha_composite_rgb(frame, sb, MV_X1 - 314, MV_Y0 + 14)

        # MV progress bar along bottom edge
        prog = float(np.clip(cur_mv_sec / total_mv_dur, 0.0, 1.0))
        bar_y0 = MV_Y1 - 7
        cv2.rectangle(frame, (MV_X0 + 18, bar_y0), (MV_X1 - 18, bar_y0 + 4), (40, 44, 58), -1)
        prog_x1 = MV_X0 + 18 + int(round((MV_W - 36) * prog))
        cv2.rectangle(frame, (MV_X0 + 18, bar_y0), (prog_x1, bar_y0 + 4), REAKSA_COLOR, -1)

        # 2. Active Speaker, Emotions & Caption Strip
        active_turn = None
        active_t_idx = -1
        for t_idx, turn in enumerate(seg["turns"]):
            if turn["start"] <= t <= turn["end"]:
                active_turn = turn
                active_t_idx = t_idx
                break

        r_expr, s_expr = "normal", "normal"
        if kind == "watch":
            r_expr, s_expr = "happy", "happy"
            for cue in seg.get("emotion_cues", []):
                if t_local >= float(cue.get("at_sec", 0.0)):
                    r_expr = str(cue.get("reaksa", r_expr))
                    s_expr = str(cue.get("sitha", s_expr))

        if active_turn is not None:
            if active_turn["speaker"] == "reaksa":
                r_expr = str(active_turn.get("emotion", r_expr))
                s_expr = str(active_turn.get("react_emotion", s_expr))
            else:
                s_expr = str(active_turn.get("emotion", s_expr))
                r_expr = str(active_turn.get("react_emotion", r_expr))
            cap_card = caption_cards.get(f"turn_{seg_idx}_{active_t_idx}")
        else:
            cap_card = caption_cards.get(f"banner_{seg_idx}")

        if cap_card is not None:
            _alpha_composite_rgb(frame, cap_card, (W - cap_card.width) // 2, 794 - cap_card.height // 2)

        # 3. Dual-Host Animated Sprites
        r_rms = reaksa_rms[f_idx] if f_idx < len(reaksa_rms) else 0.0
        s_rms = sitha_rms[f_idx] if f_idx < len(sitha_rms) else 0.0
        r_speaking = active_turn is not None and active_turn["speaker"] == "reaksa"
        s_speaking = active_turn is not None and active_turn["speaker"] == "sitha"

        # Idle breath + beat nod + speech bounce
        r_bob = int(round(4.0 * math.sin(t * 2.4) + (6.0 * m_rms if kind == "watch" else 0.0) - (8.0 * r_rms if r_speaking else 0.0)))
        s_bob = int(round(4.0 * math.sin(t * 2.4 + 1.2) + (6.0 * m_rms if kind == "watch" else 0.0) - (8.0 * s_rms if s_speaking else 0.0)))

        r_scale = 0.72 + (0.03 + 0.04 * r_rms if r_speaking else 0.0)
        s_scale = 0.72 + (0.03 + 0.04 * s_rms if s_speaking else 0.0)
        r_angle = (3.2 * math.sin(t * 9.5) * min(1.0, r_rms * 1.4)) if r_speaking else (1.4 * math.sin(t * 5.5) * m_rms if kind == "watch" else 0.0)
        s_angle = (-3.2 * math.sin(t * 9.5) * min(1.0, s_rms * 1.4)) if s_speaking else (-1.4 * math.sin(t * 5.5) * m_rms if kind == "watch" else 0.0)

        r_bright = 1.0 if (r_speaking or not s_speaking) else 0.85
        s_bright = 1.0 if (s_speaking or not r_speaking) else 0.85

        _draw_host_sprite(
            frame,
            reaksa_sprites.get(r_expr, reaksa_sprites["normal"]),
            cx=275,
            cy=1058 + r_bob,
            scale=r_scale,
            angle_deg=r_angle,
            halo_color=REAKSA_COLOR,
            halo_strength=min(1.0, 0.35 + r_rms * 0.9) if r_speaking else 0.10,
            brightness=r_bright,
        )
        _draw_host_sprite(
            frame,
            sitha_sprites.get(s_expr, sitha_sprites["normal"]),
            cx=805,
            cy=1058 + s_bob,
            scale=s_scale,
            angle_deg=s_angle,
            halo_color=SITHA_COLOR,
            halo_strength=min(1.0, 0.35 + s_rms * 0.9) if s_speaking else 0.10,
            brightness=s_bright,
        )

        # Soundwave EQ bars beside active host nameplate
        if r_speaking:
            _draw_eq_bars(frame, 424, 1286, r_rms, REAKSA_COLOR, t)
        if s_speaking:
            _draw_eq_bars(frame, 952, 1286, s_rms, SITHA_COLOR, t)

        # 4. Circular 404 Watermark on Top-Right
        apply_watermark(frame, watermark)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg render failed for {ep_id}")

    print(f"[VIDEO DONE] Saved 4:5 1080p master -> {out_video}")
    return out_video

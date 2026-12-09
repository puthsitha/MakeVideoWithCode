"""
Shared Channel Watermark Overlay Helper
Location: tools/watermark.py

Loads the channel's transparent PNG logo once (`personal/my_experience_logo.png`
or `tech/tech_time_transparent.png`), pre-scales it with a subtle drop shadow
for contrast on both light and dark scenes, and composites it fast in-place onto
either RGB24 (Reels) or BGR24 (YouTube) NumPy video frames.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parents[1]
PERSONAL_WATERMARK_PATH = ROOT_DIR / "assets" / "logos" / "personal" / "my_experience_logo.png"
TECH_WATERMARK_PATH = ROOT_DIR / "assets" / "logos" / "tech" / "tech_time_transparent.png"
CHANNEL_404_WATERMARK_PATH = ROOT_DIR / "assets" / "logos" / "reaction" / "404_channel_profile.jpg"
DEFAULT_WATERMARK_PATH = PERSONAL_WATERMARK_PATH


@dataclass(frozen=True)
class PreparedWatermark:
    color_premul: np.ndarray  # float32 (H, W, 3), already RGB or BGR matching target frame
    inv_alpha: np.ndarray     # float32 (H, W, 1), equal to (1.0 - alpha)
    width: int
    height: int
    x0: int
    y0: int


def _resolve_logo_path(channel: str, logo_path: Optional[Path]) -> Path:
    if logo_path is not None:
        return logo_path
    ch = channel.lower()
    if ch == "tech":
        candidates = [
            TECH_WATERMARK_PATH,
            ROOT_DIR / "assets" / "logos" / "tech" / "tech_time_watermark.png",
        ]
    elif ch in ("404", "404_channel", "reaction"):
        candidates = [
            CHANNEL_404_WATERMARK_PATH,
            ROOT_DIR / "assets" / "logos" / "reaction" / "404_channel_profile.png",
        ]
    else:
        candidates = [
            PERSONAL_WATERMARK_PATH,
            ROOT_DIR / "assets" / "logos" / "my_experience_logo.png",
        ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def prepare_watermark(
    frame_w: int,
    frame_h: int,
    *,
    width: Optional[int] = None,
    margin_x: Optional[int] = None,
    margin_y: Optional[int] = None,
    opacity: float = 0.72,
    position: str = "top-right",
    is_bgr: bool = False,
    channel: str = "personal",
    logo_path: Optional[Path] = None,
    circular: Optional[bool] = None,
    circle_inset: float = 0.055,
    ring_color: Tuple[int, int, int, int] = (255, 255, 255, 235),
    ring_width: int = 3,
) -> Optional[PreparedWatermark]:
    """Prepare a pre-multiplied watermark layer for fast per-frame compositing."""
    resolved = _resolve_logo_path(channel, logo_path)
    if not resolved.exists():
        print(f"[WARN] Watermark logo not found: {resolved}")
        return None

    is_404 = channel.lower() in ("404", "404_channel", "reaction")
    use_circular = is_404 if circular is None else circular

    is_vertical = frame_h > frame_w
    target_w = width if width is not None else (116 if is_vertical else 128)
    mx = margin_x if margin_x is not None else (36 if is_vertical else 44)
    my = margin_y if margin_y is not None else (46 if is_vertical else 36)

    im = Image.open(resolved).convert("RGBA")
    if use_circular:
        side = min(im.width, im.height)
        inset = int(round(side * float(np.clip(circle_inset, 0.0, 0.25))))
        x_crop = (im.width - side) // 2 + inset
        y_crop = (im.height - side) // 2 + inset
        crop_side = max(8, side - inset * 2)
        im = im.crop((x_crop, y_crop, x_crop + crop_side, y_crop + crop_side))
        im = im.resize((target_w, target_w), Image.Resampling.LANCZOS)
        target_h = target_w

        ss = 4
        mask_hi = Image.new("L", (target_w * ss, target_h * ss), 0)
        mdraw = ImageDraw.Draw(mask_hi)
        mdraw.ellipse([0, 0, target_w * ss - 1, target_h * ss - 1], fill=255)
        mask = mask_hi.resize((target_w, target_h), Image.Resampling.LANCZOS)
        im.putalpha(mask)

        if ring_width > 0 and ring_color[3] > 0:
            ring_hi = Image.new("RGBA", (target_w * ss, target_h * ss), (0, 0, 0, 0))
            rdraw = ImageDraw.Draw(ring_hi)
            rw_hi = max(1, ring_width * ss)
            rdraw.ellipse(
                [rw_hi // 2, rw_hi // 2, target_w * ss - 1 - rw_hi // 2, target_h * ss - 1 - rw_hi // 2],
                outline=ring_color,
                width=rw_hi,
            )
            ring = ring_hi.resize((target_w, target_h), Image.Resampling.LANCZOS)
            im = Image.alpha_composite(im, ring)
    else:
        scale = target_w / float(im.width)
        target_h = max(1, int(round(im.height * scale)))
        im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Subtle soft drop shadow so logo remains legible on bright pastel or white scenes
    pad = 8
    canvas = Image.new("RGBA", (target_w + pad * 2, target_h + pad * 2), (0, 0, 0, 0))
    alpha_ch = im.getchannel("A")
    shadow_alpha = alpha_ch.point(lambda p: int(p * 0.42))
    shadow = Image.new("RGBA", im.size, (12, 16, 24, 0))
    shadow.putalpha(shadow_alpha)
    shadow_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow_layer.paste(shadow, (pad + 2, pad + 3))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=3.0))
    canvas.alpha_composite(shadow_layer)
    canvas.alpha_composite(im, (pad, pad))

    arr = np.asarray(canvas, dtype=np.float32)
    rgb = arr[..., :3]
    if is_bgr:
        rgb = rgb[..., ::-1].copy()
    alpha = (arr[..., 3:4] / 255.0) * float(np.clip(opacity, 0.0, 1.0))

    ch, cw = arr.shape[:2]
    if position == "bottom-right":
        x0 = frame_w - mx - cw + pad
        y0 = frame_h - my - ch + pad
    elif position == "bottom-left":
        x0 = mx - pad
        y0 = frame_h - my - ch + pad
    elif position == "top-left":
        x0 = mx - pad
        y0 = my - pad
    else:  # "top-right" (default)
        x0 = frame_w - mx - cw + pad
        y0 = my - pad

    try:
        rel_disp = resolved.relative_to(ROOT_DIR)
    except ValueError:
        rel_disp = resolved
    print(f"[WATERMARK] Loaded {rel_disp} ({target_w}x{target_h}, pos={position}, opacity={opacity})")

    return PreparedWatermark(
        color_premul=rgb * alpha,
        inv_alpha=1.0 - alpha,
        width=cw,
        height=ch,
        x0=x0,
        y0=y0,
    )


def apply_watermark(frame: np.ndarray, wm: Optional[PreparedWatermark]) -> np.ndarray:
    """Composite a PreparedWatermark in-place onto an HxWx3 uint8 frame."""
    if wm is None:
        return frame
    fh, fw = frame.shape[:2]
    fx0 = max(0, wm.x0)
    fy0 = max(0, wm.y0)
    fx1 = min(fw, wm.x0 + wm.width)
    fy1 = min(fh, wm.y0 + wm.height)
    if fx1 <= fx0 or fy1 <= fy0:
        return frame

    wx0, wy0 = fx0 - wm.x0, fy0 - wm.y0
    wx1, wy1 = wx0 + (fx1 - fx0), wy0 + (fy1 - fy0)
    dst = frame[fy0:fy1, fx0:fx1].astype(np.float32)
    blended = wm.color_premul[wy0:wy1, wx0:wx1] + dst * wm.inv_alpha[wy0:wy1, wx0:wx1]
    frame[fy0:fy1, fx0:fx1] = np.clip(blended, 0, 255).astype(np.uint8)
    return frame

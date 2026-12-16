"""
High-CTR Vertical 9:16 Reels Thumbnail / Cover Generator for Season 2 (1080x1920)
- Keeps all primary text, badges & logos strictly inside the center 4:5 / 1:1 grid-crop safe zone
  (X: 84..996, Y: 340..1540)
- Always displays `2027` stamp + corner-only brackets on showcase card + top-right watermark
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from PIL import Image, ImageDraw

from .reel_engine import load_logo, render_khmer_png
from .themes import H, W, ReelTheme, build_background

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark


def generate_reel_thumbnail(episode: Dict[str, Any], theme: ReelTheme, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "text_cache"
    bg = build_background(theme).copy()

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)
    spot = np.exp(-((nx - 0.5) ** 2 / 0.28 + (ny - 0.48) ** 2 / 0.18))
    if theme.is_dark:
        accent_vec = np.array(theme.accent, dtype=np.float32)[None, None, :]
        bg = np.clip(bg.astype(np.float32) + accent_vec * spot[..., None] * 0.24, 0, 255).astype(np.uint8)

    canvas = Image.fromarray(bg, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    ep_num = int(episode["ep_num"])
    ep_badge = f"TECH REELS • EP {ep_num:02d}"
    year_badge = "2027"

    ep_im = render_khmer_png(ep_badge, 28, 520, theme.pill_text_hex, cache_dir, "center", 0, "Battambang-Black")
    yr_im = render_khmer_png(year_badge, 28, 180, "#FFFFFF" if theme.is_dark else "#141619", cache_dir, "center", 0, "Battambang-Black")

    ew, eh = ep_im.width + 44, ep_im.height + 20
    yw, yh = yr_im.width + 44, eh
    total_top_w = ew + 20 + yw
    tx0 = (W - total_top_w) // 2
    ty0 = 368

    draw.rounded_rectangle([tx0, ty0, tx0 + ew, ty0 + eh], radius=eh // 2, fill=theme.pill_bg + (255,), outline=theme.accent + (255,), width=3)
    canvas.alpha_composite(ep_im, (tx0 + (ew - ep_im.width) // 2, ty0 + (eh - ep_im.height) // 2))

    yx0 = tx0 + ew + 20
    yr_fill = theme.accent if theme.is_dark else (255, 224, 52)
    draw.rounded_rectangle([yx0, ty0, yx0 + yw, ty0 + yh], radius=yh // 2, fill=yr_fill + (255,), outline=theme.card_border + (255,), width=3)
    canvas.alpha_composite(yr_im, (yx0 + (yw - yr_im.width) // 2, ty0 + (yh - yr_im.height) // 2))

    # Central Showcase Card with corner-only targeting brackets (NO double border)
    cx0, cy0, cx1, cy1 = 86, 486, W - 86, 1404
    cw = cx1 - cx0
    draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=16, fill=theme.card_bg + (252,), outline=None)
    br = 46
    cb = theme.accent + (255,)
    draw.line([(cx0 + 2, cy0 + br), (cx0 + 2, cy0 + 2), (cx0 + br, cy0 + 2)], fill=cb, width=7)
    draw.line([(cx1 - br, cy0 + 2), (cx1 - 2, cy0 + 2), (cx1 - 2, cy0 + br)], fill=cb, width=7)
    draw.line([(cx0 + 2, cy1 - br), (cx0 + 2, cy1 - 2), (cx0 + br, cy1 - 2)], fill=cb, width=7)
    draw.line([(cx1 - br, cy1 - 2), (cx1 - 2, cy1 - 2), (cx1 - 2, cy1 - br)], fill=cb, width=7)

    thumb_kicker = str(episode["thumb_kicker"])
    thumb_title = str(episode["thumb_title"])
    thumb_sub = str(episode["thumb_sub"])
    sh_flag = 1 if theme.is_dark else 0

    k_im = render_khmer_png(thumb_kicker, 38, cw - 72, theme.accent_hex, cache_dir, "center", sh_flag, "Battambang-Black")
    t_im = render_khmer_png(thumb_title, 66, cw - 72, theme.text_primary_hex, cache_dir, "center", sh_flag, "Battambang-Black")
    if t_im.height > 310:
        sc = 310.0 / t_im.height
        t_im = t_im.resize((max(1, int(t_im.width * sc)), 310), Image.Resampling.LANCZOS)
    s_im = render_khmer_png(thumb_sub, 32, cw - 84, theme.text_secondary_hex, cache_dir, "center", 0, "Battambang-Bold")

    cur_y = cy0 + 54
    canvas.alpha_composite(k_im, (cx0 + (cw - k_im.width) // 2, cur_y))
    cur_y += k_im.height + 22
    draw.rounded_rectangle([W // 2 - 120, cur_y, W // 2 + 120, cur_y + 8], radius=4, fill=theme.accent2 + (255,))
    cur_y += 28
    canvas.alpha_composite(t_im, (cx0 + (cw - t_im.width) // 2, cur_y))
    cur_y += t_im.height + 26

    vis_y0 = max(cur_y + 10, cy1 - 300)
    vis_y1 = cy1 - 108
    draw.rounded_rectangle([cx0 + 44, vis_y0, cx1 - 44, vis_y1], radius=24, fill=theme.card_bg_done + (255,), outline=theme.card_border + (230,), width=3)

    logos: List[str] = list(episode.get("logos", []))
    if logos:
        loaded = [im for ln in logos[:4] if (im := load_logo(ln, 92)) is not None]
        if loaded:
            gap_l = 34
            tot_w = sum(im.width for im in loaded) + gap_l * (len(loaded) - 1)
            lx = cx0 + (cw - tot_w) // 2
            vis_mid_y = (vis_y0 + vis_y1) // 2
            for im in loaded:
                canvas.alpha_composite(im, (lx, vis_mid_y - im.height // 2))
                lx += im.width + gap_l

    canvas.alpha_composite(s_im, (cx0 + (cw - s_im.width) // 2, cy1 - 78))

    out_rgb = np.array(canvas.convert("RGB"), dtype=np.uint8)
    wm = prepare_watermark(W, H, is_bgr=False, channel="tech")
    apply_watermark(out_rgb, wm)

    out_p = out_dir / "thumbnail_1080x1920.png"
    Image.fromarray(out_rgb).save(out_p, optimize=True)
    kb = out_p.stat().st_size / 1024.0
    print(f"[THUMB DONE] {episode['topic_id']} -> {out_p.name} ({kb:.1f} KB)")
    return out_p

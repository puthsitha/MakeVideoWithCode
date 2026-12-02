"""
High-CTR Vertical 9:16 Reels Thumbnail / Cover Generator (1080x1920)
- Keeps all primary headline, logos, and badges strictly inside the center 4:5 / 1:1 grid-crop
  safe zone (X: 84..996, Y: 340..1540) so covers look bold both in full 9:16 Reels & profile grid!
- Always displays year `2027` on the year badge.
- Distinct themed artwork matching each Tech Season 1 episode.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np
from PIL import Image, ImageDraw

from reel_engine import load_logo, paste_rgba_np, render_khmer_png
from themes import H, W, ReelTheme, build_background, draw_stickman_badge


def generate_reel_thumbnail(episode: Dict[str, Any], theme: ReelTheme, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "text_cache"
    bg = build_background(theme).copy()

    # Dramatic center spotlight radial boost for high-CTR Reels cover pop
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = xx / float(W), yy / float(H)
    spot = np.exp(-((nx - 0.5) ** 2 / 0.28 + (ny - 0.48) ** 2 / 0.18))
    if theme.is_dark:
        accent_vec = np.array(theme.accent, dtype=np.float32)[None, None, :]
        bg = np.clip(bg.astype(np.float32) + accent_vec * spot[..., None] * 0.24, 0, 255).astype(np.uint8)

    # Outer accent frame inside 9:16 margin
    canvas = Image.fromarray(bg, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Top-center safe band (Y = 360, safe for 4:5 Instagram/TikTok/Shorts cover grid!)
    ep_num = int(episode["ep_num"])
    ep_badge = f"TECH REELS • EP {ep_num:02d}"
    year_badge = "2027"

    # Left pill: EP badge | Right pill: 2027 badge
    ep_im = render_khmer_png(ep_badge, 28, 520, theme.pill_text_hex, cache_dir, "center", 0, "Battambang-Black")
    yr_im = render_khmer_png(year_badge, 28, 180, "#FFFFFF" if theme.is_dark else "#141619", cache_dir, "center", 0, "Battambang-Black")

    ew = ep_im.width + 44
    eh = ep_im.height + 20
    yw = yr_im.width + 44
    yh = eh
    total_top_w = ew + 20 + yw
    tx0 = (W - total_top_w) // 2
    ty0 = 368

    # Draw opaque badges (never semi-transparent fill over text!)
    draw.rounded_rectangle([tx0, ty0, tx0 + ew, ty0 + eh], radius=eh // 2, fill=theme.pill_bg + (255,), outline=theme.accent + (255,), width=3)
    canvas.alpha_composite(ep_im, (tx0 + (ew - ep_im.width) // 2, ty0 + (eh - ep_im.height) // 2))

    yx0 = tx0 + ew + 20
    yr_fill = theme.accent if theme.is_dark else (255, 242, 0)
    draw.rounded_rectangle([yx0, ty0, yx0 + yw, ty0 + yh], radius=yh // 2, fill=yr_fill + (255,), outline=theme.card_border + (255,), width=3)
    canvas.alpha_composite(yr_im, (yx0 + (yw - yr_im.width) // 2, ty0 + (yh - yr_im.height) // 2))

    # Central Showcase Card (Y: 486..1404 — tight & punchy inside 4:5 & 1:1 grid crop!)
    cx0, cy0, cx1, cy1 = 86, 486, W - 86, 1404
    cw, ch = cx1 - cx0, cy1 - cy0
    if theme.card_style == "comic":
        draw.rounded_rectangle([cx0 + 14, cy0 + 14, cx1 + 14, cy1 + 14], radius=34, fill=(18, 18, 22, 255))
        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=34, fill=theme.card_bg + (255,), outline=(18, 18, 22, 255), width=6)
    elif theme.card_style == "vox":
        draw.rounded_rectangle([cx0 + 10, cy0 + 12, cx1 + 10, cy1 + 12], radius=28, fill=(188, 182, 170, 235))
        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=28, fill=theme.card_bg + (255,), outline=(20, 22, 25, 255), width=5)
        draw.rectangle([cx0 + 40, cy0 + 6, cx1 - 40, cy0 + 22], fill=(255, 242, 0, 255))
    else:
        sh = (0, 0, 0, 150) if theme.is_dark else (180, 172, 158, 165)
        draw.rounded_rectangle([cx0 + 8, cy0 + 12, cx1 + 8, cy1 + 12], radius=34, fill=sh)
        draw.rounded_rectangle([cx0, cy0, cx1, cy1], radius=34, fill=theme.card_bg + (252,), outline=theme.accent + (255,), width=5)

    # Kicker / Big English Hook Tag inside card
    thumb_kicker = str(episode["thumb_kicker"])
    thumb_title = str(episode["thumb_title"])
    thumb_sub = str(episode["thumb_sub"])
    sh_flag = 1 if theme.is_dark else 0

    k_im = render_khmer_png(thumb_kicker, 40, cw - 72, theme.accent_hex, cache_dir, "center", sh_flag, "Battambang-Black")
    t_im = render_khmer_png(thumb_title, 70, cw - 72, theme.text_primary_hex, cache_dir, "center", sh_flag, "Battambang-Black")
    if t_im.height > 310:
        sc = 310.0 / t_im.height
        t_im = t_im.resize((max(1, int(t_im.width * sc)), 310), Image.Resampling.LANCZOS)

    s_im = render_khmer_png(thumb_sub, 34, cw - 84, theme.text_secondary_hex, cache_dir, "center", 0, "Battambang-Bold")

    cur_y = cy0 + 54
    canvas.alpha_composite(k_im, (cx0 + (cw - k_im.width) // 2, cur_y))
    cur_y += k_im.height + 24

    # Accent divider line
    draw.rounded_rectangle([W // 2 - 120, cur_y, W // 2 + 120, cur_y + 8], radius=4, fill=theme.accent2 + (255,))
    cur_y += 28

    canvas.alpha_composite(t_im, (cx0 + (cw - t_im.width) // 2, cur_y))
    cur_y += t_im.height + 26

    # Visual centerpiece box inside bottom half of cover card
    vis_y0 = max(cur_y + 10, cy1 - 310)
    vis_y1 = cy1 - 110
    draw.rounded_rectangle(
        [cx0 + 44, vis_y0, cx1 - 44, vis_y1],
        radius=24,
        fill=theme.card_bg_done + (255,),
        outline=theme.card_border + (230,),
        width=3,
    )

    motif = str(episode.get("motif", "logos"))
    logos: List[str] = list(episode.get("logos", []))
    vis_mid_y = (vis_y0 + vis_y1) // 2

    if motif in ("stickman", "doc_stickman", "mannequin3d"):
        style = "mannequin3d" if motif == "mannequin3d" else ("doc" if motif == "doc_stickman" else "sketch")
        c1 = (232, 224, 248) if style == "mannequin3d" else (theme.accent if theme.is_dark else theme.card_border)
        draw_stickman_badge(canvas, cx0 + 185, vis_mid_y + 6, 1.15, c1, 0.8, pose="shock", style=style)
        # Logos next to mascot
        lx = cx0 + 340
        for lname in logos[:4]:
            lim = load_logo(lname, 88)
            if lim is not None:
                canvas.alpha_composite(lim, (lx, vis_mid_y - lim.height // 2))
                lx += lim.width + 26
    else:
        # Crisp centered official tech logos showcase
        loaded = [load_logo(ln, 96) for ln in logos[:5]]
        loaded = [im for im in loaded if im is not None]
        if loaded:
            gap = 34
            tw = sum(im.width for im in loaded) + gap * (len(loaded) - 1)
            lx = (W - tw) // 2
            for im in loaded:
                canvas.alpha_composite(im, (lx, vis_mid_y - im.height // 2))
                lx += im.width + gap

    # Bottom subtitle pill inside cover card
    canvas.alpha_composite(s_im, (cx0 + (cw - s_im.width) // 2, vis_y1 + 26))

    # Footer micro-banner below cover card (still inside 9:16 safe visual zone)
    foot_im = render_khmer_png(
        "SAVE ទុកមើល • SEASON 1 MOBILE DEV REELS",
        24,
        W - 180,
        theme.text_muted_hex,
        cache_dir,
        "center",
        0,
        "Battambang-Bold",
    )
    canvas.alpha_composite(foot_im, ((W - foot_im.width) // 2, cy1 + 36))

    out_p = out_dir / "thumbnail_reel.png"
    canvas.convert("RGB").save(out_p, quality=96)
    print(f"[THUMB DONE] {episode['topic_id']} -> {out_p.name} ({W}x{H})")
    return out_p

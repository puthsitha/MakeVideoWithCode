"""
404 Channel Singer History Thumbnail Generator (YouTube 16:9 & Reels 4:5)
Location: 404_channel/singer_history/_core/history_thumbnail.py

Reuses Universe 404 styling helpers from reaction_thumbnail.py & history_engine.py
to build crisp, uncluttered documentary thumbnails with assets/background/,
an archival artist portrait card (with golden ribbon fallback), and Alex & Sitha hosts.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
REACTION_CORE = CHANNEL_DIR / "reaction" / "_core"
TOP10_CORE = CHANNEL_DIR / "top10" / "_core"
for p in (CHANNEL_DIR, CORE_DIR, REACTION_CORE, TOP10_CORE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from character_sprites import load_character_sprites
from reaction_engine import ROOT_DIR, render_khmer_flex
from reaction_thumbnail import (
    _add_sticker_outline,
    _draw_host_bust,
    _load_bg_cover,
    _render_outlined_text_pil,
)
from top10_engine import _build_vinyl_disc


def _load_rounded_portrait(img_path: Optional[Path], w: int, h: int, radius: int = 24) -> Optional[Image.Image]:
    if img_path is None or not img_path.exists():
        return None
    bgr = cv2.imread(str(img_path))
    if bgr is None:
        return None
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sh, sw = rgb.shape[:2]
    sc = max(w / float(sw), h / float(sh))
    nw, nh = int(round(sw * sc)), int(round(sh * sc))
    res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0 = (nw - w) // 2
    y0 = int(round((nh - h) * 0.06))
    crop = res[y0 : y0 + h, x0 : x0 + w]
    im = Image.fromarray(crop, mode="RGB").convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    im.putalpha(mask)
    return im


def _load_emblem_rgba(
    logo_path: Optional[Path],
    target_h: int,
    tint_rgb: Tuple[int, int, int] = (255, 246, 224),
    glow_rgb: Tuple[int, int, int] = (255, 196, 62),
) -> Optional[Image.Image]:
    """Key out black background from monochrome artist logo and add respectful golden glow + shadow."""
    if logo_path is None or not logo_path.exists():
        return None
    src = Image.open(str(logo_path)).convert("RGB")
    arr = np.asarray(src, dtype=np.float32)
    max_rgb = np.max(arr, axis=2)
    alpha = np.clip((max_rgb - 28.0) / 185.0, 0.0, 1.0)
    a_u8 = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)

    ys, xs = np.where(a_u8 > 20)
    if len(xs) == 0 or len(ys) == 0:
        return None
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    a_crop = a_u8[y0:y1, x0:x1]

    cw, ch = x1 - x0, y1 - y0
    sc = target_h / float(max(1, ch))
    nw, nh = max(8, int(round(cw * sc))), max(8, int(round(target_h)))
    a_rs = Image.fromarray(a_crop, mode="L").resize((nw, nh), Image.Resampling.LANCZOS)

    pad = 18
    canvas_w, canvas_h = nw + pad * 2, nh + pad * 2

    # Crisp tinted glyph
    glyph = Image.new("RGBA", (nw, nh), (tint_rgb[0], tint_rgb[1], tint_rgb[2], 255))
    glyph.putalpha(a_rs)

    # Dark drop shadow for high legibility against bright or dark textures
    sh_alpha = a_rs.point(lambda p: int(p * 0.72))
    shadow_layer = Image.new("RGBA", (nw, nh), (8, 10, 16, 255))
    shadow_layer.putalpha(sh_alpha)
    sh_pad = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    sh_pad.alpha_composite(shadow_layer, (pad + 2, pad + 4))
    sh_pad = sh_pad.filter(ImageFilter.GaussianBlur(radius=4))

    # Respectful warm golden memorial halo
    gl_alpha = a_rs.point(lambda p: int(p * 0.68))
    glow_layer = Image.new("RGBA", (nw, nh), (glow_rgb[0], glow_rgb[1], glow_rgb[2], 255))
    glow_layer.putalpha(gl_alpha)
    gl_pad = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    gl_pad.alpha_composite(glow_layer, (pad, pad))
    gl_pad = gl_pad.filter(ImageFilter.GaussianBlur(radius=8))

    out = Image.alpha_composite(gl_pad, sh_pad)
    out.alpha_composite(glyph, (pad, pad))
    return out


def generate_history_thumbnails(ep_dir: Path) -> Dict[str, Path]:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "thumb_text_cache"

    reaksa = load_character_sprites("reaksa")
    sitha = load_character_sprites("sitha")

    bg_left_path = ROOT_DIR / str(ep.get("thumb_bg_left", "assets/background/img022.jpg"))
    bg_right_path = ROOT_DIR / str(ep.get("thumb_bg_right", "assets/background/img034.jpg"))
    bg_reel_path = ROOT_DIR / str(ep.get("thumb_bg_reel", "assets/background/img023.jpg"))

    # Find best fetched artist portrait still for thumbnail focal piece
    portrait_path: Optional[Path] = None
    for cand in (
        ep_dir / "media" / "cover_portrait.png",
        ep_dir / "media" / "03_era_breakout" / "evidence_01.png",
        ep_dir / "media" / "05_era_legacy" / "evidence_01.png",
    ):
        if cand.exists():
            portrait_path = cand
            break

    logo_path: Optional[Path] = None
    logo_rel = ep.get("artist_logo")
    if logo_rel:
        cand_logo = ep_dir / str(logo_rel)
        if cand_logo.exists():
            logo_path = cand_logo
    elif (ep_dir / "media" / "artist_logo.png").exists():
        logo_path = ep_dir / "media" / "artist_logo.png"

    top_banner = str(ep.get("thumb_artist_line", "404 SINGER HISTORY"))
    subject_en = str(ep.get("cover_artist_en", "RUTHKO"))
    lifespan_en = str(ep.get("thumb_lifespan_en", "1999 - 2025"))
    hook_km = str(ep.get("thumb_hook_km", "រឿងរ៉ាវពិត RUTHKO - ពីបាត់ដំបងដល់ Coach រ៉េបខ្មែរ!"))
    mono = str(ep.get("cover_monogram", "RK")).upper()

    # ==================== 1. YOUTUBE 16:9 THUMBNAIL (1280x720) ====================
    W16, H16 = 1280, 720
    split_x = 576
    left_panel = _load_bg_cover(bg_left_path, split_x, H16, tint_rgb=(218, 178, 172), strength=0.44)
    right_panel = _load_bg_cover(bg_right_path, W16 - split_x, H16, tint_rgb=(22, 24, 34), strength=0.72)

    yt = Image.new("RGBA", (W16, H16), (18, 20, 28, 255))
    yt.alpha_composite(left_panel, (0, 0))
    yt.alpha_composite(right_panel, (split_x, 0))

    ghost_404 = _render_outlined_text_pil("404", 210, fill=(22, 72, 68, 95), outline_px=1, outline_rgba=(0, 0, 0, 0))
    yt.alpha_composite(ghost_404, (18, 160))

    yd = ImageDraw.Draw(yt)
    yd.rectangle([split_x - 3, 0, split_x + 3, H16], fill=(255, 255, 255, 240))

    logo_404 = _render_outlined_text_pil("404", 74, fill=(255, 255, 255, 255), outline_px=5, outline_rgba=(20, 22, 32, 240))
    yt.alpha_composite(logo_404, (24, 16))

    _draw_host_bust(yt, reaksa["sad"], cx=164, bottom_y=692, head_size=262, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(yt, sitha["cool"], cx=398, bottom_y=692, head_size=262, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    hosts_im = _render_outlined_text_pil("ALEX & SITHA", 40, fill=(255, 118, 24, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(hosts_im, ((split_x - hosts_im.width) // 2, 616))

    rw = W16 - split_x
    bn_im = _render_outlined_text_pil(top_banner, 30, fill=(255, 148, 36, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(bn_im, (split_x + (rw - bn_im.width) // 2, 24))

    subj_sz = 82 if len(subject_en) >= 8 else 96
    subj_im = _render_outlined_text_pil(subject_en, subj_sz, fill=(255, 212, 55, 255), outline_px=8, outline_rgba=(20, 20, 28, 255))
    yt.alpha_composite(subj_im, (split_x + 36, 92))

    yr_im = _render_outlined_text_pil(lifespan_en, 44, fill=(255, 255, 255, 255), outline_px=6, outline_rgba=(18, 22, 32, 255))
    yt.alpha_composite(yr_im, (split_x + 42, 200))

    yt_port = _load_rounded_portrait(portrait_path, 290, 250, radius=24)
    if yt_port is not None:
        px, py = split_x + rw - 324, 210
        yd.rounded_rectangle([px - 5, py - 5, px + 295, py + 255], radius=26, fill=(10, 12, 18, 230), outline=(255, 204, 72, 255), width=5)
        yt.alpha_composite(yt_port, (px, py))
    else:
        vinyl = _build_vinyl_disc(mono, (255, 198, 48), is_champion=True, size=248)
        yt.alpha_composite(vinyl, (split_x + rw - 300, 212))

    # RuthKo identity crest cleanly between 1999 - 2025 and LEGACY, left of Coach RuthKo portrait
    yt_emblem = _load_emblem_rgba(logo_path, target_h=142)
    if yt_emblem is not None:
        ex_c = split_x + 178
        yt.alpha_composite(yt_emblem, (ex_c - yt_emblem.width // 2, 266))
        trib_im = _render_outlined_text_pil("LEGACY", 34, fill=(255, 118, 28, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
        yt.alpha_composite(trib_im, (ex_c - trib_im.width // 2, 424))
    else:
        trib_im = _render_outlined_text_pil("LEGACY", 44, fill=(255, 118, 28, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
        yt.alpha_composite(trib_im, (split_x + 42, 310))

    hk_raw = render_khmer_flex(hook_km, cache_dir, "yt_hist_hook", font_size=46, max_width=640, hex_color="FF6214", align="center", shadow=0, font_name="Battambang-Black")
    hk_stk = _add_sticker_outline(hk_raw, outline_px=8, outline_rgba=(255, 255, 255, 255), shadow=True)
    yt.alpha_composite(hk_stk, (split_x + (rw - hk_stk.width) // 2, 504))

    yt_path = out_dir / "thumbnail_youtube_16x9.png"
    yt.convert("RGB").save(str(yt_path), quality=95)

    # ==================== 2. REELS / SHORTS 4:5 THUMBNAIL (1080x1350) ====================
    WR, HR = 1080, 1350
    reel = _load_bg_cover(bg_reel_path, WR, HR, tint_rgb=(20, 22, 32), strength=0.68)
    rd = ImageDraw.Draw(reel)

    r_logo = _render_outlined_text_pil("404 HISTORY", 50, fill=(255, 255, 255, 255), outline_px=6, outline_rgba=(255, 108, 32, 255))
    reel.alpha_composite(r_logo, (40, 34))

    rl_emblem = _load_emblem_rgba(logo_path, target_h=102)
    if rl_emblem is not None:
        reel.alpha_composite(rl_emblem, ((WR - rl_emblem.width) // 2, 16))

    r_yr = _render_outlined_text_pil(lifespan_en, 42, fill=(255, 214, 72, 255), outline_px=6, outline_rgba=(20, 22, 32, 255))
    reel.alpha_composite(r_yr, (WR - r_yr.width - 42, 42))

    r_subj = _render_outlined_text_pil(subject_en, 112, fill=(255, 214, 58, 255), outline_px=9, outline_rgba=(20, 22, 32, 255))
    reel.alpha_composite(r_subj, ((WR - r_subj.width) // 2, 142))

    reel_port = _load_rounded_portrait(portrait_path, 450, 308, radius=26)
    if reel_port is not None:
        rx, ry = (WR - 450) // 2, 294
        rd.rounded_rectangle([rx - 5, ry - 5, rx + 455, ry + 313], radius=28, fill=(10, 12, 18, 230), outline=(255, 206, 78, 255), width=5)
        reel.alpha_composite(reel_port, (rx, ry))
    else:
        vinyl_r = _build_vinyl_disc(mono, (255, 198, 48), is_champion=True, size=290)
        reel.alpha_composite(vinyl_r, ((WR - 290) // 2, 286))

    rk_raw = render_khmer_flex(hook_km, cache_dir, "reel_hist_hook", font_size=52, max_width=940, hex_color="FF6214", align="center", shadow=0, font_name="Battambang-Black")
    rk_stk = _add_sticker_outline(rk_raw, outline_px=9, outline_rgba=(255, 255, 255, 255), shadow=True)
    reel.alpha_composite(rk_stk, ((WR - rk_stk.width) // 2, 646))

    _draw_host_bust(reel, reaksa["sad"], cx=324, bottom_y=1286, head_size=318, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(reel, sitha["cool"], cx=756, bottom_y=1286, head_size=318, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    rh_im = _render_outlined_text_pil("ALEX & SITHA  •  404 CHANNEL", 42, fill=(255, 118, 24, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    reel.alpha_composite(rh_im, ((WR - rh_im.width) // 2, 1236))

    reel_path = out_dir / "thumbnail_reel_4x5.png"
    reel.convert("RGB").save(str(reel_path), quality=95)

    print(f"[THUMBNAIL DONE] YouTube 16:9 -> {yt_path.name} | Reel 4:5 -> {reel_path.name}")
    return {"youtube": yt_path, "reel": reel_path}

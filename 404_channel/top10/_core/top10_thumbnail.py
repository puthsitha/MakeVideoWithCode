"""
404 Channel Top 10 Thumbnail Generator (YouTube 16:9 & Reels 4:5)
Location: 404_channel/top10/_core/top10_thumbnail.py

Reuses Universe 404 styling helpers from reaction_thumbnail.py & top10_engine.py
to build crisp, uncluttered Top 10 countdown thumbnails using assets/background/.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Dict

from PIL import Image, ImageDraw, ImageFilter

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
REACTION_CORE = CHANNEL_DIR / "reaction" / "_core"
for p in (CHANNEL_DIR, CORE_DIR, REACTION_CORE):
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


def generate_top10_thumbnails(ep_dir: Path) -> Dict[str, Path]:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "thumb_text_cache"

    reaksa = load_character_sprites("reaksa")
    sitha = load_character_sprites("sitha")

    bg_left_path = ROOT_DIR / str(ep.get("thumb_bg_left", "assets/background/img022.jpg"))
    bg_right_path = ROOT_DIR / str(ep.get("thumb_bg_right", "assets/background/img034.jpg"))
    bg_reel_path = ROOT_DIR / str(ep.get("thumb_bg_reel", "assets/background/img023.jpg"))

    hook_km = str(ep.get("thumb_hook_km", "រ៉េបខ្មែរកំពូលទាំង ១០!"))
    top_banner = str(ep.get("thumb_artist_line", "KHMER HIP-HOP EDITION"))
    mystery_km = str(ep.get("thumb_mystery_km", "#1 អ្នកណា?")).strip()
    vinyl_lbl = str(ep.get("thumb_vinyl_label", "#1?" if mystery_km else "2026"))
    hk_h6 = hashlib.md5(hook_km.encode("utf-8")).hexdigest()[:6]
    mys_h6 = hashlib.md5(mystery_km.encode("utf-8")).hexdigest()[:6]

    # ==================== 1. YOUTUBE 16:9 THUMBNAIL (1280x720) ====================
    W16, H16 = 1280, 720
    split_x = 576
    left_panel = _load_bg_cover(bg_left_path, split_x, H16, tint_rgb=(218, 178, 172), strength=0.44)
    right_panel = _load_bg_cover(bg_right_path, W16 - split_x, H16, tint_rgb=(22, 24, 34), strength=0.72)

    yt = Image.new("RGBA", (W16, H16), (18, 20, 28, 255))
    yt.alpha_composite(left_panel, (0, 0))
    yt.alpha_composite(right_panel, (split_x, 0))

    # Giant ghost 404 stencil behind left hosts
    ghost_10 = _render_outlined_text_pil("404", 210, fill=(22, 72, 68, 95), outline_px=1, outline_rgba=(0, 0, 0, 0))
    yt.alpha_composite(ghost_10, (18, 160))

    yd = ImageDraw.Draw(yt)
    yd.rectangle([split_x - 3, 0, split_x + 3, H16], fill=(255, 255, 255, 240))

    logo_404 = _render_outlined_text_pil("404", 74, fill=(255, 255, 255, 255), outline_px=5, outline_rgba=(20, 22, 32, 240))
    yt.alpha_composite(logo_404, (24, 16))

    # Left hosts: Reaksa (AMAZING) & Sitha (COOL)
    _draw_host_bust(yt, reaksa["amazing"], cx=164, bottom_y=692, head_size=262, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(yt, sitha["cool"], cx=398, bottom_y=692, head_size=262, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    hosts_im = _render_outlined_text_pil("ALEX & SITHA", 40, fill=(255, 118, 24, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(hosts_im, ((split_x - hosts_im.width) // 2, 616))

    # Right half: Top banner + Huge TOP 10 + Mystery #1 vinyl + Khmer hook
    rw = W16 - split_x
    bn_im = _render_outlined_text_pil(top_banner, 30, fill=(255, 148, 36, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(bn_im, (split_x + (rw - bn_im.width) // 2, 24))

    t10_im = _render_outlined_text_pil("TOP 10", 122, fill=(255, 212, 55, 255), outline_px=9, outline_rgba=(20, 20, 28, 255))
    yt.alpha_composite(t10_im, (split_x + (rw - t10_im.width) // 2, 84))

    vinyl = _build_vinyl_disc(vinyl_lbl, (255, 198, 48), is_champion=True, size=258)
    v_glow = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
    ImageDraw.Draw(v_glow).ellipse([24, 24, 296, 296], fill=(255, 196, 48, 90))
    v_glow = v_glow.filter(ImageFilter.GaussianBlur(radius=18))
    v_glow.alpha_composite(vinyl, (31, 31))

    if mystery_km:
        yt.alpha_composite(v_glow, (split_x + rw - 332, 224))
        mys_raw = render_khmer_flex(mystery_km, cache_dir, f"yt_mys_km_{mys_h6}", font_size=62, max_width=320, hex_color="FF5500", align="center", shadow=0, font_name="Battambang-Black")
        mys_stk = _add_sticker_outline(mys_raw, outline_px=8, outline_rgba=(255, 255, 255, 255), shadow=True)
        yt.alpha_composite(mys_stk.rotate(7, resample=Image.Resampling.BICUBIC, expand=True), (split_x + 42, 288))
        hk_raw = render_khmer_flex(hook_km, cache_dir, f"yt_t10_hook_{hk_h6}", font_size=52, max_width=640, hex_color="FF6214", align="center", shadow=0, font_name="Battambang-Black")
        hk_stk = _add_sticker_outline(hk_raw, outline_px=8, outline_rgba=(255, 255, 255, 255), shadow=True)
        yt.alpha_composite(hk_stk, (split_x + (rw - hk_stk.width) // 2, 548))
    else:
        yt.alpha_composite(v_glow, (split_x + (rw - v_glow.width) // 2, 206))
        yt_hk_sz = 46 if len(hook_km) > 20 else 52
        hk_raw = render_khmer_flex(hook_km, cache_dir, f"yt_t10_hook_{hk_h6}", font_size=yt_hk_sz, max_width=660, hex_color="FF6214", align="center", shadow=0, font_name="Battambang-Black")
        hk_stk = _add_sticker_outline(hk_raw, outline_px=8, outline_rgba=(255, 255, 255, 255), shadow=True)
        hk_y = 524 if hk_stk.height <= 165 else max(504, H16 - hk_stk.height - 18)
        yt.alpha_composite(hk_stk, (split_x + (rw - hk_stk.width) // 2, hk_y))

    yt_path = out_dir / "thumbnail_youtube_16x9.png"
    yt.convert("RGB").save(yt_path, format="PNG", optimize=True)

    # ==================== 2. REELS / YOUTUBE 4:5 THUMBNAIL (1080x1350) ====================
    W45, H45 = 1080, 1350
    r45 = _load_bg_cover(bg_reel_path, W45, H45, tint_rgb=(28, 24, 34), strength=0.52)
    r_top = _load_bg_cover(bg_left_path, W45, 620, tint_rgb=(218, 174, 166), strength=0.38)
    r45.alpha_composite(r_top, (0, 0))
    rd = ImageDraw.Draw(r45)
    rd.rectangle([0, 618, W45, 624], fill=(255, 255, 255, 240))

    r_404 = _render_outlined_text_pil("404", 74, fill=(255, 255, 255, 255), outline_px=5, outline_rgba=(20, 22, 32, 245))
    r_t10 = _render_outlined_text_pil("TOP 10", 92, fill=(255, 212, 55, 255), outline_px=8, outline_rgba=(20, 20, 28, 255))
    r45.alpha_composite(r_404, (44, 34))
    r45.alpha_composite(r_t10, (W45 - r_t10.width - 44, 24))

    r_sub = _render_outlined_text_pil(top_banner, 38, fill=(255, 132, 28, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    r45.alpha_composite(r_sub, ((W45 - r_sub.width) // 2, 152))

    # Centerpiece Vinyl
    v45 = _build_vinyl_disc(vinyl_lbl, (255, 198, 48), is_champion=True, size=340)
    vg45 = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    ImageDraw.Draw(vg45).ellipse([32, 32, 388, 388], fill=(255, 196, 48, 100))
    vg45 = vg45.filter(ImageFilter.GaussianBlur(radius=20))
    vg45.alpha_composite(v45, (40, 40))
    r45.alpha_composite(vg45, ((W45 - vg45.width) // 2, 214))

    # Khmer Hook across divider
    r45_hk_sz = 54 if len(hook_km) > 20 else 68
    r_hk_raw = render_khmer_flex(hook_km, cache_dir, f"r45_t10_hook_{hk_h6}", font_size=r45_hk_sz, max_width=940, hex_color="FF5500", align="center", shadow=0, font_name="Battambang-Black")
    r_hk_stk = _add_sticker_outline(r_hk_raw, outline_px=9, outline_rgba=(255, 255, 255, 255), shadow=True)
    r45.alpha_composite(r_hk_stk, ((W45 - r_hk_stk.width) // 2, 646))

    # Dual hosts lower section
    _draw_host_bust(r45, reaksa["amazing"], cx=304, bottom_y=1294, head_size=296, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(r45, sitha["cool"], cx=776, bottom_y=1294, head_size=296, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    host_bar_txt = "ALEX  &  SITHA  •  #1 WHO?" if mystery_km else "ALEX  &  SITHA  •  404 CHANNEL"
    r_hosts = _render_outlined_text_pil(host_bar_txt, 44, fill=(255, 216, 72, 255), outline_px=7, outline_rgba=(18, 20, 28, 255))
    r45.alpha_composite(r_hosts, ((W45 - r_hosts.width) // 2, 1228))

    r45_path = out_dir / "thumbnail_reel_4x5.png"
    r45.convert("RGB").save(r45_path, format="PNG", optimize=True)

    print(f"[THUMB DONE] YouTube 16:9 -> {yt_path.name} ({W16}x{H16})")
    print(f"[THUMB DONE] Reel 4:5     -> {r45_path.name} ({W45}x{H45})")
    return {"youtube_16x9": yt_path, "reel_4x5": r45_path}

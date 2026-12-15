"""
404 Channel (Universe 404) Master & Series Branding Generator
Location: 404_channel/branding/generate_branding.py

Generates cohesive, high-resolution branding assets for:
  - output/channel/:
      * youtube_banner_2560x1440.png   (YouTube channel banner with 1546x423 safe zone)
      * facebook_cover_1640x624.png    (Facebook Page cover with left avatar clearance)
      * profile_avatar_1080x1080.png   (Circle-safe dual-host channel avatar)
      * logo_transparent_1024x1024.png (Transparent channel crest PNG)
      * youtube_watermark_150x150.png  (150x150 circular channel watermark)
  - output/{reaction,singer_history,top10}/:
      * logo_1080x1080.png             (Series transparent crest PNG)
      * playlist_banner_1920x1080.png  (16:9 playlist/series cover banner)
      * watermark_150x150.png          (Series-accented circular corner badge)
  - output/brand_showcase_sheet.png    (2400x1600 unified brand board)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BRAND_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = BRAND_DIR.parent
OUT_ROOT = BRAND_DIR / "output"
CACHE_DIR = OUT_ROOT / "_text_cache"

REACTION_CORE = CHANNEL_DIR / "reaction" / "_core"
TOP10_CORE = CHANNEL_DIR / "top10" / "_core"
for p in (CHANNEL_DIR, REACTION_CORE, TOP10_CORE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from character_sprites import load_character_sprites
from reaction_engine import (
    REAKSA_COLOR,
    ROOT_DIR,
    SITHA_COLOR,
    _pil_font,
    _prepare_404_circle_rgba,
    render_khmer_flex,
)
from reaction_thumbnail import (
    _add_sticker_outline,
    _draw_host_bust,
    _load_bg_cover,
    _render_outlined_text_pil,
)
from top10_engine import _build_vinyl_disc


SERIES_SPECS: List[Dict[str, object]] = [
    {
        "slug": "reaction",
        "en_title": "REACTION",
        "short_tag": "REACT",
        "km_title": "ប្រតិកម្ម & វិភាគបទចម្រៀងថ្មីៗ",
        "km_sub": "ស្វែងយល់ពីអត្ថន័យ ភ្លេង និង MV ជាមួយ រក្សា & ស៊ីថា",
        "accent": (255, 90, 31),
        "secondary": (34, 184, 207),
        "accent_hex": "FF5A1F",
        "secondary_hex": "22B8CF",
        "bg": "assets/background/img022.jpg",
        "bg_alt": "assets/background/img034.jpg",
        "reaksa_expr": "amazing",
        "sitha_expr": "laugh",
        "emblem_kind": "play",
        "monogram": "RX",
    },
    {
        "slug": "singer_history",
        "en_title": "SINGER HISTORY",
        "short_tag": "HIST",
        "km_title": "ប្រវត្តិពិតសិល្បករ & ដំណើរសិល្បៈ",
        "km_sub": "រឿងរ៉ាវការតស៊ូ និងកេរ្តិ៍ដំណែលតារាហ៊ីបហប-ចម្រៀងខ្មែរ",
        "accent": (255, 196, 62),
        "secondary": (255, 138, 61),
        "accent_hex": "FFC43E",
        "secondary_hex": "FF8A3D",
        "bg": "assets/background/img023.jpg",
        "bg_alt": "assets/background/img035.jpg",
        "reaksa_expr": "normal",
        "sitha_expr": "cool",
        "emblem_kind": "archive",
        "monogram": "SH",
    },
    {
        "slug": "top10",
        "en_title": "TOP 10",
        "short_tag": "TOP10",
        "km_title": "ចំណាត់ថ្នាក់តារា & បទល្បីកំពូលទាំង ១០",
        "km_sub": "រាប់ថយក្រោយពី #10 ដល់ #1 ដោយមានភស្តុតាង & វិភាគលម្អិត",
        "accent": (255, 212, 59),
        "secondary": (255, 90, 31),
        "accent_hex": "FFD43B",
        "secondary_hex": "FF5A1F",
        "bg": "assets/background/img034.jpg",
        "bg_alt": "assets/background/img022.jpg",
        "reaksa_expr": "amazing",
        "sitha_expr": "cool",
        "emblem_kind": "podium",
        "monogram": "10",
    },
]


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_sz: int, min_sz: int = 16, bold: bool = True):
    for sz in range(start_sz, min_sz - 1, -1):
        f = _pil_font(sz, bold=bold)
        tb = draw.textbbox((0, 0), text, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, tb
    f = _pil_font(min_sz, bold=bold)
    return f, draw.textbbox((0, 0), text, font=f)


def _draw_glow_circle_ring(
    canvas: Image.Image,
    cx: int,
    cy: int,
    radius: int,
    c1: Tuple[int, int, int],
    c2: Tuple[int, int, int],
    width: int = 16,
) -> None:
    w, h = canvas.size
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=135, end=315, fill=(c1[0], c1[1], c1[2], 235), width=width + 10)
    gd.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=315, end=135, fill=(c2[0], c2[1], c2[2], 235), width=width + 10)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    d.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=135, end=315, fill=(c1[0], c1[1], c1[2], 255), width=width)
    d.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=315, end=135, fill=(c2[0], c2[1], c2[2], 255), width=width)


def _draw_vector_eq(draw: ImageDraw.ImageDraw, x0: int, y_mid: int, heights: List[int], col: Tuple[int, int, int], bar_w: int = 10, gap: int = 7) -> None:
    for i, bh in enumerate(heights):
        bx = x0 + i * (bar_w + gap)
        half = bh // 2
        draw.rounded_rectangle([bx, y_mid - half, bx + bar_w, y_mid + half], radius=max(2, bar_w // 2), fill=(col[0], col[1], col[2], 245))


def _build_master_logo_rgba(size: int = 1024) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size // 2
    r_outer = int(size * 0.44)

    # Circular dark vinyl core
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=(16, 19, 30, 252))
    for gr in (0.39, 0.34, 0.29):
        rr = int(size * gr)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, 22), width=3)

    _draw_glow_circle_ring(im, cx, cy, r_outer, REAKSA_COLOR, SITHA_COLOR, width=max(8, int(size * 0.022)))
    d = ImageDraw.Draw(im)

    # Top "UNIVERSE" pill
    pill_txt = "UNIVERSE 404"
    f_p = _pil_font(int(size * 0.044), bold=True)
    tb_p = d.textbbox((0, 0), pill_txt, font=f_p)
    pw = (tb_p[2] - tb_p[0]) + int(size * 0.07)
    ph = int(size * 0.082)
    px0, py0 = cx - pw // 2, int(size * 0.21)
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(24, 28, 44, 245), outline=(255, 255, 255, 210), width=4)
    d.text((cx - (tb_p[2] - tb_p[0]) // 2 - tb_p[0], py0 + (ph - (tb_p[3] - tb_p[1])) // 2 - tb_p[1]), pill_txt, font=f_p, fill=(255, 212, 59, 255))

    # Big center "404"
    big_404 = _render_outlined_text_pil("404", int(size * 0.27), fill=(255, 255, 255, 255), outline_px=max(4, int(size * 0.015)), outline_rgba=(255, 90, 31, 255))
    im.alpha_composite(big_404, (cx - big_404.width // 2, int(size * 0.31)))

    # Eq accents flanking bottom strip
    d = ImageDraw.Draw(im)
    eq_h = [int(size * s) for s in (0.04, 0.075, 0.105, 0.065, 0.04)]
    _draw_vector_eq(d, int(size * 0.16), int(size * 0.68), eq_h, REAKSA_COLOR, bar_w=max(4, int(size * 0.012)), gap=max(3, int(size * 0.008)))
    _draw_vector_eq(d, int(size * 0.74), int(size * 0.68), eq_h[::-1], SITHA_COLOR, bar_w=max(4, int(size * 0.012)), gap=max(3, int(size * 0.008)))

    # Bottom CHANNEL banner
    ch_im = _render_outlined_text_pil("CHANNEL", int(size * 0.088), fill=(34, 184, 207, 255), outline_px=max(3, int(size * 0.010)), outline_rgba=(255, 255, 255, 255))
    im.alpha_composite(ch_im, (cx - ch_im.width // 2, int(size * 0.61)))

    sub_txt = "MUSIC • REACTION • HISTORY • TOP 10"
    f_sub = _pil_font(int(size * 0.025), bold=True)
    tb_s = d.textbbox((0, 0), sub_txt, font=f_sub)
    d.text((cx - (tb_s[2] - tb_s[0]) // 2 - tb_s[0], int(size * 0.76)), sub_txt, font=f_sub, fill=(224, 232, 248, 245))
    return im


def _build_watermark_badge(size: int, c1: Tuple[int, int, int], c2: Tuple[int, int, int], short_tag: str = "") -> Image.Image:
    """150x150 crisp circular RGBA watermark badge with optional series pill."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cx = cy = size // 2
    r = int(size * 0.44)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(14, 17, 26, 238))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=135, end=315, fill=(c1[0], c1[1], c1[2], 255), width=max(4, size // 22))
    d.arc([cx - r, cy - r, cx + r, cy + r], start=315, end=135, fill=(c2[0], c2[1], c2[2], 255), width=max(4, size // 22))

    if short_tag:
        f_4 = _pil_font(int(size * 0.25), bold=True)
        tb_4 = d.textbbox((0, 0), "404", font=f_4)
        tw_4, th_4 = tb_4[2] - tb_4[0], tb_4[3] - tb_4[1]
        d.text(
            (cx - tw_4 // 2 - tb_4[0], int(size * 0.34) - th_4 // 2 - tb_4[1]),
            "404",
            font=f_4,
            fill=(255, 255, 255, 255),
            stroke_width=2,
            stroke_fill=(c1[0], c1[1], c1[2], 255),
        )
        f_t = _pil_font(max(11, int(size * 0.14)), bold=True)
        tb = d.textbbox((0, 0), short_tag, font=f_t)
        pw, ph = (tb[2] - tb[0]) + int(size * 0.14), int(size * 0.21)
        px0, py0 = cx - pw // 2, int(size * 0.56)
        d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=(c1[0], c1[1], c1[2], 245))
        txt_col = (18, 20, 28, 255) if sum(c1) > 450 else (255, 255, 255, 255)
        d.text((cx - (tb[2] - tb[0]) // 2 - tb[0], py0 + (ph - (tb[3] - tb[1])) // 2 - tb[1]), short_tag, font=f_t, fill=txt_col)
    else:
        base_wm = _prepare_404_circle_rgba(base_size=int(size * 0.88))
        if base_wm is not None:
            im.alpha_composite(base_wm, ((size - base_wm.width) // 2, (size - base_wm.height) // 2))
            d = ImageDraw.Draw(im)
            d.arc([cx - r, cy - r, cx + r, cy + r], start=135, end=315, fill=(c1[0], c1[1], c1[2], 255), width=max(4, size // 24))
            d.arc([cx - r, cy - r, cx + r, cy + r], start=315, end=135, fill=(c2[0], c2[1], c2[2], 255), width=max(4, size // 24))
        else:
            t404 = _render_outlined_text_pil("404", int(size * 0.36), fill=(255, 255, 255, 255), outline_px=3, outline_rgba=(c1[0], c1[1], c1[2], 255))
            im.alpha_composite(t404, (cx - t404.width // 2, cy - t404.height // 2))
    return im


def _build_master_assets(reaksa: Dict[str, Image.Image], sitha: Dict[str, Image.Image]) -> Dict[str, Path]:
    ch_dir = OUT_ROOT / "channel"
    ch_dir.mkdir(parents=True, exist_ok=True)

    # 1. Transparent Channel Logo (1024x1024 RGBA)
    logo_im = _build_master_logo_rgba(1024)
    logo_p = ch_dir / "logo_transparent_1024x1024.png"
    logo_im.save(str(logo_p))

    # 2. YouTube Watermark (150x150 RGBA)
    wm_im = _build_watermark_badge(150, REAKSA_COLOR, SITHA_COLOR)
    wm_p = ch_dir / "youtube_watermark_150x150.png"
    wm_im.save(str(wm_p))

    # 3. Profile Avatar (1080x1080 RGB, circle-safe centered)
    WA = 1080
    av = _load_bg_cover(ROOT_DIR / "assets/background/img034.jpg", WA, WA, tint_rgb=(18, 22, 34), strength=0.72)
    spot = Image.new("RGBA", (WA, WA), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot)
    sd.ellipse([80, 140, 620, 740], fill=(255, 90, 31, 48))
    sd.ellipse([460, 140, 1000, 740], fill=(34, 184, 207, 48))
    av = Image.alpha_composite(av, spot.filter(ImageFilter.GaussianBlur(radius=46)))
    _draw_glow_circle_ring(av, WA // 2, WA // 2, 464, REAKSA_COLOR, SITHA_COLOR, width=18)

    av_404 = _render_outlined_text_pil("404", 174, fill=(255, 255, 255, 255), outline_px=11, outline_rgba=(255, 90, 31, 255))
    av.alpha_composite(av_404, ((WA - av_404.width) // 2, 132))
    av_u = _render_outlined_text_pil("UNIVERSE 404", 44, fill=(255, 212, 59, 255), outline_px=6, outline_rgba=(18, 22, 32, 255))
    av.alpha_composite(av_u, ((WA - av_u.width) // 2, 326))

    _draw_host_bust(av, reaksa["happy"], cx=378, bottom_y=850, head_size=268, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(av, sitha["cool"], cx=702, bottom_y=850, head_size=268, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    av_hosts = _render_outlined_text_pil("ALEX & SITHA", 48, fill=(255, 118, 24, 255), outline_px=7, outline_rgba=(255, 255, 255, 255))
    av.alpha_composite(av_hosts, ((WA - av_hosts.width) // 2, 818))
    av_p = ch_dir / "profile_avatar_1080x1080.png"
    av.convert("RGB").save(str(av_p), quality=95)

    # 4. YouTube Banner (2560x1440 RGB, critical assets inside safe zone x=507..2053, y=508..931)
    WY, HY = 2560, 1440
    yt = _load_bg_cover(ROOT_DIR / "assets/background/img034.jpg", WY, HY, tint_rgb=(16, 19, 30), strength=0.76)
    g_yt = Image.new("RGBA", (WY, HY), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g_yt)
    gd.ellipse([360, 260, 1440, 1180], fill=(255, 90, 31, 44))
    gd.ellipse([1160, 260, 2240, 1180], fill=(34, 184, 207, 44))
    yt = Image.alpha_composite(yt, g_yt.filter(ImageFilter.GaussianBlur(radius=64)))
    yd = ImageDraw.Draw(yt)

    # Subtle framing vinyls outside the safe zone for TV viewing
    v_left = _build_vinyl_disc("404", REAKSA_COLOR, is_champion=False, size=340)
    v_right = _build_vinyl_disc("404", SITHA_COLOR, is_champion=True, size=340)
    yt.alpha_composite(v_left, (110, 550))
    yt.alpha_composite(v_right, (WY - 450, 550))

    # Safe zone subtle glass backplate
    yd.rounded_rectangle([518, 514, 2042, 926], radius=34, fill=(14, 17, 28, 190), outline=(255, 255, 255, 65), width=3)

    # Hosts inside left side of safe zone (x=548..980, y=524..916)
    _draw_host_bust(yt, reaksa["happy"], cx=664, bottom_y=858, head_size=210, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(yt, sitha["cool"], cx=866, bottom_y=858, head_size=210, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))
    yt_hb = _render_outlined_text_pil("ALEX & SITHA", 30, fill=(255, 118, 24, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(yt_hb, (765 - yt_hb.width // 2, 848))

    # Right side of safe zone: 404 title, Khmer slogan, 3 series pills (x=1015..2010, y=534..904)
    yt_badge = _render_outlined_text_pil("UNIVERSE 404  •  MUSIC STUDIO", 28, fill=(255, 212, 59, 255), outline_px=5, outline_rgba=(18, 20, 30, 255))
    yt.alpha_composite(yt_badge, (1018, 536))

    yt_main = _render_outlined_text_pil("404 CHANNEL", 112, fill=(255, 255, 255, 255), outline_px=9, outline_rgba=(255, 90, 31, 255))
    yt.alpha_composite(yt_main, (1016, 576))

    yt_km = render_khmer_flex(
        "ប្រព័ន្ធផ្សព្វផ្សាយតន្ត្រី — ប្រតិកម្ម ប្រវត្តិសិល្បករ និង ចំណាត់ថ្នាក់កំពូលទាំង ១០",
        CACHE_DIR,
        "yt_banner_km_slogan",
        font_size=28,
        max_width=970,
        hex_color="E8F4FF",
        align="left",
        shadow=2,
        font_name="Battambang-Bold",
    )
    yt.alpha_composite(yt_km, (1018, 720))

    # 3 Series pills along bottom of safe zone (y=802..868)
    pill_specs = [
        ("REACTION", (255, 90, 31)),
        ("SINGER HISTORY", (255, 196, 62)),
        ("TOP 10", (34, 184, 207)),
    ]
    px_cur = 1018
    f_pill = _pil_font(26, bold=True)
    for lbl, col in pill_specs:
        tb = yd.textbbox((0, 0), lbl, font=f_pill)
        pw = (tb[2] - tb[0]) + 46
        ph = 56
        yd.rounded_rectangle([px_cur, 804, px_cur + pw, 804 + ph], radius=18, fill=(col[0], col[1], col[2], 242), outline=(255, 255, 255, 220), width=3)
        tc = (18, 20, 28, 255) if sum(col) > 450 else (255, 255, 255, 255)
        yd.text((px_cur + 23 - tb[0], 804 + (ph - (tb[3] - tb[1])) // 2 - tb[1]), lbl, font=f_pill, fill=tc)
        px_cur += pw + 20

    yt_p = ch_dir / "youtube_banner_2560x1440.png"
    yt.convert("RGB").save(str(yt_p), quality=95)

    # 5. Facebook Cover (1640x624 RGB, keep left x < 310 clean for profile picture overlap)
    WF, HF = 1640, 624
    fb = _load_bg_cover(ROOT_DIR / "assets/background/img022.jpg", WF, HF, tint_rgb=(20, 24, 38), strength=0.72)
    g_fb = Image.new("RGBA", (WF, HF), (0, 0, 0, 0))
    gfd = ImageDraw.Draw(g_fb)
    gfd.ellipse([280, 40, 960, 580], fill=(255, 90, 31, 46))
    gfd.ellipse([900, 40, 1580, 580], fill=(34, 184, 207, 46))
    fb = Image.alpha_composite(fb, g_fb.filter(ImageFilter.GaussianBlur(radius=42)))
    fd = ImageDraw.Draw(fb)

    # Clear left strip note line + hosts centered around x=470..770
    _draw_host_bust(fb, reaksa["happy"], cx=446, bottom_y=556, head_size=226, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(fb, sitha["cool"], cx=664, bottom_y=556, head_size=226, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))
    fb_hb = _render_outlined_text_pil("ALEX & SITHA", 32, fill=(255, 118, 24, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
    fb.alpha_composite(fb_hb, (555 - fb_hb.width // 2, 534))

    # Right stage (x=820..1580)
    fb_u = _render_outlined_text_pil("UNIVERSE 404  •  KHMER MUSIC HUB", 28, fill=(255, 212, 59, 255), outline_px=5, outline_rgba=(16, 18, 28, 255))
    fb.alpha_composite(fb_u, (830, 68))

    fb_t = _render_outlined_text_pil("404 CHANNEL", 104, fill=(255, 255, 255, 255), outline_px=8, outline_rgba=(255, 90, 31, 255))
    fb.alpha_composite(fb_t, (828, 122))

    fb_km = render_khmer_flex(
        "ឆានែលតន្ត្រីខ្មែរ-អន្តរជាតិ៖ រីអ៊ែកសិន • ប្រវត្តិសិល្បករ • កំពូលទាំង ១០",
        CACHE_DIR,
        "fb_cover_km_slogan",
        font_size=30,
        max_width=740,
        hex_color="E8F4FF",
        align="left",
        shadow=2,
        font_name="Battambang-Bold",
    )
    fb.alpha_composite(fb_km, (830, 274))

    px_cur = 830
    f_fp = _pil_font(24, bold=True)
    for lbl, col in pill_specs:
        tb = fd.textbbox((0, 0), lbl, font=f_fp)
        pw = (tb[2] - tb[0]) + 40
        ph = 52
        fd.rounded_rectangle([px_cur, 414, px_cur + pw, 414 + ph], radius=16, fill=(col[0], col[1], col[2], 242), outline=(255, 255, 255, 220), width=3)
        tc = (18, 20, 28, 255) if sum(col) > 450 else (255, 255, 255, 255)
        fd.text((px_cur + 20 - tb[0], 414 + (ph - (tb[3] - tb[1])) // 2 - tb[1]), lbl, font=f_fp, fill=tc)
        px_cur += pw + 16

    fd.text((832, 504), "REELS 4:5  &  YOUTUBE 16:9  •  DAILY MUSIC CONTENT", font=_pil_font(22, bold=True), fill=(196, 212, 236, 240))
    fb_p = ch_dir / "facebook_cover_1640x624.png"
    fb.convert("RGB").save(str(fb_p), quality=95)

    return {
        "youtube_banner": yt_p,
        "facebook_cover": fb_p,
        "profile_avatar": av_p,
        "logo_transparent": logo_p,
        "youtube_watermark": wm_p,
    }


def _build_series_assets(
    spec: Dict[str, object],
    reaksa: Dict[str, Image.Image],
    sitha: Dict[str, Image.Image],
) -> Dict[str, Path]:
    slug = str(spec["slug"])
    en_title = str(spec["en_title"])
    short_tag = str(spec["short_tag"])
    km_title = str(spec["km_title"])
    km_sub = str(spec["km_sub"])
    c1 = tuple(int(v) for v in spec["accent"])  # type: ignore[arg-type]
    c2 = tuple(int(v) for v in spec["secondary"])  # type: ignore[arg-type]
    accent_hex = str(spec["accent_hex"])
    emblem_kind = str(spec["emblem_kind"])
    monogram = str(spec["monogram"])

    s_dir = OUT_ROOT / slug
    s_dir.mkdir(parents=True, exist_ok=True)

    # 1. Series Logo 1080x1080 RGBA
    WL = 1080
    logo = Image.new("RGBA", (WL, WL), (0, 0, 0, 0))
    cx = cy = WL // 2
    r_outer = 472
    d = ImageDraw.Draw(logo)
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=(16, 19, 30, 252))
    for gr in (0.41, 0.36):
        rr = int(WL * gr)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, 24), width=3)
    _draw_glow_circle_ring(logo, cx, cy, r_outer, c1, c2, width=22)
    d = ImageDraw.Draw(logo)

    # Top "404" badge pill
    d.rounded_rectangle([cx - 102, 146, cx + 102, 214], radius=30, fill=(c1[0], c1[1], c1[2], 250), outline=(255, 255, 255, 230), width=3)
    f_404 = _pil_font(44, bold=True)
    tb_4 = d.textbbox((0, 0), "404", font=f_404)
    tcol_4 = (18, 20, 28, 255) if sum(c1) > 450 else (255, 255, 255, 255)
    d.text((cx - (tb_4[2] - tb_4[0]) // 2 - tb_4[0], 146 + (68 - (tb_4[3] - tb_4[1])) // 2 - tb_4[1]), "404", font=f_404, fill=tcol_4)

    # Center custom vector symbol
    if emblem_kind == "play":
        # Stylized Play Triangle + EQ rings
        tri = [(cx - 72, 266), (cx - 72, 434), (cx + 88, 350)]
        d.polygon(tri, fill=(c2[0], c2[1], c2[2], 255), outline=(255, 255, 255, 240))
    elif emblem_kind == "archive":
        # Stylized Documentary Film/Timeline Crest
        d.rounded_rectangle([cx - 92, 276, cx + 92, 424], radius=24, fill=(24, 30, 48, 240), outline=(c1[0], c1[1], c1[2], 255), width=6)
        d.line([(cx - 64, 350), (cx + 64, 350)], fill=(c2[0], c2[1], c2[2], 255), width=5)
        for nx in (cx - 48, cx, cx + 48):
            d.ellipse([nx - 16, 334, nx + 16, 366], fill=(c1[0], c1[1], c1[2], 255), outline=(255, 255, 255, 240), width=3)
    else:
        # Podium / Rank Bars #1 > #2 > #3
        bars = [(cx - 88, 344, cx - 34, 424, c2), (cx - 27, 272, cx + 27, 424, c1), (cx + 34, 314, cx + 88, 424, c2)]
        for bx0, by0, bx1, by1, bcol in bars:
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(bcol[0], bcol[1], bcol[2], 255), outline=(255, 255, 255, 230), width=3)

    # Series English Title (auto-fit width inside 820px)
    f_ser, tb_ser = _fit_font(d, en_title, max_w=780, start_sz=96, min_sz=48, bold=True)
    ser_im = _render_outlined_text_pil(en_title, f_ser.size, fill=(255, 255, 255, 255), outline_px=8, outline_rgba=(c1[0], c1[1], c1[2], 255))
    logo.alpha_composite(ser_im, (cx - ser_im.width // 2, 464))

    # Series Khmer Sub-label
    km_im = render_khmer_flex(
        km_title,
        CACHE_DIR,
        f"ser_logo_km_{slug}",
        font_size=33,
        max_width=710,
        hex_color=accent_hex,
        align="center",
        shadow=2,
        font_name="Battambang-Black",
    )
    logo.alpha_composite(km_im, (cx - km_im.width // 2, 610))

    d = ImageDraw.Draw(logo)
    f_u4 = _pil_font(24, bold=True)
    u4_txt = "UNIVERSE 404 SERIES"
    tb_u4 = d.textbbox((0, 0), u4_txt, font=f_u4)
    d.text((cx - (tb_u4[2] - tb_u4[0]) // 2 - tb_u4[0], 796), u4_txt, font=f_u4, fill=(216, 226, 244, 240))
    logo_p = s_dir / "logo_1080x1080.png"
    logo.save(str(logo_p))

    # 2. Playlist Banner 1920x1080 RGB
    WP, HP = 1920, 1080
    split_x = 800
    left_p = _load_bg_cover(ROOT_DIR / str(spec["bg"]), split_x, HP, tint_rgb=(210, 180, 172), strength=0.45)
    right_p = _load_bg_cover(ROOT_DIR / str(spec["bg_alt"]), WP - split_x, HP, tint_rgb=(18, 22, 34), strength=0.75)

    pl = Image.new("RGBA", (WP, HP), (16, 19, 28, 255))
    pl.alpha_composite(left_p, (0, 0))
    pl.alpha_composite(right_p, (split_x, 0))

    pl_glow = Image.new("RGBA", (WP, HP), (0, 0, 0, 0))
    ImageDraw.Draw(pl_glow).ellipse([split_x + 420, 60, WP + 120, HP - 60], fill=(c1[0], c1[1], c1[2], 65))
    pl = Image.alpha_composite(pl, pl_glow.filter(ImageFilter.GaussianBlur(radius=54)))

    pld = ImageDraw.Draw(pl)
    pld.rectangle([split_x - 4, 0, split_x + 4, HP], fill=(255, 255, 255, 235))

    ghost = _render_outlined_text_pil("404", 290, fill=(22, 64, 60, 88), outline_px=1, outline_rgba=(0, 0, 0, 0))
    pl.alpha_composite(ghost, (36, 220))

    pl_404 = _render_outlined_text_pil("404", 98, fill=(255, 255, 255, 255), outline_px=7, outline_rgba=(20, 22, 32, 245))
    pl.alpha_composite(pl_404, (38, 28))

    _draw_host_bust(pl, reaksa[str(spec["reaksa_expr"])], cx=232, bottom_y=1032, head_size=372, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(pl, sitha[str(spec["sitha_expr"])], cx=568, bottom_y=1032, head_size=372, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    pl_hosts = _render_outlined_text_pil("ALEX & SITHA", 56, fill=(255, 118, 24, 255), outline_px=7, outline_rgba=(255, 255, 255, 255))
    pl.alpha_composite(pl_hosts, ((split_x - pl_hosts.width) // 2, 928))

    rw = WP - split_x
    pl_u = _render_outlined_text_pil("UNIVERSE 404  •  OFFICIAL SERIES", 36, fill=(c1[0], c1[1], c1[2], 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    pl.alpha_composite(pl_u, (split_x + (rw - pl_u.width) // 2, 64))

    pl_en_f, _ = _fit_font(pld, en_title, max_w=rw - 120, start_sz=124, min_sz=72, bold=True)
    pl_en = _render_outlined_text_pil(en_title, pl_en_f.size, fill=(255, 214, 58, 255), outline_px=10, outline_rgba=(18, 20, 28, 255))
    pl.alpha_composite(pl_en, (split_x + 68, 168))

    # Vinyl emblem on bottom right
    vinyl = _build_vinyl_disc(monogram, c1, is_champion=(slug == "top10"), size=280)
    pl.alpha_composite(vinyl, (WP - 332, 368))

    # Khmer title & description stack on right pane
    pl_km1_raw = render_khmer_flex(km_title, CACHE_DIR, f"pl_km1_{slug}", font_size=54, max_width=700, hex_color="FFFFFF", align="left", shadow=0, font_name="Battambang-Black")
    pl_km1_stk = _add_sticker_outline(pl_km1_raw, outline_px=8, outline_rgba=(c1[0], c1[1], c1[2], 255), shadow=True)
    pl.alpha_composite(pl_km1_stk, (split_x + 64, 376))

    pl_km2 = render_khmer_flex(km_sub, CACHE_DIR, f"pl_km2_{slug}", font_size=34, max_width=940, hex_color="DCE8FA", align="left", shadow=2, font_name="Battambang-Bold")
    pl.alpha_composite(pl_km2, (split_x + 68, 690))

    pld = ImageDraw.Draw(pl)
    pld.rounded_rectangle([split_x + 68, 868, split_x + 560, 944], radius=24, fill=(14, 17, 26, 232), outline=(c2[0], c2[1], c2[2], 235), width=3)
    pld.text((split_x + 98, 892), "1080P 4:5 REELS  &  YOUTUBE 16:9", font=_pil_font(25, bold=True), fill=(255, 255, 255, 255))

    pl_p = s_dir / "playlist_banner_1920x1080.png"
    pl.convert("RGB").save(str(pl_p), quality=95)

    # 3. Series Watermark 150x150 RGBA
    swm = _build_watermark_badge(150, c1, c2, short_tag=short_tag)
    swm_p = s_dir / "watermark_150x150.png"
    swm.save(str(swm_p))

    return {"logo": logo_p, "playlist_banner": pl_p, "watermark": swm_p}


def _build_showcase_sheet(master_paths: Dict[str, Path], series_paths: Dict[str, Dict[str, Path]]) -> Path:
    WS, HS = 2400, 1600
    sheet = Image.new("RGBA", (WS, HS), (13, 16, 24, 255))
    sd = ImageDraw.Draw(sheet)

    # Top title bar
    sd.rectangle([0, 0, WS, 118], fill=(20, 24, 36, 255))
    sd.line([(0, 118), (WS, 118)], fill=(255, 90, 31, 220), width=4)
    sd.text((54, 30), "404 CHANNEL (UNIVERSE 404)  —  MASTER & SERIES BRAND SYSTEM", font=_pil_font(42, bold=True), fill=(255, 255, 255, 255))

    # Color swatches top-right
    swatches = [
        ("REACT", (255, 90, 31)),
        ("CYAN", (34, 184, 207)),
        ("HIST", (255, 196, 62)),
        ("AMBER", (255, 138, 61)),
        ("TOP10", (255, 212, 59)),
    ]
    sx = 1720
    for nm, col in swatches:
        sd.rounded_rectangle([sx, 24, sx + 114, 70], radius=12, fill=(col[0], col[1], col[2], 255), outline=(255, 255, 255, 200), width=2)
        sd.text((sx + 10, 78), f"#{col[0]:02X}{col[1]:02X}{col[2]:02X}", font=_pil_font(18, bold=True), fill=(205, 215, 232, 255))
        sx += 130

    # Row 1: Master Channel Assets (y=148..760)
    sd.text((54, 146), "MASTER CHANNEL SUITE (YOUTUBE BANNER, FACEBOOK COVER, AVATAR, CREST & WATERMARK)", font=_pil_font(24, bold=True), fill=(255, 212, 59, 255))

    yt_im = Image.open(master_paths["youtube_banner"]).convert("RGBA").resize((980, 551), Image.Resampling.LANCZOS)
    sd.rounded_rectangle([50, 192, 1038, 751], radius=18, outline=(255, 255, 255, 140), width=3)
    sheet.alpha_composite(yt_im, (54, 196))

    fb_im = Image.open(master_paths["facebook_cover"]).convert("RGBA").resize((760, 289), Image.Resampling.LANCZOS)
    sd.rounded_rectangle([1072, 192, 1840, 489], radius=18, outline=(255, 255, 255, 140), width=3)
    sheet.alpha_composite(fb_im, (1076, 196))

    av_im = Image.open(master_paths["profile_avatar"]).convert("RGBA").resize((232, 232), Image.Resampling.LANCZOS)
    lg_im = Image.open(master_paths["logo_transparent"]).convert("RGBA").resize((232, 232), Image.Resampling.LANCZOS)
    wm_im = Image.open(master_paths["youtube_watermark"]).convert("RGBA")

    sheet.alpha_composite(av_im, (1076, 514))
    sheet.alpha_composite(lg_im, (1340, 514))
    sheet.alpha_composite(wm_im, (1614, 555))
    sd.text((1900, 218), "SAFE ZONE", font=_pil_font(28, bold=True), fill=(34, 184, 207, 255))
    sd.text((1900, 258), "YT: 2560x1440 (1546x423)", font=_pil_font(22, bold=False), fill=(220, 228, 244, 240))
    sd.text((1900, 294), "FB: 1640x624 (left clear)", font=_pil_font(22, bold=False), fill=(220, 228, 244, 240))
    sd.text((1900, 330), "AVATAR: 1080x1080", font=_pil_font(22, bold=False), fill=(220, 228, 244, 240))
    sd.text((1900, 366), "WATERMARK: 150x150", font=_pil_font(22, bold=False), fill=(220, 228, 244, 240))

    # Row 2: 3 Series Cards (y=800..1555)
    sd.line([(54, 782), (WS - 54, 782)], fill=(70, 82, 110, 180), width=3)
    for idx, spec in enumerate(SERIES_SPECS):
        slug = str(spec["slug"])
        c1 = tuple(int(v) for v in spec["accent"])  # type: ignore[arg-type]
        sp = series_paths[slug]
        x0 = 54 + idx * 778

        sd.rounded_rectangle([x0, 804, x0 + 736, 1554], radius=24, fill=(20, 24, 36, 255), outline=(c1[0], c1[1], c1[2], 210), width=4)
        sd.text((x0 + 26, 824), f"SERIES {idx + 1}:  {spec['en_title']}", font=_pil_font(28, bold=True), fill=(c1[0], c1[1], c1[2], 255))

        pl_im = Image.open(sp["playlist_banner"]).convert("RGBA").resize((684, 385), Image.Resampling.LANCZOS)
        sheet.alpha_composite(pl_im, (x0 + 26, 874))

        s_lg = Image.open(sp["logo"]).convert("RGBA").resize((220, 220), Image.Resampling.LANCZOS)
        s_wm = Image.open(sp["watermark"]).convert("RGBA")
        sheet.alpha_composite(s_lg, (x0 + 38, 1296))
        sheet.alpha_composite(s_wm, (x0 + 296, 1330))

        sd.text((x0 + 482, 1326), f"ACCENT #{spec['accent_hex']}", font=_pil_font(20, bold=True), fill=(240, 244, 255, 255))
        sd.text((x0 + 482, 1362), f"SECOND #{spec['secondary_hex']}", font=_pil_font(20, bold=True), fill=(200, 212, 232, 240))
        sd.text((x0 + 482, 1398), "1080x1080 Logo", font=_pil_font(19, bold=False), fill=(180, 194, 218, 240))
        sd.text((x0 + 482, 1430), "1920x1080 Banner", font=_pil_font(19, bold=False), fill=(180, 194, 218, 240))
        sd.text((x0 + 482, 1462), "150x150 Badge", font=_pil_font(19, bold=False), fill=(180, 194, 218, 240))

    sheet_p = OUT_ROOT / "brand_showcase_sheet.png"
    sheet.convert("RGB").save(str(sheet_p), quality=95)
    return sheet_p


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    reaksa = load_character_sprites("reaksa")
    sitha = load_character_sprites("sitha")

    master_paths = _build_master_assets(reaksa, sitha)
    print(f"[BRAND:CHANNEL] Built {len(master_paths)} assets in output/channel/")

    series_paths: Dict[str, Dict[str, Path]] = {}
    for spec in SERIES_SPECS:
        slug = str(spec["slug"])
        series_paths[slug] = _build_series_assets(spec, reaksa, sitha)
        print(f"[BRAND:{slug.upper()}] Built 3 assets in output/{slug}/")

    sheet_p = _build_showcase_sheet(master_paths, series_paths)
    print(f"[BRAND:SHOWCASE] Saved unified brand board -> {sheet_p}")


if __name__ == "__main__":
    main()

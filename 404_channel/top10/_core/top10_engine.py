"""
404 Channel 4:5 Top 10 Music Countdown Renderer
Location: 404_channel/top10/_core/top10_engine.py

Renders 1080x1350 (4:5, 30fps) Top 10 countdown videos with:
  - Slow-drifting studio textured background + accent radial lighting
  - Beat-bouncing circular 404_channel_profile watermark top-right
  - Styled Artist Poster Cards (#10 -> #1) featuring textured backdrop, rank badge,
    era/label pill, signature track & milestone chips, animated stat bars, spinning vinyl crest,
    and beat-synced glowing rounded border (radius=22)
  - Dual animated cartoon hosts (Reaksa/Alex & Sitha) + subscribe_green_screen.mp4 outro
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
REACTION_CORE = CHANNEL_DIR / "reaction" / "_core"
for p in (CHANNEL_DIR, REACTION_CORE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from character_sprites import load_character_sprites
from reaction_engine import (
    FFMPEG,
    FPS,
    H,
    MV_H,
    MV_W,
    MV_X0,
    MV_X1,
    MV_Y0,
    MV_Y1,
    REAKSA_COLOR,
    ROOT_DIR,
    SITHA_COLOR,
    W,
    _alpha_composite_rgb,
    _build_host_pod_card,
    _build_mv_rounded_border_assets,
    _build_rounded_mask,
    _draw_beat_watermark,
    _draw_eq_bars,
    _draw_host_sprite,
    _ease_in_out,
    _ease_out_cubic,
    _load_chroma_keyed_frames,
    _pil_font,
    _prepare_404_circle_rgba,
    _render_caption_card,
    render_khmer_flex,
)


def _build_top10_header_chrome(show_title: str, cache_dir: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Return (header_premul_f32, header_inv_a_f32) for the top 404 TOP 10 chrome."""
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    f_badge = _pil_font(24, bold=True)
    draw.rounded_rectangle([36, 36, 224, 82], radius=23, fill=(255, 90, 31, 255))
    draw.text((54, 46), "404 TOP 10", font=f_badge, fill=(255, 255, 255, 255))

    title_im = render_khmer_flex(
        show_title,
        cache_dir,
        "header_top10_title",
        font_size=23,
        max_width=860,
        hex_color="E8ECF5",
        align="left",
        shadow=1,
        font_name="Battambang-Bold",
    )
    canvas.alpha_composite(title_im, (36, 92))
    arr = np.asarray(canvas, dtype=np.float32)
    a = arr[..., 3:4] / 255.0
    return arr[..., :3] * a, 1.0 - a


def _build_gold_champion_border(
    w: int, h: int, radius: int = 22, glow_pad: int = 26
) -> Tuple[Image.Image, Image.Image]:
    """Extra gold champion bloom + rounded stroke for Top 1 / #1 rank."""
    cw, ch = w + glow_pad * 2, h + glow_pad * 2
    g = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle(
        [glow_pad - 2, glow_pad - 2, glow_pad + w + 1, glow_pad + h + 1],
        radius=radius + 2,
        outline=(255, 212, 59, 225),
        width=11,
    )
    g = g.filter(ImageFilter.GaussianBlur(radius=15))

    ss = 2
    st = Image.new("RGBA", (cw * ss, ch * ss), (0, 0, 0, 0))
    ImageDraw.Draw(st).rounded_rectangle(
        [glow_pad * ss, glow_pad * ss, (glow_pad + w) * ss - 1, (glow_pad + h) * ss - 1],
        radius=radius * ss,
        outline=(255, 218, 82, 255),
        width=4 * ss,
    )
    return g, st.resize((cw, ch), Image.Resampling.LANCZOS)


class Top10StudioBG:
    """Smooth drifting background (textured studio or cosmic space multi-universe with twinkling stars & shooting stars)."""

    def __init__(
        self,
        bg_path: Path,
        chrome_premul: np.ndarray,
        chrome_inv_a: np.ndarray,
        bw: int = 270,
        bh: int = 338,
        bg_style: str = "studio",
    ):
        self.bg_style = str(bg_style or "studio").lower()
        self.is_space = self.bg_style == "space_universe"
        if self.is_space:
            bw, bh = 540, 675
        self.bw = bw
        self.bh = bh
        self.chrome_premul = chrome_premul
        self.chrome_inv_a = chrome_inv_a

        if bg_path.exists():
            bgr = cv2.imread(str(bg_path))
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        else:
            rgb = np.full((bh, bw, 3), 18 if self.is_space else 26, dtype=np.uint8)

        sh, sw = rgb.shape[:2]
        sc = max((bw * 1.16) / float(sw), (bh * 1.16) / float(sh))
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA)
        x0, y0 = (nw - bw) // 2, (nh - bh) // 2
        gain_bg = 0.72 if self.is_space else 0.34
        base = res[y0 : y0 + bh, x0 : x0 + bw].astype(np.float32) * gain_bg
        self.base = base

        yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
        nx = xx / float(bw) - 0.5
        ny = yy / float(bh) - 0.38
        self.rad_mask = np.exp(-3.4 * (nx * nx + ny * ny))[..., None].astype(np.float32)

        self.stars: List[Tuple[int, int, int, float, float, Tuple[int, int, int]]] = []
        self.shooting_stars: List[Tuple[float, float, float, float, float, float]] = []
        if self.is_space:
            rng_s = random.Random(4042026)
            star_cols = [
                (255, 255, 255),
                (198, 232, 255),
                (255, 234, 178),
                (218, 198, 255),
            ]
            for _ in range(150):
                sx = rng_s.randint(10, W - 11)
                sy = rng_s.randint(10, H - 11)
                rad = rng_s.choices([1, 2, 3], weights=[62, 30, 8])[0]
                ph = rng_s.uniform(0.0, math.tau)
                spd = rng_s.uniform(1.6, 4.4)
                col = rng_s.choice(star_cols)
                self.stars.append((sx, sy, rad, ph, spd, col))
            self.shooting_stars = [
                (1.5, 9.0, 120.0, 180.0, 520.0, 290.0),
                (4.8, 11.5, 940.0, 240.0, -560.0, 260.0),
                (8.2, 13.0, 260.0, 110.0, 620.0, 340.0),
            ]

    def render_frame(self, accent_rgb: Tuple[int, int, int], beat: float, t: float) -> np.ndarray:
        drift_deg = (2.6 if self.is_space else 4.5) * math.sin(t * 0.22)
        zoom = (1.04 if self.is_space else 1.05) + (0.022 if self.is_space else 0.03) * math.sin(t * 0.34)
        mat = cv2.getRotationMatrix2D((self.bw * 0.5, self.bh * 0.5), drift_deg, zoom)
        drifted = cv2.warpAffine(self.base, mat, (self.bw, self.bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        acc = np.array(accent_rgb, dtype=np.float32)[None, None, :]
        glow_str = (0.12 + 0.12 * beat) if self.is_space else (0.20 + 0.16 * beat)
        glow = acc * self.rad_mask * glow_str
        lit = np.clip(drifted + glow, 0, 255)
        up = cv2.resize(lit, (W, H), interpolation=cv2.INTER_CUBIC)
        if self.is_space:
            star_layer = np.zeros((H, W, 3), dtype=np.uint8)
            for sx, sy, rad, ph, spd, col in self.stars:
                tw = 0.28 + 0.72 * (0.5 + 0.5 * math.sin(t * spd + ph)) + 0.18 * beat
                scol = tuple(min(255, int(c * min(1.0, tw))) for c in col)
                cv2.circle(star_layer, (sx, sy), rad, scol, -1, lineType=cv2.LINE_AA)
                if rad >= 3 and tw > 0.75:
                    cv2.line(star_layer, (sx - 5, sy), (sx + 5, sy), scol, 1, lineType=cv2.LINE_AA)
                    cv2.line(star_layer, (sx, sy - 5), (sx, sy + 5), scol, 1, lineType=cv2.LINE_AA)
            for t0, period, x0, y0, vx, vy in self.shooting_stars:
                cyc = (t - t0) % period
                if 0.0 <= cyc <= 0.72:
                    u = cyc / 0.72
                    hx = x0 + vx * u
                    hy = y0 + vy * u
                    tx = hx - vx * 0.14
                    ty = hy - vy * 0.14
                    fade = math.sin(u * math.pi)
                    c_head = (min(255, int(255 * fade)), min(255, int(246 * fade)), min(255, int(210 * fade)))
                    cv2.line(star_layer, (int(tx), int(ty)), (int(hx), int(hy)), c_head, 2, lineType=cv2.LINE_AA)
                    cv2.circle(star_layer, (int(hx), int(hy)), 3, c_head, -1, lineType=cv2.LINE_AA)
            up = np.clip(up + star_layer.astype(np.float32), 0, 255)
        out = up * self.chrome_inv_a + self.chrome_premul
        return np.clip(out, 0, 255).astype(np.uint8)


def _load_cover_rgb(bg_path: Path, w: int, h: int, darkness: float = 0.28) -> Image.Image:
    if bg_path.exists():
        bgr = cv2.imread(str(bg_path))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        sh, sw = rgb.shape[:2]
        sc = max(w / float(sw), h / float(sh))
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
        x0, y0 = (nw - w) // 2, (nh - h) // 2
        arr = res[y0 : y0 + h, x0 : x0 + w].astype(np.float32) * darkness
    else:
        arr = np.full((h, w, 3), 24.0, dtype=np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def _build_vinyl_disc(monogram: str, accent_rgb: Tuple[int, int, int], is_champion: bool = False, size: int = 290) -> Image.Image:
    """Create a sleek high-contrast spinning vinyl record crest with center monogram."""
    disc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    cx, cy = size // 2, size // 2
    r_out = size // 2 - 4

    # Outer vinyl body + metallic rim
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=(16, 18, 24, 255), outline=(255, 255, 255, 70), width=3)
    for gr in range(r_out - 14, 58, -11):
        d.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], outline=(48, 52, 66, 150), width=2)

    # Diagonal sheen wedges
    d.pieslice([cx - r_out + 4, cy - r_out + 4, cx + r_out - 4, cy + r_out - 4], start=300, end=338, fill=(255, 255, 255, 24))
    d.pieslice([cx - r_out + 4, cy - r_out + 4, cx + r_out - 4, cy + r_out - 4], start=120, end=158, fill=(255, 255, 255, 24))

    # Colored center label
    r_lbl = 58
    rim_col = (255, 224, 96, 255) if is_champion else (255, 255, 255, 235)
    d.ellipse([cx - r_lbl, cy - r_lbl, cx + r_lbl, cy + r_lbl], fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 255), outline=rim_col, width=4)

    f_mono = _pil_font(40, bold=True)
    tb = d.textbbox((0, 0), monogram, font=f_mono)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    txt_col = (14, 16, 24, 255) if sum(accent_rgb) > 420 else (255, 255, 255, 255)
    d.text((cx - tw // 2 - tb[0], cy - th // 2 - tb[1] - 2), monogram, font=f_mono, fill=txt_col)
    return disc


def _render_top10_cover_card(ep: dict, cache_dir: Path) -> Tuple[Image.Image, Image.Image]:
    """Create the Intro Top 10 Hero Cover Card + Mystery #1 vinyl."""
    bg_p = ROOT_DIR / str(ep.get("cover_bg", "assets/background/img022.jpg"))
    card = _load_cover_rgb(bg_p, MV_W, MV_H, darkness=0.34)
    d = ImageDraw.Draw(card)

    # Diagonal right-side spotlight
    spot = Image.new("RGBA", (MV_W, MV_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(spot)
    sd.ellipse([MV_W - 430, -40, MV_W + 60, MV_H + 40], fill=(255, 118, 32, 44))
    spot = spot.filter(ImageFilter.GaussianBlur(radius=36))
    card = Image.alpha_composite(card, spot)
    d = ImageDraw.Draw(card)

    # Top pill (dynamically sized to text width)
    f_tag = _pil_font(18, bold=True)
    tag_txt = "404 CHANNEL SPECIAL COUNTDOWN"
    tb_tag = d.textbbox((0, 0), tag_txt, font=f_tag)
    tag_w = tb_tag[2] - tb_tag[0] + 40
    d.rounded_rectangle([38, 34, 38 + tag_w, 74], radius=19, fill=(255, 90, 31, 240), outline=(255, 224, 130, 235), width=2)
    d.text((58 - tb_tag[0], 44 - tb_tag[1]), tag_txt, font=f_tag, fill=(255, 255, 255, 255))

    # Big TOP 10 English display
    f_big = _pil_font(86, bold=True)
    d.text((40, 96), "TOP 10", font=f_big, fill=(255, 212, 59, 255))
    sub_en = str(ep.get("cover_en_subtitle", "KHMER RAPPERS"))
    f_sub = _pil_font(36 if len(sub_en) > 15 else 44, bold=True)
    d.text((42, 198 if len(sub_en) > 15 else 194), sub_en, font=f_sub, fill=(255, 255, 255, 255))

    km_title = render_khmer_flex(
        str(ep.get("cover_khmer_title", "តារារ៉េបខ្មែរកំពូលទាំង ១០!")),
        cache_dir,
        "cover_km_title",
        font_size=44,
        max_width=620,
        hex_color="FF8A3D",
        align="left",
        shadow=2,
        font_name="Battambang-Black",
    )
    card.alpha_composite(km_title, (40, 266))

    # 10 -> 1 Countdown strip
    d.rounded_rectangle([40, 366, 610, 440], radius=20, fill=(14, 17, 26, 220), outline=(255, 170, 64, 190), width=2)
    f_cd = _pil_font(24, bold=True)
    d.text((64, 390), "#10  ›  #7  ›  #4  ›  #3  ›  #2  ›  #1 ?", font=f_cd, fill=(255, 224, 130, 255))

    km_hosts = render_khmer_flex(
        "វិភាគ & ដាក់ចំណាត់ថ្នាក់ដោយ រក្សា (Alex) & ស៊ីថា",
        cache_dir,
        "cover_hosts",
        font_size=26,
        max_width=610,
        hex_color="DCE4F5",
        align="left",
        shadow=1,
        font_name="Battambang-Bold",
    )
    card.alpha_composite(km_hosts, (42, 468))

    mystery_vinyl = _build_vinyl_disc("#1?", (255, 198, 48), is_champion=True, size=290)
    return card, mystery_vinyl


def _fit_text_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_sz: int, min_sz: int = 18, bold: bool = True):
    for sz in range(start_sz, min_sz - 1, -1):
        f = _pil_font(sz, bold=bold)
        tb = draw.textbbox((0, 0), text, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, tb
    f = _pil_font(min_sz, bold=bold)
    return f, draw.textbbox((0, 0), text, font=f)


def _ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def _apply_flash_spark_fx(
    img_rgb: np.ndarray,
    u: float,
    is_exit: bool = False,
    beat: float = 0.5,
    seed: int = 404,
) -> np.ndarray:
    """Apply bright flash bloom + flying golden/cyan spark burst particles for favorite-song highlight transitions."""
    u = max(0.0, min(1.0, u))
    h, w = img_rgb.shape[:2]
    out = img_rgb.astype(np.float32)

    # Radial center white-gold flash burst
    flash_strength = (u ** 1.4 if is_exit else math.exp(-u * 5.2))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx / float(w)) - 0.5
    ny = (yy / float(h)) - 0.5
    rad = np.exp(-5.0 * (nx * nx + ny * ny))[..., None]
    flash_rgb = np.array([255.0, 232.0, 168.0], dtype=np.float32)[None, None, :]
    out = np.clip(out + flash_rgb * rad * (0.78 * flash_strength + 0.14 * flash_strength), 0, 255)

    # Flying spark burst particles radiating outward
    canvas_u8 = out.astype(np.uint8)
    rng = random.Random(seed + (101 if is_exit else 0))
    n_sparks = 22
    t_burst = (1.0 - u) if is_exit else u
    alpha_spark = max(0.0, min(1.0, (1.0 - t_burst * 0.92)))
    if alpha_spark > 0.05:
        for _ in range(n_sparks):
            ang = rng.uniform(0.0, math.tau)
            spd = rng.uniform(110.0, 260.0)
            r_now = 18.0 + spd * t_burst
            r_tail = max(4.0, r_now - rng.uniform(18.0, 42.0))
            sx0 = int(round(w * 0.5 + math.cos(ang) * r_tail))
            sy0 = int(round(h * 0.5 + math.sin(ang) * r_tail))
            sx1 = int(round(w * 0.5 + math.cos(ang) * r_now))
            sy1 = int(round(h * 0.5 + math.sin(ang) * r_now))
            col = rng.choice([(255, 224, 96), (255, 255, 255), (86, 226, 255), (255, 148, 56)])
            col_s = tuple(int(c * alpha_spark) for c in col)
            cv2.line(canvas_u8, (sx0, sy0), (sx1, sy1), col_s, thickness=rng.choice([2, 3]), lineType=cv2.LINE_AA)
            cv2.circle(canvas_u8, (sx1, sy1), rng.choice([2, 3, 4]), (255, 255, 255), -1, lineType=cv2.LINE_AA)
    return canvas_u8


def _render_album_track_tile(
    track: Dict[str, Any],
    idx: int,
    thumb_path: Optional[Path],
    accent: Tuple[int, int, int],
    cache_dir: Path,
    sid: str,
) -> Image.Image:
    """Render one 252x46 playlist item pill for the animated in-order track grid."""
    tw, th = 252, 46
    is_fav = bool(track.get("is_fav", False))
    tile = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    fill_c = (38, 30, 14, 240) if is_fav else (16, 20, 32, 232)
    out_c = (255, 212, 59, 250) if is_fav else (accent[0], accent[1], accent[2], 185)
    d.rounded_rectangle([0, 0, tw - 1, th - 1], radius=12, fill=fill_c, outline=out_c, width=2)

    # 36x36 rounded track thumbnail on left
    sz = 36
    th_im: Optional[Image.Image] = None
    if thumb_path is not None and thumb_path.exists():
        bgr = cv2.imread(str(thumb_path))
        if bgr is not None:
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            sh, sw = rgb.shape[:2]
            sc = max(sz / float(sw), sz / float(sh))
            nw, nh = int(round(sw * sc)), int(round(sh * sc))
            res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA)
            x0, y0 = (nw - sz) // 2, (nh - sz) // 2
            th_im = Image.fromarray(res[y0 : y0 + sz, x0 : x0 + sz], mode="RGB").convert("RGBA")
    if th_im is None:
        th_im = Image.new("RGBA", (sz, sz), (accent[0], accent[1], accent[2], 210))
        ImageDraw.Draw(th_im).text((9, 9), f"{idx + 1}", font=_pil_font(16, bold=True), fill=(255, 255, 255, 255))
    tmask = Image.new("L", (sz, sz), 0)
    ImageDraw.Draw(tmask).rounded_rectangle([0, 0, sz - 1, sz - 1], radius=8, fill=255)
    th_im.putalpha(tmask)
    tile.alpha_composite(th_im, (5, 5))

    # Track number badge + Title via render_khmer_flex (handles Khmer + English cleanly)
    num_lbl = f"{idx + 1}."
    f_n = _pil_font(13, bold=True)
    d.text((46, 5), num_lbl, font=f_n, fill=(255, 218, 86, 255) if is_fav else (178, 194, 224, 255))
    if is_fav:
        # Compact vector star badge on top-right
        sx, sy = tw - 14, 11
        star_pts = [
            (sx, sy - 6), (sx + 2, sy - 2), (sx + 6, sy - 2), (sx + 3, sy + 1),
            (sx + 4, sy + 6), (sx, sy + 3), (sx - 4, sy + 6), (sx - 3, sy + 1),
            (sx - 6, sy - 2), (sx - 2, sy - 2),
        ]
        d.polygon(star_pts, fill=(255, 214, 59, 255))

    title_txt = str(track.get("title", f"Track {idx + 1}"))
    h6 = hashlib.md5(title_txt.encode("utf-8")).hexdigest()[:6]
    t_im = render_khmer_flex(
        title_txt,
        cache_dir,
        f"trk_lbl_{sid}_{idx:02d}_{h6}",
        font_size=15,
        max_width=174 if is_fav else 192,
        hex_color="FFE484" if is_fav else "FFFFFF",
        align="left",
        shadow=0,
        font_name="Battambang-Bold",
    )
    if t_im.height > 26:
        sc_h = 24.0 / float(t_im.height)
        t_im = t_im.resize((max(8, int(round(t_im.width * sc_h))), 24), Image.Resampling.LANCZOS)
    tile.alpha_composite(t_im, (46, 20 if t_im.height <= 22 else 18))
    return tile


def _render_collab_page(
    artists: List[Dict[str, Any]],
    collabs_dir: Path,
    accent: Tuple[int, int, int],
    is_solo: bool = False,
    solo_note: str = "",
) -> Image.Image:
    """Render 532x112 collaborating artist portrait strip (or solo instrument callout)."""
    pw, ph = 532, 112
    panel = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle([0, 0, pw - 1, ph - 1], radius=16, fill=(14, 17, 28, 224), outline=(accent[0], accent[1], accent[2], 185), width=2)

    if is_solo or not artists:
        d.text((16, 12), "SOLO ARTIST PROJECT  •  NO COLLABS", font=_pil_font(15, bold=True), fill=(255, 214, 72, 255))
        note = solo_note or "Original Solo Flow & Traditional Khmer Instruments"
        f_n, _ = _fit_text_font(d, note, max_w=496, start_sz=21, min_sz=14, bold=True)
        d.text((16, 48), note, font=f_n, fill=(238, 244, 255, 255))
        return panel

    d.text((14, 8), "FEATURING & COLLAB ARTISTS:", font=_pil_font(13, bold=True), fill=(196, 208, 232, 245))
    n = min(5, len(artists))
    slot_w = (pw - 24) // max(1, n)
    av_sz = 54
    for i, art in enumerate(artists[:5]):
        cx = 12 + slot_w * i + slot_w // 2
        cy = 56
        slug = str(art.get("slug", "")).strip()
        p_img = collabs_dir / f"{slug}.png" if slug else None
        av: Optional[Image.Image] = None
        if p_img is not None and p_img.exists():
            bgr = cv2.imread(str(p_img))
            if bgr is not None:
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                sh, sw = rgb.shape[:2]
                sc = max(av_sz / float(sw), av_sz / float(sh))
                nw, nh = int(round(sw * sc)), int(round(sh * sc))
                res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_AREA)
                x0, y0 = (nw - av_sz) // 2, (nh - av_sz) // 2
                av = Image.fromarray(res[y0 : y0 + av_sz, x0 : x0 + av_sz], mode="RGB").convert("RGBA")
        if av is None:
            av = Image.new("RGBA", (av_sz, av_sz), (accent[0], accent[1], accent[2], 220))
            inits = str(art.get("name", "?"))[:2].upper()
            ImageDraw.Draw(av).text((13, 15), inits, font=_pil_font(20, bold=True), fill=(255, 255, 255, 255))

        cmask = Image.new("L", (av_sz, av_sz), 0)
        ImageDraw.Draw(cmask).ellipse([0, 0, av_sz - 1, av_sz - 1], fill=255)
        av.putalpha(cmask)
        d.ellipse([cx - av_sz // 2 - 2, cy - av_sz // 2 - 2, cx + av_sz // 2 + 2, cy + av_sz // 2 + 2], fill=(255, 255, 255, 235))
        panel.alpha_composite(av, (cx - av_sz // 2, cy - av_sz // 2))

        nm = str(art.get("name", ""))
        f_nm, tb_nm = _fit_text_font(d, nm, max_w=slot_w - 6, start_sz=13, min_sz=10, bold=True)
        d.text((cx - (tb_nm[2] - tb_nm[0]) // 2 - tb_nm[0], 89), nm, font=f_nm, fill=(255, 240, 200, 255))
    return panel


MEDIA_BOX_X, MEDIA_BOX_Y = 586, 98
MEDIA_BOX_W, MEDIA_BOX_H = 396, 344
MOTION_FX_LIST = ("pop_up", "zoom_in", "zoom_out", "fade", "glitch", "slide_up")


def _load_album_revival_assets(
    ep_dir: Path,
    seg: dict,
    media_dir: Path,
    cache_dir: Path,
    box_w: int = MEDIA_BOX_W,
    box_h: int = MEDIA_BOX_H,
) -> Optional[Dict[str, Any]]:
    """Pre-load animated playlist tiles, paginated collab portrait strips, and highlight song MV frames."""
    if not seg.get("playlist_tracks"):
        return None
    sid = str(seg["id"])
    accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 90, 31]))
    tracks = list(seg.get("playlist_tracks", []))
    tracks_dir = media_dir / "tracks"
    tiles: List[Image.Image] = []
    for idx, tr in enumerate(tracks):
        tp = tracks_dir / f"track_{idx + 1:02d}.png"
        if not tp.exists():
            alt = media_dir / f"evidence_{(idx % 3) + 1:02d}.png"
            tp = alt if alt.exists() else tp
        tiles.append(_render_album_track_tile(tr, idx, tp, accent, cache_dir, sid))

    collabs = list(seg.get("collab_artists", []))
    collabs_dir = media_dir / "collabs"
    is_solo = bool(seg.get("is_solo", False))
    solo_note = str(seg.get("solo_note", ""))
    collab_pages: List[Image.Image] = []
    if is_solo or not collabs:
        collab_pages.append(_render_collab_page([], collabs_dir, accent, is_solo=True, solo_note=solo_note))
    else:
        for i in range(0, len(collabs), 5):
            collab_pages.append(_render_collab_page(collabs[i : i + 5], collabs_dir, accent, is_solo=False))

    hl_frames: List[np.ndarray] = []
    hw = seg.get("highlight_window")
    if isinstance(hw, dict) and hw.get("video"):
        vp = Path(str(hw["video"]))
        if not vp.is_absolute():
            vp = (ep_dir / vp) if (ep_dir / vp).exists() else (ROOT_DIR / vp)
        if vp.exists() and vp.stat().st_size > 10_000:
            cmd = [
                FFMPEG, "-hide_banner", "-loglevel", "error",
                "-i", str(vp),
                "-vf", f"scale={box_w}:{box_h}:force_original_aspect_ratio=increase,crop={box_w}:{box_h},fps={FPS}",
                "-frames:v", "400",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
            ]
            raw = subprocess.check_output(cmd)
            fb = box_w * box_h * 3
            for i in range(len(raw) // fb):
                hl_frames.append(np.frombuffer(raw[i * fb : (i + 1) * fb], dtype=np.uint8).reshape((box_h, box_w, 3)).copy())

    return {"tiles": tiles, "collab_pages": collab_pages, "hl_frames": hl_frames}


def _render_rank_poster_card(seg: dict, cache_dir: Path) -> Tuple[Image.Image, Image.Image]:
    """Pre-render base 1008x567 Styled Artist Poster Card + matching spinning Vinyl disc."""
    sid = str(seg["id"])
    rank_num = int(seg["rank"])
    accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 90, 31]))
    is_champ = rank_num == 1
    bg_path = ROOT_DIR / str(seg.get("card_bg", "assets/background/img034.jpg"))

    card = _load_cover_rgb(bg_path, MV_W, MV_H, darkness=0.28)
    # Soft gradient & accent lighting
    glow = Image.new("RGBA", (MV_W, MV_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([MV_W - 440, -60, MV_W + 70, MV_H + 60], fill=(accent[0], accent[1], accent[2], 62))
    gd.ellipse([-80, -80, 360, 290], fill=(accent[0], accent[1], accent[2], 38))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=38))
    card = Image.alpha_composite(card, glow)
    d = ImageDraw.Draw(card)

    # Top-left Rank Badge (crisp vector crown for #1 — no missing Unicode tofu)
    badge_w = 166 if is_champ else (156 if rank_num < 10 else 172)
    badge_fill = (255, 198, 42, 255) if is_champ else (accent[0], accent[1], accent[2], 245)
    badge_txt_col = (14, 16, 24, 255) if is_champ or sum(accent) > 450 else (255, 255, 255, 255)
    d.rounded_rectangle([32, 28, 32 + badge_w, 96], radius=22, fill=badge_fill, outline=(255, 255, 255, 235), width=3)
    if is_champ:
        # Crisp vector 3-point crown + "#1"
        cx_cr, cy_cr = 66, 63
        crown_pts = [
            (cx_cr - 18, cy_cr + 12),
            (cx_cr - 20, cy_cr - 10),
            (cx_cr - 9, cy_cr + 1),
            (cx_cr, cy_cr - 14),
            (cx_cr + 9, cy_cr + 1),
            (cx_cr + 20, cy_cr - 10),
            (cx_cr + 18, cy_cr + 12),
        ]
        d.polygon(crown_pts, fill=(18, 20, 28, 255))
        d.rectangle([cx_cr - 18, cy_cr + 14, cx_cr + 18, cy_cr + 18], fill=(18, 20, 28, 255))
        f_rk = _pil_font(38, bold=True)
        d.text((98, 42), "#1", font=f_rk, fill=badge_txt_col)
    else:
        rank_lbl = f"RANK #{rank_num}"
        f_rk = _pil_font(30, bold=True)
        tb_r = d.textbbox((0, 0), rank_lbl, font=f_rk)
        rw, rh = tb_r[2] - tb_r[0], tb_r[3] - tb_r[1]
        d.text((32 + (badge_w - rw) // 2 - tb_r[0], 28 + (68 - rh) // 2 - tb_r[1] - 1), rank_lbl, font=f_rk, fill=badge_txt_col)

    # Top-center-right 10->1 dot tracker
    dot_x0 = 230
    for r_i, val in enumerate(range(10, 0, -1)):
        cx_d = dot_x0 + r_i * 34
        cy_d = 62
        active_d = val == rank_num
        passed_d = val > rank_num
        rad = 11 if active_d else 7
        col_d = (255, 220, 72, 255) if active_d else ((accent[0], accent[1], accent[2], 210) if passed_d else (90, 98, 122, 130))
        d.ellipse([cx_d - rad, cy_d - rad, cx_d + rad, cy_d + rad], fill=col_d, outline=(255, 255, 255, 220) if active_d else None, width=2)

    # Top-right Era / Label pill
    era = str(seg.get("era_label", "KHMER HIP-HOP")).upper()
    f_era = _pil_font(18, bold=True)
    tb_e = d.textbbox((0, 0), era, font=f_era)
    ew = tb_e[2] - tb_e[0] + 32
    d.rounded_rectangle([MV_W - 28 - ew, 34, MV_W - 28, 72], radius=19, fill=(14, 17, 26, 225), outline=(accent[0], accent[1], accent[2], 220), width=2)
    d.text((MV_W - 28 - ew + 16, 44), era, font=f_era, fill=(255, 236, 178, 255) if is_champ else (238, 242, 252, 255))

    # Artist / Song English Hero Name (keep strictly left of MEDIA_BOX_X=586)
    is_album_revival = bool(seg.get("playlist_tracks"))
    artist_en = str(seg.get("artist_en", "")).upper()
    if is_album_revival:
        f_name, _ = _fit_text_font(d, artist_en, max_w=526, start_sz=44, min_sz=26, bold=True)
        d.text((34, 108), artist_en, font=f_name, fill=(255, 255, 255, 255))

        artist_km = str(seg.get("artist_km", ""))
        if artist_km:
            km_h6 = hashlib.md5(artist_km.encode("utf-8")).hexdigest()[:6]
            km_im = render_khmer_flex(
                artist_km,
                cache_dir,
                f"poster_km_{sid}_{km_h6}",
                font_size=19,
                max_width=526,
                hex_color="FFD43B" if is_champ else "9CEBFF",
                align="left",
                shadow=1,
                font_name="Battambang-Bold",
            )
            card.alpha_composite(km_im, (34, 156))

        milestone = str(seg.get("milestone", ""))
        if milestone:
            ms_im = render_khmer_flex(
                milestone,
                cache_dir,
                f"poster_chip_{sid}_0_v5",
                font_size=15,
                max_width=504,
                hex_color="FFFFFF",
                align="left",
                shadow=0,
                font_name="Battambang-Bold",
            )
            pw = min(532, ms_im.width + 26)
            ph = max(32, ms_im.height + 10)
            d.rounded_rectangle([34, 194, 34 + pw, 194 + ph], radius=11, fill=(16, 20, 30, 224), outline=(accent[0], accent[1], accent[2], 185), width=2)
            card.alpha_composite(ms_im, (47, 194 + (ph - ms_im.height) // 2))

        # Playlist showcase panel shell [34, 234, 566, 422] (animated tiles composite dynamically per frame)
        d.rounded_rectangle([34, 234, 566, 422], radius=16, fill=(12, 15, 24, 210), outline=(accent[0], accent[1], accent[2], 165), width=2)
        d.text((48, 242), "PLAYLIST TRACKS  •  SITHA FAVS IN GOLD", font=_pil_font(13, bold=True), fill=(255, 218, 92, 245))
        monogram = str(seg.get("monogram", artist_en[:2] or "404")).upper()
        vinyl = _build_vinyl_disc(monogram, accent, is_champion=is_champ, size=290)
        return card, vinyl, 426

    name_sz = 52 if len(artist_en) <= 11 else (42 if len(artist_en) <= 14 else 35)
    f_name = _pil_font(name_sz, bold=True)
    d.text((34, 122 if name_sz < 44 else 118), artist_en, font=f_name, fill=(255, 255, 255, 255))

    # Khmer Subtitle (prevent overlap with chips below via dynamic chip_y)
    artist_km = str(seg.get("artist_km", ""))
    chip_y = 234
    if artist_km:
        km_im = render_khmer_flex(
            artist_km,
            cache_dir,
            f"poster_km_{sid}_v5",
            font_size=21,
            max_width=532,
            hex_color="FFD43B" if is_champ else "DCE4F5",
            align="left",
            shadow=1,
            font_name="Battambang-Bold",
        )
        card.alpha_composite(km_im, (34, 180))
        chip_y = max(230, 180 + km_im.height + 10)

    # Signature Track & Milestone pills (compact left-column fit leaving x>=586 clear for media box)
    sig_track = str(seg.get("signature_track", ""))
    milestone = str(seg.get("milestone", ""))
    for c_i, chip_txt in enumerate((sig_track, milestone)):
        if not chip_txt:
            continue
        chip_im = render_khmer_flex(
            chip_txt,
            cache_dir,
            f"poster_chip_{sid}_{c_i}_v5",
            font_size=17,
            max_width=508,
            hex_color="FFFFFF",
            align="left",
            shadow=0,
            font_name="Battambang-Bold",
        )
        pill_w = min(540, chip_im.width + 30)
        pill_h = max(36, chip_im.height + 12)
        d.rounded_rectangle(
            [34, chip_y, 34 + pill_w, chip_y + pill_h],
            radius=13,
            fill=(16, 20, 30, 224),
            outline=(accent[0], accent[1], accent[2], 185),
            width=2,
        )
        card.alpha_composite(chip_im, (49, chip_y + (pill_h - chip_im.height) // 2))
        chip_y += pill_h + 8

    # Stat Bars background tracks (animated fill happens per-frame)
    f_stat = _pil_font(18, bold=True)
    stat_labels = ("FLOW", "IMPACT", "LEGACY")
    stats = list(seg.get("stats", [88, 90, 92]))
    bar_y_base = min(432, max(388, chip_y + 10))
    for idx, (lbl, val) in enumerate(zip(stat_labels, stats)):
        ry = bar_y_base + idx * 40
        d.text((34, ry), lbl, font=f_stat, fill=(196, 206, 226, 255))
        d.rounded_rectangle([124, ry + 2, 502, ry + 20], radius=9, fill=(24, 28, 42, 235), outline=(72, 82, 108, 160), width=1)
        d.text((514, ry), f"{int(val)}", font=f_stat, fill=(255, 224, 120, 255) if is_champ else (238, 244, 255, 255))

    monogram = str(seg.get("monogram", artist_en[:2] or "404")).upper()
    vinyl = _build_vinyl_disc(monogram, accent, is_champion=is_champ, size=290)
    return card, vinyl, bar_y_base


def _load_artist_media_pack(media_dir: Path, box_w: int = MEDIA_BOX_W, box_h: int = MEDIA_BOX_H) -> Optional[Dict[str, Any]]:
    """Load real artist video frames (30fps) & 3 evidence stills resized cleanly to media box."""
    if not media_dir.exists():
        return None
    clip_p = media_dir / "clip.mp4"
    stills_rgb: List[np.ndarray] = []
    for i in range(1, 4):
        sp = media_dir / f"evidence_{i:02d}.png"
        if sp.exists():
            bgr = cv2.imread(str(sp))
            if bgr is not None:
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                sh, sw = rgb.shape[:2]
                sc = max(box_w / float(sw), box_h / float(sh))
                nw, nh = int(round(sw * sc)), int(round(sh * sc))
                res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
                x0, y0 = (nw - box_w) // 2, (nh - box_h) // 2
                stills_rgb.append(res[y0 : y0 + box_h, x0 : x0 + box_w].copy())

    video_frames: List[np.ndarray] = []
    if clip_p.exists() and clip_p.stat().st_size > 20_000:
        cmd = [
            FFMPEG, "-hide_banner", "-loglevel", "error",
            "-i", str(clip_p),
            "-vf", f"scale={box_w}:{box_h}:force_original_aspect_ratio=increase,crop={box_w}:{box_h},fps={FPS}",
            "-frames:v", "660",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1",
        ]
        raw = subprocess.check_output(cmd)
        fbytes = box_w * box_h * 3
        n_vid = len(raw) // fbytes
        for idx in range(n_vid):
            arr = np.frombuffer(raw[idx * fbytes : (idx + 1) * fbytes], dtype=np.uint8).reshape((box_h, box_w, 3)).copy()
            video_frames.append(arr)

    if not video_frames and not stills_rgb:
        return None
    print(f"[MEDIA] Loaded {media_dir.name}: {len(video_frames)} video frames + {len(stills_rgb)} evidence photos")
    return {"video": video_frames, "stills": stills_rgb}


def _zoom_crop_rgb(img: np.ndarray, scale: float) -> np.ndarray:
    h, w = img.shape[:2]
    if abs(scale - 1.0) < 0.005:
        return img
    if scale > 1.0:
        cw = max(16, int(round(w / scale)))
        ch = max(16, int(round(h / scale)))
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        return cv2.resize(img[y0 : y0 + ch, x0 : x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
    nw = max(16, int(round(w * scale)))
    nh = max(16, int(round(h * scale)))
    small = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    out = np.zeros_like(img)
    px, py = (w - nw) // 2, (h - nh) // 2
    out[py : py + nh, px : px + nw] = small
    return out


def _apply_motion_fx(
    img_rgb: np.ndarray,
    prev_rgb: Optional[np.ndarray],
    effect: str,
    u_trans: float,
    t_in_shot: float,
    beat: float,
) -> np.ndarray:
    """Apply randomized motion animation (pop_up, zoom_in, zoom_out, fade, glitch, slide_up)."""
    h, w = img_rgb.shape[:2]
    u = max(0.0, min(1.0, u_trans))
    bg_ref = prev_rgb if prev_rgb is not None else np.zeros_like(img_rgb)

    if effect == "pop_up":
        c1, c3 = 1.60, 2.60
        sc = 0.72 + 0.28 * (1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)) if u < 1.0 else (1.0 + 0.025 * beat)
        frame = _zoom_crop_rgb(img_rgb, max(0.55, sc))
        if u < 0.35:
            a = _ease_out_cubic(u / 0.35)
            frame = np.clip(frame.astype(np.float32) * a + bg_ref.astype(np.float32) * (1.0 - a), 0, 255).astype(np.uint8)
        flash = max(0.0, 1.0 - u * 3.0) * 35.0
        return np.clip(frame.astype(np.float32) + flash, 0, 255).astype(np.uint8)

    if effect == "zoom_in":
        sc = 1.00 + 0.14 * min(1.0, t_in_shot / 3.4) + 0.02 * beat
        frame = _zoom_crop_rgb(img_rgb, sc)
        if u < 0.70:
            a = _ease_out_cubic(u / 0.70)
            frame = np.clip(frame.astype(np.float32) * a + bg_ref.astype(np.float32) * (1.0 - a), 0, 255).astype(np.uint8)
        return frame

    if effect == "zoom_out":
        eu = _ease_out_cubic(u)
        sc = 1.24 - 0.24 * eu + 0.02 * beat
        frame = _zoom_crop_rgb(img_rgb, sc)
        if u < 0.55:
            a = _ease_out_cubic(u / 0.55)
            frame = np.clip(frame.astype(np.float32) * a + bg_ref.astype(np.float32) * (1.0 - a), 0, 255).astype(np.uint8)
        return frame

    if effect == "fade":
        a = _ease_in_out(u)
        sc = 1.04 - 0.04 * a + 0.015 * beat
        cur = _zoom_crop_rgb(img_rgb, sc).astype(np.float32)
        return np.clip(cur * a + bg_ref.astype(np.float32) * (1.0 - a), 0, 255).astype(np.uint8)

    if effect == "glitch":
        frame = img_rgb.copy()
        decay = max(0.0, 1.0 - u * 1.15)
        if decay > 0.04:
            dx_rgb = max(2, int(round(11 * decay)))
            gl = frame.copy()
            gl[:, dx_rgb:, 0] = frame[:, :-dx_rgb, 0]
            gl[:, :-dx_rgb, 2] = frame[:, dx_rgb:, 2]
            seed_step = int(t_in_shot * 24)
            rng_g = random.Random(seed_step + 77)
            for _ in range(4):
                y0 = rng_g.randint(0, max(1, h - 44))
                sh_h = rng_g.randint(14, 38)
                shift = rng_g.randint(-18, 18)
                gl[y0 : y0 + sh_h] = np.roll(gl[y0 : y0 + sh_h], int(shift * decay), axis=1)
            return np.clip(gl.astype(np.float32) + 18.0 * decay, 0, 255).astype(np.uint8)
        return _zoom_crop_rgb(frame, 1.0 + 0.02 * beat)

    # slide_up
    eu = _ease_out_cubic(u)
    dy = int(round(68 * (1.0 - eu)))
    if dy <= 1:
        return _zoom_crop_rgb(img_rgb, 1.0 + 0.02 * beat)
    canvas = bg_ref.copy()
    canvas[: h - dy] = img_rgb[dy:]
    return canvas


def _sample_rank_media_frame(
    media_pack: Dict[str, Any],
    rank_num: int,
    t_local: float,
    t_global: float,
    beat: float,
) -> Tuple[np.ndarray, str]:
    """Select video/evidence shot & apply deterministic randomized motion FX."""
    vid = media_pack.get("video", [])
    stills = media_pack.get("stills", [])

    # Multi-shot cycle alternating Live Video & Evidence 1/2/3 every ~3.5-4.4s
    shot_windows = [
        (0.0, 4.4, "video", "● ARTIST VIDEO"),
        (4.4, 7.8, "still_0", "📸 EVIDENCE 1/3"),
        (7.8, 11.2, "still_1", "🎤 LIVE / MV"),
        (11.2, 15.0, "video", "● ARTIST VIDEO"),
        (15.0, 18.6, "still_2", "🔥 STAGE / VIBE"),
        (18.6, 40.0, "video", "● ARTIST VIDEO"),
    ]
    shot_idx = 0
    s_start = 0.0
    src_kind = "video"
    badge_txt = "● ARTIST VIDEO"
    for idx, (t0, t1, sk, lbl) in enumerate(shot_windows):
        if t_local < t1:
            shot_idx, s_start, src_kind, badge_txt = idx, t0, sk, lbl
            break

    def _get_raw(sk_name: str, t_rel: float) -> np.ndarray:
        if sk_name == "video" and vid:
            f_i = int(round(t_rel * FPS)) % len(vid)
            return vid[f_i]
        if sk_name.startswith("still_") and stills:
            si = int(sk_name.split("_")[1]) % len(stills)
            return stills[si]
        if vid:
            return vid[int(round(t_rel * FPS)) % len(vid)]
        return stills[0]

    cur_raw = _get_raw(src_kind, t_local)
    prev_sk = shot_windows[shot_idx - 1][2] if shot_idx > 0 else None
    prev_raw = _get_raw(prev_sk, max(0.0, s_start - 0.03)) if prev_sk else None

    rng = random.Random(40400 + rank_num * 37 + shot_idx * 13)
    if src_kind == "video":
        fx = rng.choice(["zoom_out", "pop_up", "glitch", "fade", "slide_up"])
    else:
        fx = rng.choice(MOTION_FX_LIST)

    t_in_shot = max(0.0, t_local - s_start)
    u_trans = min(1.0, t_in_shot / 0.42)
    out = _apply_motion_fx(cur_raw, prev_raw, fx, u_trans, t_in_shot, beat)
    return out, badge_txt


def _overlay_animated_poster(
    base_card: Image.Image,
    vinyl: Image.Image,
    t_local: float,
    t: float,
    beat: float,
    accent: Tuple[int, int, int],
    stats: Optional[List[int]] = None,
    bar_y_base: int = 392,
    media_pack: Optional[Dict[str, Any]] = None,
    media_mask: Optional[np.ndarray] = None,
    rank_num: int = 10,
    album_assets: Optional[Dict[str, Any]] = None,
    playlist_reveal_times: Optional[List[float]] = None,
    highlight_window: Optional[Dict[str, Any]] = None,
) -> np.ndarray:
    """Composite live artist video/evidence + motion FX + animated playlist & highlight flash/spark onto poster card."""
    comp = base_card.copy()
    d = ImageDraw.Draw(comp)

    if album_assets is not None:
        # 1) Animated In-Order Playlist Pop-Up Grid (2 cols x 3 rows inside [34, 234, 566, 422])
        tiles = album_assets.get("tiles", [])
        n_total_tiles = len(tiles)
        n_pages = max(1, (n_total_tiles + 5) // 6)
        if n_pages == 1:
            rev_times = playlist_reveal_times or []
            for idx, tile in enumerate(tiles[:6]):
                t_rev = float(rev_times[idx]) if idx < len(rev_times) else (0.5 + idx * 0.55)
                if t < t_rev:
                    continue
                u_pop = min(1.0, (t - t_rev) / 0.34)
                eu = _ease_out_back(u_pop)
                col_i, row_i = idx % 2, idx // 2
                tx = 44 + col_i * 260
                ty_target = 266 + row_i * 50
                ty = int(round(ty_target + (1.0 - eu) * 24.0))
                sc = max(0.45, min(1.06, 0.55 + 0.45 * eu))
                if abs(sc - 1.0) > 0.015:
                    sw, sh = max(20, int(round(tile.width * sc))), max(10, int(round(tile.height * sc)))
                    t_draw = tile.resize((sw, sh), Image.Resampling.LANCZOS)
                    comp.alpha_composite(t_draw, (tx + (tile.width - sw) // 2, ty + (tile.height - sh) // 2))
                else:
                    comp.alpha_composite(tile, (tx, ty))
        else:
            page_dur = 5.8
            t_pl = max(0.0, t_local - 0.35)
            p_pl_idx = int(t_pl // page_dur) % n_pages
            t_in_page = t_pl % page_dur
            page_tiles = tiles[p_pl_idx * 6 : (p_pl_idx + 1) * 6]
            for i, tile in enumerate(page_tiles):
                t_trigger = i * 0.28
                if t_in_page < t_trigger:
                    continue
                u_pop = min(1.0, (t_in_page - t_trigger) / 0.30)
                eu = _ease_out_back(u_pop)
                col_i, row_i = i % 2, i // 2
                tx = 44 + col_i * 260
                ty_target = 266 + row_i * 50
                ty = int(round(ty_target + (1.0 - eu) * 24.0))
                sc = max(0.45, min(1.06, 0.55 + 0.45 * eu))
                if abs(sc - 1.0) > 0.015:
                    sw, sh = max(20, int(round(tile.width * sc))), max(10, int(round(tile.height * sc)))
                    t_draw = tile.resize((sw, sh), Image.Resampling.LANCZOS)
                    comp.alpha_composite(t_draw, (tx + (tile.width - sw) // 2, ty + (tile.height - sh) // 2))
                else:
                    comp.alpha_composite(tile, (tx, ty))
            d_pl = ImageDraw.Draw(comp)
            s_num = p_pl_idx * 6 + 1
            e_num = min(n_total_tiles, (p_pl_idx + 1) * 6)
            pg_lbl = f"PAGE {p_pl_idx + 1}/{n_pages} ({s_num}-{e_num}/{n_total_tiles})"
            f_pg = _pil_font(12, bold=True)
            tb_pg = d_pl.textbbox((0, 0), pg_lbl, font=f_pg)
            pg_w = tb_pg[2] - tb_pg[0]
            d_pl.text((554 - pg_w - tb_pg[0], 242), pg_lbl, font=f_pg, fill=(255, 218, 92, 245))

        # 2) Collaborating Artist Portrait Strip (or Solo Instrument Banner)
        pages = album_assets.get("collab_pages", [])
        if pages:
            p_idx = int(t_local // 5.5) % len(pages)
            comp.alpha_composite(pages[p_idx], (34, 428))
        d = ImageDraw.Draw(comp)
    elif stats:
        # Animate 3 stat bars over first 0.90s
        fill_u = _ease_out_cubic(min(1.0, t_local / 0.90))
        bar_w_max = 374
        for idx, val in enumerate(stats[:3]):
            ry = bar_y_base + idx * 40
            bw = max(14, int(round(bar_w_max * (float(val) / 100.0) * fill_u)))
            d.rounded_rectangle([126, ry + 4, 126 + bw, ry + 18], radius=7, fill=(accent[0], accent[1], accent[2], 245))

    in_highlight = False
    hl_title = ""
    hl_prog = 0.0
    if isinstance(highlight_window, dict) and float(highlight_window.get("start", -1)) <= t <= float(highlight_window.get("end", -1)):
        in_highlight = True
        hl_s = float(highlight_window["start"])
        hl_e = float(highlight_window["end"])
        hl_d = max(0.5, hl_e - hl_s)
        hl_t = t - hl_s
        hl_prog = max(0.0, min(1.0, hl_t / hl_d))
        hl_title = str(highlight_window.get("title", "FAVORITE TRACK"))

    if media_pack is not None and media_mask is not None:
        if in_highlight:
            hl_vid = (album_assets or {}).get("hl_frames") or media_pack.get("video", [])
            if hl_vid:
                fi = int(round((t - float(highlight_window["start"])) * FPS)) % len(hl_vid)
                raw_hl = hl_vid[fi]
            else:
                raw_hl = media_pack.get("stills", [np.zeros((MEDIA_BOX_H, MEDIA_BOX_W, 3), dtype=np.uint8)])[0]
            t_in = t - float(highlight_window["start"])
            t_rem = float(highlight_window["end"]) - t
            if t_in < 0.55:
                media_rgb = _apply_flash_spark_fx(raw_hl, t_in / 0.55, is_exit=False, beat=beat, seed=400 + rank_num)
            elif t_rem < 0.36:
                media_rgb = _apply_flash_spark_fx(raw_hl, 1.0 - (t_rem / 0.36), is_exit=True, beat=beat, seed=500 + rank_num)
            else:
                media_rgb = _zoom_crop_rgb(raw_hl, 1.03 + 0.03 * beat)
            shot_badge = f"● FAV SONG: {hl_title[:22]}"
        else:
            media_rgb, shot_badge = _sample_rank_media_frame(media_pack, rank_num, t_local, t, beat)
        comp_rgb = np.array(comp.convert("RGB"), dtype=np.uint8, copy=True)
        roi = comp_rgb[MEDIA_BOX_Y : MEDIA_BOX_Y + MEDIA_BOX_H, MEDIA_BOX_X : MEDIA_BOX_X + MEDIA_BOX_W].astype(np.float32)
        blended = media_rgb.astype(np.float32) * media_mask + roi * (1.0 - media_mask)
        comp_rgb[MEDIA_BOX_Y : MEDIA_BOX_Y + MEDIA_BOX_H, MEDIA_BOX_X : MEDIA_BOX_X + MEDIA_BOX_W] = np.clip(blended, 0, 255).astype(np.uint8)
        comp = Image.fromarray(comp_rgb, mode="RGB").convert("RGBA")
        d = ImageDraw.Draw(comp)

        # Glowing rounded media frame stroke (gold during favorite highlight playback!)
        glow_b = min(255, int(round(190 + 65 * beat)))
        frame_col = (255, 212, 59, glow_b) if in_highlight else (accent[0], accent[1], accent[2], glow_b)
        d.rounded_rectangle(
            [MEDIA_BOX_X, MEDIA_BOX_Y, MEDIA_BOX_X + MEDIA_BOX_W - 1, MEDIA_BOX_Y + MEDIA_BOX_H - 1],
            radius=18,
            outline=frame_col,
            width=4 if in_highlight else 3,
        )
        if in_highlight:
            pb_x0, pb_x1, pb_y = MEDIA_BOX_X + 16, MEDIA_BOX_X + MEDIA_BOX_W - 16, MEDIA_BOX_Y + MEDIA_BOX_H - 12
            d.rounded_rectangle([pb_x0, pb_y, pb_x1, pb_y + 5], radius=2, fill=(255, 255, 255, 80))
            d.rounded_rectangle([pb_x0, pb_y, int(round(pb_x0 + (pb_x1 - pb_x0) * hl_prog)), pb_y + 5], radius=2, fill=(255, 212, 59, 250))

        # Clean top-left shot badge pill inside media box
        f_sh = _pil_font(15, bold=True)
        lbl_txt = shot_badge.lstrip("●📸🎤🔥 ").strip()
        is_live_vid = shot_badge.startswith("●")
        tb_s = d.textbbox((0, 0), lbl_txt, font=f_sh)
        pw_s = (tb_s[2] - tb_s[0]) + (38 if is_live_vid else 24)
        bx0, by0 = MEDIA_BOX_X + 12, MEDIA_BOX_Y + 12
        d.rounded_rectangle([bx0, by0, bx0 + pw_s, by0 + 28], radius=14, fill=(12, 15, 24, 220), outline=(accent[0], accent[1], accent[2], 235), width=2)
        if is_live_vid:
            dot_col = (255, 62, 54, 255 if int(t * 2.5) % 2 == 0 else 130)
            d.ellipse([bx0 + 10, by0 + 8, bx0 + 20, by0 + 18], fill=dot_col)
            d.text((bx0 + 26, by0 + 6), lbl_txt, font=f_sh, fill=(255, 255, 255, 255))
        else:
            d.text((bx0 + 12, by0 + 6), lbl_txt, font=f_sh, fill=(255, 232, 165, 255))

        # Compact spinning vinyl badge tucked cleanly at bottom-right of media frame
        v_sz = int(round(78 * (1.0 + 0.055 * beat)))
        v_ang = -(t * 52.0) % 360.0
        v_rot = vinyl.resize((v_sz, v_sz), Image.Resampling.LANCZOS).rotate(v_ang, resample=Image.Resampling.BICUBIC, expand=True)
        comp.alpha_composite(v_rot, (956 - v_rot.width // 2, 418 - v_rot.height // 2))

        # Beat-reactive 10-bar spectrum directly under media frame
        spec_x0 = 636
        spec_y_base = 520
        for b in range(10):
            wave = 0.5 + 0.5 * math.sin(t * 11.5 + b * 0.85)
            bh = int(round(10 + (18 + 38 * beat) * wave))
            bx = spec_x0 + b * 31
            d.rounded_rectangle([bx, spec_y_base - bh, bx + 18, spec_y_base], radius=5, fill=(accent[0], accent[1], accent[2], 235))
    else:
        # Fallback: full spinning vinyl disc (Cover card or episodes without media_dir)
        v_sc = 1.0 + 0.055 * beat
        v_ang = -(t * 42.0) % 360.0
        sz = max(120, int(round(vinyl.width * v_sc)))
        v_rot = vinyl.resize((sz, sz), Image.Resampling.LANCZOS).rotate(v_ang, resample=Image.Resampling.BICUBIC, expand=True)
        comp.alpha_composite(v_rot, (806 - v_rot.width // 2, 278 - v_rot.height // 2))

        spec_x0 = 672
        spec_y_base = 516
        for b in range(10):
            wave = 0.5 + 0.5 * math.sin(t * 11.5 + b * 0.85)
            bh = int(round(10 + (18 + 38 * beat) * wave))
            bx = spec_x0 + b * 28
            d.rounded_rectangle([bx, spec_y_base - bh, bx + 16, spec_y_base], radius=5, fill=(accent[0], accent[1], accent[2], 235))

    return np.asarray(comp.convert("RGB"), dtype=np.uint8)


def render_top10_video(ep_dir: Path) -> Path:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    ep_id = str(ep["episode_id"])
    out_dir = ep_dir / "output"
    timeline_path = out_dir / "resolved_timeline.json"
    if not timeline_path.exists():
        raise FileNotFoundError(f"resolved_timeline.json not found: {timeline_path}. Run generate_vo.py first.")
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    audio_master = out_dir / f"{ep_id}_audio_master.wav"
    out_video = out_dir / f"{ep_id}_4x5_1080p.mp4"
    cache_dir = out_dir / "render_text_cache"

    bg_path = ROOT_DIR / str(ep.get("background_image", "assets/background/img034.jpg"))
    chrome_premul, chrome_inv_a = _build_top10_header_chrome(str(ep["track_display"]), cache_dir)
    studio_bg = Top10StudioBG(bg_path, chrome_premul, chrome_inv_a, bg_style=str(ep.get("bg_style", "studio")))

    mv_mask = _build_rounded_mask(MV_W, MV_H, radius=22)
    glow_pad = 26
    mv_glow_play, mv_stroke_play, mv_stroke_play_hot, mv_stroke_pause = _build_mv_rounded_border_assets(
        MV_W, MV_H, radius=22, glow_pad=glow_pad
    )
    mv_glow_gold, mv_stroke_gold = _build_gold_champion_border(MV_W, MV_H, radius=22, glow_pad=glow_pad)

    pod_reaksa = _build_host_pod_card("REAKSA (ALEX)", REAKSA_COLOR)
    pod_sitha = _build_host_pod_card("SITHA", SITHA_COLOR)
    reaksa_sprites = load_character_sprites("reaksa")
    sitha_sprites = load_character_sprites("sitha")
    wm_404_rgba = _prepare_404_circle_rgba(base_size=104)

    reaksa_rms = timeline["envelopes"]["reaksa_rms"]
    sitha_rms = timeline["envelopes"]["sitha_rms"]
    beat_rms = timeline["envelopes"]["beat_rms"]
    total_frames = int(timeline["total_frames"])
    segments = timeline["segments"]

    # Pre-render caption cards, poster cards & artist media packs
    media_root = out_dir / "artist_media"
    media_mask = _build_rounded_mask(MEDIA_BOX_W, MEDIA_BOX_H, radius=18)
    cover_card, cover_vinyl = _render_top10_cover_card(ep, cache_dir)
    rank_posters: Dict[str, Tuple[Image.Image, Image.Image, int]] = {}
    rank_media: Dict[str, Optional[Dict[str, Any]]] = {}
    rank_album_fx: Dict[str, Optional[Dict[str, Any]]] = {}
    caption_cards: Dict[str, Image.Image] = {}
    for s_idx, seg in enumerate(segments):
        if seg["type"] == "rank":
            rank_posters[seg["id"]] = _render_rank_poster_card(seg, cache_dir)
            m_dir = media_root / str(seg["id"])
            rank_media[seg["id"]] = _load_artist_media_pack(m_dir, MEDIA_BOX_W, MEDIA_BOX_H)
            rank_album_fx[seg["id"]] = _load_album_revival_assets(ep_dir, seg, m_dir, cache_dir, MEDIA_BOX_W, MEDIA_BOX_H)
        for t_idx, turn in enumerate(seg["turns"]):
            caption_cards[f"turn_{s_idx}_{t_idx}"] = _render_caption_card(turn["caption"], turn["speaker"], cache_dir, f"turn_{s_idx}_{t_idx}")

    # Outro subscribe green screen setup
    outro_seg = segments[-1]
    outro_sub_cfg = outro_seg.get("subscribe_overlay")
    sub_frames: List[Image.Image] = []
    t_outro_cta = float(outro_seg["end"]) + 10.0
    t_sub_start = t_outro_cta
    outro_cta_pill: Optional[Image.Image] = None
    if isinstance(outro_sub_cfg, dict) and outro_sub_cfg.get("video"):
        sub_frames = _load_chroma_keyed_frames(ROOT_DIR / str(outro_sub_cfg["video"]), target_w=880, target_h=495)
        at_idx = int(outro_sub_cfg.get("at_turn_idx", 0))
        o_turns = outro_seg.get("turns", [])
        if 0 <= at_idx < len(o_turns):
            t_outro_cta = float(o_turns[at_idx]["start"])
            t_sub_start = t_outro_cta + float(outro_sub_cfg.get("offset_sec", 0.35))
        outro_cta_pill = _render_caption_card("👍 LIKE   •   🔔 SUBSCRIBE   •   💬 COMMENT", "both", cache_dir, "outro_cta_pill")

    intro_seg = segments[0]
    intro_turns = intro_seg.get("turns", [])
    t_intro_cover = float(intro_turns[1]["start"]) if len(intro_turns) > 1 else float(intro_seg["end"]) * 0.45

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

    outro_fade_sec = 2.6
    outro_hold_black_sec = 0.25
    f_pill = _pil_font(17, bold=True)

    for f_idx in range(total_frames):
        t = f_idx / float(FPS)
        seg_idx = len(segments) - 1
        for i, s in enumerate(segments):
            if s["start"] <= t < s["end"]:
                seg_idx = i
                break
        seg = segments[seg_idx]
        t_local = max(0.0, t - seg["start"])
        accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 90, 31]))
        b_rms = beat_rms[f_idx] if f_idx < len(beat_rms) else 0.0

        frame = studio_bg.render_frame(accent, b_rms, t)

        # Stage alpha: intro phase 1 hides poster, outro CTA zooms to hosts
        if seg_idx == 0:
            stage_u = 0.0 if t < t_intro_cover else _ease_in_out((t - t_intro_cover) / 0.50)
            outro_zoom_u = 0.0
        elif seg_idx == len(segments) - 1:
            stage_u = 1.0
            outro_zoom_u = _ease_in_out((t - seg["start"]) / 0.55)
        else:
            stage_u = 1.0
            outro_zoom_u = 0.0

        poster_alpha = stage_u * (1.0 - outro_zoom_u)

        if poster_alpha > 0.01:
            if seg["type"] == "rank":
                base_c, vinyl, bar_y0 = rank_posters[seg["id"]]
                poster_rgb = _overlay_animated_poster(
                    base_c,
                    vinyl,
                    t_local,
                    t,
                    b_rms,
                    accent,
                    stats=seg.get("stats"),
                    bar_y_base=bar_y0,
                    media_pack=rank_media.get(seg["id"]),
                    media_mask=media_mask,
                    rank_num=int(seg.get("rank", 10)),
                    album_assets=rank_album_fx.get(seg["id"]),
                    playlist_reveal_times=seg.get("playlist_reveal_times"),
                    highlight_window=seg.get("highlight_window"),
                )
                is_champ = int(seg.get("rank", 10)) <= 3
            else:
                poster_rgb = _overlay_animated_poster(
                    cover_card, cover_vinyl, t_local, t, b_rms, (255, 198, 48), stats=None
                )
                is_champ = False

            # Drop shadow
            sh_pad = Image.new("RGBA", (MV_W + 12, MV_H + 14), (0, 0, 0, 0))
            ImageDraw.Draw(sh_pad).rounded_rectangle([0, 0, MV_W + 11, MV_H + 13], radius=24, fill=(4, 5, 10, int(215 * poster_alpha)))
            _alpha_composite_rgb(frame, sh_pad, MV_X0 - 6, MV_Y0 - 4)

            # Subtle slam-in settle on rank start
            slam_u = _ease_out_cubic(min(1.0, t_local / 0.34)) if seg["type"] == "rank" else 1.0
            eff_alpha = poster_alpha * (0.25 + 0.75 * slam_u)
            roi = frame[MV_Y0:MV_Y1, MV_X0:MV_X1].astype(np.float32)
            blended = poster_rgb.astype(np.float32) * mv_mask * eff_alpha + roi * (1.0 - mv_mask * eff_alpha)
            frame[MV_Y0:MV_Y1, MV_X0:MV_X1] = np.clip(blended, 0, 255).astype(np.uint8)

            if eff_alpha > 0.25:
                glow_op = eff_alpha * float(np.clip(0.45 + 0.55 * b_rms + 0.10 * math.sin(t * 6.5), 0.35, 1.0))
                if is_champ:
                    _alpha_composite_rgb(frame, mv_glow_gold, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=glow_op)
                    _alpha_composite_rgb(frame, mv_stroke_gold, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)
                elif seg["type"] == "rank":
                    hot_op = eff_alpha * float(np.clip(0.20 + 0.70 * b_rms, 0.15, 0.92))
                    _alpha_composite_rgb(frame, mv_glow_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=glow_op)
                    _alpha_composite_rgb(frame, mv_stroke_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)
                    _alpha_composite_rgb(frame, mv_stroke_play_hot, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=hot_op)
                else:
                    _alpha_composite_rgb(frame, mv_stroke_pause, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)

        # Active turn & caption
        active_turn = None
        active_t_idx = -1
        for t_idx, turn in enumerate(seg["turns"]):
            if turn["start"] <= t <= turn["end"]:
                active_turn = turn
                active_t_idx = t_idx
                break

        r_expr, s_expr = "happy", "cool"
        cap_card = None
        if active_turn is not None:
            if active_turn["speaker"] == "both":
                r_expr = str(active_turn.get("emotion", "laugh"))
                s_expr = str(active_turn.get("react_emotion", "laugh"))
            elif active_turn["speaker"] == "reaksa":
                r_expr = str(active_turn.get("emotion", r_expr))
                s_expr = str(active_turn.get("react_emotion", "happy"))
            else:
                s_expr = str(active_turn.get("emotion", s_expr))
                r_expr = str(active_turn.get("react_emotion", "happy"))
            cap_card = caption_cards.get(f"turn_{seg_idx}_{active_t_idx}")

        # Host Pods (intro glide & outro zoom)
        if seg_idx == 0:
            pod_y_cur = int(round(320 + (870 - 320) * stage_u))
            cap_cy = int(round(880 + (794 - 880) * stage_u))
            base_head_sc = 0.72
        elif outro_zoom_u > 0.0:
            pod_y_cur = int(round(870 + (228 - 870) * outro_zoom_u))
            cap_cy = int(round(794 + (746 - 794) * outro_zoom_u))
            base_head_sc = 0.72 + 0.05 * outro_zoom_u
        else:
            pod_y_cur = 870
            cap_cy = 794
            base_head_sc = 0.72

        _alpha_composite_rgb(frame, pod_reaksa, 42, pod_y_cur)
        _alpha_composite_rgb(frame, pod_sitha, 572, pod_y_cur)

        if cap_card is not None:
            _alpha_composite_rgb(frame, cap_card, (W - cap_card.width) // 2, cap_cy - cap_card.height // 2)

        if outro_zoom_u > 0.35 and t >= t_sub_start:
            sub_f = int(round((t - t_sub_start) * FPS))
            if sub_frames and sub_f < len(sub_frames):
                sf_im = sub_frames[sub_f]
                _alpha_composite_rgb(frame, sf_im, (W - sf_im.width) // 2, 1045 - sf_im.height // 2)
            elif outro_cta_pill is not None:
                _alpha_composite_rgb(frame, outro_cta_pill, (W - outro_cta_pill.width) // 2, 1020 - outro_cta_pill.height // 2)

        r_rms = reaksa_rms[f_idx] if f_idx < len(reaksa_rms) else 0.0
        s_rms = sitha_rms[f_idx] if f_idx < len(sitha_rms) else 0.0
        r_speaking = active_turn is not None and active_turn["speaker"] in ("reaksa", "both")
        s_speaking = active_turn is not None and active_turn["speaker"] in ("sitha", "both")

        r_bob = int(round(4.0 * math.sin(t * 2.4) + 5.0 * b_rms - (8.0 * r_rms if r_speaking else 0.0)))
        s_bob = int(round(4.0 * math.sin(t * 2.4 + 1.2) + 5.0 * b_rms - (8.0 * s_rms if s_speaking else 0.0)))
        r_scale = base_head_sc + (0.03 + 0.04 * r_rms if r_speaking else 0.0)
        s_scale = base_head_sc + (0.03 + 0.04 * s_rms if s_speaking else 0.0)
        r_angle = (3.2 * math.sin(t * 9.5) * min(1.0, r_rms * 1.4)) if r_speaking else (1.2 * math.sin(t * 5.0) * b_rms)
        s_angle = (-3.2 * math.sin(t * 9.5) * min(1.0, s_rms * 1.4)) if s_speaking else (-1.2 * math.sin(t * 5.0) * b_rms)

        r_bright = 1.0 if (r_speaking or not s_speaking) else 0.85
        s_bright = 1.0 if (s_speaking or not r_speaking) else 0.85

        head_cy_base = pod_y_cur + 188
        eq_y = pod_y_cur + 416
        _draw_host_sprite(
            frame, reaksa_sprites.get(r_expr, reaksa_sprites["normal"]),
            cx=275, cy=head_cy_base + r_bob, scale=r_scale, angle_deg=r_angle,
            halo_color=REAKSA_COLOR, halo_strength=min(1.0, 0.35 + r_rms * 0.9) if r_speaking else 0.10, brightness=r_bright,
        )
        _draw_host_sprite(
            frame, sitha_sprites.get(s_expr, sitha_sprites["normal"]),
            cx=805, cy=head_cy_base + s_bob, scale=s_scale, angle_deg=s_angle,
            halo_color=SITHA_COLOR, halo_strength=min(1.0, 0.35 + s_rms * 0.9) if s_speaking else 0.10, brightness=s_bright,
        )

        if r_speaking:
            _draw_eq_bars(frame, 424, eq_y, r_rms, REAKSA_COLOR, t)
        if s_speaking:
            _draw_eq_bars(frame, 952, eq_y, s_rms, SITHA_COLOR, t)

        # Beat-bouncing circular 404 watermark top-right
        wm_beat = float(np.clip((b_rms - 0.10) * 1.9, 0.0, 1.0))
        _draw_beat_watermark(frame, wm_404_rgba, wm_beat, t)

        # Smooth fade to black at video end
        rem = (total_frames - 1 - f_idx) / float(FPS)
        if rem <= outro_fade_sec + outro_hold_black_sec:
            if rem <= outro_hold_black_sec:
                frame.fill(0)
            else:
                u = (rem - outro_hold_black_sec) / outro_fade_sec
                fade = float(max(0.0, min(1.0, u))) ** 1.35
                frame = np.clip(frame.astype(np.float32) * fade, 0, 255).astype(np.uint8)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"FFmpeg render failed for {ep_id}")

    print(f"[VIDEO DONE] Saved Top 10 4:5 1080p master -> {out_video}")
    return out_video

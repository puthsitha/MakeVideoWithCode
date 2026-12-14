"""
404 Channel Singer History Documentary Visual Engine (4:5 1080x1350, 30fps)
Location: 404_channel/singer_history/_core/history_engine.py

Builds on reaction_engine.py and top10_engine.py studio infrastructure:
  - "404 HISTORY" documentary top chrome bar
  - Chronological 5-era timeline header strip inside the 1008x567 feature stage
  - Auto-fitted left-column documentary card (era badge, heading, Khmer subtitle,
    key track & milestone pills, documentary stat meters) with zero overlap
  - Right-column showcase (586, 98, 396x344) alternating Official MV clips &
    web-searched archival photos with motion FX (gentle fade/zoom only on tributes)
  - Symmetrical animated Reaksa & Sitha hosts, bottom studio caption card,
    chroma-keyed subscribe green screen outro, beat watermark & 2.6s fade-to-black
"""

from __future__ import annotations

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
TOP10_CORE = CHANNEL_DIR / "top10" / "_core"
for p in (CHANNEL_DIR, REACTION_CORE, TOP10_CORE):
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
from top10_engine import (
    MEDIA_BOX_H,
    MEDIA_BOX_W,
    MEDIA_BOX_X,
    MEDIA_BOX_Y,
    MOTION_FX_LIST,
    Top10StudioBG,
    _apply_motion_fx,
    _build_gold_champion_border,
    _build_vinyl_disc,
    _load_artist_media_pack,
    _load_cover_rgb,
)


TRIBUTE_MOTION_FX = ("fade", "zoom_in", "zoom_out")


def _build_history_header_chrome(show_title: str, cache_dir: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Pre-render transparent 1080x1350 studio chrome header for '404 HISTORY'."""
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    # Left '404' badge + 'HISTORY' documentary pill
    d.rounded_rectangle([36, 26, 134, 80], radius=16, fill=(255, 90, 31, 255))
    d.text((52, 34), "404", font=_pil_font(34, bold=True), fill=(255, 255, 255, 255))

    f_hist = _pil_font(23, bold=True)
    hist_txt = "SINGER HISTORY"
    tb_h = d.textbbox((0, 0), hist_txt, font=f_hist)
    hw = (tb_h[2] - tb_h[0]) + 38
    d.rounded_rectangle([146, 29, 146 + hw, 77], radius=16, fill=(22, 26, 38, 226), outline=(255, 198, 72, 230), width=2)
    d.text((165 - tb_h[0], 39 - tb_h[1]), hist_txt, font=f_hist, fill=(255, 214, 92, 255))

    u_x0 = 146 + hw + 12
    f_u = _pil_font(22, bold=True)
    u_txt = "UNIVERSE 404"
    tb_u = d.textbbox((0, 0), u_txt, font=f_u)
    uw = (tb_u[2] - tb_u[0]) + 32
    d.rounded_rectangle([u_x0, 29, u_x0 + uw, 77], radius=16, fill=(24, 28, 42, 200), outline=(255, 255, 255, 95), width=2)
    d.text((u_x0 + 16 - tb_u[0], 39 - tb_u[1]), u_txt, font=f_u, fill=(226, 232, 246, 255))

    title_im = render_khmer_flex(
        show_title,
        cache_dir,
        "header_history_title",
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


def _fit_pil_text_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_sz: int, min_sz: int = 12, bold: bool = True):
    for sz in range(start_sz, min_sz - 1, -1):
        f = _pil_font(sz, bold=bold)
        tb = draw.textbbox((0, 0), text, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, tb
    f = _pil_font(min_sz, bold=bold)
    return f, draw.textbbox((0, 0), text, font=f)


def _render_history_cover_card(ep: dict, cache_dir: Path, portrait_path: Optional[Path] = None) -> Tuple[Image.Image, Image.Image]:
    """Create the Intro Documentary Cover Card + monogram vinyl."""
    bg_p = ROOT_DIR / str(ep.get("cover_bg", "assets/background/img022.jpg"))
    card = _load_cover_rgb(bg_p, MV_W, MV_H, darkness=0.32)

    spot = Image.new("RGBA", (MV_W, MV_H), (0, 0, 0, 0))
    ImageDraw.Draw(spot).ellipse([MV_W - 440, -50, MV_W + 60, MV_H + 50], fill=(255, 176, 62, 46))
    spot = spot.filter(ImageFilter.GaussianBlur(radius=36))
    card = Image.alpha_composite(card, spot)
    d = ImageDraw.Draw(card)

    # Top pill
    f_tag = _pil_font(17, bold=True)
    tag_txt = "404 DOCUMENTARY SERIES  •  SPECIAL BIOGRAPHY"
    tb_tag = d.textbbox((0, 0), tag_txt, font=f_tag)
    tag_w = tb_tag[2] - tb_tag[0] + 38
    d.rounded_rectangle([38, 34, 38 + tag_w, 72], radius=18, fill=(255, 128, 36, 240), outline=(255, 224, 130, 235), width=2)
    d.text((57 - tb_tag[0], 43 - tb_tag[1]), tag_txt, font=f_tag, fill=(255, 255, 255, 255))

    # Big Artist Display Title + Lifespan
    artist_display = str(ep.get("cover_artist_en", ep.get("artist_name", "RUTHKO")))
    f_big = _pil_font(78, bold=True)
    d.text((40, 92), artist_display, font=f_big, fill=(255, 212, 59, 255))

    sub_en = str(ep.get("cover_sub_en", "1999 - 2025  |  BATTAMBANG TO PHNOM PENH"))
    f_sub, _ = _fit_pil_text_font(d, sub_en, max_w=556, start_sz=24, min_sz=14, bold=True)
    d.text((42, 186), sub_en, font=f_sub, fill=(255, 255, 255, 255))

    km_title = render_khmer_flex(
        str(ep.get("cover_khmer_title", "ប្រវត្តិពិតរបស់ រូតកូ (RuthKo)")),
        cache_dir,
        "history_cover_km_title",
        font_size=36,
        max_width=540,
        hex_color="FF9E44",
        align="left",
        shadow=2,
        font_name="Battambang-Black",
    )
    card.alpha_composite(km_title, (40, 234))

    strip_y = max(326, 234 + km_title.height + 16)
    pill_x0, pill_x1, pill_y1 = 40, 594, strip_y + 62
    d.rounded_rectangle([pill_x0, strip_y, pill_x1, pill_y1], radius=18, fill=(14, 17, 26, 224), outline=(255, 188, 72, 195), width=2)
    timeline_str = str(ep.get("cover_timeline_strip", "1999 Roots  >  2018 KYH  >  2022 Hit  >  2024 Coach  >  2025 Legacy"))
    f_cd, tb_cd = _fit_pil_text_font(d, timeline_str, max_w=524, start_sz=18, min_sz=12, bold=True)
    tx_cd = pill_x0 + (pill_x1 - pill_x0 - (tb_cd[2] - tb_cd[0])) // 2 - tb_cd[0]
    ty_cd = strip_y + (62 - (tb_cd[3] - tb_cd[1])) // 2 - tb_cd[1]
    d.text((tx_cd, ty_cd), timeline_str, font=f_cd, fill=(255, 226, 138, 255))

    km_hosts = render_khmer_flex(
        "និទានប្រវត្តិដោយ រក្សា (Alex) និង ស៊ីថា",
        cache_dir,
        "history_cover_hosts",
        font_size=24,
        max_width=540,
        hex_color="DCE4F5",
        align="left",
        shadow=1,
        font_name="Battambang-Bold",
    )
    card.alpha_composite(km_hosts, (42, min(492, strip_y + 84)))

    # Optional archival artist portrait framed neatly on the right side
    if portrait_path is not None and portrait_path.exists():
        bgr = cv2.imread(str(portrait_path))
        if bgr is not None:
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            pw, ph = 340, 390
            sh, sw = rgb.shape[:2]
            sc = max(pw / float(sw), ph / float(sh))
            nw, nh = int(round(sw * sc)), int(round(sh * sc))
            res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
            x0, y0 = (nw - pw) // 2, (nh - ph) // 2
            crop = res[y0 : y0 + ph, x0 : x0 + pw]
            p_im = Image.fromarray(crop, mode="RGB").convert("RGBA")
            pmask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(pmask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=22, fill=255)
            p_im.putalpha(pmask)
            px, py = 626, 56
            d.rounded_rectangle([px - 4, py - 4, px + pw + 3, py + ph + 3], radius=24, fill=(10, 12, 18, 220), outline=(255, 204, 88, 235), width=4)
            card.alpha_composite(p_im, (px, py))

    mono = str(ep.get("cover_monogram", "RK")).upper()
    has_port = bool(portrait_path and portrait_path.exists())
    vinyl = _build_vinyl_disc(mono, (255, 196, 62), is_champion=True, size=116 if has_port else 290)
    return card, vinyl


def _render_chapter_poster_card(
    seg: dict,
    era_nodes: List[Dict[str, str]],
    cache_dir: Path,
) -> Tuple[Image.Image, Image.Image, int, int]:
    """Pre-render 1008x567 chronological Era Documentary Card.
    Returns (base_card_rgba, vinyl_rgba, bar_y_base, max_y_used).
    """
    sid = str(seg["id"])
    era_idx = int(seg.get("era_index", 1))
    accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 148, 64]))
    is_tribute = bool(seg.get("is_tribute", False))

    bg_p = ROOT_DIR / str(seg.get("card_bg", "assets/background/img035.jpg"))
    card = _load_cover_rgb(bg_p, MV_W, MV_H, darkness=0.28 if is_tribute else 0.34)
    d = ImageDraw.Draw(card)

    # Diagonal color panel gradient left->right
    grad = Image.new("RGBA", (MV_W, MV_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    gd.rectangle([0, 0, 565, MV_H], fill=(10, 12, 20, 178))
    gd.ellipse([540, -35, MV_W + 70, MV_H + 35], fill=(accent[0], accent[1], accent[2], 46))
    card = Image.alpha_composite(card, grad.filter(ImageFilter.GaussianBlur(radius=22)))
    d = ImageDraw.Draw(card)

    # 1) Top Chronological 5-Era Timeline Bar (y=22..72)
    bar_x0, bar_x1, bar_y = 34, 974, 46
    d.line([(bar_x0 + 44, bar_y), (bar_x1 - 44, bar_y)], fill=(75, 86, 114, 210), width=4)
    n_nodes = max(1, len(era_nodes))
    f_node = _pil_font(15, bold=True)
    for ni, node in enumerate(era_nodes, start=1):
        nx = int(round(bar_x0 + 60 + (bar_x1 - bar_x0 - 120) * ((ni - 1) / max(1, n_nodes - 1))))
        lbl = str(node.get("short", f"E{ni}"))
        tb_n = d.textbbox((0, 0), lbl, font=f_node)
        nw = (tb_n[2] - tb_n[0]) + 28
        is_cur = ni == era_idx
        is_past = ni < era_idx
        if is_cur:
            fill_c = (255, 206, 78, 255) if is_tribute else (accent[0], accent[1], accent[2], 255)
            out_c = (255, 255, 255, 245)
            txt_c = (18, 20, 28, 255) if sum(fill_c[:3]) > 420 else (255, 255, 255, 255)
        elif is_past:
            fill_c = (28, 34, 48, 235)
            out_c = (accent[0], accent[1], accent[2], 200)
            txt_c = (224, 232, 248, 255)
        else:
            fill_c = (18, 22, 32, 220)
            out_c = (74, 86, 116, 180)
            txt_c = (145, 156, 180, 240)
        d.rounded_rectangle([nx - nw // 2, bar_y - 16, nx + nw // 2, bar_y + 16], radius=14, fill=fill_c, outline=out_c, width=2)
        d.text((nx - (tb_n[2] - tb_n[0]) // 2 - tb_n[0], bar_y - (tb_n[3] - tb_n[1]) // 2 - tb_n[1]), lbl, font=f_node, fill=txt_c)

    # 2) Era Badge Pill (y=90..124)
    era_badge = str(seg.get("era_label", f"CHAPTER {era_idx}/5")).upper()
    f_badge = _pil_font(16, bold=True)
    tb_b = d.textbbox((0, 0), era_badge, font=f_badge)
    bw = (tb_b[2] - tb_b[0]) + 30
    badge_fill = (255, 208, 78, 255) if is_tribute else (accent[0], accent[1], accent[2], 242)
    badge_txt = (18, 20, 28, 255) if sum(badge_fill[:3]) > 420 else (255, 255, 255, 255)
    d.rounded_rectangle([34, 90, 34 + bw, 124], radius=15, fill=badge_fill, outline=(255, 255, 255, 210), width=2)
    d.text((49 - tb_b[0], 98 - tb_b[1]), era_badge, font=f_badge, fill=badge_txt)

    # 3) Chapter Heading (y=132..176)
    title_en = str(seg.get("title_en", "Chapter"))
    f_art = _pil_font(36, bold=True)
    d.text((34, 134), title_en, font=f_art, fill=(255, 224, 118, 255) if is_tribute else (255, 255, 255, 255))

    # 4) Khmer Chapter Subtitle (y=184, compact max_width=524, dynamic spacing)
    title_km = str(seg.get("title_km", ""))
    chip_y = 228
    if title_km:
        km_im = render_khmer_flex(
            title_km,
            cache_dir,
            f"hist_km_{sid}_v1",
            font_size=21,
            max_width=524,
            hex_color="FFD66B" if is_tribute else "9CEBFF",
            align="left",
            shadow=1,
            font_name="Battambang-Bold",
        )
        card.alpha_composite(km_im, (34, 184))
        chip_y = max(230, 184 + km_im.height + 10)

    # 5) Two Documentary Info Pills (Key Track / Location + Milestone)
    key_track = str(seg.get("key_track", ""))
    milestone = str(seg.get("milestone", ""))
    for c_i, chip_txt in enumerate((key_track, milestone)):
        if not chip_txt:
            continue
        chip_im = render_khmer_flex(
            chip_txt,
            cache_dir,
            f"hist_chip_{sid}_{c_i}_v1",
            font_size=17,
            max_width=506,
            hex_color="FFFFFF",
            align="left",
            shadow=0,
            font_name="Battambang-Bold",
        )
        pill_w = min(538, chip_im.width + 30)
        pill_h = max(36, chip_im.height + 12)
        d.rounded_rectangle(
            [34, chip_y, 34 + pill_w, chip_y + pill_h],
            radius=13,
            fill=(16, 20, 30, 226),
            outline=(255, 212, 82, 205) if is_tribute else (accent[0], accent[1], accent[2], 190),
            width=2,
        )
        card.alpha_composite(chip_im, (49, chip_y + (pill_h - chip_im.height) // 2))
        chip_y += pill_h + 8

    # 6) Documentary Impact Meters (STORY / IMPACT / LEGACY)
    f_stat = _pil_font(17, bold=True)
    stat_labels = ("STORY", "IMPACT", "LEGACY")
    stats = list(seg.get("stats", [90, 92, 95]))
    bar_y_base = max(chip_y + 10, 386)
    max_y_used = bar_y_base
    for idx, (lbl, val) in enumerate(zip(stat_labels, stats)):
        ry = bar_y_base + idx * 38
        d.text((34, ry), lbl, font=f_stat, fill=(196, 206, 226, 255))
        d.rounded_rectangle([124, ry + 2, 502, ry + 19], radius=8, fill=(24, 28, 42, 235), outline=(72, 82, 108, 160), width=1)
        d.text((514, ry), f"{int(val)}", font=f_stat, fill=(255, 224, 120, 255) if is_tribute else (238, 244, 255, 255))
        max_y_used = ry + 24

    mono = str(seg.get("monogram", "RK")).upper()
    vinyl = _build_vinyl_disc(mono, accent, is_champion=is_tribute, size=290)
    return card, vinyl, bar_y_base, max_y_used


def _sample_history_media_frame(
    media_pack: Dict[str, Any],
    era_idx: int,
    t_local: float,
    beat: float,
    is_tribute: bool = False,
) -> Tuple[np.ndarray, str]:
    """Select MV / documentary archive shot and apply era-appropriate motion FX."""
    vid = media_pack.get("video", [])
    stills = media_pack.get("stills", [])

    if is_tribute:
        shot_windows = [
            (0.0, 4.6, "still_0", "IN MEMORIAM 1/3"),
            (4.6, 9.4, "video", "TRIBUTE VIDEO"),
            (9.4, 14.0, "still_1", "LEGACY ARCHIVE 2/3"),
            (14.0, 18.8, "still_2", "ETERNAL VOICE 3/3"),
            (18.8, 50.0, "video", "TRIBUTE VIDEO"),
        ]
    else:
        shot_windows = [
            (0.0, 4.5, "video", "OFFICIAL MV"),
            (4.5, 8.2, "still_0", "ARCHIVE PHOTO 1/3"),
            (8.2, 11.9, "still_1", "TIMELINE 2/3"),
            (11.9, 16.0, "video", "OFFICIAL MV"),
            (16.0, 19.8, "still_2", "MILESTONE 3/3"),
            (19.8, 50.0, "video", "OFFICIAL MV"),
        ]

    shot_idx = 0
    s_start = 0.0
    src_kind = "video"
    badge_txt = "OFFICIAL MV"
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

    rng = random.Random(40900 + era_idx * 41 + shot_idx * 17)
    if is_tribute:
        fx = rng.choice(TRIBUTE_MOTION_FX)
    elif src_kind == "video":
        fx = rng.choice(["zoom_out", "pop_up", "fade", "slide_up"])
    else:
        fx = rng.choice(MOTION_FX_LIST)

    t_in_shot = max(0.0, t_local - s_start)
    u_trans = min(1.0, t_in_shot / (0.65 if is_tribute else 0.42))
    out = _apply_motion_fx(cur_raw, prev_raw, fx, u_trans, t_in_shot, 0.35 * beat if is_tribute else beat)
    return out, badge_txt


def _overlay_animated_history_poster(
    base_card: Image.Image,
    vinyl: Image.Image,
    t_local: float,
    t: float,
    beat: float,
    accent: Tuple[int, int, int],
    stats: Optional[List[int]] = None,
    bar_y_base: int = 386,
    media_pack: Optional[Dict[str, Any]] = None,
    media_mask: Optional[np.ndarray] = None,
    era_idx: int = 1,
    is_tribute: bool = False,
    has_cover_portrait: bool = False,
) -> np.ndarray:
    """Composite MV/archive photos, stat bars, spinning disc, and spectrum onto documentary card."""
    comp = base_card.copy()
    d = ImageDraw.Draw(comp)

    if stats:
        fill_u = _ease_out_cubic(min(1.0, t_local / 0.90))
        bar_w_max = 374
        bar_col = (255, 206, 78, 245) if is_tribute else (accent[0], accent[1], accent[2], 245)
        for idx, val in enumerate(stats[:3]):
            ry = bar_y_base + idx * 38
            bw = max(14, int(round(bar_w_max * (float(val) / 100.0) * fill_u)))
            d.rounded_rectangle([126, ry + 4, 126 + bw, ry + 17], radius=6, fill=bar_col)

    if media_pack is not None and media_mask is not None:
        media_rgb, shot_badge = _sample_history_media_frame(
            media_pack, era_idx, t_local, beat, is_tribute=is_tribute
        )
        comp_rgb = np.array(comp.convert("RGB"), dtype=np.uint8, copy=True)
        roi = comp_rgb[MEDIA_BOX_Y : MEDIA_BOX_Y + MEDIA_BOX_H, MEDIA_BOX_X : MEDIA_BOX_X + MEDIA_BOX_W].astype(np.float32)
        blended = media_rgb.astype(np.float32) * media_mask + roi * (1.0 - media_mask)
        comp_rgb[MEDIA_BOX_Y : MEDIA_BOX_Y + MEDIA_BOX_H, MEDIA_BOX_X : MEDIA_BOX_X + MEDIA_BOX_W] = np.clip(blended, 0, 255).astype(np.uint8)
        comp = Image.fromarray(comp_rgb, mode="RGB").convert("RGBA")
        d = ImageDraw.Draw(comp)

        glow_b = min(255, int(round(195 + 60 * beat)))
        stroke_col = (255, 212, 82, glow_b) if is_tribute else (accent[0], accent[1], accent[2], glow_b)
        d.rounded_rectangle(
            [MEDIA_BOX_X, MEDIA_BOX_Y, MEDIA_BOX_X + MEDIA_BOX_W - 1, MEDIA_BOX_Y + MEDIA_BOX_H - 1],
            radius=18,
            outline=stroke_col,
            width=3,
        )

        # Clean badge pill inside top-left of showcase frame (plain ASCII - zero missing glyphs)
        f_sh = _pil_font(14, bold=True)
        is_vid = "MV" in shot_badge or "VIDEO" in shot_badge
        tb_s = d.textbbox((0, 0), shot_badge, font=f_sh)
        pw_s = (tb_s[2] - tb_s[0]) + (38 if is_vid else 24)
        bx0, by0 = MEDIA_BOX_X + 12, MEDIA_BOX_Y + 12
        d.rounded_rectangle([bx0, by0, bx0 + pw_s, by0 + 27], radius=13, fill=(12, 15, 24, 222), outline=stroke_col, width=2)
        if is_vid:
            dot_col = (255, 206, 78, 255) if is_tribute else (255, 62, 54, 255 if int(t * 2.5) % 2 == 0 else 130)
            d.ellipse([bx0 + 10, by0 + 8, bx0 + 20, by0 + 18], fill=dot_col)
            d.text((bx0 + 26, by0 + 6), shot_badge, font=f_sh, fill=(255, 255, 255, 255))
        else:
            d.text((bx0 + 12, by0 + 6), shot_badge, font=f_sh, fill=(255, 232, 165, 255))

        # Subtle spinning vinyl badge tucked at bottom-right corner of showcase
        v_sz = int(round(76 * (1.0 + 0.04 * beat)))
        v_ang = -(t * 42.0) % 360.0
        v_rot = vinyl.resize((v_sz, v_sz), Image.Resampling.LANCZOS).rotate(v_ang, resample=Image.Resampling.BICUBIC, expand=True)
        comp.alpha_composite(v_rot, (956 - v_rot.width // 2, 418 - v_rot.height // 2))

        spec_x0 = 636
        spec_y_base = 520
        for b in range(10):
            wave = 0.5 + 0.5 * math.sin(t * (6.5 if is_tribute else 10.0) + b * 0.85)
            bh = int(round(8 + ((12 + 22 * beat) if is_tribute else (16 + 34 * beat)) * wave))
            bx = spec_x0 + b * 31
            b_col = (255, 208, 78, 225) if is_tribute else (accent[0], accent[1], accent[2], 230)
            d.rounded_rectangle([bx, spec_y_base - bh, bx + 18, spec_y_base], radius=5, fill=b_col)
    else:
        # Cover card showcase
        v_sc = 1.0 + 0.045 * beat
        v_ang = -(t * 36.0) % 360.0
        sz = max(110, int(round(vinyl.width * v_sc)))
        v_rot = vinyl.resize((sz, sz), Image.Resampling.LANCZOS).rotate(v_ang, resample=Image.Resampling.BICUBIC, expand=True)
        vx_c, vy_c = (946, 422) if has_cover_portrait else (806, 278)
        comp.alpha_composite(v_rot, (vx_c - v_rot.width // 2, vy_c - v_rot.height // 2))

        spec_x0 = 636 if has_cover_portrait else 672
        spec_y_base = 516
        for b in range(10):
            wave = 0.5 + 0.5 * math.sin(t * 9.0 + b * 0.85)
            bh = int(round(9 + (16 + 30 * beat) * wave))
            bx = spec_x0 + b * 24
            d.rounded_rectangle([bx, spec_y_base - bh, bx + 14, spec_y_base], radius=5, fill=(accent[0], accent[1], accent[2], 230))

    return np.asarray(comp.convert("RGB"), dtype=np.uint8)


def verify_poster_layouts(ep_dir: Path, preview_out_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Fast 1-second check of all chapter cards to guarantee zero text clipping or overlap."""
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    out_dir = ep_dir / "output"
    cache_dir = out_dir / "render_text_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    if preview_out_dir is not None:
        preview_out_dir.mkdir(parents=True, exist_ok=True)

    era_nodes = [
        {"short": str(s.get("year_range", "")).split("-")[0].strip() or f"E{s.get('era_index', 1)}"}
        for s in ep["segments"]
        if s["type"] == "chapter"
    ]

    if preview_out_dir is not None:
        port_p: Optional[Path] = None
        for cand in (ep_dir / "media" / "cover_portrait.png", ep_dir / "media" / "03_era_breakout" / "evidence_01.png"):
            if cand.exists():
                port_p = cand
                break
        cov_c, _ = _render_history_cover_card(ep, cache_dir, portrait_path=port_p)
        cov_c.convert("RGB").save(str(preview_out_dir / "card_preview_00_cover.png"))

    report: List[Dict[str, Any]] = []
    for seg in ep["segments"]:
        if seg["type"] != "chapter":
            continue
        card, _, bar_y0, max_y = _render_chapter_poster_card(seg, era_nodes, cache_dir)
        status = "OK" if max_y <= 548 else "OVERFLOW"
        report.append({"id": seg["id"], "bar_y0": bar_y0, "max_y": max_y, "status": status})
        print(f"[LAYOUT CHECK] {seg['id']}: bar_y0={bar_y0}, max_y={max_y} / 567 -> {status}")
        if preview_out_dir is not None:
            card.convert("RGB").save(str(preview_out_dir / f"card_preview_{seg['id']}.png"))
        if max_y > 552:
            raise AssertionError(f"Poster card {seg['id']} bottom bounds overflow: max_y={max_y} > 552")
    return report


def render_history_video(ep_dir: Path) -> Path:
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
    chrome_premul, chrome_inv_a = _build_history_header_chrome(str(ep["track_display"]), cache_dir)
    studio_bg = Top10StudioBG(bg_path, chrome_premul, chrome_inv_a)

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

    era_nodes = [
        {"short": str(s.get("year_range", "")).split("-")[0].strip() or f"E{s.get('era_index', 1)}"}
        for s in segments
        if s["type"] == "chapter"
    ]

    # Check optional cover portrait photo
    cover_portrait_p: Optional[Path] = None
    for cand in (
        ep_dir / "media" / "cover_portrait.png",
        ep_dir / "media" / "03_era_breakout" / "evidence_01.png",
    ):
        if cand.exists():
            cover_portrait_p = cand
            break

    # Pre-render caption cards, documentary chapter poster cards & media packs
    caption_cards: Dict[str, Image.Image] = {}
    chapter_posters: Dict[str, Tuple[Image.Image, Image.Image, int]] = {}
    chapter_media: Dict[str, Dict[str, Any]] = {}
    media_mask = _build_rounded_mask(MEDIA_BOX_W, MEDIA_BOX_H, radius=18)

    cover_card, cover_vinyl = _render_history_cover_card(ep, cache_dir, portrait_path=cover_portrait_p)
    media_root = ep_dir / "media"

    for seg_i, seg in enumerate(segments):
        if seg["type"] == "chapter":
            card, vinyl, bar_y0, max_y = _render_chapter_poster_card(seg, era_nodes, cache_dir)
            if max_y > 552:
                raise AssertionError(f"Poster card {seg['id']} bottom bounds overflow: max_y={max_y}")
            chapter_posters[seg["id"]] = (card, vinyl, bar_y0)
            mpack = _load_artist_media_pack(media_root / seg["id"], MEDIA_BOX_W, MEDIA_BOX_H)
            if mpack is not None:
                chapter_media[seg["id"]] = mpack
        for t_i, turn in enumerate(seg["turns"]):
            disp_cap = str(turn.get("caption") or turn["text"])
            caption_cards[f"turn_{seg_i}_{t_i}"] = _render_caption_card(
                disp_cap, turn["speaker"], cache_dir, f"turn_{seg_i}_{t_i}"
            )

    # Outro green screen subscribe animation
    outro_seg = segments[-1]
    sub_ov = outro_seg.get("subscribe_overlay")
    sub_frames: List[Image.Image] = []
    t_sub_start = float(outro_seg["start"])
    outro_cta_pill: Optional[Image.Image] = None
    if isinstance(sub_ov, dict) and sub_ov.get("video"):
        ov_p = ROOT_DIR / str(sub_ov["video"])
        if ov_p.exists():
            sub_frames = _load_chroma_keyed_frames(ov_p, target_w=880, target_h=495)
            t_idx = min(int(sub_ov.get("at_turn_idx", 0)), max(0, len(outro_seg["turns"]) - 1))
            if outro_seg["turns"]:
                t_sub_start = float(outro_seg["turns"][t_idx]["start"]) + float(sub_ov.get("offset_sec", 0.35))
        cta_im = render_khmer_flex(
            str(sub_ov.get("cta_text", "LIKE  •  COMMENT  •  SUBSCRIBE 404!")),
            cache_dir,
            "outro_cta_pill",
            font_size=26,
            max_width=880,
            hex_color="FFFFFF",
            align="center",
            shadow=2,
            font_name="Battambang-Black",
        )
        pill = Image.new("RGBA", (cta_im.width + 52, cta_im.height + 24), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle(
            [0, 0, pill.width - 1, pill.height - 1], radius=24, fill=(255, 72, 24, 240), outline=(255, 224, 130, 235), width=2
        )
        pill.alpha_composite(cta_im, (26, 12))
        outro_cta_pill = pill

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

    for f_idx in range(total_frames):
        t = f_idx / float(FPS)
        seg_idx = len(segments) - 1
        for i, s in enumerate(segments):
            if s["start"] <= t < s["end"]:
                seg_idx = i
                break
        seg = segments[seg_idx]
        t_local = max(0.0, t - seg["start"])
        accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 138, 61]))
        b_rms = beat_rms[f_idx] if f_idx < len(beat_rms) else 0.0

        frame = studio_bg.render_frame(accent, b_rms, t)

        # Stage alpha: intro phase 1 focuses on hosts, outro zooms to hosts + subscribe overlay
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
            if seg["type"] == "chapter":
                base_c, vinyl, bar_y0 = chapter_posters[seg["id"]]
                is_trib = bool(seg.get("is_tribute", False))
                poster_rgb = _overlay_animated_history_poster(
                    base_c,
                    vinyl,
                    t_local,
                    t,
                    b_rms,
                    accent,
                    stats=seg.get("stats"),
                    bar_y_base=bar_y0,
                    media_pack=chapter_media.get(seg["id"]),
                    media_mask=media_mask,
                    era_idx=int(seg.get("era_index", 1)),
                    is_tribute=is_trib,
                )
            else:
                poster_rgb = _overlay_animated_history_poster(
                    cover_card,
                    cover_vinyl,
                    t_local,
                    t,
                    b_rms,
                    (255, 198, 48),
                    stats=None,
                    has_cover_portrait=(cover_portrait_p is not None and cover_portrait_p.exists()),
                )
                is_trib = False

            sh_pad = Image.new("RGBA", (MV_W + 12, MV_H + 14), (0, 0, 0, 0))
            ImageDraw.Draw(sh_pad).rounded_rectangle(
                [0, 0, MV_W + 11, MV_H + 13], radius=24, fill=(4, 5, 10, int(215 * poster_alpha))
            )
            _alpha_composite_rgb(frame, sh_pad, MV_X0 - 6, MV_Y0 - 4)

            slam_u = _ease_out_cubic(min(1.0, t_local / 0.40)) if seg["type"] == "chapter" else 1.0
            eff_alpha = poster_alpha * (0.25 + 0.75 * slam_u)
            roi = frame[MV_Y0:MV_Y1, MV_X0:MV_X1].astype(np.float32)
            blended = poster_rgb.astype(np.float32) * mv_mask * eff_alpha + roi * (1.0 - mv_mask * eff_alpha)
            frame[MV_Y0:MV_Y1, MV_X0:MV_X1] = np.clip(blended, 0, 255).astype(np.uint8)

            if eff_alpha > 0.25:
                glow_op = eff_alpha * float(np.clip(0.45 + 0.55 * b_rms + 0.10 * math.sin(t * 5.5), 0.35, 1.0))
                if is_trib:
                    _alpha_composite_rgb(frame, mv_glow_gold, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=glow_op)
                    _alpha_composite_rgb(frame, mv_stroke_gold, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)
                elif seg["type"] == "chapter":
                    hot_op = eff_alpha * float(np.clip(0.20 + 0.70 * b_rms, 0.15, 0.92))
                    _alpha_composite_rgb(frame, mv_glow_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=glow_op)
                    _alpha_composite_rgb(frame, mv_stroke_play, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)
                    _alpha_composite_rgb(frame, mv_stroke_play_hot, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=hot_op)
                else:
                    _alpha_composite_rgb(frame, mv_stroke_pause, MV_X0 - glow_pad, MV_Y0 - glow_pad, opacity=eff_alpha)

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
                r_expr = str(active_turn.get("emotion", "happy"))
                s_expr = str(active_turn.get("react_emotion", "happy"))
            elif active_turn["speaker"] == "reaksa":
                r_expr = str(active_turn.get("emotion", r_expr))
                s_expr = str(active_turn.get("react_emotion", "normal"))
            else:
                s_expr = str(active_turn.get("emotion", s_expr))
                r_expr = str(active_turn.get("react_emotion", "normal"))
            cap_card = caption_cards.get(f"turn_{seg_idx}_{active_t_idx}")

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

        r_bob = int(round(4.0 * math.sin(t * 2.4) + 4.5 * b_rms - (7.5 * r_rms if r_speaking else 0.0)))
        s_bob = int(round(4.0 * math.sin(t * 2.4 + 1.2) + 4.5 * b_rms - (7.5 * s_rms if s_speaking else 0.0)))
        r_scale = base_head_sc + (0.03 + 0.04 * r_rms if r_speaking else 0.0)
        s_scale = base_head_sc + (0.03 + 0.04 * s_rms if s_speaking else 0.0)
        r_angle = (3.0 * math.sin(t * 9.0) * min(1.0, r_rms * 1.4)) if r_speaking else (1.0 * math.sin(t * 4.5) * b_rms)
        s_angle = (-3.0 * math.sin(t * 9.0) * min(1.0, s_rms * 1.4)) if s_speaking else (-1.0 * math.sin(t * 4.5) * b_rms)

        r_bright = 1.0 if (r_speaking or not s_speaking) else 0.85
        s_bright = 1.0 if (s_speaking or not r_speaking) else 0.85

        head_cy_base = pod_y_cur + 188
        eq_y = pod_y_cur + 416
        _draw_host_sprite(
            frame,
            reaksa_sprites.get(r_expr, reaksa_sprites["normal"]),
            cx=275,
            cy=head_cy_base + r_bob,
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
            cy=head_cy_base + s_bob,
            scale=s_scale,
            angle_deg=s_angle,
            halo_color=SITHA_COLOR,
            halo_strength=min(1.0, 0.35 + s_rms * 0.9) if s_speaking else 0.10,
            brightness=s_bright,
        )

        if r_speaking:
            _draw_eq_bars(frame, 424, eq_y, r_rms, REAKSA_COLOR, t)
        if s_speaking:
            _draw_eq_bars(frame, 952, eq_y, s_rms, SITHA_COLOR, t)

        wm_beat = float(np.clip((b_rms - 0.10) * 1.9, 0.0, 1.0))
        _draw_beat_watermark(frame, wm_404_rgba, wm_beat, t)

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

    print(f"[VIDEO DONE] Saved Singer History 4:5 1080p master -> {out_video}")
    return out_video

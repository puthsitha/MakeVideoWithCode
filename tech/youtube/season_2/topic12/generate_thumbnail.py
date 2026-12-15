"""
High-CTR Classic Dark-Green Chalkboard Blueprint Poster Thumbnail Generator
Season 2 Topic #12 — Mobile System Design (Junior -> Senior): Caching, Pagination & Offline-First
- Generates 1920x1080 (`thumbnail_1920x1080.png`) and 1280x720 (`thumbnail_1280x720.png` < 2 MB)
- Distinct Chalkboard Classroom Aesthetic: textured dark-green slate board, wooden chalk rail,
  hand-sketched chalk architecture diagram (`UI -> SSOT REPO <-> SQLITE / API`), chalk-yellow
  & chalk-white Khmer headline, `2027` stamp, official stack logos, and Tech Time watermark.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_chalkboard import (
    CHALK_CYAN,
    CHALK_MINT,
    CHALK_WHITE,
    CHALK_YELLOW,
    build_chalkboard_bg,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUT_DIR / "text_cache"


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bg = build_chalkboard_bg().copy()

    # Soft chalk-cyan & warm classroom lamp radial boost
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
    nx, ny = xx / 1920.0, yy / 1080.0
    diag_glow = np.exp(-((nx - 0.75) ** 2 / 0.16 + (ny - 0.52) ** 2 / 0.25))
    title_glow = np.exp(-((nx - 0.30) ** 2 / 0.22 + (ny - 0.45) ** 2 / 0.26))
    bg_f = bg.astype(np.float32)
    bg_f += diag_glow[..., None] * np.array([10.0, 44.0, 42.0], dtype=np.float32)
    bg_f += title_glow[..., None] * np.array([14.0, 28.0, 18.0], dtype=np.float32)

    canvas = Image.fromarray(np.clip(bg_f, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Top-Left: SEASON 2 • EP 12 + 2027 Chalk Badges
    p_ep = render_khmer_png("SEASON 2 • EP 12", 34, 480, "#10241D", CACHE_DIR, "center", 0, "Battambang-Black")
    p_yr = render_khmer_png("2027", 36, 220, "#10241D", CACHE_DIR, "center", 0, "Battambang-Black")

    ew, eh = p_ep.width + 48, p_ep.height + 22
    yw, yh = p_yr.width + 46, eh
    tx0, ty0 = 96, 84
    draw.rounded_rectangle([tx0, ty0, tx0 + ew, ty0 + eh], radius=14, fill=CHALK_YELLOW + (255,), outline=CHALK_WHITE + (255,), width=4)
    canvas.alpha_composite(p_ep, (tx0 + 24, ty0 + 11))

    yx0 = tx0 + ew + 20
    draw.rounded_rectangle([yx0, ty0, yx0 + yw, ty0 + yh], radius=14, fill=CHALK_CYAN + (255,), outline=CHALK_WHITE + (255,), width=4)
    canvas.alpha_composite(p_yr, (yx0 + 23, ty0 + (yh - p_yr.height) // 2))

    # Top-Right: Tech Time Watermark Logo
    wm = Image.fromarray(load_watermark(196), mode="RGBA")
    canvas.alpha_composite(wm, (1920 - 52 - wm.width, 46))

    # Left-Center Headline Zone
    h1 = render_khmer_png("Mobile System Design", 88, 1040, "#F4F7F2", CACHE_DIR, "left", 1, "Battambang-Black")
    h2 = render_khmer_png("កម្រិត Junior → Senior!", 80, 1020, "#FDE68A", CACHE_DIR, "left", 1, "Battambang-Black")
    canvas.alpha_composite(h1, (96, 206))
    hy2 = 206 + h1.height + 16
    canvas.alpha_composite(h2, (96, hy2))

    # Chalk Ribbon Box: Caching • Pagination • Offline-First
    by0 = hy2 + h2.height + 36
    bx0, bx1, by1 = 96, 1060, by0 + 132
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=(14, 34, 26, 248), outline=CHALK_MINT + (255,), width=5)
    draw.rounded_rectangle([bx0 + 6, by0 + 6, bx1 - 6, by1 - 6], radius=16, outline=CHALK_WHITE + (90,), width=2)
    b_txt = render_khmer_png("Caching • Pagination • Offline-First", 42, 920, "#6EE7B7", CACHE_DIR, "center", 0, "Battambang-Black")
    canvas.alpha_composite(b_txt, (bx0 + (bx1 - bx0 - b_txt.width) // 2, by0 + (132 - b_txt.height) // 2))

    # Bottom-Left Official Tech Stack Logos Bar
    ly0 = by1 + 44
    lx = 104
    for lname in ("flutter", "react", "kotlin", "swift", "android"):
        lim = load_logo(lname, 86)
        if lim is not None:
            draw.rounded_rectangle([lx - 12, ly0 - 12, lx + lim.width + 12, ly0 + lim.height + 12], radius=18, fill=(16, 36, 28, 240), outline=CHALK_YELLOW + (190,), width=3)
            canvas.alpha_composite(lim, (lx, ly0))
            lx += lim.width + 36

    # Right Side: Chalkboard Architecture Diagram Board (UI -> REPO SSOT -> CACHE / 4G API)
    dx0, dy0, dx1, dy1 = 1150, 186, 1824, 946
    draw.rounded_rectangle([dx0, dy0, dx1, dy1], radius=28, fill=(14, 30, 24, 248), outline=CHALK_WHITE + (240,), width=5)
    draw.rounded_rectangle([dx0 + 8, dy0 + 8, dx1 - 8, dy1 - 8], radius=22, outline=CHALK_YELLOW + (110,), width=2)

    diag_hdr = render_khmer_png("CHALKBOARD BLUEPRINT", 30, 560, "#FDE68A", CACHE_DIR, "center", 0, "Battambang-Black")
    canvas.alpha_composite(diag_hdr, (dx0 + (dx1 - dx0 - diag_hdr.width) // 2, dy0 + 34))

    nodes = [
        ("UI + STATE LAYER", "អេក្រង់ស្តាប់ State (0 HTTP)", CHALK_CYAN, "#67E8F9", dy0 + 114),
        ("REPOSITORY (SSOT)", "ប្រភពពិតតែ 1 (Cache First)", CHALK_YELLOW, "#FDE68A", dy0 + 286),
        ("LOCAL DB (5ms) + SYNC", "SQLite / Drift / MMKV + 4G Queue", CHALK_MINT, "#6EE7B7", dy0 + 458),
    ]
    nx0, nx1, nh = dx0 + 48, dx1 - 48, 126
    for i, (t1, t2, col_rgb, col_hex, ny0) in enumerate(nodes):
        draw.rounded_rectangle([nx0, ny0, nx1, ny0 + nh], radius=18, fill=(20, 46, 36, 255), outline=col_rgb + (255,), width=4)
        im1 = render_khmer_png(t1, 32, nx1 - nx0 - 36, col_hex, CACHE_DIR, "center", 0, "Battambang-Black")
        im2 = render_khmer_png(t2, 24, nx1 - nx0 - 36, "#F4F7F2", CACHE_DIR, "center", 0, "Battambang-Bold")
        canvas.alpha_composite(im1, (nx0 + (nx1 - nx0 - im1.width) // 2, ny0 + 20))
        canvas.alpha_composite(im2, (nx0 + (nx1 - nx0 - im2.width) // 2, ny0 + 68))
        # Chalk arrow downward between boxes
        if i < len(nodes) - 1:
            ax = (nx0 + nx1) // 2
            ay1 = ny0 + nh + 4
            ay2 = ny0 + nh + 42
            draw.line([(ax, ay1), (ax, ay2)], fill=CHALK_WHITE + (255,), width=5)
            draw.polygon([(ax - 12, ay2 - 12), (ax + 12, ay2 - 12), (ax, ay2 + 4)], fill=CHALK_WHITE + (255,))

    # Bottom Metric Badge inside Diagram (single crisp line!)
    m_y0 = dy1 - 122
    draw.rounded_rectangle([dx0 + 54, m_y0, dx1 - 54, dy1 - 36], radius=18, fill=CHALK_MINT + (255,), outline=CHALK_WHITE + (255,), width=3)
    m_txt = render_khmer_png("កាត់ API CALL 80% • 10X FASTER!", 27, 900, "#10241D", CACHE_DIR, "center", 0, "Battambang-Black")
    if m_txt.width > (dx1 - dx0 - 136):
        sc_m = (dx1 - dx0 - 136) / float(m_txt.width)
        m_txt = m_txt.resize((max(1, int(m_txt.width * sc_m)), max(1, int(m_txt.height * sc_m))), Image.Resampling.LANCZOS)
    canvas.alpha_composite(m_txt, (dx0 + (dx1 - dx0 - m_txt.width) // 2, m_y0 + (86 - m_txt.height) // 2))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    rgb_1080 = canvas.convert("RGB")
    rgb_1080.save(out_1080, optimize=True)
    rgb_720 = rgb_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    rgb_720.save(out_720, optimize=True)

    kb_720 = out_720.stat().st_size / 1024.0
    print(f"[THUMB DONE] 1920x1080: {out_1080} | 1280x720: {out_720} ({kb_720:.1f} KB)")
    assert out_720.stat().st_size < 2 * 1024 * 1024, "1280x720 thumbnail exceeds 2 MB limit!"


if __name__ == "__main__":
    generate_thumbnails()

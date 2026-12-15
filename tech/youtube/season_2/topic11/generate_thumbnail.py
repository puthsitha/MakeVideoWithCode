"""
High-CTR Crime-Board Forensics Detective Poster Thumbnail Generator
Season 2 Topic #11 — Production Crash Debugging: Firebase Crashlytics & Sentry
- Generates 1920x1080 (`thumbnail_1920x1080.png`) and 1280x720 (`thumbnail_1280x720.png` < 2 MB)
- Distinct Crime-Board Forensics style: dark textured corkboard, glowing crimson yarn,
  tilted Polaroid crashed-phone stack trace (`CRASHED!`), `CASE #011` + `2027` stamp,
  bold Khmer hook (`App Crash លើទូរស័ព្ទភ្ញៀវ?!`), Crashlytics vs Sentry banner,
  official stack logos, and Tech Time watermark.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_crimeboard import (
    AMBER,
    CRIMSON,
    EMERALD,
    MANILA_BG,
    build_corkboard_bg,
    draw_pushpin,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUT_DIR / "text_cache"


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bg = build_corkboard_bg().copy()

    # Dramatic crimson-amber crime-spotlight radial boost
    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
    nx, ny = xx / 1920.0, yy / 1080.0
    red_glow = np.exp(-((nx - 0.78) ** 2 / 0.14 + (ny - 0.54) ** 2 / 0.24))
    amber_glow = np.exp(-((nx - 0.28) ** 2 / 0.20 + (ny - 0.45) ** 2 / 0.25))
    bg_f = bg.astype(np.float32)
    bg_f += red_glow[..., None] * np.array([62.0, 12.0, 14.0], dtype=np.float32)
    bg_f += amber_glow[..., None] * np.array([34.0, 22.0, 8.0], dtype=np.float32)

    # Subtle red investigation yarn web in background
    canvas_cv = np.clip(bg_f, 0, 255).astype(np.uint8)
    yarn_pts = [
        ((150, 120), (1460, 260)),
        ((1460, 260), (1760, 740)),
        ((260, 880), (1460, 260)),
        ((1060, 140), (1320, 920)),
    ]
    for p1, p2 in yarn_pts:
        cv2.line(canvas_cv, p1, p2, (12, 6, 4), 7, cv2.LINE_AA)
        cv2.line(canvas_cv, p1, p2, (195, 28, 28), 4, cv2.LINE_AA)

    canvas = Image.fromarray(canvas_cv, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Top-Left: CASE #011 + 2027 Detective Dossier Pills
    p_case = render_khmer_png("CASE #011 • SEASON 2", 34, 480, "#FEF3C7", CACHE_DIR, "center", 0, "Battambang-Black")
    p_yr = render_khmer_png("2027", 36, 200, "#141619", CACHE_DIR, "center", 0, "Battambang-Black")

    cw, ch = p_case.width + 48, p_case.height + 22
    yw, yh = p_yr.width + 46, ch
    tx0, ty0 = 96, 84
    draw.rounded_rectangle([tx0, ty0, tx0 + cw, ty0 + ch], radius=14, fill=(153, 27, 27, 255), outline=(251, 191, 36, 255), width=4)
    canvas.alpha_composite(p_case, (tx0 + 24, ty0 + 11))

    yx0 = tx0 + cw + 20
    draw.rounded_rectangle([yx0, ty0, yx0 + yw, ty0 + yh], radius=14, fill=(251, 191, 36, 255), outline=(20, 14, 10, 255), width=4)
    canvas.alpha_composite(p_yr, (yx0 + 23, ty0 + (yh - p_yr.height) // 2))

    # Top-Right: Tech Time Watermark Logo
    wm = Image.fromarray(load_watermark(196), mode="RGBA")
    canvas.alpha_composite(wm, (1920 - 52 - wm.width, 46))

    # Left-Center Headline Zone (bold solid Battambang-Black, stroke_width=0.0, shadow=1)
    h1 = render_khmer_png("App Crash លើទូរស័ព្ទភ្ញៀវ?!", 104, 1060, "#F8FAFC", CACHE_DIR, "left", 1, "Battambang-Black")
    h2 = render_khmer_png("តែលើម៉ាស៊ីនយើងដើរស្រួល 100%!", 66, 1020, "#FBBF24", CACHE_DIR, "left", 1, "Battambang-Black")
    canvas.alpha_composite(h1, (96, 212))
    hy2 = 212 + h1.height + 14
    canvas.alpha_composite(h2, (96, hy2))

    # Yellow/Crimson Highlight Evidence Strip: CRASHLYTICS vs SENTRY
    by0 = hy2 + h2.height + 38
    bx0, bx1, by1 = 96, 1040, by0 + 128
    draw.rounded_rectangle([bx0 + 8, by0 + 10, bx1 + 8, by1 + 10], radius=22, fill=(10, 6, 4, 210))
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=22, fill=MANILA_BG + (255,), outline=CRIMSON + (255,), width=5)
    draw_pushpin(draw, bx0 + 52, by0 + 20, CRIMSON)
    draw_pushpin(draw, bx1 - 52, by0 + 20, AMBER)
    b_txt = render_khmer_png("ចាប់ Bug 10 នាទី: Crashlytics vs Sentry", 44, 880, "#1A1614", CACHE_DIR, "center", 0, "Battambang-Black")
    canvas.alpha_composite(b_txt, (bx0 + (bx1 - bx0 - b_txt.width) // 2, by0 + (128 - b_txt.height) // 2))

    # Bottom-Left Official Tech Stack Logos Bar
    ly0 = by1 + 44
    logos = ["flutter", "react", "kotlin", "swift", "android"]
    lx = 104
    for lname in logos:
        lim = load_logo(lname, 88)
        if lim is not None:
            # Subtle dark glass coaster behind each logo
            draw.rounded_rectangle([lx - 12, ly0 - 12, lx + lim.width + 12, ly0 + lim.height + 12], radius=18, fill=(20, 25, 35, 235), outline=(90, 74, 58, 220), width=3)
            canvas.alpha_composite(lim, (lx, ly0))
            lx += lim.width + 38

    # Right Side: Tilted Polaroid Crashed-Phone Evidence Exhibit!
    pol_w, pol_h = 620, 760
    pol = Image.new("RGBA", (pol_w, pol_h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pol)
    # White/cream polaroid frame
    pd.rounded_rectangle([14, 14, pol_w - 14, pol_h - 14], radius=20, fill=(246, 240, 228, 255), outline=(40, 32, 26, 255), width=5)
    # Inner dark crashed terminal screen
    pd.rounded_rectangle([42, 46, pol_w - 42, pol_h - 155], radius=16, fill=(16, 21, 31, 255), outline=(220, 38, 38, 255), width=4)

    t_err = render_khmer_png("FATAL EXCEPTION\nNullPointerException\nCheckoutScreen.kt:142", 33, 520, "#FCA5A5", CACHE_DIR, "left", 0, "Battambang-Black")
    t_trace = render_khmer_png("at o.a.b(Unknown:14)\n420 USERS IMPACTED\nRAM: 3GB Android", 26, 520, "#FCD34D", CACHE_DIR, "left", 0, "Battambang-Bold")
    pol.alpha_composite(t_err, (64, 72))
    pol.alpha_composite(t_trace, (64, 272))

    # Giant crimson CRASHED! stamp diagonally inside Polaroid (cleanly below trace text!)
    st_im = render_khmer_png("CRASHED!", 60, 460, "#EF4444", CACHE_DIR, "center", 0, "Battambang-Black")
    stamp_box = Image.new("RGBA", (st_im.width + 52, st_im.height + 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp_box)
    sd.rounded_rectangle([0, 0, stamp_box.width - 1, stamp_box.height - 1], radius=14, fill=(32, 10, 12, 240), outline=(239, 68, 68, 255), width=7)
    stamp_box.alpha_composite(st_im, (26, 12))
    stamp_rot = stamp_box.rotate(-10, resample=Image.Resampling.BICUBIC, expand=True)
    pol.alpha_composite(stamp_rot, ((pol_w - stamp_rot.width) // 2, 424))

    # Polaroid handwritten bottom caption
    pol_cap = render_khmer_png("EXHIBIT A • PRODUCTION LOG", 30, 500, "#1A1614", CACHE_DIR, "center", 0, "Battambang-Black")
    pol.alpha_composite(pol_cap, ((pol_w - pol_cap.width) // 2, pol_h - 115))
    draw_pushpin(pd, pol_w // 2, 26, CRIMSON)

    # Rotate whole Polaroid slightly for authentic crime-board collage depth
    pol_rot = pol.rotate(4.5, resample=Image.Resampling.BICUBIC, expand=True)
    # Shadow behind rotated polaroid
    sh_alpha = pol_rot.getchannel("A")
    sh_img = Image.new("RGBA", pol_rot.size, (8, 4, 3, 0))
    sh_img.putalpha(sh_alpha.point(lambda a: int(a * 0.65)))
    px, py = 1170, 178
    canvas.alpha_composite(sh_img, (px + 18, py + 22))
    canvas.alpha_composite(pol_rot, (px, py))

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

#!/usr/bin/env python3
"""
Generate 35mm Archival Prestige Documentary thumbnails (1920x1080 & 1280x720) for Topic #20 (Season Finale).
- 2027-stamped, single-line bold Khmer headlines
- Right golden prestige career ladder card: JR $400 -> MID $1,000 -> SR $2,000+
- Tech logos + top-right Tech Time watermark
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from engine_archival import (
    AMBER_GOLD,
    COPPER_RED,
    FILM_PANEL,
    SAGE_GREEN,
    STEEL_BLUE,
    build_archival_bg,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_film_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 24,
    outline: tuple[int, int, int, int] | None = (88, 72, 54, 255),
    outline_w: int = 3,
    corner_brackets: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 14),
    shadow_blur: int = 18,
    shadow_alpha: int = 90,
) -> Image.Image:
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(4, 3, 2, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    canvas = Image.alpha_composite(canvas, sh)

    cd = ImageDraw.Draw(canvas)
    if corner_brackets is not None:
        cd.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=fill, outline=None)
        br = 34
        cd.line([(x0 + 2, y0 + br), (x0 + 2, y0 + 2), (x0 + br, y0 + 2)], fill=corner_brackets, width=6)
        cd.line([(x1 - br, y0 + 2), (x1 - 2, y0 + 2), (x1 - 2, y0 + br)], fill=corner_brackets, width=6)
        cd.line([(x0 + 2, y1 - br), (x0 + 2, y1 - 2), (x0 + br, y1 - 2)], fill=corner_brackets, width=6)
        cd.line([(x1 - br, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y1 - br)], fill=corner_brackets, width=6)
    else:
        cd.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=outline_w)
    return canvas


def draw_text_pil(
    canvas: Image.Image,
    text: str,
    font_size: int,
    max_w: int,
    hex_color: str,
    pos: tuple[int, int],
    single_line: bool = False,
) -> tuple[Image.Image, int, int]:
    render_w = max(max_w, 1600) if single_line else max_w
    img = render_khmer_png(text, font_size, render_w, hex_color, CACHE_DIR, align="left", shadow=0, font_name="Battambang-Black")
    if img.width > max_w:
        sc = max_w / float(img.width)
        img = img.resize((max_w, max(1, int(round(img.height * sc)))), Image.Resampling.LANCZOS)
    canvas.alpha_composite(img, pos)
    return img, img.width, img.height


def generate_thumbnails() -> None:
    import cv2
    import numpy as np

    bg_np = build_archival_bg()
    canvas = Image.fromarray(bg_np).convert("RGBA")

    # Top badges: Season Finale pill + 2027 amber stamp
    canvas = add_film_card(canvas, (148, 86, 618, 146), (44, 32, 16, 255), radius=14, outline=AMBER_GOLD + (255,), outline_w=3)
    draw_text_pil(canvas, "EP 20 • SEASON 2 FINALE", 25, 440, "#FAF5EB", (174, 100), single_line=True)

    canvas = add_film_card(canvas, (640, 86, 796, 146), AMBER_GOLD + (255,), radius=14, outline=(255, 245, 220, 255), outline_w=3)
    draw_text_pil(canvas, "2027", 30, 120, "#1A1410", (678, 98), single_line=True)

    # Big Hero Single-Line Headlines (clear of right card)
    draw_text_pil(canvas, "Junior $400 ->", 86, 980, "#FAF5EB", (148, 178), single_line=True)
    draw_text_pil(canvas, "Senior $2,000+!", 94, 980, "#E5A93C", (148, 286), single_line=True)
    draw_text_pil(canvas, "ផែនទី Mobile Dev នៅកម្ពុជា 2027!", 54, 980, "#4CC393", (148, 412), single_line=True)

    # 3 crisp archival milestone pills bottom-left (corner-only brackets)
    pills = [
        (148, 524, 466, 636, SAGE_GREEN, "SYSTEMS", "Offline + Real-Time"),
        (486, 524, 804, 636, STEEL_BLUE, "OWNERSHIP", "99.8% Crash-Free"),
        (824, 524, 1142, 636, AMBER_GOLD, "LEVERAGE", "AI + Global Remote"),
    ]
    for x0, y0, x1, y1, acol, top_t, bot_t in pills:
        canvas = add_film_card(canvas, (x0, y0, x1, y1), FILM_PANEL + (250,), corner_brackets=acol + (255,))
        draw_text_pil(canvas, top_t, 28, 280, "#FAF5EB", (x0 + 22, y0 + 18), single_line=True)
        draw_text_pil(canvas, bot_t, 22, 280, "#D6CBB8", (x0 + 22, y0 + 62), single_line=True)

    # Bottom Tech Logos row
    lx = 148
    for lname in ["flutter", "react", "kotlin", "swift"]:
        lim = load_logo(lname, 68)
        if lim is not None:
            canvas.alpha_composite(lim, (lx, 704))
            lx += lim.width + 26
    draw_text_pil(canvas, "FULL 2027 ROADMAP", 28, 560, "#D6CBB8", (lx + 16, 722), single_line=True)

    # Right 35mm Career Ladder Staircase Box
    bx0, by0, bx1, by1 = 1176, 178, 1776, 926
    canvas = add_film_card(canvas, (bx0, by0, bx1, by1), FILM_PANEL + (254,), radius=26, corner_brackets=AMBER_GOLD + (255,))
    c_np = np.array(canvas.convert("RGB"), dtype=np.uint8)

    cv2.rectangle(c_np, (bx0 + 24, by0 + 24), (bx1 - 24, by0 + 82), AMBER_GOLD, -1)
    cv2.putText(c_np, "CAMBODIA 2027 TIERS", (bx0 + 96, by0 + 64), cv2.FONT_HERSHEY_SIMPLEX, 0.92, (20, 16, 12), 3, cv2.LINE_AA)

    bars = [
        ("JUNIOR", "$400 - $700", 145, COPPER_RED),
        ("MID", "$800 - $1.4K", 295, STEEL_BLUE),
        ("SENIOR", "$2,000+", 455, AMBER_GOLD),
    ]
    base_y = by1 - 110
    bw_b = 148
    gap_b = 34
    sx0_b = bx0 + 42
    for i, (t1, t2, bh_v, bcol) in enumerate(bars):
        bx = sx0_b + i * (bw_b + gap_b)
        top = base_y - bh_v
        cv2.rectangle(c_np, (bx, top), (bx + bw_b, base_y), bcol, -1)
        cv2.putText(c_np, t2, (bx + 6, top - 16), cv2.FONT_HERSHEY_SIMPLEX, 0.56, bcol, 2, cv2.LINE_AA)
        cv2.putText(c_np, t1, (bx + 24, base_y + 38), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (250, 245, 235), 2, cv2.LINE_AA)

    canvas = Image.fromarray(c_np).convert("RGBA")

    # Top-right Tech Time watermark
    wm_im = Image.fromarray(load_watermark(170))
    canvas.alpha_composite(wm_im, (1920 - 66 - wm_im.width, 28))

    out_1080 = OUTPUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUTPUT_DIR / "thumbnail_1280x720.png"
    canvas.convert("RGB").save(out_1080, optimize=True)
    canvas.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, optimize=True)

    s1 = out_1080.stat().st_size / 1024.0
    s2 = out_720.stat().st_size / 1024.0
    print(f"[THUMB OK] {out_1080} ({s1:.1f} KB) | {out_720} ({s2:.1f} KB)")


if __name__ == "__main__":
    generate_thumbnails()

#!/usr/bin/env python3
"""
Generate Hand-Inked True-Story Comic thumbnails (1920x1080 & 1280x720) for Topic #19.
- 2027-stamped, single-line bold Khmer headlines (no accidental wrapping)
- Expressive comic duel card: $500 SCAM CRY vs $5,000 CONTRACT WIN
- Tech logos + top-right Tech Time watermark
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from engine_comic import (
    CARD_IVORY,
    INK_CHARCOAL,
    INK_CRIMSON,
    INK_GOLD,
    INK_TEAL,
    build_comic_bg,
    draw_stickman,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_comic_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 24,
    outline: tuple[int, int, int, int] | None = (26, 22, 20, 255),
    outline_w: int = 3,
    corner_brackets: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (6, 10),
    shadow_blur: int = 14,
    shadow_alpha: int = 75,
) -> Image.Image:
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(28, 20, 14, shadow_alpha))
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
    import numpy as np

    bg_np = build_comic_bg()
    canvas = Image.fromarray(bg_np).convert("RGBA")

    # Top badges: Crimson comic pill + Gold 2027 year pill
    canvas = add_comic_card(canvas, (148, 86, 560, 146), INK_CHARCOAL + (255,), radius=14, outline=INK_CRIMSON + (255,), outline_w=3, shadow_alpha=60)
    draw_text_pil(canvas, "EP 19 • TRUE COMIC", 26, 380, "#FFFFFF", (174, 100), single_line=True)

    canvas = add_comic_card(canvas, (584, 86, 738, 146), INK_CRIMSON + (255,), radius=14, outline=INK_CHARCOAL + (255,), outline_w=3, shadow_alpha=60)
    draw_text_pil(canvas, "2027", 30, 120, "#FFFFFF", (622, 98), single_line=True)

    # Big Hero Headlines (left side, safe area clear of right duel panel)
    draw_text_pil(canvas, "Freelance ឬ Job?!", 76, 980, "#1A1614", (148, 180), single_line=True)
    draw_text_pil(canvas, "$500 vs $5,000!", 90, 980, "#D62638", (148, 286), single_line=True)
    draw_text_pil(canvas, "ការពារកុំឲ្យភ្ញៀវបោក & ចរចាតម្លៃ!", 52, 980, "#0D7A6E", (148, 412), single_line=True)

    # 3 punchy comic sticker cards bottom-left
    pills = [
        (148, 524, 466, 636, INK_CRIMSON, "RED FLAGS", "គ្មានកក់ = ហាម Code!"),
        (486, 524, 804, 636, INK_TEAL, "40/30/30", "SOW + Hold Git!"),
        (824, 524, 1142, 636, INK_GOLD, "RETAINER", "$300-$500/ខែ MRR"),
    ]
    for x0, y0, x1, y1, acol, top_t, bot_t in pills:
        canvas = add_comic_card(canvas, (x0, y0, x1, y1), CARD_IVORY + (252,), corner_brackets=acol + (255,))
        draw_text_pil(canvas, top_t, 28, 280, "#1A1614", (x0 + 22, y0 + 18), single_line=True)
        draw_text_pil(canvas, bot_t, 24, 280, "#473F37", (x0 + 22, y0 + 60), single_line=True)

    # Bottom Tech Logos row
    lx = 148
    for lname in ["flutter", "react", "kotlin", "swift"]:
        lim = load_logo(lname, 68)
        if lim is not None:
            canvas.alpha_composite(lim, (lx, 704))
            lx += lim.width + 26
    draw_text_pil(canvas, "KHMER MOBILE DEV", 28, 560, "#473F37", (lx + 16, 722), single_line=True)

    # Right side Hand-Inked Comic Duel Box ($500 CRY vs $5,000 WIN)
    bx0, by0, bx1, by1 = 1176, 178, 1776, 926
    canvas = add_comic_card(canvas, (bx0, by0, bx1, by1), CARD_IVORY + (254,), radius=28, outline=INK_CHARCOAL + (255,), outline_w=5)
    c_np = np.array(canvas.convert("RGB"), dtype=np.uint8)

    import cv2
    mid_y = (by0 + by1) // 2
    # Top half: $500 Scam Crying Stickman + laptop & 2 AM stress bubble
    cv2.rectangle(c_np, (bx0 + 22, by0 + 22), (bx1 - 22, mid_y - 12), (254, 226, 226), -1)
    cv2.rectangle(c_np, (bx0 + 22, by0 + 22), (bx1 - 22, mid_y - 12), INK_CRIMSON, 3, cv2.LINE_AA)
    cv2.putText(c_np, "$500 SCAM!", (bx0 + 48, by0 + 84), cv2.FONT_HERSHEY_SIMPLEX, 1.15, INK_CRIMSON, 3, cv2.LINE_AA)
    cv2.putText(c_np, "2 MONTHS -> BLOCKED!", (bx0 + 48, by0 + 130), cv2.FONT_HERSHEY_SIMPLEX, 0.72, INK_CHARCOAL, 2, cv2.LINE_AA)
    cv2.rectangle(c_np, (bx0 + 48, by0 + 162), (bx0 + 310, by0 + 220), (255, 255, 255), -1)
    cv2.rectangle(c_np, (bx0 + 48, by0 + 162), (bx0 + 310, by0 + 220), INK_CRIMSON, 2, cv2.LINE_AA)
    cv2.putText(c_np, "$2.50 / HOUR?!", (bx0 + 68, by0 + 200), cv2.FONT_HERSHEY_SIMPLEX, 0.72, INK_CRIMSON, 2, cv2.LINE_AA)
    draw_stickman(c_np, bx1 - 126, by0 + 224, scale=1.45, pose="crying", col=INK_CHARCOAL, accent=INK_CRIMSON, global_t=1.2)

    # Bottom half: $5,000 Contract Shield Winning Stickman + cash coin badge
    cv2.rectangle(c_np, (bx0 + 22, mid_y + 12), (bx1 - 22, by1 - 22), (204, 251, 241), -1)
    cv2.rectangle(c_np, (bx0 + 22, mid_y + 12), (bx1 - 22, by1 - 22), INK_TEAL, 3, cv2.LINE_AA)
    cv2.putText(c_np, "$5,000 WIN!", (bx0 + 48, mid_y + 78), cv2.FONT_HERSHEY_SIMPLEX, 1.15, INK_TEAL, 3, cv2.LINE_AA)
    cv2.putText(c_np, "40/30/30 SOW SHIELD", (bx0 + 48, mid_y + 124), cv2.FONT_HERSHEY_SIMPLEX, 0.70, INK_CHARCOAL, 2, cv2.LINE_AA)
    cv2.rectangle(c_np, (bx0 + 48, mid_y + 156), (bx0 + 310, mid_y + 214), INK_TEAL, -1)
    cv2.putText(c_np, "PAID 100% [OK]", (bx0 + 66, mid_y + 194), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, cv2.LINE_AA)
    draw_stickman(c_np, bx1 - 126, by1 - 120, scale=1.45, pose="cash", col=INK_CHARCOAL, accent=INK_TEAL, global_t=1.2)

    canvas = Image.fromarray(c_np).convert("RGBA")

    # Top-right Tech Time watermark
    wm_im = Image.fromarray(load_watermark(170))
    canvas.alpha_composite(wm_im, (1920 - 34 - wm_im.width, 28))

    out_1080 = OUTPUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUTPUT_DIR / "thumbnail_1280x720.png"
    canvas.convert("RGB").save(out_1080, optimize=True)
    canvas.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, optimize=True)

    s1 = out_1080.stat().st_size / 1024.0
    s2 = out_720.stat().st_size / 1024.0
    print(f"[THUMB OK] {out_1080} ({s1:.1f} KB) | {out_720} ({s2:.1f} KB)")


if __name__ == "__main__":
    generate_thumbnails()

#!/usr/bin/env python3
"""
Generate 3D Paper-Cut Craft Shadowbox thumbnails (1920x1080 & 1280x720) for Topic #14.
"""

from __future__ import annotations

import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine_papercut import (
    CORAL_HEX,
    INK_DARK,
    INK_SUB,
    MUSTARD_HEX,
    SAGE_HEX,
    TEAL_HEX,
    build_papercut_bg,
    draw_papercut_characters,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_paper_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 26,
    outline: tuple[int, int, int, int] = (224, 212, 194, 255),
    outline_w: int = 3,
    shadow_offset: tuple[int, int] = (0, 12),
    shadow_blur: int = 18,
    shadow_alpha: int = 58,
) -> Image.Image:
    """Composite a soft-shadowed cardstock panel onto an RGBA canvas."""
    x0, y0, x1, y1 = box
    pad = shadow_blur * 2 + 20
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle(
        [x0 + dx, y0 + dy, x1 + dx, y1 + dy],
        radius=radius,
        fill=(62, 46, 30, shadow_alpha),
    )
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    canvas = Image.alpha_composite(canvas, sh)

    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle(
        [x0, y0, x1, y1],
        radius=radius,
        fill=fill,
        outline=outline,
        width=outline_w,
    )
    return canvas


def draw_text_pil(
    canvas: Image.Image,
    text: str,
    font_size: int,
    max_w: int,
    hex_color: str,
    pos: tuple[int, int],
    anchor: str = "lt",
) -> tuple[Image.Image, int, int]:
    """Render crisp Khmer/Latin text via CoreText and paste onto RGBA canvas."""
    img = render_khmer_png(
        text, font_size, max_w, hex_color, CACHE_DIR, align="left", shadow=0
    )
    if img.width > max_w:
        scale = max_w / img.width
        img = img.resize(
            (max(1, int(img.width * scale)), max(1, int(img.height * scale))),
            Image.Resampling.LANCZOS,
        )
    x, y = pos
    if anchor == "mt":
        x -= img.width // 2
    elif anchor == "mm":
        x -= img.width // 2
        y -= img.height // 2
    canvas.alpha_composite(img, (x, y))
    return canvas, img.width, img.height


def generate() -> None:
    """Build 1920x1080 and 1280x720 3D Paper-Cut Shadowbox thumbnails."""
    base_rgb = build_papercut_bg()
    canvas = Image.fromarray(base_rgb).convert("RGBA")

    # Subtle warm studio vignette border
    vig = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rounded_rectangle([18, 18, 1902, 1062], radius=36, outline=(218, 202, 178, 180), width=4)
    canvas = Image.alpha_composite(canvas, vig)

    # Top-left Paper-Cut Series Tag + 2027 Stamp
    canvas = add_paper_card(
        canvas,
        (110, 86, 535, 162),
        fill=(232, 111, 82, 255),
        radius=22,
        outline=(255, 248, 240, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "PAPER-CUT  •  EP 14", 34, 420, "#FFFFFF", (322, 124), anchor="mm"
    )

    # Mustard 2027 cardstock seal (mandatory 2027 stamp)
    canvas = add_paper_card(
        canvas,
        (558, 86, 742, 162),
        fill=(217, 138, 22, 255),
        radius=22,
        outline=(255, 250, 240, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "2027", 40, 220, "#FFFFFF", (650, 124), anchor="mm"
    )

    # Main Cream Cardstock Hero Panel (Left)
    canvas = add_paper_card(
        canvas,
        (106, 192, 1086, 650),
        fill=(255, 253, 248, 255),
        radius=34,
        outline=(226, 214, 194, 255),
        outline_w=4,
        shadow_offset=(0, 16),
        shadow_blur=24,
        shadow_alpha=68,
    )
    # Coral cardstock left spine strip
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([126, 226, 144, 616], radius=9, fill=(232, 111, 82, 255))

    # Hero Khmer Headline
    canvas, _, h1 = draw_text_pil(
        canvas,
        "ចុច Link ពី Telegram",
        74,
        900,
        INK_DARK,
        (174, 232),
        anchor="lt",
    )
    canvas, _, h2 = draw_text_pil(
        canvas,
        "ឲ្យបើកចំ Screen ភ្លាម!",
        74,
        900,
        CORAL_HEX,
        (174, 246 + h1),
        anchor="lt",
    )

    # Sage Green Ribbon Tag inside / below hero headline
    ribbon_y = 266 + h1 + h2
    canvas = add_paper_card(
        canvas,
        (174, ribbon_y, 980, ribbon_y + 78),
        fill=(58, 148, 104, 255),
        radius=20,
        outline=(255, 253, 248, 255),
        outline_w=3,
        shadow_offset=(0, 6),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(
        canvas,
        "FCM   •   APNs   •   Universal Links",
        38,
        780,
        "#FFFFFF",
        (577, ribbon_y + 39),
        anchor="mm",
    )

    # Sub-caption bar under hero card
    canvas = add_paper_card(
        canvas,
        (106, 678, 926, 766),
        fill=(250, 243, 232, 255),
        radius=24,
        outline=(220, 206, 184, 255),
        outline_w=3,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas,
        "ឈប់ភ្លាត់ទៅ Home • ដោះស្រាយ Kill Mode & FB Browser",
        27,
        780,
        INK_SUB,
        (516, 722),
        anchor="mm",
    )

    # Tech Stack Paper-Cut Medallions (bottom-left)
    logos = ["flutter", "react", "android", "swift"]
    lx = 152
    for name in logos:
        canvas = add_paper_card(
            canvas,
            (lx - 44, 816, lx + 44, 904),
            fill=(255, 253, 248, 255),
            radius=44,
            outline=(220, 208, 190, 255),
            outline_w=3,
            shadow_offset=(0, 8),
            shadow_blur=12,
        )
        logo = load_logo(name, 52)
        if logo is not None:
            canvas.alpha_composite(logo, (lx - logo.width // 2, 860 - logo.height // 2))
        lx += 116

    # Paper-Cut Characters standing cleanly near bottom-center
    rgb_temp = np.array(canvas.convert("RGB"))
    draw_papercut_characters(rgb_temp, 740, 912, 0.92, "senior", 0.4, pose="celebrate")
    draw_papercut_characters(rgb_temp, 950, 918, 0.88, "junior", 1.1, pose="idle")
    canvas = Image.fromarray(rgb_temp).convert("RGBA")

    # Right Side: 3D Paper-Cut Smartphone Shadowbox Mockup
    px0, py0, px1, py1 = 1152, 182, 1732, 956
    # Phone outer shell
    canvas = add_paper_card(
        canvas,
        (px0, py0, px1, py1),
        fill=(38, 45, 58, 255),
        radius=54,
        outline=(255, 252, 246, 255),
        outline_w=6,
        shadow_offset=(12, 22),
        shadow_blur=30,
        shadow_alpha=95,
    )
    # Inner cream cardstock screen
    canvas = add_paper_card(
        canvas,
        (px0 + 24, py0 + 28, px1 - 24, py1 - 28),
        fill=(250, 245, 236, 255),
        radius=38,
        outline=(226, 214, 196, 255),
        outline_w=2,
        shadow_offset=(0, 0),
        shadow_blur=0,
        shadow_alpha=0,
    )
    # Dynamic Island notch
    sd = ImageDraw.Draw(canvas)
    sd.rounded_rectangle([(px0 + px1) // 2 - 72, py0 + 42, (px0 + px1) // 2 + 72, py0 + 70], radius=14, fill=(31, 36, 45, 255))

    # Card 1 inside phone: Incoming Push / Telegram Deep Link
    canvas = add_paper_card(
        canvas,
        (px0 + 48, py0 + 104, px1 - 48, py0 + 276),
        fill=(255, 253, 248, 255),
        radius=24,
        outline=(24, 134, 168, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "TELEGRAM / FCM LINK", 26, 420, TEAL_HEX, (px0 + 76, py0 + 124), anchor="lt"
    )
    canvas, _, _ = draw_text_pil(
        canvas, "https://shop.app/p/42", 34, 450, INK_DARK, (px0 + 76, py0 + 168), anchor="lt"
    )
    canvas, _, _ = draw_text_pil(
        canvas, "payload: { screen: 'product', id: 42 }", 24, 450, INK_SUB, (px0 + 76, py0 + 220), anchor="lt"
    )

    # Routing arrow between card 1 and card 2
    cx_mid = (px0 + px1) // 2
    sd = ImageDraw.Draw(canvas)
    sd.line([(cx_mid, py0 + 284), (cx_mid, py0 + 344)], fill=(232, 111, 82, 255), width=8)
    sd.polygon(
        [(cx_mid - 16, py0 + 332), (cx_mid + 16, py0 + 332), (cx_mid, py0 + 356)],
        fill=(232, 111, 82, 255),
    )

    # Card 2 inside phone: Exact Destination Screen
    canvas = add_paper_card(
        canvas,
        (px0 + 48, py0 + 366, px1 - 48, py0 + 610),
        fill=(255, 253, 248, 255),
        radius=26,
        outline=(58, 148, 104, 255),
        outline_w=4,
        shadow_offset=(0, 10),
        shadow_blur=16,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "EXACT SCREEN", 26, 360, SAGE_HEX, (px0 + 76, py0 + 388), anchor="lt"
    )
    canvas, _, _ = draw_text_pil(
        canvas, "Product #42", 48, 430, INK_DARK, (px0 + 76, py0 + 432), anchor="lt"
    )
    canvas, _, _ = draw_text_pil(
        canvas, "បើកចំទំព័រភ្លាម (មិនវង្វេង!)", 30, 440, CORAL_HEX, (px0 + 76, py0 + 506), anchor="lt"
    )

    # Bottom Sage Seal Badge inside phone
    canvas = add_paper_card(
        canvas,
        (px0 + 68, py0 + 636, px1 - 68, py0 + 716),
        fill=(58, 148, 104, 255),
        radius=22,
        outline=(255, 253, 248, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "100% EXACT ROUTE!", 34, 400, "#FFFFFF", (cx_mid, py0 + 676), anchor="mm"
    )

    # Top-right Tech Time Watermark
    wm_np = load_watermark(196)
    wm_img = Image.fromarray(wm_np)
    canvas.alpha_composite(wm_img, (1920 - 34 - wm_img.width, 30))

    # Save 1920x1080
    out_1080 = OUTPUT_DIR / "thumbnail_1920x1080.png"
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_1080, "PNG", optimize=True)

    # Save 1280x720 under 2 MB
    out_720 = OUTPUT_DIR / "thumbnail_1280x720.png"
    img_720 = final_rgb.resize((1280, 720), Image.Resampling.LANCZOS)
    img_720.save(out_720, "PNG", optimize=True)
    if out_720.stat().st_size >= 2 * 1024 * 1024:
        img_720.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(
            out_720, "PNG", optimize=True
        )

    print(
        f"Saved {out_1080} ({out_1080.stat().st_size/1024:.0f} KB) and "
        f"{out_720} ({out_720.stat().st_size/1024:.0f} KB)"
    )


if __name__ == "__main__":
    generate()

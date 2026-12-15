#!/usr/bin/env python3
"""
Generate 3D Claymation Studio thumbnails (1920x1080 & 1280x720) for Topic #15.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine_clay import (
    CLAY_BUTTER,
    CLAY_CORAL,
    CLAY_CORAL_HEX,
    CLAY_CREAM,
    CLAY_LAVENDER,
    CLAY_MINT,
    CLAY_MINT_HEX,
    CLAY_SKY,
    INK_DARK,
    INK_SUB,
    build_clay_bg,
    draw_clay_characters,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_clay_panel(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 32,
    outline: tuple[int, int, int, int] = (218, 206, 190, 255),
    outline_w: int = 4,
    shadow_offset: tuple[int, int] = (0, 12),
    shadow_blur: int = 16,
    shadow_alpha: int = 52,
) -> Image.Image:
    """Composite a sculpted 3D clay pillow block with soft studio shadow & glossy bevel."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(84, 68, 48, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    canvas = Image.alpha_composite(canvas, sh)

    cd = ImageDraw.Draw(canvas)
    cd.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=outline_w)
    # Soft glossy clay top highlight
    if x1 - x0 > radius * 3:
        cd.line([(x0 + radius, y0 + 6), (x1 - radius, y0 + 6)], fill=(255, 255, 255, 165), width=4)
    return canvas


def draw_text_pil(
    canvas: Image.Image,
    text: str,
    font_size: int,
    max_w: int,
    hex_color: str,
    pos: tuple[int, int],
    anchor: str = "lt",
    single_line: bool = False,
) -> tuple[Image.Image, int, int]:
    render_w = max(max_w, 1600) if single_line else max_w
    img = render_khmer_png(text, font_size, render_w, hex_color, CACHE_DIR, align="left", shadow=0)
    if img.width > max_w:
        sc = max_w / img.width
        img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.Resampling.LANCZOS)
    x, y = pos
    if anchor == "mt":
        x -= img.width // 2
    elif anchor == "mm":
        x -= img.width // 2
        y -= img.height // 2
    canvas.alpha_composite(img, (x, y))
    return canvas, img.width, img.height


def generate() -> None:
    base_rgb = build_clay_bg()
    canvas = Image.fromarray(base_rgb).convert("RGBA")

    # Sculpted Sky Clay Series Tag + 2027 Butter Clay Seal
    canvas = add_clay_panel(
        canvas,
        (106, 86, 530, 164),
        fill=CLAY_SKY + (255,),
        radius=36,
        outline=(255, 255, 255, 240),
        outline_w=4,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "CLAY STUDIO  •  EP 15", 30, 388, "#FFFFFF", (318, 125), anchor="mm", single_line=True)

    canvas = add_clay_panel(
        canvas,
        (554, 86, 738, 164),
        fill=CLAY_BUTTER + (255,),
        radius=36,
        outline=(255, 255, 255, 240),
        outline_w=4,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "2027", 40, 220, "#FFFFFF", (646, 125), anchor="mm")

    # Hero Clay Pillow Panel (Left)
    canvas = add_clay_panel(
        canvas,
        (106, 192, 1086, 650),
        fill=CLAY_CREAM + (255,),
        radius=38,
        outline=(220, 206, 190, 255),
        outline_w=4,
        shadow_offset=(0, 16),
        shadow_blur=24,
        shadow_alpha=62,
    )
    ImageDraw.Draw(canvas).rounded_rectangle([128, 228, 146, 614], radius=9, fill=CLAY_CORAL + (255,))

    canvas, _, h1 = draw_text_pil(
        canvas, "Clean Arch ឬ Feature-First?!", 62, 870, INK_DARK, (176, 234), anchor="lt", single_line=True
    )
    canvas, _, h2 = draw_text_pil(
        canvas, "ឈប់ Over-Engineer Project!", 64, 870, CLAY_CORAL_HEX, (176, 250 + h1), anchor="lt", single_line=True
    )

    ribbon_y = 282 + h1 + h2
    canvas = add_clay_panel(
        canvas,
        (176, ribbon_y, 986, ribbon_y + 78),
        fill=CLAY_MINT + (255,),
        radius=28,
        outline=(255, 255, 255, 235),
        outline_w=3,
        shadow_offset=(0, 6),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "features/   •   core/   •   shared/", 38, 780, "#FFFFFF", (581, ribbon_y + 39), anchor="mm"
    )

    # Sub-caption clay bar under hero panel
    canvas = add_clay_panel(
        canvas,
        (106, 678, 940, 766),
        fill=(252, 244, 234, 255),
        radius=28,
        outline=(216, 202, 184, 255),
        outline_w=3,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "រៀប Folder ឲ្យស្អាត • 0 Git Conflict • Ship លឿន 3 ដង!", 27, 790, INK_SUB, (523, 722), anchor="mm"
    )

    # Tech Stack Clay Medallions (bottom-left)
    logos = ["flutter", "react", "kotlin", "swift"]
    lx = 152
    for name in logos:
        canvas = add_clay_panel(
            canvas,
            (lx - 44, 816, lx + 44, 904),
            fill=CLAY_CREAM + (255,),
            radius=44,
            outline=(216, 204, 188, 255),
            outline_w=3,
            shadow_offset=(0, 8),
            shadow_blur=12,
        )
        logo = load_logo(name, 50)
        if logo is not None:
            canvas.alpha_composite(logo, (lx - logo.width // 2, 860 - logo.height // 2))
        lx += 116

    # Cute Claymation Host Figurines
    rgb_temp = np.array(canvas.convert("RGB"))
    draw_clay_characters(rgb_temp, 752, 904, 0.92, "senior", 0.5, pose="celebrate")
    draw_clay_characters(rgb_temp, 956, 910, 0.88, "junior", 1.1, pose="idle")
    canvas = Image.fromarray(rgb_temp).convert("RGBA")

    # Right Diorama: Clay Folder Comparison Block ("Before Maze" vs "Feature-First Hybrid")
    px0, py0, px1, py1 = 1142, 186, 1742, 948
    canvas = add_clay_panel(
        canvas,
        (px0, py0, px1, py1),
        fill=(255, 252, 246, 255),
        radius=44,
        outline=CLAY_LAVENDER + (255,),
        outline_w=5,
        shadow_offset=(10, 20),
        shadow_blur=28,
        shadow_alpha=72,
    )

    # Card 1 inside diorama: Layer-First 14 Folders Pain
    canvas = add_clay_panel(
        canvas,
        (px0 + 36, py0 + 42, px1 - 36, py0 + 278),
        fill=(254, 240, 238, 255),
        radius=28,
        outline=CLAY_CORAL + (255,),
        outline_w=4,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "❌ LAYER-FIRST MAZE", 27, 450, CLAY_CORAL_HEX, (px0 + 64, py0 + 64), anchor="lt")
    canvas, _, _ = draw_text_pil(canvas, "14 Folders 1 Button!", 42, 480, INK_DARK, (px0 + 64, py0 + 110), anchor="lt")
    canvas, _, _ = draw_text_pil(canvas, "models/ + repos/ + usecases/", 25, 480, INK_SUB, (px0 + 64, py0 + 186), anchor="lt")

    # Downward clay connector arrow
    cx_mid = (px0 + px1) // 2
    sd = ImageDraw.Draw(canvas)
    sd.line([(cx_mid, py0 + 292), (cx_mid, py0 + 344)], fill=CLAY_MINT + (255,), width=9)
    sd.polygon([(cx_mid - 16, py0 + 332), (cx_mid + 16, py0 + 332), (cx_mid, py0 + 356)], fill=CLAY_MINT + (255,))

    # Card 2 inside diorama: Feature-First Hybrid Winner
    canvas = add_clay_panel(
        canvas,
        (px0 + 36, py0 + 366, px1 - 36, py0 + 628),
        fill=(238, 250, 245, 255),
        radius=28,
        outline=CLAY_MINT + (255,),
        outline_w=4,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(canvas, "✅ FEATURE-FIRST HYBRID", 27, 480, CLAY_MINT_HEX, (px0 + 64, py0 + 390), anchor="lt")
    canvas, _, _ = draw_text_pil(canvas, "features/ + core/", 44, 480, INK_DARK, (px0 + 64, py0 + 436), anchor="lt")
    canvas, _, _ = draw_text_pil(canvas, "ស្អាត • ងាយកែ • 0 Git Conflict!", 29, 480, CLAY_MINT_HEX, (px0 + 64, py0 + 516), anchor="lt")

    # Bottom Clay Stamp inside Diorama
    canvas = add_clay_panel(
        canvas,
        (px0 + 60, py0 + 652, px1 - 60, py0 + 732),
        fill=CLAY_MINT + (255,),
        radius=28,
        outline=(255, 255, 255, 240),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "SHIP 3X FASTER!", 34, 420, "#FFFFFF", (cx_mid, py0 + 692), anchor="mm")

    # Top-right Tech Time Watermark
    wm_np = load_watermark(196)
    wm_img = Image.fromarray(wm_np)
    canvas.alpha_composite(wm_img, (1920 - 34 - wm_img.width, 30))

    out_1080 = OUTPUT_DIR / "thumbnail_1920x1080.png"
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_1080, "PNG", optimize=True)

    out_720 = OUTPUT_DIR / "thumbnail_1280x720.png"
    img_720 = final_rgb.resize((1280, 720), Image.Resampling.LANCZOS)
    img_720.save(out_720, "PNG", optimize=True)
    if out_720.stat().st_size >= 2 * 1024 * 1024:
        img_720.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(out_720, "PNG", optimize=True)

    print(
        f"Saved {out_1080} ({out_1080.stat().st_size/1024:.0f} KB) and "
        f"{out_720} ({out_720.stat().st_size/1024:.0f} KB)"
    )


if __name__ == "__main__":
    generate()

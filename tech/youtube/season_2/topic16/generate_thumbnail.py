#!/usr/bin/env python3
"""
Generate 3D X-Ray Cutaway Lab thumbnails (1920x1080 & 1280x720) for Topic #16.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from engine_xray import (
    AMBER,
    COBALT,
    COBALT_HEX,
    CYAN,
    CYAN_HEX,
    INK_DARK,
    INK_SUB,
    LAB_TEAL,
    LAB_TEAL_HEX,
    LASER_RED,
    LASER_RED_HEX,
    XRAY_PANEL,
    build_xray_bg,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_lab_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 24,
    outline: tuple[int, int, int, int] | None = (188, 210, 232, 255),
    outline_w: int = 3,
    corner_brackets: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 12),
    shadow_blur: int = 16,
    shadow_alpha: int = 48,
) -> Image.Image:
    """Composite a clinical X-Ray card (never drawing both full outline and corner brackets)."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(15, 23, 42, shadow_alpha))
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
    base_rgb = build_xray_bg()
    canvas = Image.fromarray(base_rgb).convert("RGBA")

    # Series Tag + 2027 Amber Seal
    canvas = add_lab_card(
        canvas,
        (106, 86, 520, 162),
        fill=COBALT + (255,),
        radius=20,
        outline=CYAN + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "X-RAY LAB  •  EP 16", 30, 380, "#FFFFFF", (313, 124), anchor="mm", single_line=True)

    canvas = add_lab_card(
        canvas,
        (544, 86, 728, 162),
        fill=AMBER + (255,),
        radius=20,
        outline=(255, 250, 240, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "2027", 40, 200, "#FFFFFF", (636, 124), anchor="mm", single_line=True)

    # Hero Diagnostic Card (Left) with corner brackets (no full perimeter outline border)
    canvas = add_lab_card(
        canvas,
        (106, 194, 1086, 650),
        fill=XRAY_PANEL + (255,),
        corner_brackets=COBALT + (255,),
        shadow_offset=(0, 16),
        shadow_blur=24,
        shadow_alpha=60,
    )
    ImageDraw.Draw(canvas).rounded_rectangle([128, 228, 146, 616], radius=9, fill=LASER_RED + (255,))

    canvas, _, h1 = draw_text_pil(
        canvas, "App អ្វីធំដល់ 120MB?!", 66, 860, INK_DARK, (176, 232), anchor="lt", single_line=True
    )
    canvas, _, h2 = draw_text_pil(
        canvas, "បង្រួម APK 60% & បើកលឿន 2X!", 62, 860, LASER_RED_HEX, (176, 248 + h1), anchor="lt", single_line=True
    )

    ribbon_y = 282 + h1 + h2
    canvas = add_lab_card(
        canvas,
        (176, ribbon_y, 996, ribbon_y + 78),
        fill=LAB_TEAL + (255,),
        radius=18,
        outline=(255, 255, 255, 235),
        outline_w=3,
        shadow_offset=(0, 6),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "R8   •   WebP   •   AAB   •   Cold-Start", 34, 780, "#FFFFFF", (586, ribbon_y + 39), anchor="mm", single_line=True
    )

    # Sub-caption bar under hero card
    canvas = add_lab_card(
        canvas,
        (106, 678, 960, 766),
        fill=(242, 248, 255, 255),
        radius=20,
        outline=(180, 206, 234, 255),
        outline_w=3,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "កាត់ Asset 82% • បំបែក ABI • លុប Blocking await ក្នុង main()", 26, 810, INK_SUB, (533, 722), anchor="mm", single_line=True
    )

    # Tech Stack Medallions (bottom-left)
    logos = ["android", "flutter", "react", "swift"]
    lx = 152
    for name in logos:
        canvas = add_lab_card(
            canvas,
            (lx - 44, 816, lx + 44, 904),
            fill=XRAY_PANEL + (255,),
            radius=44,
            outline=(184, 208, 234, 255),
            outline_w=3,
            shadow_offset=(0, 8),
            shadow_blur=12,
        )
        logo = load_logo(name, 50)
        if logo is not None:
            canvas.alpha_composite(logo, (lx - logo.width // 2, 860 - logo.height // 2))
        lx += 116

    # Stat Pill beside medallions
    canvas = add_lab_card(
        canvas,
        (652, 816, 1052, 904),
        fill=(11, 22, 42, 255),
        radius=22,
        outline=CYAN + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "5.2s  -->  1.4s COLD START", 28, 360, "#67E8F9", (852, 860), anchor="mm", single_line=True)

    # Right Side: Glowing 3D X-Ray Cutaway Phone Dissection Viewport
    px0, py0, px1, py1 = 1142, 186, 1742, 948
    canvas = add_lab_card(
        canvas,
        (px0, py0, px1, py1),
        fill=(11, 22, 42, 255),
        radius=42,
        outline=CYAN + (255,),
        outline_w=5,
        shadow_offset=(10, 20),
        shadow_blur=28,
        shadow_alpha=88,
    )
    # Animated-look static glowing scan beam inside X-Ray phone mockup
    sd = ImageDraw.Draw(canvas)
    sd.rounded_rectangle([(px0 + px1) // 2 - 68, py0 + 26, (px0 + px1) // 2 + 68, py0 + 52], radius=13, fill=(30, 48, 80, 255))

    # Layer 1: Bloated APK (Before)
    canvas = add_lab_card(
        canvas,
        (px0 + 38, py0 + 78, px1 - 38, py0 + 292),
        fill=(44, 16, 28, 255),
        radius=22,
        outline=LASER_RED + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(canvas, "BEFORE X-RAY", 25, 360, "#FDA4AF", (px0 + 66, py0 + 98), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "120 MB  •  5.2s", 46, 460, "#FFFFFF", (px0 + 66, py0 + 142), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "PNG Bloat + Fat ABI + Blocking main()", 24, 480, "#FECDD3", (px0 + 66, py0 + 226), anchor="lt", single_line=True)

    # Bright Cyan X-Ray laser divider line across middle
    cx_mid = (px0 + px1) // 2
    sd = ImageDraw.Draw(canvas)
    sd.line([(px0 + 18, py0 + 324), (px1 - 18, py0 + 324)], fill=(103, 232, 249, 255), width=6)
    sd.line([(cx_mid, py0 + 300), (cx_mid, py0 + 356)], fill=(103, 232, 249, 255), width=7)
    sd.polygon([(cx_mid - 15, py0 + 344), (cx_mid + 15, py0 + 344), (cx_mid, py0 + 368)], fill=(103, 232, 249, 255))

    # Layer 2: Optimized Slim APK (After)
    canvas = add_lab_card(
        canvas,
        (px0 + 38, py0 + 378, px1 - 38, py0 + 626),
        fill=(12, 46, 44, 255),
        radius=22,
        outline=(52, 211, 153, 255),
        outline_w=4,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(canvas, "OPTIMIZED AAB / IPA", 25, 420, "#6EE7B7", (px0 + 66, py0 + 398), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "38 MB  •  1.4s!", 48, 460, "#FFFFFF", (px0 + 66, py0 + 446), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "WebP + R8 + AAB + Baseline Profile!", 24, 480, "#A7F3D0", (px0 + 66, py0 + 536), anchor="lt", single_line=True)

    # Bottom Seal inside X-Ray phone
    canvas = add_lab_card(
        canvas,
        (px0 + 64, py0 + 652, px1 - 64, py0 + 732),
        fill=LAB_TEAL + (255,),
        radius=20,
        outline=(255, 255, 255, 240),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "-68% SIZE & 2X FASTER!", 32, 420, "#FFFFFF", (cx_mid, py0 + 692), anchor="mm", single_line=True)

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

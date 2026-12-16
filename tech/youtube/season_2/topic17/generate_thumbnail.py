#!/usr/bin/env python3
"""
Generate Editorial Broadcast Telemetry thumbnails (1920x1080 & 1280x720) for Topic #17.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from engine_editorial import (
    BRASS,
    ED_PANEL,
    FOREST,
    INK_DARK,
    INK_SUB,
    NEWS_RED,
    NEWS_RED_HEX,
    TICKER_GREEN,
    build_editorial_bg,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_ed_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 20,
    outline: tuple[int, int, int, int] | None = (200, 194, 180, 255),
    outline_w: int = 3,
    corner_brackets: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 12),
    shadow_blur: int = 16,
    shadow_alpha: int = 46,
) -> Image.Image:
    """Composite an editorial card (corner-only L-brackets OR single full outline)."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(24, 34, 28, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    canvas = Image.alpha_composite(canvas, sh)

    cd = ImageDraw.Draw(canvas)
    if corner_brackets is not None:
        cd.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill, outline=None)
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
    base_rgb = build_editorial_bg()
    canvas = Image.fromarray(base_rgb).convert("RGBA")

    # Series Tag + 2027 Brass Seal
    canvas = add_ed_card(
        canvas,
        (106, 86, 520, 162),
        fill=FOREST + (255,),
        radius=16,
        outline=BRASS + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "EDITORIAL  •  EP 17", 30, 380, "#FFFFFF", (313, 124), anchor="mm", single_line=True)

    canvas = add_ed_card(
        canvas,
        (544, 86, 728, 162),
        fill=BRASS + (255,),
        radius=16,
        outline=(255, 250, 240, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "2027", 40, 200, "#FFFFFF", (636, 124), anchor="mm", single_line=True)

    # Hero Editorial Card (Left) with corner brackets (no double full outline border)
    canvas = add_ed_card(
        canvas,
        (106, 194, 1086, 650),
        fill=ED_PANEL + (255,),
        corner_brackets=FOREST + (255,),
        shadow_offset=(0, 16),
        shadow_blur=24,
        shadow_alpha=58,
    )
    ImageDraw.Draw(canvas).rounded_rectangle([128, 228, 146, 616], radius=8, fill=NEWS_RED + (255,))

    canvas, _, h1 = draw_text_pil(
        canvas, "ឈប់ Build APK លើ Laptop!", 60, 860, INK_DARK, (176, 234), anchor="lt", single_line=True
    )
    canvas, _, h2 = draw_text_pil(
        canvas, "រៀប Mobile CI/CD ស្វ័យប្រវត្តិ!", 62, 860, NEWS_RED_HEX, (176, 250 + h1), anchor="lt", single_line=True
    )

    ribbon_y = 286 + h1 + h2
    canvas = add_ed_card(
        canvas,
        (176, ribbon_y, 996, ribbon_y + 78),
        fill=FOREST + (255,),
        radius=16,
        outline=BRASS + (235,),
        outline_w=3,
        shadow_offset=(0, 6),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "GitHub Actions  •  Fastlane  •  Codemagic", 32, 780, "#FFFFFF", (586, ribbon_y + 39), anchor="mm", single_line=True
    )

    # Sub-caption ledger bar under hero card
    canvas = add_ed_card(
        canvas,
        (106, 678, 960, 766),
        fill=(252, 248, 240, 255),
        radius=18,
        outline=(200, 192, 176, 255),
        outline_w=3,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "ការពារ Keystore សម្ងាត់ • 0 កំហុស • TestFlight & Play Store Live!", 26, 810, INK_SUB, (533, 722), anchor="mm", single_line=True
    )

    # Tech Stack Medallions + Ticker Pill (bottom-left)
    logos = ["flutter", "react", "android", "swift"]
    lx = 152
    for name in logos:
        canvas = add_ed_card(
            canvas,
            (lx - 44, 816, lx + 44, 904),
            fill=ED_PANEL + (255,),
            radius=44,
            outline=(198, 190, 174, 255),
            outline_w=3,
            shadow_offset=(0, 8),
            shadow_blur=12,
        )
        logo = load_logo(name, 50)
        if logo is not None:
            canvas.alpha_composite(logo, (lx - logo.width // 2, 860 - logo.height // 2))
        lx += 116

    canvas = add_ed_card(
        canvas,
        (652, 816, 1052, 904),
        fill=(10, 42, 34, 255),
        radius=18,
        outline=TICKER_GREEN + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "GIT PUSH  -->  STORE LIVE", 28, 360, "#6EE7B7", (852, 860), anchor="mm", single_line=True)

    # Right Side: Editorial Broadcast Live Pipeline Telemetry Monitor
    px0, py0, px1, py1 = 1142, 186, 1742, 948
    canvas = add_ed_card(
        canvas,
        (px0, py0, px1, py1),
        fill=(10, 42, 34, 255),
        radius=36,
        outline=BRASS + (255,),
        outline_w=5,
        shadow_offset=(10, 20),
        shadow_blur=28,
        shadow_alpha=84,
    )

    # Card 1 inside monitor: Manual Laptop Build (Before)
    canvas = add_ed_card(
        canvas,
        (px0 + 38, py0 + 60, px1 - 38, py0 + 278),
        fill=(62, 18, 26, 255),
        radius=20,
        outline=NEWS_RED + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(canvas, "MANUAL LAPTOP BUILD", 25, 420, "#FCA5A5", (px0 + 66, py0 + 80), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "45 MIN FREEZE!", 44, 460, "#FFFFFF", (px0 + 66, py0 + 124), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "Staging URL Leak + Shared .jks Risk", 24, 480, "#FECACA", (px0 + 66, py0 + 210), anchor="lt", single_line=True)

    # Brass pipeline connector arrow
    cx_mid = (px0 + px1) // 2
    sd = ImageDraw.Draw(canvas)
    sd.line([(px0 + 18, py0 + 312), (px1 - 18, py0 + 312)], fill=(252, 211, 77, 255), width=5)
    sd.line([(cx_mid, py0 + 288), (cx_mid, py0 + 344)], fill=(252, 211, 77, 255), width=7)
    sd.polygon([(cx_mid - 15, py0 + 332), (cx_mid + 15, py0 + 332), (cx_mid, py0 + 356)], fill=(252, 211, 77, 255))

    # Card 2 inside monitor: Cloud CI/CD Telemetry (After)
    canvas = add_ed_card(
        canvas,
        (px0 + 38, py0 + 368, px1 - 38, py0 + 622),
        fill=(14, 58, 44, 255),
        radius=20,
        outline=TICKER_GREEN + (255,),
        outline_w=4,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(canvas, "AUTO CLOUD PIPELINE", 25, 420, "#6EE7B7", (px0 + 66, py0 + 388), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "6 MIN  •  100% SAFE!", 44, 460, "#FFFFFF", (px0 + 66, py0 + 436), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "TestFlight + Play Internal + dSYM", 24, 480, "#A7F3D0", (px0 + 66, py0 + 528), anchor="lt", single_line=True)

    # Bottom Gold/Emerald Banner inside monitor
    canvas = add_ed_card(
        canvas,
        (px0 + 64, py0 + 650, px1 - 64, py0 + 730),
        fill=TICKER_GREEN + (255,),
        radius=18,
        outline=(255, 255, 255, 240),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "ZERO MANUAL ERRORS!", 32, 420, "#FFFFFF", (cx_mid, py0 + 690), anchor="mm", single_line=True)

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

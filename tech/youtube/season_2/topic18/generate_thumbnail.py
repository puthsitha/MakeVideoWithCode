#!/usr/bin/env python3
"""
Generate 2.5D Phnom Penh Map Parallax thumbnails (1920x1080 & 1280x720) for Topic #18.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from engine_map import (
    GPS_AMBER,
    INK_SUB,
    INK_WHITE,
    MAP_PANEL,
    PANDA_PINK,
    RIDER_MINT,
    RIDER_MINT_HEX,
    WS_CYAN,
    build_map_bg,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUTPUT_DIR / "cache_thumb"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def add_map_card(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    radius: int = 24,
    outline: tuple[int, int, int, int] | None = (44, 68, 102, 255),
    outline_w: int = 3,
    corner_brackets: tuple[int, int, int, int] | None = None,
    shadow_offset: tuple[int, int] = (0, 14),
    shadow_blur: int = 18,
    shadow_alpha: int = 90,
) -> Image.Image:
    """Composite a 2.5D twilight map card (corner-only brackets OR single full outline)."""
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    dx, dy = shadow_offset
    sd.rounded_rectangle([x0 + dx, y0 + dy, x1 + dx, y1 + dy], radius=radius, fill=(2, 6, 16, shadow_alpha))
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
    base_rgb = build_map_bg()
    canvas = Image.fromarray(base_rgb).convert("RGBA")

    # Series Tag + 2027 Amber Seal
    canvas = add_map_card(
        canvas,
        (106, 86, 512, 162),
        fill=(10, 52, 54, 255),
        radius=20,
        outline=RIDER_MINT + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "2.5D MAP  •  EP 18", 30, 360, "#FFFFFF", (309, 124), anchor="mm", single_line=True)

    canvas = add_map_card(
        canvas,
        (536, 86, 720, 162),
        fill=GPS_AMBER + (255,),
        radius=20,
        outline=(255, 250, 240, 255),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "2027", 40, 200, "#0F172A", (628, 124), anchor="mm", single_line=True)

    # Hero Card (Left) with corner-only brackets
    canvas = add_map_card(
        canvas,
        (106, 194, 1086, 650),
        fill=MAP_PANEL + (252,),
        corner_brackets=RIDER_MINT + (255,),
        shadow_offset=(0, 16),
        shadow_blur=24,
        shadow_alpha=110,
    )
    ImageDraw.Draw(canvas).rounded_rectangle([128, 228, 146, 616], radius=9, fill=PANDA_PINK + (255,))

    canvas, _, h1 = draw_text_pil(
        canvas, "Grab & Foodpanda ដើរយ៉ាងម៉េច?!", 62, 860, INK_WHITE, (176, 232), anchor="lt", single_line=True
    )
    canvas, _, h2 = draw_text_pil(
        canvas, "WebSockets, Live GPS & Chat!", 64, 860, RIDER_MINT_HEX, (176, 250 + h1), anchor="lt", single_line=True
    )

    ribbon_y = 286 + h1 + h2
    canvas = add_map_card(
        canvas,
        (176, ribbon_y, 996, ribbon_y + 78),
        fill=(14, 116, 144, 255),
        radius=18,
        outline=WS_CYAN + (240,),
        outline_w=3,
        shadow_offset=(0, 6),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "WebSockets  •  Lerp GPS  •  Redis GEO", 32, 780, "#FFFFFF", (586, ribbon_y + 39), anchor="mm", single_line=True
    )

    # Sub-caption bar under hero card
    canvas = add_map_card(
        canvas,
        (106, 678, 970, 766),
        fill=(18, 30, 54, 250),
        radius=20,
        outline=(48, 80, 120, 255),
        outline_w=3,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(
        canvas, "ម៉ូតូរអិលស្អាតលើផែនទី • សន្សំថ្ម 9h • Zero Lost Chat!", 26, 820, INK_SUB, (538, 722), anchor="mm", single_line=True
    )

    # Tech Stack Medallions + Latency Badge
    logos = ["flutter", "react", "kotlin", "swift"]
    lx = 152
    for name in logos:
        canvas = add_map_card(
            canvas,
            (lx - 44, 816, lx + 44, 904),
            fill=(18, 30, 52, 255),
            radius=44,
            outline=(56, 88, 130, 255),
            outline_w=3,
            shadow_offset=(0, 8),
            shadow_blur=12,
        )
        logo = load_logo(name, 50)
        if logo is not None:
            canvas.alpha_composite(logo, (lx - logo.width // 2, 860 - logo.height // 2))
        lx += 116

    canvas = add_map_card(
        canvas,
        (652, 816, 1052, 904),
        fill=(10, 42, 42, 255),
        radius=20,
        outline=RIDER_MINT + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "WS 42ms  •  9H BATTERY", 27, 360, "#6EE7B7", (852, 860), anchor="mm", single_line=True)

    # Right Side: Stylized 2.5D Phnom Penh Live Route & WebSocket Comparison
    px0, py0, px1, py1 = 1142, 186, 1742, 948
    canvas = add_map_card(
        canvas,
        (px0, py0, px1, py1),
        fill=(10, 18, 34, 255),
        radius=40,
        outline=RIDER_MINT + (255,),
        outline_w=5,
        shadow_offset=(10, 20),
        shadow_blur=28,
        shadow_alpha=120,
    )

    # Top card inside panel: HTTP Polling Trap
    canvas = add_map_card(
        canvas,
        (px0 + 38, py0 + 54, px1 - 38, py0 + 272),
        fill=(48, 16, 36, 255),
        radius=22,
        outline=PANDA_PINK + (255,),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=10,
    )
    canvas, _, _ = draw_text_pil(canvas, "HTTP POLLING 1S", 25, 420, "#FDA4AF", (px0 + 66, py0 + 74), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "Pin លោត & អស់ថ្ម 2h!", 40, 460, "#FFFFFF", (px0 + 66, py0 + 120), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "10k Req/s + Chat Drops in Lift", 24, 480, "#FECDD3", (px0 + 66, py0 + 206), anchor="lt", single_line=True)

    # Live cyan route connector
    cx_mid = (px0 + px1) // 2
    sd = ImageDraw.Draw(canvas)
    sd.line([(px0 + 18, py0 + 308), (px1 - 18, py0 + 308)], fill=WS_CYAN + (255,), width=5)
    sd.line([(cx_mid, py0 + 284), (cx_mid, py0 + 340)], fill=WS_CYAN + (255,), width=7)
    sd.polygon([(cx_mid - 15, py0 + 328), (cx_mid + 15, py0 + 328), (cx_mid, py0 + 352)], fill=WS_CYAN + (255,))

    # Bottom card inside panel: Live WebSocket + Lerp Rider Route
    canvas = add_map_card(
        canvas,
        (px0 + 38, py0 + 366, px1 - 38, py0 + 622),
        fill=(10, 44, 42, 255),
        radius=22,
        outline=RIDER_MINT + (255,),
        outline_w=4,
        shadow_offset=(0, 10),
        shadow_blur=14,
    )
    canvas, _, _ = draw_text_pil(canvas, "WEBSOCKETS + LERP", 25, 420, "#6EE7B7", (px0 + 66, py0 + 388), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "42ms Smooth Glide!", 42, 460, "#FFFFFF", (px0 + 66, py0 + 436), anchor="lt", single_line=True)
    canvas, _, _ = draw_text_pil(canvas, "Redis GEO + Ack/Seq + Backoff", 24, 480, "#A7F3D0", (px0 + 66, py0 + 528), anchor="lt", single_line=True)

    # Bottom Badge inside panel
    canvas = add_map_card(
        canvas,
        (px0 + 64, py0 + 650, px1 - 64, py0 + 730),
        fill=RIDER_MINT + (255,),
        radius=20,
        outline=(255, 255, 255, 240),
        outline_w=3,
        shadow_offset=(0, 8),
        shadow_blur=12,
    )
    canvas, _, _ = draw_text_pil(canvas, "PHNOM PENH LIVE!", 32, 420, "#0F172A", (cx_mid, py0 + 690), anchor="mm", single_line=True)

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

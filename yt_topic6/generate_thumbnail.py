"""
YouTube Topic 6 — High-CTR 16:9 Pop-Art Meme & Cartoon Thumbnail Generator
Generates:
  - yt_topic6/output/thumbnail_1920x1080.png
  - yt_topic6/output/thumbnail_1280x720.png (< 2MB YouTube-ready)
"""

from __future__ import annotations

from typing import Tuple

import cv2
from PIL import Image, ImageDraw

from engine_meme import (
    CARD_WHITE,
    COMIC_BG,
    INK,
    LOGOS_DIR,
    OUT_DIR,
    POP_BLUE,
    POP_GREEN,
    POP_ORANGE,
    POP_PINK,
    POP_PURPLE,
    POP_RED,
    POP_YELLOW,
    draw_comic_burst,
    get_kid_avatar_bgra,
    load_font,
    paste_emoji,
    render_khmer_png,
)


def paste_outlined_khmer(
    canvas: Image.Image,
    text: str,
    x: int,
    y: int,
    font_size: int,
    max_width: int,
    fill_hex: str,
    outline_hex: str = "111827",
    outline_px: int = 6,
    font_name: str = "Battambang-Black",
) -> Tuple[int, int]:
    out_im = render_khmer_png(text, font_size, max_width, outline_hex, "left", 0, font_name, 0.0, outline_hex)
    fill_im = render_khmer_png(text, font_size, max_width, fill_hex, "left", 0, font_name, 0.0, outline_hex)
    canvas.alpha_composite(out_im, (x + outline_px + 4, y + outline_px + 6))
    for dx in (-outline_px, 0, outline_px):
        for dy in (-outline_px, 0, outline_px):
            if dx == 0 and dy == 0:
                continue
            canvas.alpha_composite(out_im, (x + dx, y + dy))
    canvas.alpha_composite(fill_im, (x, y))
    return fill_im.width, fill_im.height


def build_thumbnail() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    W, H = 1920, 1080
    im = Image.new("RGBA", (W, H), COMIC_BG + (255,))
    d = ImageDraw.Draw(im)

    # Bold Comic Pop Split: Left Electric Indigo-Slate + Right Comic Yellow Halftone Meme Panel!
    d.polygon([(0, 0), (1140, 0), (1020, H), (0, H)], fill=(23, 21, 46, 255))
    d.polygon([(1140, 0), (W, 0), (W, H), (1020, H)], fill=(255, 244, 180, 255))

    # Ben-Day halftone comic dots on right panel
    for gy in range(28, H, 36):
        x_lim = int(1140 - (gy / H) * 120) + 18
        for gx in range(x_lim, W, 36):
            d.ellipse((gx - 3, gy - 3, gx + 3, gy + 3), fill=(245, 208, 90, 255))

    # Thick Pop-Art Diagonal Comic Divider
    d.line([(1140, 0), (1020, H)], fill=INK + (255,), width=22)
    d.line([(1140, 0), (1020, H)], fill=POP_YELLOW + (255,), width=10)

    # ── LEFT SIDE: POP-ART MEME HEADLINE + LOGOS ──
    d.rounded_rectangle((84, 72, 740, 148), radius=20, fill=POP_PINK + (255,), outline=INK + (255,), width=5)
    d.text((118, 92), "MEME DEV TRUTH  •  CAMBODIA", font=load_font(32, bold=True), fill=(255, 255, 255, 255))

    paste_outlined_khmer(im, "អត់មាន Mac $2,000", 68, 178, 102, 990, "FFFFFF", "090814", outline_px=6)
    paste_outlined_khmer(im, "ធ្វើ iOS បានទេ?!", 68, 336, 114, 990, "FFDE21", "090814", outline_px=6)
    paste_outlined_khmer(im, "Native នៅមានតម្លៃទេ?", 68, 510, 74, 960, "38BDF8", "090814", outline_px=5)

    # Big vibrant budget badge
    d.rounded_rectangle((84, 678, 860, 756), radius=20, fill=POP_GREEN + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((118, 698), "$0 WINDOWS  OR  ~$500 MAC MINI!", font=load_font(32, bold=True), fill=(255, 255, 255, 255))

    # Official transparent logos row at bottom-left
    for idx, lname in enumerate(["swift", "kotlin", "android", "flutter"]):
        lp = LOGOS_DIR / f"{lname}.png"
        if lp.exists():
            lx = 96 + idx * 146
            ly = 828
            d.rounded_rectangle((lx - 14, ly - 14, lx + 106, ly + 106), radius=24, fill=(38, 36, 72, 255), outline=POP_YELLOW + (255,), width=3)
            lg = Image.open(lp).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
            im.alpha_composite(lg, (lx, ly))

    # ── RIGHT SIDE: CLASSIC MEME COMPARISON WITH SHOCKED KID BOY + SUNGLASSES KID GIRL! ──
    # Top Card: $2,000 MacBook Pro ❌ + Shocked Kid Boy!
    d.rounded_rectangle((1174, 86, 1858, 496), radius=28, fill=INK + (255,))
    d.rounded_rectangle((1162, 74, 1846, 484), radius=28, fill=CARD_WHITE + (255,), outline=INK + (255,), width=6)
    d.rounded_rectangle((1162, 74, 1846, 150), radius=28, fill=POP_RED + (255,))
    d.rectangle((1162, 118, 1846, 150), fill=POP_RED + (255,))
    d.line((1162, 150, 1846, 150), fill=INK + (255,), width=5)
    d.text((1194, 94), "NOPE!  $2,000 MACBOOK PRO", font=load_font(31, bold=True), fill=(255, 255, 255, 255))

    av_b = Image.fromarray(cv2.cvtColor(get_kid_avatar_bgra("boy", "shocked", True), cv2.COLOR_BGRA2RGBA)).resize((220, 220), Image.Resampling.LANCZOS)
    im.alpha_composite(av_b, (1188, 194))
    paste_emoji(im, "🍜", 1484, 240, size=68)
    d.text((1534, 210), "$12.50 Left!", font=load_font(40, bold=True), fill=POP_RED + (255,))
    km_t = render_khmer_png("ដេកហូបមីកញ្ចប់!", font_size=44, max_width=400, hex_color="111827", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_t, (1436, 308))

    # Bottom Card: $500 Used M1 / Mac Mini ✅ + Rich Sunglasses Kid Girl!
    d.rounded_rectangle((1174, 574, 1858, 996), radius=28, fill=INK + (255,))
    d.rounded_rectangle((1162, 562, 1846, 984), radius=28, fill=CARD_WHITE + (255,), outline=INK + (255,), width=6)
    d.rounded_rectangle((1162, 562, 1846, 638), radius=28, fill=POP_GREEN + (255,))
    d.rectangle((1162, 606, 1846, 638), fill=POP_GREEN + (255,))
    d.line((1162, 638, 1846, 638), fill=INK + (255,), width=5)
    d.text((1194, 582), "BIG BRAIN!  $500 M1 / MAC MINI", font=load_font(30, bold=True), fill=(255, 255, 255, 255))

    av_g = Image.fromarray(cv2.cvtColor(get_kid_avatar_bgra("girl", "rich", True), cv2.COLOR_BGRA2RGBA)).resize((220, 220), Image.Resampling.LANCZOS)
    im.alpha_composite(av_g, (1188, 690))
    paste_emoji(im, "💰", 1484, 738, size=68)
    d.text((1534, 708), "Save $1,500!", font=load_font(40, bold=True), fill=POP_GREEN + (255,))
    km_b = render_khmer_png("ប្រាក់ខែ Native ខ្ពស់!", font_size=40, max_width=400, hex_color="111827", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_b, (1432, 804))

    # Center-right Comic Starburst Sticker overlapping the gap!
    burst = draw_comic_burst("SAVE\n$1,500!", POP_YELLOW, INK, size=186, font_size=28, angle_deg=-10.0)
    im.alpha_composite(burst, (1654, 424))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, format="PNG", optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, format="PNG", optimize=True)
    print(f"[THUMB] Saved {out_1080} ({out_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {out_720} ({out_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

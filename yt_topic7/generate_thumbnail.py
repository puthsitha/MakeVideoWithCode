"""
YouTube Topic 7 — High-CTR 16:9 Whiteboard Blueprint Thumbnail Generator
Generates:
  - yt_topic7/output/thumbnail_1920x1080.png
  - yt_topic7/output/thumbnail_1280x720.png (< 2MB YouTube-ready)
"""

from __future__ import annotations

from typing import Tuple

import cv2
from PIL import Image, ImageDraw

from engine_whiteboard import (
    BOARD_WHITE,
    CARD_WHITE,
    LOGOS_DIR,
    MARKER_BLACK,
    MARKER_BLUE,
    MARKER_BLUE_HL,
    MARKER_GREEN,
    MARKER_GREEN_HL,
    MARKER_ORANGE,
    MARKER_RED,
    MARKER_RED_HL,
    OUT_DIR,
    get_marker_pen_bgra,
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
    outline_hex: str = "18181B",
    outline_px: int = 6,
    font_name: str = "Battambang-Black",
) -> Tuple[int, int]:
    out_im = render_khmer_png(text, font_size, max_width, outline_hex, "left", 0, font_name, 0.0, outline_hex)
    fill_im = render_khmer_png(text, font_size, max_width, fill_hex, "left", 0, font_name, 0.0, outline_hex)
    canvas.alpha_composite(out_im, (x + outline_px + 3, y + outline_px + 5))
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
    im = Image.new("RGBA", (W, H), BOARD_WHITE + (255,))
    d = ImageDraw.Draw(im)

    # Split: Left bold Slate-Navy Studio Panel + Right Bright Dry-Erase Whiteboard Sketch!
    d.polygon([(0, 0), (1130, 0), (1010, H), (0, H)], fill=(17, 24, 39, 255))
    # Subtle whiteboard calibration dots on right side
    for gy in range(32, H, 44):
        x_start = int(1130 - (gy / H) * 120) + 18
        for gx in range(x_start, W, 44):
            d.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=(214, 222, 232, 255))

    # Crisp Blue + Green Dry-Erase Marker Diagonal Stripe
    d.line([(1130, 0), (1010, H)], fill=MARKER_BLUE + (255,), width=18)
    d.line([(1116, 0), (996, H)], fill=(250, 204, 21, 255), width=5)

    # ── LEFT SIDE: GIANT BATTAMBANG HEADLINE + LOGOS ──
    d.rounded_rectangle((84, 74, 784, 148), radius=18, fill=MARKER_BLUE + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((118, 94), "WHITEBOARD BLUEPRINT  •  CV", font=load_font(33, bold=True), fill=(255, 255, 255, 255))

    paste_outlined_khmer(im, "ឈប់ធ្វើ Todo App!", 68, 178, 102, 1010, "FF6B6B", "090D16", outline_px=6)
    paste_outlined_khmer(im, "ធ្វើ App ១ នេះដាក់ CV", 68, 340, 82, 1010, "FACC15", "090D16", outline_px=6)
    paste_outlined_khmer(im, "ធានាទាក់ទាញក្រុមហ៊ុន!", 68, 492, 78, 990, "FFFFFF", "090D16", outline_px=5)

    d.rounded_rectangle((84, 676, 868, 754), radius=18, fill=MARKER_GREEN + (255,), outline=(255, 255, 255, 255), width=4)
    d.text((118, 696), "OFFLINE SYNC • OCR • APK • 4 WEEKS", font=load_font(31, bold=True), fill=(255, 255, 255, 255))

    for idx, lname in enumerate(["flutter", "react", "swift", "android"]):
        lp = LOGOS_DIR / f"{lname}.png"
        if lp.exists():
            lx = 96 + idx * 146
            ly = 828
            d.rounded_rectangle((lx - 14, ly - 14, lx + 106, ly + 106), radius=24, fill=(30, 41, 59, 255), outline=(147, 197, 253, 255), width=3)
            lg = Image.open(lp).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
            im.alpha_composite(lg, (lx, ly))

    # ── RIGHT SIDE: WHITEBOARD SKETCH — CROSSED-OUT TODO VS HIRED PORTFOLIO! ──
    # Top Sketched Card: Todo App Crossed Out in Red Marker!
    d.rounded_rectangle((1174, 86, 1852, 344), radius=24, fill=(24, 24, 27, 30))
    d.rounded_rectangle((1164, 76, 1842, 334), radius=24, fill=MARKER_RED_HL + (255,), outline=MARKER_RED + (255,), width=6)
    paste_emoji(im, "❌", 1228, 146, size=56)
    d.text((1282, 114), "TODO / WEATHER APP", font=load_font(40, bold=True), fill=MARKER_RED + (255,))
    # Bold red dry-erase cross-out line!
    d.line([(1276, 144), (1792, 130)], fill=MARKER_RED + (235,), width=10)
    km_no = render_khmer_png("និស្សិត 50 នាក់ដាក់ដូចគ្នា → ស្ងាត់ឈឹង!", font_size=34, max_width=620, hex_color="18181B", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_no, (1200, 212))

    # Bottom Big Sketched Card: 1 Killer App ("LuyKnhom") + Marker Pen!
    d.rounded_rectangle((1174, 410, 1852, 994), radius=28, fill=(24, 24, 27, 36))
    d.rounded_rectangle((1164, 400, 1842, 984), radius=28, fill=MARKER_GREEN_HL + (255,), outline=MARKER_GREEN + (255,), width=6)
    d.rounded_rectangle((1164, 400, 1842, 482), radius=28, fill=MARKER_GREEN + (255,))
    d.rectangle((1164, 446, 1842, 482), fill=MARKER_GREEN + (255,))
    d.text((1204, 420), "1 KILLER PORTFOLIO APP -> HIRED!", font=load_font(33, bold=True), fill=(255, 255, 255, 255))

    km_app = render_khmer_png("«លុយខ្ញុំ» — Khmer Expense Tracker", font_size=29, max_width=640, hex_color="1D4ED8", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_app, (1196, 512))
    feats = [
        ("USD <-> KHR + Biometric Lock", MARKER_BLUE),
        ("Offline-First SQLite + Sync", MARKER_GREEN),
        ("Camera Receipt OCR + Charts", MARKER_ORANGE),
        ("5 Unit Tests + Direct APK!", MARKER_GREEN),
    ]
    fy = 594
    for txt, col in feats:
        d.rounded_rectangle((1200, fy, 1806, fy + 76), radius=16, fill=CARD_WHITE + (255,), outline=col + (255,), width=4)
        paste_emoji(im, "✅", 1242, fy + 38, size=36)
        d.text((1280, fy + 22), txt, font=load_font(28, bold=True), fill=MARKER_BLACK + (255,))
        fy += 92

    # Crisp Dry-Erase Marker Pen resting on bottom-right corner!
    pen = Image.fromarray(cv2.cvtColor(get_marker_pen_bgra(MARKER_BLUE), cv2.COLOR_BGRA2RGBA)).resize((170, 170), Image.Resampling.LANCZOS)
    im.alpha_composite(pen, (1716, 846))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, format="PNG", optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, format="PNG", optimize=True)
    print(f"[THUMB] Saved {out_1080} ({out_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {out_720} ({out_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

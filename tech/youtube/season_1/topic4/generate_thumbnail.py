"""
YouTube Topic 4 — High-CTR 16:9 YouTube Thumbnail Generator (`under-the-hood` KHQR Editorial Style)
Generates:
  - yt_topic4/output/thumbnail_1920x1080.png
  - yt_topic4/output/thumbnail_1280x720.png (< 2MB YouTube-ready)
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw

from engine_uth import (
    BLUE,
    CARD_WHITE,
    GREEN,
    INK,
    LOGOS_DIR,
    ORANGE,
    OUT_DIR,
    PAPER_BG,
    RED,
    draw_qr_pattern,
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
    outline_hex: str = "1E2430",
    outline_px: int = 5,
    font_name: str = "Battambang-Black",
) -> Tuple[int, int]:
    """Composite crisp offset outline behind clean zero-stroke Battambang-Black fill (never swallows thin strokes!)."""
    out_im = render_khmer_png(text, font_size, max_width, outline_hex, "left", 0, font_name, 0.0, outline_hex)
    fill_im = render_khmer_png(text, font_size, max_width, fill_hex, "left", 0, font_name, 0.0, outline_hex)
    # Soft drop shadow
    canvas.alpha_composite(out_im, (x + outline_px + 3, y + outline_px + 5))
    # 8-direction outline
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
    im = Image.new("RGBA", (W, H), PAPER_BG + (255,))
    d = ImageDraw.Draw(im)

    # Diagonal high-contrast split: Left bold deep-navy/ink editorial zone + Right warm cream dot-grid KHQR blueprint!
    d.polygon([(0, 0), (1180, 0), (1040, H), (0, H)], fill=(18, 25, 42, 255))
    # Subtle warm cream dot-grid on the right side
    for gy in range(28, H, 36):
        for gx in range(1060, W, 36):
            if gx > 1180 - (gy / H) * 140:
                d.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=(198, 190, 176, 255))

    # Crisp diagonal accent divider bar (KHQR Crimson + Gold)
    d.line([(1180, 0), (1040, H)], fill=(234, 88, 12, 255), width=14)
    d.line([(1168, 0), (1028, H)], fill=(250, 204, 21, 255), width=5)

    # ── LEFT SIDE: GIANT HOOK TYPOGRAPHY + OFFICIAL LOGOS ──
    # Top bright crimson/orange pill badge
    d.rounded_rectangle((86, 78, 720, 152), radius=37, fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=4)
    d.text((126, 98), "UNDER THE HOOD  •  KHQR FLOW", font=load_font(32, bold=True), fill=(255, 255, 255, 255))

    # Giant 3-line Battambang-Black headline
    paste_outlined_khmer(im, "តភ្ជាប់ KHQR", 72, 184, 124, 1020, "FFFFFF", "090D16", outline_px=6)
    paste_outlined_khmer(im, "ក្នុង Mobile App!", 72, 344, 108, 1020, "FACC15", "090D16", outline_px=6)
    paste_outlined_khmer(im, "កុំឲ្យកាត់លុយ 2 ដង!", 72, 514, 86, 1000, "FF7A59", "090D16", outline_px=5)

    # 3 crisp status chips
    chips = [
        ("Deep Link", BLUE, 86),
        ("OS Kill Fix", ORANGE, 338),
        ("HMAC PAID OK", GREEN, 614),
    ]
    for txt, col, cx in chips:
        f = load_font(30, bold=True)
        tw = int(d.textlength(txt, font=f)) + 48
        d.rounded_rectangle((cx, 692, cx + tw, 764), radius=20, fill=col + (255,), outline=(255, 255, 255, 220), width=3)
        d.text((cx + 24, 710), txt, font=f, fill=(255, 255, 255, 255))

    # Official transparent logos row at bottom-left
    logo_names = ["flutter", "react", "swift", "android"]
    for idx, lname in enumerate(logo_names):
        lp = LOGOS_DIR / f"{lname}.png"
        if lp.exists():
            lx = 96 + idx * 144
            ly = 836
            d.rounded_rectangle((lx - 14, ly - 14, lx + 106, ly + 106), radius=26, fill=(30, 41, 64, 255), outline=(96, 118, 158, 255), width=3)
            lg = Image.open(lp).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
            im.alpha_composite(lg, (lx, ly))

    # ── RIGHT SIDE: HAND-INKED KHQR CARD + FAILED vs PAID ARCHITECTURE VISUAL ──
    # Top RED Bug Card: PENDING / DOUBLE CHARGE
    d.rounded_rectangle((1178, 88, 1848, 304), radius=28, fill=(30, 36, 48, 52))
    d.rounded_rectangle((1170, 80, 1840, 296), radius=28, fill=(254, 242, 242, 255), outline=RED + (255,), width=6)
    paste_emoji(im, "❌", 1236, 152, size=56)
    d.text((1288, 116), "PENDING... -$25 x2?!", font=load_font(42, bold=True), fill=RED + (255,))
    km_err = render_khmer_png("បាត់ Order ID • កាត់លុយជាន់គ្នា!", font_size=34, max_width=580, hex_color="1E2430", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_err, (1222, 198))

    # Center Giant Hand-Inked KHQR Card
    d.rounded_rectangle((1248, 344, 1788, 768), radius=34, fill=(30, 36, 48, 56))
    d.rounded_rectangle((1238, 334, 1778, 758), radius=34, fill=CARD_WHITE + (255,), outline=INK + (255,), width=6)
    # KHQR Red Top Header
    d.rounded_rectangle((1238, 334, 1778, 418), radius=34, fill=RED + (255,))
    d.rectangle((1238, 380, 1778, 418), fill=RED + (255,))
    d.text((1430, 352), "KHQR", font=load_font(46, bold=True), fill=(255, 255, 255, 255))
    draw_qr_pattern(d, 1384, 434, 248, accent=INK)
    d.text((1404, 698), "$25.00 USD", font=load_font(36, bold=True), fill=INK + (255,))

    # Bottom GREEN Verified Card: HMAC WEBHOOK PAID
    d.rounded_rectangle((1178, 804, 1848, 1006), radius=28, fill=(30, 36, 48, 52))
    d.rounded_rectangle((1170, 796, 1840, 998), radius=28, fill=(240, 253, 244, 255), outline=GREEN + (255,), width=6)
    paste_emoji(im, "✅", 1236, 868, size=56)
    d.text((1288, 832), "HMAC PAID • 100% SAFE", font=load_font(40, bold=True), fill=GREEN + (255,))
    km_ok = render_khmer_png("Webhook ផ្ទៀងផ្ទាត់ + Atomic DB!", font_size=34, max_width=580, hex_color="1E2430", align="left", font_name="Battambang-Bold")
    im.alpha_composite(km_ok, (1222, 906))

    # Save 1920x1080 and 1280x720 (< 2MB)
    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, format="PNG", optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, format="PNG", optimize=True)
    print(f"[THUMB] Saved {out_1080} ({out_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {out_720} ({out_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

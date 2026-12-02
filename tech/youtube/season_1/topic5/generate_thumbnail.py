"""
YouTube Topic 5 — High-CTR 16:9 Vox Editorial Thumbnail Generator
Generates:
  - yt_topic5/output/thumbnail_1920x1080.png
  - yt_topic5/output/thumbnail_1280x720.png (< 2MB YouTube-ready)
"""

from __future__ import annotations

from typing import Tuple

from PIL import Image, ImageDraw

from engine_vox import (
    CARD_WHITE,
    CHARCOAL,
    COBALT,
    CRIMSON,
    EMERALD,
    LOGOS_DIR,
    NEWSPRINT,
    OUT_DIR,
    VOX_YELLOW,
    draw_vox_stamp,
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
    outline_hex: str = "141619",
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
    im = Image.new("RGBA", (W, H), NEWSPRINT + (255,))
    d = ImageDraw.Draw(im)

    # Bold Vox Editorial Split: Left Deep Charcoal Magazine Panel + Right Archival Newsprint Code Audit!
    d.polygon([(0, 0), (1140, 0), (1020, H), (0, H)], fill=(20, 22, 27, 255))
    # Subtle archival column hairlines on the right side
    for gx in range(1140, W, 160):
        d.line([(gx, 0), (gx, H)], fill=(214, 208, 198, 255), width=2)
    for gy in range(80, H, 160):
        x_start = int(1140 - (gy / H) * 120) + 12
        d.line([(x_start, gy), (W, gy)], fill=(220, 214, 204, 255), width=2)

    # Signature Vox Yellow thick diagonal tape stripe!
    d.line([(1140, 0), (1020, H)], fill=VOX_YELLOW + (255,), width=20)
    d.line([(1124, 0), (1004, H)], fill=CRIMSON + (255,), width=6)

    # ── LEFT SIDE: VOX YELLOW EYEBROW + GIANT BATTAMBANG HEADLINE + LOGOS ──
    d.rounded_rectangle((84, 76, 784, 150), radius=16, fill=VOX_YELLOW + (255,), outline=CHARCOAL + (255,), width=4)
    d.text((118, 96), "LIVE CODE REVIEW  •  INTERVIEW", font=load_font(33, bold=True), fill=CHARCOAL + (255,))

    paste_outlined_khmer(im, "5 កំហុសធំៗ", 70, 182, 126, 980, "FFFFFF", "07090D", outline_px=6)
    paste_outlined_khmer(im, "ធ្លាក់ Interview!", 70, 344, 110, 980, "FFE600", "07090D", outline_px=6)
    paste_outlined_khmer(im, "Junior ❌ vs Senior ✅", 70, 514, 78, 960, "FF7A59", "07090D", outline_px=5)

    # Editorial verdict strip
    d.rounded_rectangle((84, 686, 860, 760), radius=16, fill=(36, 42, 56, 255), outline=VOX_YELLOW + (255,), width=3)
    d.text((116, 706), "30-SEC TAKE-HOME AUDIT  •  FIX ALL 5", font=load_font(30, bold=True), fill=(255, 255, 255, 255))

    # Official transparent logos row at bottom-left
    for idx, lname in enumerate(["flutter", "react", "swift", "android"]):
        lp = LOGOS_DIR / f"{lname}.png"
        if lp.exists():
            lx = 96 + idx * 146
            ly = 832
            d.rounded_rectangle((lx - 14, ly - 14, lx + 106, ly + 106), radius=24, fill=(32, 38, 52, 255), outline=(92, 108, 138, 255), width=3)
            lg = Image.open(lp).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
            im.alpha_composite(lg, (lx, ly))

    # ── RIGHT SIDE: CUT-PAPER JUNIOR CODE (REJECTED) vs SENIOR CODE (HIRED) ──
    # Top Card: Junior Code ❌
    d.rounded_rectangle((1170, 88, 1852, 502), radius=24, fill=(20, 22, 25, 62))
    d.rounded_rectangle((1160, 78, 1842, 492), radius=24, fill=(24, 28, 38, 255), outline=CRIMSON + (255,), width=6)
    d.rounded_rectangle((1160, 78, 1842, 146), radius=24, fill=CRIMSON + (255,))
    d.rectangle((1160, 118, 1842, 146), fill=CRIMSON + (255,))
    d.text((1192, 96), "JUNIOR: HomeScreen.dart (842 lines)", font=load_font(28, bold=True), fill=(255, 255, 255, 255))
    f_c = load_font(25, mono=True, bold=True)
    for i, ln in enumerate([
        "const API_KEY = 'sk_live_...';",
        "http.get(url); // Inside UI!",
        "// No Loading / No Error / Leak!",
    ]):
        d.text((1192, 174 + i * 54), ln, font=f_c, fill=(254, 202, 202, 255))
    # Bold Angled REJECTED Stamp!
    st_rej = draw_vox_stamp("REJECTED", CRIMSON, angle_deg=-10.0, font_size=46)
    im.alpha_composite(st_rej, (1470, 310))

    # Bottom Card: Senior Code ✅
    d.rounded_rectangle((1170, 560, 1852, 994), radius=24, fill=(20, 22, 25, 62))
    d.rounded_rectangle((1160, 550, 1842, 984), radius=24, fill=(24, 28, 38, 255), outline=EMERALD + (255,), width=6)
    d.rounded_rectangle((1160, 550, 1842, 618), radius=24, fill=EMERALD + (255,))
    d.rectangle((1160, 590, 1842, 618), fill=EMERALD + (255,))
    d.text((1192, 568), "SENIOR: Clean 3-Layer + Tests", font=load_font(28, bold=True), fill=(255, 255, 255, 255))
    for i, ln in enumerate([
        "UI -> ViewModel -> Repository",
        "EnvConfig + Loading/Empty/Retry",
        "dispose() + if (!mounted) OK!",
    ]):
        d.text((1192, 646 + i * 54), ln, font=f_c, fill=(167, 243, 208, 255))
    # Bold Angled HIRED Stamp!
    st_ok = draw_vox_stamp("HIRED!", EMERALD, angle_deg=7.0, font_size=46)
    im.alpha_composite(st_ok, (1516, 800))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, format="PNG", optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, format="PNG", optimize=True)
    print(f"[THUMB] Saved {out_1080} ({out_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {out_720} ({out_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

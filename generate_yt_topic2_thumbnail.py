"""
YouTube 16:9 High-CTR Thumbnail Generator
Topic 2: បញ្ហាអក្សរខ្មែរដាច់ជើង & បាក់បន្ទាត់ក្នុង Mobile App — វិធីដោះស្រាយ 100%

Generates:
  - output/yt_topic2_thumbnail_1920x1080.png  (Master 1080p)
  - output/yt_topic2_thumbnail_1280x720.png   (Standard YouTube 1280x720 upload, < 2MB)

Uses native macOS AppKit Khmer typography (`bin/khmer_text_render_flex`) so Khmer
subscripts and diacritics are 100% sharp with bold outline + drop shadow.
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
KHMER_FLEX_BIN = Path("bin/khmer_text_render_flex")
CACHE_DIR = Path("output/yt_topic2_text_cache")
OUT_1080 = Path("output/yt_topic2_thumbnail_1920x1080.png")
OUT_720 = Path("output/yt_topic2_thumbnail_1280x720.png")


def load_font(size: int, mono: bool = False, bold: bool = True) -> ImageFont.FreeTypeFont:
    paths = (
        ["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc"]
        if mono
        else (
            ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Avenir Next.ttc", "/System/Library/Fonts/SFNS.ttf"]
            if bold
            else ["/System/Library/Fonts/SFNS.ttf"]
        )
    )
    for p in paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size, index=1 if (bold and p.endswith(".ttc")) else 0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def render_khmer(
    text: str,
    font_size: int,
    max_width: int,
    hex_color: str,
    align: str = "center",
    shadow: int = 1,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"thumb_btb|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_p = CACHE_DIR / f"th_{key}.png"
    subprocess.check_call(
        [
            str(KHMER_FLEX_BIN), text, str(font_size), str(max_width), hex_color, str(out_p),
            align, str(shadow), font_name, str(stroke_width), stroke_hex,
        ],
        stdout=subprocess.DEVNULL,
    )
    return Image.open(out_p).convert("RGBA")


def build_split_backdrop() -> Image.Image:
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]

    # Dramatic diagonal split: left = Crimson Dark, right = Emerald/Cyan Dark
    split_x = 0.50 + (yy - 0.5) * 0.07
    mask_right = np.clip((xx - split_x) * 28.0 + 0.5, 0.0, 1.0)

    # Left glow (Hot Rose/Crimson)
    dl = np.sqrt(((xx - 0.24) * 1.3) ** 2 + (yy - 0.56) ** 2)
    gl = np.exp(-(dl ** 2) * 4.5)
    rl = 24 + 140 * gl * (1.0 - 0.3 * yy)
    gl_c = 10 + 24 * gl
    bl = 20 + 46 * gl

    # Right glow (Vibrant Emerald/Cyan)
    dr = np.sqrt(((xx - 0.76) * 1.3) ** 2 + (yy - 0.56) ** 2)
    gr = np.exp(-(dr ** 2) * 4.5)
    rr = 8 + 18 * gr
    gr_c = 28 + 135 * gr
    br = 34 + 115 * gr

    r = rl * (1 - mask_right) + rr * mask_right
    g = gl_c * (1 - mask_right) + gr_c * mask_right
    b = bl * (1 - mask_right) + br * mask_right

    # Subtle vignette for center focus
    dv = np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2)
    vig = np.clip(1.12 - dv * 0.65, 0.52, 1.0)
    r, g, b = np.clip(r * vig, 0, 255), np.clip(g * vig, 0, 255), np.clip(b * vig, 0, 255)

    arr = np.stack([r, g, b, np.full((H, W), 255, dtype=np.float32)], axis=-1).astype(np.uint8)
    # Subtle grid texture
    arr[::54, :, :3] = np.clip(arr[::54, :, :3].astype(np.int16) + 9, 0, 255).astype(np.uint8)
    arr[:, ::54, :3] = np.clip(arr[:, ::54, :3].astype(np.int16) + 9, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")

    # Faint background code texture on both sides
    code_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(code_layer)
    fc = load_font(22, mono=True, bold=False)
    bg_lines_l = [
        "height: 36, // CLIPPED!",
        "includeFontPadding: false",
        "text.substring(0, 8) // ◌",
        "db === query // false",
        "Number('០១២') // NaN",
    ]
    bg_lines_r = [
        "lineHeight: 28, // CRISP!",
        "includeFontPadding: true",
        "text.characters.take(8)",
        "normalizeKhmerSearch(q)",
        "khmerDigitsToAscii(v)",
    ]
    for i in range(14):
        cd.text((34, 48 + i * 74), bg_lines_l[i % len(bg_lines_l)], font=fc, fill=(255, 130, 150, 32))
        cd.text((1460, 48 + i * 74), bg_lines_r[i % len(bg_lines_r)], font=fc, fill=(110, 255, 210, 34))
    img.alpha_composite(code_layer)
    return img


def make_phone_card(broken: bool) -> Image.Image:
    """Create a high-impact smartphone UI card (broken vs fixed) ready to tilt & glow."""
    pw, ph = 520, 660
    card = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0))
    glow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    accent = (244, 63, 94) if broken else (16, 185, 129)
    gd.rounded_rectangle((36, 36, pw + 44, ph + 44), radius=54, fill=accent + (145,))
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    card.alpha_composite(glow)

    d = ImageDraw.Draw(card)
    x0, y0, x1, y1 = 40, 40, pw + 40, ph + 40
    d.rounded_rectangle((x0, y0, x1, y1), radius=48, fill=(13, 19, 36, 255), outline=accent + (255,), width=7)
    # Notch
    d.rounded_rectangle(((x0 + x1) // 2 - 64, y0 + 18, (x0 + x1) // 2 + 64, y0 + 42), radius=12, fill=(2, 6, 23, 255))

    # Top status badge inside phone
    badge_txt = "X  KHMER BUG!" if broken else "OK  100% CLEAN!"
    d.rounded_rectangle((x0 + 28, y0 + 66, x1 - 28, y0 + 132), radius=20, fill=accent + (255,))
    fb = load_font(34, bold=True)
    tw = int(d.textlength(badge_txt, font=fb))
    d.text((x0 + (pw - tw) // 2, y0 + 78), badge_txt, font=fb, fill=(255, 255, 255, 255) if broken else (4, 47, 36, 255))

    if broken:
        # Clipped input box with red slice lines
        d.rounded_rectangle((x0 + 28, y0 + 162, x1 - 28, y0 + 236), radius=16, fill=(42, 16, 28, 255), outline=(251, 113, 133, 255), width=4)
        full = render_khmer("បញ្ជាក់ការទូទាត់", 50, 440, "FFE4E6", "center", 0)
        ch = max(28, int(full.height * 0.40))
        tc = int(full.height * 0.30)
        sliced = full.crop((0, tc, full.width, tc + ch))
        card.alpha_composite(sliced, (x0 + (pw - sliced.width) // 2, y0 + 162 + (74 - sliced.height) // 2))
        for dx in range(x0 + 36, x1 - 36, 20):
            d.line((dx, y0 + 178, min(x1 - 36, dx + 12), y0 + 178), fill=(255, 230, 0, 255), width=3)
            d.line((dx, y0 + 220, min(x1 - 36, dx + 12), y0 + 220), fill=(255, 230, 0, 255), width=3)

        # Broken wrap + tofu box card
        d.rounded_rectangle((x0 + 28, y0 + 266, x1 - 28, y0 + 448), radius=20, fill=(35, 16, 28, 255), outline=(244, 63, 94, 180), width=3)
        b1 = render_khmer("ប្រទេសកម្◌...", 48, 430, "FBBF24", "center", 1)
        card.alpha_composite(b1, (x0 + (pw - b1.width) // 2, y0 + 268))
        d.text((x0 + 68, y0 + 382), "Font □□□  |  0 Results", font=load_font(28, mono=True, bold=True), fill=(253, 164, 175, 255))

        # Big clipped button
        d.rounded_rectangle((x0 + 28, y0 + 480, x1 - 28, y0 + 548), radius=16, fill=(225, 29, 72, 255))
        full2 = render_khmer("ស្ត្រី និង ក្រុមហ៊ុន", 46, 430, "FFFFFF", "center", 0)
        ch2 = max(26, int(full2.height * 0.42))
        tc2 = int(full2.height * 0.29)
        sl2 = full2.crop((0, tc2, full2.width, tc2 + ch2))
        card.alpha_composite(sl2, (x0 + (pw - sl2.width) // 2, y0 + 480 + (68 - sl2.height) // 2))

        d.text((x0 + 54, y0 + 578), "height: 36  |  substring()", font=load_font(26, mono=True, bold=True), fill=(251, 113, 133, 255))
    else:
        # Crisp unclipped input
        d.rounded_rectangle((x0 + 28, y0 + 162, x1 - 28, y0 + 268), radius=18, fill=(14, 42, 40, 255), outline=(52, 211, 153, 255), width=4)
        ok1 = render_khmer("បញ្ជាក់ការទូទាត់", 46, 440, "ECFDF5", "center", 1)
        card.alpha_composite(ok1, (x0 + (pw - ok1.width) // 2, y0 + 162 + (106 - ok1.height) // 2))

        # Clean bilingual card
        d.rounded_rectangle((x0 + 28, y0 + 294, x1 - 28, y0 + 468), radius=20, fill=(15, 34, 44, 255), outline=(56, 189, 248, 220), width=3)
        ok2 = render_khmer("ទូទាត់ជោគជ័យ!", 44, 430, "34D399", "center", 1)
        card.alpha_composite(ok2, (x0 + (pw - ok2.width) // 2, y0 + 290))
        d.text((x0 + 116, y0 + 394), "$25.00 USD", font=load_font(44, bold=True), fill=(248, 250, 252, 255))

        # Crisp emerald CTA button
        d.rounded_rectangle((x0 + 28, y0 + 496, x1 - 28, y0 + 592), radius=20, fill=(16, 185, 129, 255))
        ok3 = render_khmer("ស្ត្រី និង ក្រុមហ៊ុន", 44, 430, "042F24", "center", 0)
        card.alpha_composite(ok3, (x0 + (pw - ok3.width) // 2, y0 + 496 + (96 - ok3.height) // 2))

        d.text((x0 + 58, y0 + 606), "lineHeight: 1.7 + Battambang", font=load_font(24, mono=True, bold=True), fill=(110, 231, 183, 255))

    return card


def draw_lightning_divider(canvas: Image.Image) -> None:
    """Draw a bold glowing electric-yellow split divider & center arrow."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    pts = [(992, 0), (940, 320), (1005, 360), (925, 680), (985, 720), (920, 1080)]
    gd.line(pts, fill=(250, 204, 21, 210), width=26, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    d.line(pts, fill=(254, 240, 138, 255), width=10, joint="curve")
    d.line(pts, fill=(255, 255, 255, 255), width=4, joint="curve")

    # Center VS / Arrow medallion
    cx, cy = W // 2, 575
    d.ellipse((cx - 66, cy - 66, cx + 66, cy + 66), fill=(15, 23, 42, 255), outline=(250, 204, 21, 255), width=7)
    d.polygon([(cx - 26, cy - 16), (cx + 4, cy - 16), (cx + 4, cy - 32), (cx + 36, cy), (cx + 4, cy + 32), (cx + 4, cy + 16), (cx - 26, cy + 16)], fill=(250, 204, 21, 255))


def generate_thumbnail() -> None:
    canvas = build_split_backdrop()

    # Left tilted broken phone + Right tilted clean phone
    left_phone = make_phone_card(broken=True).rotate(4.5, resample=Image.Resampling.BICUBIC, expand=True)
    right_phone = make_phone_card(broken=False).rotate(-4.5, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(left_phone, (125, 245))
    canvas.alpha_composite(right_phone, (1145, 245))

    draw_lightning_divider(canvas)

    # Top Center Dark Backdrop Band behind Headline for max YouTube mobile readability
    top_grad = Image.new("RGBA", (W, 330), (0, 0, 0, 0))
    tg_arr = np.zeros((330, W, 4), dtype=np.uint8)
    alpha_y = np.linspace(215, 0, 330, dtype=np.float32)[:, None]
    tg_arr[:, :, 0] = 6
    tg_arr[:, :, 1] = 10
    tg_arr[:, :, 2] = 22
    tg_arr[:, :, 3] = alpha_y.astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(tg_arr, mode="RGBA"), (0, 0))

    # Giant Bold Stroked Khmer Headline (Top Center — Battambang-Black dark outline + bright yellow fill!)
    hl_outline = render_khmer(
        "ដាច់ជើងអក្សរខ្មែរ?",
        font_size=118,
        max_width=1760,
        hex_color="020617",
        align="center",
        shadow=1,
        font_name="Battambang-Black",
        stroke_width=8.0,
        stroke_hex="020617",
    )
    hl_fill = render_khmer(
        "ដាច់ជើងអក្សរខ្មែរ?",
        font_size=118,
        max_width=1760,
        hex_color="FDE047",
        align="center",
        shadow=0,
        font_name="Battambang-Black",
        stroke_width=0.0,
        stroke_hex="020617",
    )
    hx = (W - hl_fill.width) // 2
    hy = -6
    # Thick crisp dark contour behind bright yellow Khmer glyphs
    for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4), (0, 8)]:
        canvas.alpha_composite(hl_outline, (hx + dx, hy + dy))
    canvas.alpha_composite(hl_fill, (hx, hy))

    # High-contrast pill badge under headline: "FIX 100%  •  MOBILE APP"
    d = ImageDraw.Draw(canvas)
    sub_txt = "FIX 100%   •   MOBILE APP"
    f_sub = load_font(42, bold=True)
    sw = int(d.textlength(sub_txt, font=f_sub)) + 68
    sx0 = (W - sw) // 2
    d.rounded_rectangle((sx0, 212, sx0 + sw, 282), radius=35, fill=(225, 29, 72, 255), outline=(254, 240, 138, 255), width=4)
    d.text((sx0 + 34, 223), sub_txt, font=f_sub, fill=(255, 255, 255, 255))

    # Bottom Stack Badges Strip with official transparent brand logos (kept left of YouTube bottom-right duration!)
    stacks = [
        ("flutter", "Flutter", (56, 189, 248)),
        ("react", "React Native", (129, 140, 248)),
        ("swift", "iOS", (244, 114, 182)),
        ("android", "Android", (52, 211, 153)),
    ]
    f_st = load_font(33, bold=True)
    logos_dir = Path("assets/logos")
    bx = 128
    for logo_name, name, col in stacks:
        logo_im = Image.open(logos_dir / f"{logo_name}.png").convert("RGBA").resize((42, 42), Image.Resampling.LANCZOS)
        bw = int(d.textlength(name, font=f_st)) + 98
        d.rounded_rectangle((bx, 960, bx + bw, 1034), radius=24, fill=(10, 16, 32, 242), outline=col + (255,), width=4)
        canvas.alpha_composite(logo_im, (bx + 20, 976))
        d.text((bx + 72, 976), name, font=f_st, fill=(248, 250, 252, 255))
        bx += bw + 20

    OUT_1080.parent.mkdir(parents=True, exist_ok=True)
    rgb_1080 = canvas.convert("RGB")
    rgb_1080.save(str(OUT_1080), "PNG", optimize=True)

    rgb_720 = rgb_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    rgb_720.save(str(OUT_720), "PNG", optimize=True)
    print(f"[DONE] Saved thumbnails:\n  - {OUT_1080} ({OUT_1080.stat().st_size // 1024} KB)\n  - {OUT_720} ({OUT_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    generate_thumbnail()

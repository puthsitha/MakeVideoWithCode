"""
YouTube Topic 3 — 16:9 High-CTR Thumbnail Generator (Battambang + Official Transparent Logos)
Topic: App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច!

Outputs:
  - yt_topic3/output/thumbnail_1920x1080.png
  - yt_topic3/output/thumbnail_1280x720.png  (YouTube Studio upload ready, < 2MB)
"""

from __future__ import annotations

import hashlib
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "output"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
CACHE_DIR = OUT_DIR / "text_cache"
OUT_1080 = OUT_DIR / "thumbnail_1920x1080.png"
OUT_720 = OUT_DIR / "thumbnail_1280x720.png"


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
        f"t3thumb|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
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

    split_x = 0.50 + (yy - 0.5) * 0.07
    mask_right = np.clip((xx - split_x) * 28.0 + 0.5, 0.0, 1.0)

    # Left: Intense Crimson Lag Glow | Right: Electric Emerald 60 FPS Glow
    dl = np.sqrt(((xx - 0.24) * 1.3) ** 2 + (yy - 0.56) ** 2)
    gl = np.exp(-(dl ** 2) * 4.5)
    rl, gl_c, bl = 26 + 145 * gl, 10 + 22 * gl, 20 + 44 * gl

    dr = np.sqrt(((xx - 0.76) * 1.3) ** 2 + (yy - 0.56) ** 2)
    gr = np.exp(-(dr ** 2) * 4.5)
    rr, gr_c, br = 8 + 18 * gr, 30 + 142 * gr, 34 + 115 * gr

    r = rl * (1 - mask_right) + rr * mask_right
    g = gl_c * (1 - mask_right) + gr_c * mask_right
    b = bl * (1 - mask_right) + br * mask_right

    dv = np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2)
    vig = np.clip(1.12 - dv * 0.65, 0.52, 1.0)
    r, g, b = np.clip(r * vig, 0, 255), np.clip(g * vig, 0, 255), np.clip(b * vig, 0, 255)

    arr = np.stack([r, g, b, np.full((H, W), 255, dtype=np.float32)], axis=-1).astype(np.uint8)
    arr[::54, :, :3] = np.clip(arr[::54, :, :3].astype(np.int16) + 9, 0, 255).astype(np.uint8)
    arr[:, ::54, :3] = np.clip(arr[:, ::54, :3].astype(np.int16) + 9, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGBA")

    code_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(code_layer)
    fc = load_font(22, mono=True, bold=False)
    bg_l = ["ScrollView.map(500)", "48 MB Image RAM!", "45ms -> 14 FPS", "Memory Leak OOM!", "Debug Mode 3x Slow"]
    bg_r = ["ListView.builder()", "memCacheWidth: 400", "5ms -> 60 FPS!", "Isolate.run(parse)", "flutter run --profile"]
    for i in range(14):
        cd.text((34, 48 + i * 74), bg_l[i % len(bg_l)], font=fc, fill=(255, 130, 150, 34))
        cd.text((1460, 48 + i * 74), bg_r[i % len(bg_r)], font=fc, fill=(110, 255, 210, 36))
    img.alpha_composite(code_layer)
    return img


def make_fps_phone(lagging: bool) -> Image.Image:
    pw, ph = 520, 660
    card = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0))
    glow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    accent = (244, 63, 94) if lagging else (16, 185, 129)
    gd.rounded_rectangle((36, 36, pw + 44, ph + 44), radius=54, fill=accent + (155,))
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    card.alpha_composite(glow)

    d = ImageDraw.Draw(card)
    x0, y0, x1, y1 = 40, 40, pw + 40, ph + 40
    d.rounded_rectangle((x0, y0, x1, y1), radius=48, fill=(13, 19, 36, 255), outline=accent + (255,), width=7)
    d.rounded_rectangle(((x0 + x1) // 2 - 64, y0 + 18, (x0 + x1) // 2 + 64, y0 + 42), radius=12, fill=(2, 6, 23, 255))

    # Big top FPS badge
    badge_txt = "14 FPS   LAG!" if lagging else "60 FPS   SMOOTH!"
    d.rounded_rectangle((x0 + 28, y0 + 66, x1 - 28, y0 + 140), radius=22, fill=accent + (255,))
    fb = load_font(38, bold=True)
    tw = int(d.textlength(badge_txt, font=fb))
    d.text((x0 + (pw - tw) // 2, y0 + 80), badge_txt, font=fb, fill=(255, 255, 255, 255) if lagging else (4, 47, 36, 255))

    # FPS Telemetry Sparkline Box
    gx0, gy0, gx1, gy1 = x0 + 28, y0 + 168, x1 - 28, y0 + 382
    d.rounded_rectangle((gx0, gy0, gx1, gy1), radius=20, fill=(10, 15, 28, 255), outline=accent + (200,), width=3)
    pts = []
    for i in range(25):
        px = gx0 + 18 + int((gx1 - gx0 - 36) * (i / 24))
        if lagging:
            py = gy0 + int((gy1 - gy0) * (0.58 + 0.25 * math.sin(i * 1.9) + (0.14 if i % 4 == 0 else -0.06)))
        else:
            py = gy0 + 48 + int(math.sin(i * 0.7) * 5)
        pts.append((px, py))
    d.line(pts, fill=accent + (255,), width=8, joint="curve")
    d.text((gx0 + 20, gy0 + 16), "45ms/frame (JANK)" if lagging else "5ms/frame (LOCKED)", font=load_font(24, mono=True, bold=True), fill=accent + (255,))

    # RAM usage bar
    d.text((x0 + 32, y0 + 408), "RAM: 98% FULL (OOM!)" if lagging else "RAM: 24% CLEAN!", font=load_font(28, mono=True, bold=True), fill=(253, 164, 175, 255) if lagging else (110, 231, 183, 255))
    d.rounded_rectangle((x0 + 28, y0 + 452, x1 - 28, y0 + 506), radius=16, fill=(24, 32, 52, 255), outline=(71, 85, 105, 255), width=2)
    fill_w = int((pw - 64) * (0.95 if lagging else 0.28))
    d.rounded_rectangle((x0 + 32, y0 + 456, x0 + 32 + fill_w, y0 + 502), radius=14, fill=accent + (255,))

    # Bottom Khmer tag inside phone
    km = render_khmer("🔥 គាំង & Crash!" if lagging else "⚡ ដើរលឿនដូច iPhone!", 40, 440, "FFE4E6" if lagging else "A7F3D0", "center", 1, "Battambang-Bold")
    card.alpha_composite(km, (x0 + (pw - km.width) // 2, y0 + 528))
    return card


def draw_lightning_divider(canvas: Image.Image) -> None:
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    pts = [(992, 0), (940, 320), (1005, 360), (925, 680), (985, 720), (920, 1080)]
    gd.line(pts, fill=(250, 204, 21, 210), width=26, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(glow)

    d = ImageDraw.Draw(canvas)
    d.line(pts, fill=(254, 240, 138, 255), width=10, joint="curve")
    d.line(pts, fill=(255, 255, 255, 255), width=4, joint="curve")

    cx, cy = W // 2, 575
    d.ellipse((cx - 66, cy - 66, cx + 66, cy + 66), fill=(15, 23, 42, 255), outline=(250, 204, 21, 255), width=7)
    d.polygon([(cx - 26, cy - 16), (cx + 4, cy - 16), (cx + 4, cy - 32), (cx + 36, cy), (cx + 4, cy + 32), (cx + 4, cy + 16), (cx - 26, cy + 16)], fill=(250, 204, 21, 255))


def generate_thumbnail() -> None:
    canvas = build_split_backdrop()

    left_p = make_fps_phone(lagging=True).rotate(4.5, resample=Image.Resampling.BICUBIC, expand=True)
    right_p = make_fps_phone(lagging=False).rotate(-4.5, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(left_p, (125, 245))
    canvas.alpha_composite(right_p, (1145, 245))

    draw_lightning_divider(canvas)

    # Top dark vignette band for headline pop
    tg_arr = np.zeros((330, W, 4), dtype=np.uint8)
    tg_arr[:, :, 0], tg_arr[:, :, 1], tg_arr[:, :, 2] = 6, 10, 22
    tg_arr[:, :, 3] = np.linspace(220, 0, 330, dtype=np.float32)[:, None].astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(tg_arr, mode="RGBA"), (0, 0))

    # Giant Bold Stroked Battambang-Black Headline
    hl_outline = render_khmer("App Lag លើ Android $100?", 108, 1780, "020617", "center", 1, "Battambang-Black", 8.0, "020617")
    hl_fill = render_khmer("App Lag លើ Android $100?", 108, 1780, "FDE047", "center", 0, "Battambang-Black", 0.0, "020617")
    hx = (W - hl_fill.width) // 2
    hy = -2
    for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4), (0, 8)]:
        canvas.alpha_composite(hl_outline, (hx + dx, hy + dy))
    canvas.alpha_composite(hl_fill, (hx, hy))

    # High-contrast pill under headline
    d = ImageDraw.Draw(canvas)
    sub_im = render_khmer("🔥 កែ 5 ចំណុច  •  SMOOTH 60 FPS!", 40, 1200, "FFFFFF", "center", 0, "Battambang-Bold")
    sbb = sub_im.getbbox()
    if sbb:
        sub_im = sub_im.crop(sbb)
    sw = sub_im.width + 72
    sx0 = (W - sw) // 2
    d.rounded_rectangle((sx0, 208, sx0 + sw, 282), radius=37, fill=(225, 29, 72, 255), outline=(254, 240, 138, 255), width=4)
    canvas.alpha_composite(sub_im, (sx0 + 36, 208 + (74 - sub_im.height) // 2))

    # Bottom Stack Badges with official transparent brand logos
    stacks = [
        ("flutter", "Flutter", (56, 189, 248)),
        ("react", "React Native", (129, 140, 248)),
        ("android", "Android", (52, 211, 153)),
        ("swift", "iOS", (244, 114, 182)),
    ]
    f_st = load_font(33, bold=True)
    bx = 128
    for lname, name, col in stacks:
        logo_im = Image.open(LOGOS_DIR / f"{lname}.png").convert("RGBA").resize((42, 42), Image.Resampling.LANCZOS)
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
    print(f"[DONE] Saved Topic 3 thumbnails:\n  - {OUT_1080} ({OUT_1080.stat().st_size // 1024} KB)\n  - {OUT_720} ({OUT_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    generate_thumbnail()

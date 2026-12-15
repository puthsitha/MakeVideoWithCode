"""
High-CTR Cyber-Noir Thriller Breach Alert Poster Thumbnail Generator
Season 2 Topic #13 — Mobile App Security: Hackers Steal Your API Keys in 60s!
- Generates 1920x1080 (`thumbnail_1920x1080.png`) and 1280x720 (`thumbnail_1280x720.png` < 2 MB)
- Distinct Cyber-Noir Aesthetic: pitch-black CRT scanline terminal backdrop, glowing crimson
  hacker silhouette cracking APK strings (`sk-live-... EXPOSED`), bold Khmer alert hook,
  `2027` stamp, 7 Security Laws shield strip, official stack logos, and Tech Time watermark.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_cybernoir import (
    NEON_AMBER,
    NEON_CYAN,
    NEON_RED,
    SHIELD_GREEN,
    build_cybernoir_bg,
    draw_cyber_characters,
    load_logo,
    load_watermark,
    render_khmer_png,
)

TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
CACHE_DIR = OUT_DIR / "text_cache"


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bg = build_cybernoir_bg().copy()

    yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
    nx, ny = xx / 1920.0, yy / 1080.0
    red_spot = np.exp(-((nx - 0.76) ** 2 / 0.16 + (ny - 0.50) ** 2 / 0.25))
    cyan_spot = np.exp(-((nx - 0.26) ** 2 / 0.22 + (ny - 0.45) ** 2 / 0.25))
    bg_f = bg.astype(np.float32)
    bg_f += red_spot[..., None] * np.array([78.0, 10.0, 22.0], dtype=np.float32)
    bg_f += cyan_spot[..., None] * np.array([8.0, 24.0, 44.0], dtype=np.float32)

    canvas = Image.fromarray(np.clip(bg_f, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Top-Left: BREACH ALERT • EP 13 + 2027 Badges
    p_ep = render_khmer_png("BREACH ALERT • EP 13", 32, 520, "#FFFFFF", CACHE_DIR, "center", 0, "Battambang-Black")
    p_yr = render_khmer_png("2027", 36, 220, "#090D15", CACHE_DIR, "center", 0, "Battambang-Black")

    ew, eh = p_ep.width + 48, p_ep.height + 22
    yw, yh = p_yr.width + 46, eh
    tx0, ty0 = 96, 84
    draw.rounded_rectangle([tx0, ty0, tx0 + ew, ty0 + eh], radius=12, fill=(159, 18, 57, 255), outline=NEON_RED + (255,), width=4)
    canvas.alpha_composite(p_ep, (tx0 + 24, ty0 + 11))

    yx0 = tx0 + ew + 20
    draw.rounded_rectangle([yx0, ty0, yx0 + yw, ty0 + yh], radius=12, fill=NEON_AMBER + (255,), outline=(255, 255, 255, 220), width=3)
    canvas.alpha_composite(p_yr, (yx0 + 23, ty0 + (yh - p_yr.height) // 2))

    # Top-Right: Tech Time Watermark Logo
    wm = Image.fromarray(load_watermark(196), mode="RGBA")
    canvas.alpha_composite(wm, (1920 - 52 - wm.width, 46))

    # Left Headline Zone
    h1 = render_khmer_png("Hacker លួច API Key", 92, 1040, "#F8FAFC", CACHE_DIR, "left", 1, "Battambang-Black")
    h2 = render_khmer_png("ក្នុង APK ត្រឹម 60 វិនាទី?!", 80, 1040, "#FF4D6D", CACHE_DIR, "left", 1, "Battambang-Black")
    canvas.alpha_composite(h1, (96, 206))
    hy2 = 206 + h1.height + 14
    canvas.alpha_composite(h2, (96, hy2))

    # Neon Shield Sub-Banner
    by0 = hy2 + h2.height + 36
    bx0, bx1, by1 = 96, 1050, by0 + 128
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=20, fill=(10, 16, 28, 248), outline=SHIELD_GREEN + (255,), width=4)
    b_txt = render_khmer_png("7 ច្បាប់ការពារ: SSL Pinning • Keychain • R8", 40, 920, "#34D399", CACHE_DIR, "center", 0, "Battambang-Black")
    canvas.alpha_composite(b_txt, (bx0 + (bx1 - bx0 - b_txt.width) // 2, by0 + (128 - b_txt.height) // 2))

    # Bottom-Left Official Tech Stack Logos Bar
    ly0 = by1 + 44
    lx = 104
    for lname in ("flutter", "react", "kotlin", "swift", "android"):
        lim = load_logo(lname, 86)
        if lim is not None:
            draw.rounded_rectangle([lx - 12, ly0 - 12, lx + lim.width + 12, ly0 + lim.height + 12], radius=18, fill=(13, 18, 29, 240), outline=NEON_CYAN + (180,), width=3)
            canvas.alpha_composite(lim, (lx, ly0))
            lx += lim.width + 36

    # Right Side: Terminal Leak Panel + Hooded Cyber Hacker Silhouette
    dx0, dy0, dx1, dy1 = 1140, 178, 1824, 960
    draw.rounded_rectangle([dx0, dy0, dx1, dy1], radius=26, fill=(9, 13, 21, 250), outline=NEON_RED + (255,), width=5)

    # Terminal window header dots
    for di, dcol in enumerate([(255, 77, 109), (251, 191, 36), (52, 211, 153)]):
        dcx = dx0 + 42 + di * 30
        draw.ellipse([dcx - 9, dy0 + 26, dcx + 9, dy0 + 44], fill=dcol + (255,))
    t_bar = render_khmer_png("root@kali: ~/unzip-apk", 24, 420, "#94A3B8", CACHE_DIR, "left", 0, "Battambang-Bold")
    canvas.alpha_composite(t_bar, (dx0 + 152, dy0 + 14))
    draw.line([(dx0 + 16, dy0 + 68), (dx1 - 16, dy0 + 68)], fill=(48, 32, 46, 255), width=2)

    # Render hooded hacker silhouette inside top-right corner of terminal!
    canvas_rgb = np.array(canvas.convert("RGB"), dtype=np.uint8)
    draw_cyber_characters(canvas_rgb, dx1 - 115, dy0 + 210, 1.32, "hacker", 0.4, pose="idle")
    canvas = Image.fromarray(canvas_rgb, mode="RGB").convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Leaked terminal lines cleanly on left side of terminal box
    cmd1 = render_khmer_png("$ strings libapp.so | grep sk", 26, 460, "#22D3EE", CACHE_DIR, "left", 0, "Battambang-Bold")
    cmd2 = render_khmer_png("OPENAI_KEY = sk-live-94F...\nMAPS_KEY = AIzaSyD...\nDB_SECRET = 88412a...", 27, 460, "#FCA5A5", CACHE_DIR, "left", 0, "Battambang-Black")
    bill = render_khmer_png("AWS / API BILL: $4,000!", 34, 600, "#FBBF24", CACHE_DIR, "left", 0, "Battambang-Black")
    canvas.alpha_composite(cmd1, (dx0 + 36, dy0 + 104))
    canvas.alpha_composite(cmd2, (dx0 + 36, dy0 + 178))
    canvas.alpha_composite(bill, (dx0 + 36, dy0 + 442))

    # Diagonal BREACHED! stamp cleanly below bill warning
    st_im = render_khmer_png("BREACHED!", 58, 520, "#FF4D6D", CACHE_DIR, "center", 0, "Battambang-Black")
    stamp_box = Image.new("RGBA", (st_im.width + 52, st_im.height + 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp_box)
    sd.rounded_rectangle([0, 0, stamp_box.width - 1, stamp_box.height - 1], radius=14, fill=(28, 8, 14, 240), outline=NEON_RED + (255,), width=7)
    stamp_box.alpha_composite(st_im, (26, 12))
    stamp_rot = stamp_box.rotate(-8, resample=Image.Resampling.BICUBIC, expand=True)
    canvas.alpha_composite(stamp_rot, (dx0 + (dx1 - dx0 - stamp_rot.width) // 2, dy1 - stamp_rot.height - 42))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    rgb_1080 = canvas.convert("RGB")
    rgb_1080.save(out_1080, optimize=True)
    rgb_720 = rgb_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    rgb_720.save(out_720, optimize=True)

    kb_720 = out_720.stat().st_size / 1024.0
    print(f"[THUMB DONE] 1920x1080: {out_1080} | 1280x720: {out_720} ({kb_720:.1f} KB)")
    assert out_720.stat().st_size < 2 * 1024 * 1024, "1280x720 thumbnail exceeds 2 MB limit!"


if __name__ == "__main__":
    generate_thumbnails()

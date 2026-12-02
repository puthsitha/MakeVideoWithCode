"""
YouTube Topic 8 — Brand-New Dramatic Comic-Editorial Stickman Thumbnail Generator (16:9)
Style: Deep Midnight Charcoal-Crimson Split Poster + Sunburst Comic Rays + Giant Shocked Stickman
       + Tilted Red 'REJECTED!' Rubber Stamp + High-Contrast Yellow/White Khmer Headline!
Outputs:
  yt_topic8/output/thumbnail_1920x1080.png
  yt_topic8/output/thumbnail_1280x720.png  (< 2MB YouTube upload-ready)
"""

from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_stickman import (
    INK_AMBER,
    INK_BLACK,
    INK_GREEN,
    INK_RED,
    LOGOS_DIR,
    OUT_DIR,
    draw_rubber_stamp,
    load_font,
    paste_emoji,
    render_khmer_png,
)


def _make_dramatic_poster_bg(w: int = 1920, h: int = 1080) -> Image.Image:
    """Deep Charcoal-Slate left transitioning into Dramatic Crimson-Sunset Burst right!"""
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]

    # Deep dramatic studio slate-charcoal base (#16181F -> #28131A warm crimson glow on right)
    r = 22.0 + 96.0 * (xx ** 1.45) + 36.0 * np.clip(1.0 - np.hypot((xx - 0.76) * 1.4, (yy - 0.50) * 1.5), 0.0, 1.0)
    g = 24.0 + 14.0 * xx + 16.0 * (1.0 - yy)
    b = 33.0 + 18.0 * (1.0 - xx) + 6.0 * yy

    # Dynamic comic sunburst speed-rays radiating from right-center (behind the Shocked Stickman!)
    ang = np.arctan2(yy - 0.52, (xx - 0.74) * (w / h))
    rays = (np.sin(ang * 18.0) > 0.25).astype(np.float32)
    dist = np.hypot((xx - 0.74) * 1.35, (yy - 0.52) * 1.25)
    ray_mask = rays * np.clip(1.05 - dist, 0.0, 1.0) * 0.22
    r += ray_mask * 220.0
    g += ray_mask * 95.0
    b += ray_mask * 35.0

    # Diagonal comic halftone dot accents along center split
    rgb = np.stack([r, g, b], axis=-1)
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb, mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(im)

    # Diagonal warm kraft comic panel slash on the right side behind Stickman!
    panel_pts = [(1110, 0), (1920, 0), (1920, 1080), (960, 1080)]
    d.polygon(panel_pts, fill=(246, 236, 214, 255))
    # Subtle kraft halftone/dot pattern inside right panel
    for gy in range(36, h, 42):
        for gx in range(980, w, 42):
            if gx > 1110 - (150 * gy / h):
                d.ellipse((gx - 2, gy - 2, gx + 2, gy + 2), fill=(214, 196, 166, 175))
    # Bold comic divider slash with vibrant amber highlight trim
    d.line([(1110, 0), (960, 1080)], fill=(245, 158, 11, 255), width=18)
    d.line([(1100, 0), (950, 1080)], fill=(20, 18, 18, 255), width=8)
    return im


def _draw_giant_shocked_stickman(im: Image.Image) -> None:
    """Draw a super crisp, thick-inked giant shocked Stickman right on the warm kraft panel!"""
    arr = cv2.cvtColor(np.asarray(im.convert("RGBA")), cv2.COLOR_RGBA2BGRA)
    ink = (23, 25, 28, 255)
    red = (40, 40, 214, 255)
    blu = (204, 88, 29, 255)
    amb = (6, 145, 235, 255)

    cx, fy = 1525, 950
    lw = 16

    # Ground shadow
    cv2.ellipse(arr, (cx, fy + 10), (135, 24), 0, 0, 360, (170, 152, 126, 160), -1, cv2.LINE_AA)

    hip = (cx, fy - 245)
    shoulder = (cx - 12, fy - 465)
    head = (cx - 24, fy - 615)
    hr = 104

    # Legs (wide shocked jump stance)
    cv2.line(arr, hip, (cx - 72, fy - 120), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 72, fy - 120), (cx - 102, fy), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 102, fy), (cx - 134, fy), ink, lw, cv2.LINE_AA)

    cv2.line(arr, hip, (cx + 76, fy - 120), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 76, fy - 120), (cx + 108, fy), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 108, fy), (cx + 140, fy), ink, lw, cv2.LINE_AA)

    # Torso + blue hoodie tie dot
    cv2.line(arr, hip, shoulder, lw_t := lw + 2, ink) if False else None
    cv2.line(arr, hip, shoulder, ink, lw + 2, cv2.LINE_AA)
    cv2.circle(arr, (shoulder[0], shoulder[1] + 20), 20, blu, -1, cv2.LINE_AA)
    cv2.circle(arr, (shoulder[0], shoulder[1] + 20), 20, ink, 5, cv2.LINE_AA)

    # Arms clutching head in pure shock!
    cv2.line(arr, shoulder, (cx - 165, fy - 520), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 165, fy - 520), (head[0] - hr + 6, head[1] - 12), ink, lw, cv2.LINE_AA)
    cv2.line(arr, shoulder, (cx + 140, fy - 520), ink, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 140, fy - 520), (head[0] + hr - 6, head[1] - 12), ink, lw, cv2.LINE_AA)

    # Giant crisp white head + charcoal outline
    cv2.circle(arr, head, hr, (255, 255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(arr, head, hr, ink, lw, cv2.LINE_AA)

    # Wide-open panic eyes + flying brows
    for ex in (head[0] - 34, head[0] + 34):
        ey = head[1] - 16
        cv2.circle(arr, (ex, ey), 20, ink, 6, cv2.LINE_AA)
        cv2.circle(arr, (ex, ey), 8, ink, -1, cv2.LINE_AA)
    cv2.line(arr, (head[0] - 58, head[1] - 48), (head[0] - 14, head[1] - 60), ink, 8, cv2.LINE_AA)
    cv2.line(arr, (head[0] + 14, head[1] - 60), (head[0] + 58, head[1] - 48), ink, 8, cv2.LINE_AA)

    # Giant shocked O-mouth!
    cv2.ellipse(arr, (head[0], head[1] + 44), (28, 34), 0, 0, 360, red, -1, cv2.LINE_AA)
    cv2.ellipse(arr, (head[0], head[1] + 44), (28, 34), 0, 0, 360, ink, 7, cv2.LINE_AA)

    # Flying sweat droplets + red panic bursts around head!
    cv2.circle(arr, (head[0] - 135, head[1] - 75), 14, blu, -1, cv2.LINE_AA)
    cv2.circle(arr, (head[0] + 140, head[1] - 55), 12, blu, -1, cv2.LINE_AA)
    for k, ang_d in enumerate((-135, -90, -45)):
        a = math.radians(ang_d)
        p0 = (int(head[0] + math.cos(a) * (hr + 28)), int(head[1] + math.sin(a) * (hr + 28)))
        p1 = (int(head[0] + math.cos(a) * (hr + 74)), int(head[1] + math.sin(a) * (hr + 74)))
        cv2.line(arr, p0, p1, red if k == 1 else amb, 11, cv2.LINE_AA)

    im.paste(Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA), mode="RGBA"), (0, 0))


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    im = _make_dramatic_poster_bg(1920, 1080)
    _draw_giant_shocked_stickman(im)
    d = ImageDraw.Draw(im)

    # ── RIGHT PANEL: Giant Tilted Red 'REJECTED!' Rubber Stamp + Mini Phone Card ──
    # Floating phone screen above-left of stickman showing red X
    ph_x, ph_y = 1090, 520
    d.rounded_rectangle((ph_x + 10, ph_y + 10, ph_x + 250, ph_y + 470), radius=34, fill=(30, 26, 22, 95))
    d.rounded_rectangle((ph_x, ph_y, ph_x + 240, ph_y + 460), radius=34, fill=(255, 253, 248, 255), outline=INK_BLACK + (255,), width=7)
    d.rounded_rectangle((ph_x + 74, ph_y + 16, ph_x + 166, ph_y + 34), radius=9, fill=INK_BLACK + (255,))
    # Red error banner inside phone
    d.rounded_rectangle((ph_x + 20, ph_y + 72, ph_x + 220, ph_y + 246), radius=18, fill=(254, 226, 226, 255), outline=INK_RED + (255,), width=4)
    d.text((ph_x + 38, ph_y + 194), "GUIDELINE 2.1", font=load_font(20, bold=True), fill=INK_RED + (255,))
    paste_emoji(im, "❌", ph_x + 120, ph_y + 132, size=68)
    # 12 Testers warning pill inside phone
    d.rounded_rectangle((ph_x + 20, ph_y + 272, ph_x + 220, ph_y + 342), radius=14, fill=(254, 243, 199, 255), outline=INK_AMBER + (255,), width=3)
    d.text((ph_x + 36, ph_y + 296), "12 TESTERS?!", font=load_font(22, bold=True), fill=INK_BLACK + (255,))
    d.rounded_rectangle((ph_x + 36, ph_y + 370, ph_x + 204, ph_y + 422), radius=24, fill=INK_GREEN + (255,))
    d.text((ph_x + 62, ph_y + 385), "FIX NOW!", font=load_font(22, bold=True), fill=(255, 255, 255, 255))

    # Giant tilted REJECTED! rubber stamp across top-right corner!
    stamp = draw_rubber_stamp("REJECTED!", INK_RED, width=410, height=116, angle_deg=11.0)
    im.alpha_composite(stamp, (1120, 68))

    # ── LEFT DARK DRAMATIC PANEL: Bold High-CTR Bilingual Headline! ──
    # Top bright crimson/amber pill
    d.rounded_rectangle((76, 82, 740, 152), radius=35, fill=INK_RED + (255,), outline=(255, 220, 100, 255), width=4)
    d.text((112, 101), "GOOGLE PLAY  &  APP STORE", font=load_font(34, bold=True), fill=(255, 255, 255, 255))

    # Massive Khmer Headline Line 1 (Vibrant Solid Yellow-Gold with crisp shadow!)
    km1 = render_khmer_png(
        "APP ត្រូវ REJECT?!",
        font_size=82, max_width=940, hex_color="FACC15",
        align="left", shadow=1, font_name="Battambang-Bold",
        stroke_width=0.0,
    )
    im.alpha_composite(km1, (74, 210))

    # Massive Khmer Headline Line 2 (Crisp Solid White with drop shadow!)
    km2 = render_khmer_png(
        "មូលហេតុទាំង ៧",
        font_size=84, max_width=940, hex_color="FFFFFF",
        align="left", shadow=1, font_name="Battambang-Bold",
        stroke_width=0.0,
    )
    im.alpha_composite(km2, (74, 376))

    # Massive Green Highlight Pill Line 3: វិធី PASS លើកដំបូង!
    d.rounded_rectangle((76, 560, 874, 694), radius=24, fill=INK_GREEN + (255,), outline=(255, 255, 255, 235), width=5)
    km3 = render_khmer_png(
        "វិធី PASS លើកដំបូង 100%!",
        font_size=54, max_width=760, hex_color="FFFFFF",
        align="center", shadow=0, font_name="Battambang-Bold",
    )
    im.alpha_composite(km3, (76 + (798 - km3.width) // 2, 560 + (134 - km3.height) // 2 + 4))

    # Sub-badge row: Official Transparent Stack Logos in crisp white circles along bottom-left!
    d.text((82, 748), "STICKMAN EXPLAINER  •  FOR CAMBODIA DEVS", font=load_font(26, bold=True), fill=(226, 232, 240, 255))
    for i, nm in enumerate(["flutter", "react", "swift", "android", "kotlin"]):
        cx_l = 128 + i * 134
        cy_l = 886
        d.ellipse((cx_l - 48, cy_l - 48, cx_l + 48, cy_l + 48), fill=(255, 253, 248, 255), outline=(245, 158, 11, 255), width=4)
        lg = Image.open(LOGOS_DIR / f"{nm}.png").convert("RGBA").resize((62, 62), Image.Resampling.LANCZOS)
        im.alpha_composite(lg, (cx_l - 31, cy_l - 31))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, optimize=True)
    print(f"[DONE] {out_1080} ({out_1080.stat().st_size // 1024} KB)")
    print(f"[DONE] {out_720} ({out_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    generate_thumbnails()

"""
YouTube Topic 9 — Brand-New Modern Obsidian-Emerald Documentary VS Arena Thumbnail (16:9)
Style: Sleek Midnight Teal-Obsidian Architectural Grid + Electric Cyan/Gold Volumetric Spotlights
       + 2x2 Luminous Framework Quadrant Cards (BLoC / Riverpod / Zustand / ViewModel)
       + Expressive Luminous Documentary Stickman with glowing '?' + Bold Cyan/White/Gold Khmer Headline!
Outputs:
  yt_topic9/output/thumbnail_1920x1080.png
  yt_topic9/output/thumbnail_1280x720.png  (< 2MB YouTube upload-ready)
"""

from __future__ import annotations

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_doc import (
    CARD_DARK,
    DOC_BLUE,
    DOC_CYAN,
    DOC_EMERALD,
    DOC_GOLD,
    LOGOS_DIR,
    OUT_DIR,
    TEXT_WHITE,
    load_font,
    render_khmer_png,
)


def _make_doc_arena_bg(w: int = 1920, h: int = 1080) -> Image.Image:
    """Deep Midnight Obsidian-Emerald Tech Documentary Canvas with Volumetric Cyan & Gold Beams."""
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]

    # Base deep obsidian-emerald gradient
    r = 7.0 + 10.0 * yy + 0.0 * xx
    g = 18.0 + 22.0 * (1.0 - np.abs(yy - 0.45)) + 14.0 * xx
    b = 26.0 + 30.0 * (1.0 - yy) + 18.0 * (1.0 - xx)

    # Volumetric cyan spotlight top-left + warm gold-emerald glow right behind 2x2 arena!
    g_cyn = np.clip(1.0 - np.hypot((xx - 0.22) * 1.4, (yy - 0.28) * 1.4), 0.0, 1.0) ** 2.0
    g_gld = np.clip(1.0 - np.hypot((xx - 0.78) * 1.3, (yy - 0.56) * 1.3), 0.0, 1.0) ** 2.0
    r += g_cyn * 10.0 + g_gld * 78.0
    g += g_cyn * 86.0 + g_gld * 58.0
    b += g_cyn * 110.0 + g_gld * 18.0

    rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    im = Image.fromarray(rgb, mode="RGB").convert("RGBA")
    d = ImageDraw.Draw(im)

    # Crisp architectural documentary blueprint gridlines
    for gx in range(64, w, 64):
        d.line([(gx, 0), (gx, h)], fill=(56, 118, 134, 34), width=1)
    for gy in range(64, h, 64):
        d.line([(0, gy), (w, gy)], fill=(56, 118, 134, 34), width=1)

    # Subtle glowing horizontal studio stage floor line near bottom
    d.line([(0, 960), (w, 960)], fill=(6, 182, 212, 130), width=3)
    return im


def _draw_luminous_doc_stickman(im: Image.Image) -> None:
    """Draw a large, crisp, luminous white Documentary Stickman scratching head in center-right!"""
    arr = cv2.cvtColor(np.asarray(im.convert("RGBA")), cv2.COLOR_RGBA2BGRA)
    chalk = (252, 250, 248, 255)
    dark = (22, 18, 12, 255)
    cyn = (212, 182, 6, 255)
    gld = (11, 158, 245, 255)

    cx, fy = 1045, 960
    lw = 14

    # Glowing cyan floor halo
    cv2.ellipse(arr, (cx, fy + 8), (112, 20), 0, 0, 360, (140, 120, 12, 110), -1, cv2.LINE_AA)

    hip = (cx, fy - 220)
    shoulder = (cx + 10, fy - 420)
    head = (cx + 16, fy - 554)
    hr = 88

    # Legs
    cv2.line(arr, hip, (cx - 48, fy - 110), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 48, fy - 110), (cx - 72, fy), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 72, fy), (cx - 102, fy), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, hip, (cx + 52, fy - 110), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 52, fy - 110), (cx + 76, fy), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 76, fy), (cx + 106, fy), chalk, lw, cv2.LINE_AA)

    # Torso + glowing gold documentary tie
    cv2.line(arr, hip, shoulder, chalk, lw + 2, cv2.LINE_AA)
    pts_tie = np.array([[shoulder[0], shoulder[1] + 10], [shoulder[0] + 18, shoulder[1] + 92], [shoulder[0] + 6, shoulder[1] + 132], [shoulder[0] - 12, shoulder[1] + 92]], dtype=np.int32)
    cv2.fillPoly(arr, [pts_tie], gld, cv2.LINE_AA)

    # Left arm scratching head in thought, right arm pointing dramatically to the 2x2 VS Arena!
    cv2.line(arr, shoulder, (cx - 110, fy - 445), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx - 110, fy - 445), (head[0] - hr + 8, head[1] - 14), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, shoulder, (cx + 110, fy - 455), chalk, lw, cv2.LINE_AA)
    cv2.line(arr, (cx + 110, fy - 455), (cx + 195, fy - 495), chalk, lw, cv2.LINE_AA)
    cv2.circle(arr, (cx + 200, fy - 498), 11, cyn, -1, cv2.LINE_AA)

    # Crisp glowing chalk head + cyan rim
    cv2.circle(arr, head, hr + 5, cyn, 4, cv2.LINE_AA)
    cv2.circle(arr, head, hr, chalk, -1, cv2.LINE_AA)

    # Thoughtful documentary glasses + expressive eyes
    e1, e2 = (head[0] - 24, head[1] - 12), (head[0] + 34, head[1] - 12)
    for ex, ey in (e1, e2):
        cv2.circle(arr, (ex, ey), 10, dark, -1, cv2.LINE_AA)
        cv2.rectangle(arr, (ex - 24, ey - 16), (ex + 24, ey + 16), gld, 5)
    cv2.line(arr, (e1[0] + 24, e1[1]), (e2[0] - 24, e2[1]), gld, 5)
    # Curious tilted mouth
    cv2.ellipse(arr, (head[0] + 8, head[1] + 38), (22, 14), 0, 190, 350, dark, 6, cv2.LINE_AA)

    # Glowing floating gold '?' marks above head
    cv2.putText(arr, "?", (head[0] - 112, head[1] - 96), cv2.FONT_HERSHEY_DUPLEX, 2.8, gld, 8, cv2.LINE_AA)
    cv2.putText(arr, "?", (head[0] + 74, head[1] - 112), cv2.FONT_HERSHEY_DUPLEX, 2.2, cyn, 7, cv2.LINE_AA)

    im.paste(Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA), mode="RGBA"), (0, 0))


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    im = _make_doc_arena_bg(1920, 1080)
    _draw_luminous_doc_stickman(im)
    d = ImageDraw.Draw(im)

    # ── RIGHT SIDE: Glowing 2x2 State Management VS Arena Grid! ──
    quads = [
        (1244, 152, "BLoC", "Flutter Banks", "flutter", DOC_CYAN),
        (1564, 152, "Riverpod", "Flutter Modern", "dart", DOC_BLUE),
        (1244, 526, "Zustand", "React Native", "react", DOC_GOLD),
        (1564, 526, "ViewModel", "iOS / Android", "android", DOC_EMERALD),
    ]
    for qx, qy, title, sub, lg_name, col in quads:
        # Soft outer glow ring
        d.rounded_rectangle((qx - 6, qy - 6, qx + 296, qy + 332), radius=30, outline=col + (95,), width=8)
        d.rounded_rectangle((qx, qy, qx + 290, qy + 326), radius=26, fill=(14, 28, 38, 245), outline=col + (255,), width=5)
        # Logo circle at top center of card
        cx_l, cy_l = qx + 145, qy + 92
        d.ellipse((cx_l - 54, cy_l - 54, cx_l + 54, cy_l + 54), fill=(255, 255, 255, 245), outline=col + (255,), width=4)
        lg = Image.open(LOGOS_DIR / f"{lg_name}.png").convert("RGBA").resize((72, 72), Image.Resampling.LANCZOS)
        im.alpha_composite(lg, (cx_l - 36, cy_l - 36))
        # Framework Name & Subtitle
        ft = load_font(44, bold=True)
        bt = d.textbbox((0, 0), title, font=ft)
        d.text((qx + (290 - (bt[2] - bt[0])) // 2, qy + 174), title, font=ft, fill=TEXT_WHITE + (255,))
        fs = load_font(23, bold=True)
        bs = d.textbbox((0, 0), sub, font=fs)
        d.rounded_rectangle((qx + 28, qy + 246, qx + 262, qy + 296), radius=24, fill=col + (255,))
        fg = (10, 16, 22, 255) if col in (DOC_CYAN, DOC_GOLD, DOC_EMERALD) else (255, 255, 255, 255)
        d.text((qx + (290 - (bs[2] - bs[0])) // 2, qy + 258), sub, font=fs, fill=fg)

    # Center glowing VS badge right at intersection of the 2x2 grid!
    vx, vy = 1549, 502
    d.ellipse((vx - 54, vy - 54, vx + 54, vy + 54), fill=(244, 63, 94, 255), outline=(255, 255, 255, 255), width=6)
    fvs = load_font(44, bold=True)
    bvs = d.textbbox((0, 0), "VS", font=fvs)
    d.text((vx - (bvs[2] - bvs[0]) // 2, vy - (bvs[3] - bvs[1]) // 2 - 4), "VS", font=fvs, fill=(255, 255, 255, 255))

    # ── LEFT SIDE: Crisp Documentary Headline Hierarchy ──
    d.rounded_rectangle((72, 92, 668, 160), radius=34, fill=(11, 30, 42, 255), outline=DOC_CYAN + (255,), width=4)
    d.text((104, 110), "STICKMAN DOCUMENTARY  •  2027", font=load_font(30, bold=True), fill=DOC_CYAN + (255,))

    km1 = render_khmer_png(
        "ឈប់វង្វេង!",
        font_size=98, max_width=860, hex_color="F59E0B",
        align="left", shadow=1, font_name="Battambang-Bold",
    )
    im.alpha_composite(km1, (68, 198))

    d.text((74, 388), "STATE", font=load_font(104, bold=True), fill=TEXT_WHITE + (255,))
    d.text((74, 496), "MANAGEMENT", font=load_font(90, bold=True), fill=DOC_CYAN + (255,))

    # Big vibrant Emerald Pill: មួយណាល្អបំផុត?!
    d.rounded_rectangle((72, 650, 816, 784), radius=24, fill=DOC_EMERALD + (255,), outline=(255, 255, 255, 235), width=5)
    km2 = render_khmer_png(
        "មួយណាល្អបំផុត?! (10s Rule)",
        font_size=50, max_width=720, hex_color="09121A",
        align="center", shadow=0, font_name="Battambang-Bold",
    )
    im.alpha_composite(km2, (72 + (744 - km2.width) // 2, 650 + (134 - km2.height) // 2 + 4))

    d.text((78, 834), "FLUTTER  •  REACT NATIVE  •  IOS  •  ANDROID", font=load_font(27, bold=True), fill=(186, 214, 228, 255))

    out_1080 = OUT_DIR / "thumbnail_1920x1080.png"
    out_720 = OUT_DIR / "thumbnail_1280x720.png"
    im.convert("RGB").save(out_1080, optimize=True)
    im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS).save(out_720, optimize=True)
    print(f"[DONE] {out_1080} ({out_1080.stat().st_size // 1024} KB)")
    print(f"[DONE] {out_720} ({out_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    generate_thumbnails()

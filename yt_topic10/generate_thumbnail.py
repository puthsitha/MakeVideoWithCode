"""
YouTube Topic 10 — Brand-New 2027 3D Mannequin Diorama Documentary Thumbnail (16:9)
Style: Deep Velvet Plum-Violet Studio Stage + Warm Sunset Amber Volumetric Rim Light
       + Giant Glossy Sculpted 3D Faceless Porcelain Mannequin + Glowing Holographic AI Orb
       + Floating 3D Glass Chips (CURSOR / COPILOT / GEMINI) + High-CTR 2027 Khmer Headline!
Outputs:
  yt_topic10/output/thumbnail_1920x1080.png
  yt_topic10/output/thumbnail_1280x720.png  (< 2MB YouTube upload-ready)
"""

from __future__ import annotations

import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_mannequin3d import (
    LOGOS_DIR,
    M3D_AMBER,
    M3D_CORAL,
    M3D_GOLD,
    M3D_MINT,
    M3D_SKY,
    M3D_VIOLET,
    OUT_DIR,
    TEXT_IVORY,
    _draw_3d_capsule,
    _draw_3d_head,
    _draw_3d_joint,
    _draw_3d_torso,
    load_font,
    render_khmer_png,
)


def _make_3d_studio_poster_bg(w: int = 1920, h: int = 1080) -> Image.Image:
    """Luxury Velvet Plum-Indigo 3D Studio Stage with Sunset Amber & Electric Violet Volumetric Beams!"""
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]

    r = 20.0 + 26.0 * (1.0 - yy) + 12.0 * xx
    g = 12.0 + 14.0 * (1.0 - yy) + 6.0 * xx
    b = 42.0 + 34.0 * (1.0 - yy) + 14.0 * xx

    # Dramatic Sunset Amber studio key light behind right mannequin + Electric Violet orb aura!
    key = np.clip(1.0 - np.hypot((xx - 0.74) * 1.45, (yy - 0.44) * 1.35), 0.0, 1.0) ** 1.9
    vio = np.clip(1.0 - np.hypot((xx - 0.62) * 1.65, (yy - 0.25) * 1.65), 0.0, 1.0) ** 2.0
    r += key * 135.0 + vio * 62.0
    g += key * 64.0 + vio * 24.0
    b += key * 24.0 + vio * 125.0

    # Perspective studio floor below y=910
    rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    fy = 905
    vp_x, vp_y = 1420, 520
    ov = bgr.copy()
    for frac in (0.05, 0.20, 0.42, 0.70, 1.0):
        gy = int(fy + frac * (h - fy))
        cv2.line(ov, (0, gy), (w, gy), (140, 100, 190), 2, cv2.LINE_AA)
    for bx in range(-600, w + 700, 150):
        t_hit = (fy - vp_y) / float(h - vp_y)
        hx = int(vp_x + (bx - vp_x) * t_hit)
        cv2.line(ov, (hx, fy), (bx, h), (140, 100, 190), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.34, bgr, 0.66, 0, bgr)
    cv2.line(bgr, (0, fy), (w, fy), (188, 132, 245), 3, cv2.LINE_AA)
    return Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), mode="RGB").convert("RGBA")


def _draw_hero_3d_mannequin(im: Image.Image) -> None:
    """Draw a massive, super-glossy 3D Porcelain Mannequin + Glowing Holographic AI Neural Orb!"""
    arr = cv2.cvtColor(np.asarray(im.convert("RGBA")), cv2.COLOR_RGBA2BGR)

    # Material palette: glossy studio ivory ceramic with vivid amber-violet rim!
    sh_bgr = (146, 130, 168)
    mid_bgr = (224, 216, 240)
    hi_bgr = (255, 253, 255)
    rim_bgr = (60, 155, 252)  # Sunset Amber rim!
    j_dark = (70, 56, 94)
    j_hi = (210, 200, 232)

    cx, fy = 1485, 950
    sc = 2.65

    # Studio pedestal shadow + glowing violet rim ring
    ov = arr.copy()
    cv2.ellipse(ov, (cx, fy + 10), (195, 36), 0, 0, 360, (12, 6, 22), -1, cv2.LINE_AA)
    cv2.ellipse(ov, (cx, fy + 10), (148, 24), 0, 0, 360, (247, 85, 168), 4, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.72, arr, 0.28, 0, arr)

    hip = (float(cx), float(fy - 102 * sc))
    sh_c = (float(cx - 10), float(hip[1] - 78 * sc))
    l_sh = (sh_c[0] - 25 * sc, sh_c[1] + 5 * sc)
    r_sh = (sh_c[0] + 25 * sc, sh_c[1] + 5 * sc)
    l_hip = (hip[0] - 13 * sc, hip[1] + 4 * sc)
    r_hip = (hip[0] + 13 * sc, hip[1] + 4 * sc)
    neck_t = (sh_c[0], sh_c[1] - 14 * sc)
    head_c = (neck_t[0], neck_t[1] - 34 * sc)

    # Sculpted 3D legs
    lk, rk = (l_hip[0] - 10 * sc, l_hip[1] + 48 * sc), (r_hip[0] + 10 * sc, r_hip[1] + 48 * sc)
    lf, rf = (l_hip[0] - 16 * sc, float(fy)), (r_hip[0] + 16 * sc, float(fy))
    _draw_3d_capsule(arr, l_hip, lk, 9.2 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(arr, lk, lf, 7.6 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(arr, r_hip, rk, 9.2 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(arr, rk, rf, 7.6 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_joint(arr, lk, 8.2 * sc, j_dark, j_hi)
    _draw_3d_joint(arr, rk, 8.2 * sc, j_dark, j_hi)

    # Sculpted 3D torso + neck
    _draw_3d_torso(arr, sh_c, hip, sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
    _draw_3d_capsule(arr, sh_c, neck_t, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)

    # Dramatic expressive 3D arms clutching its glossy faceless head in realization!
    le, lh = (l_sh[0] - 32 * sc, l_sh[1] - 16 * sc), (head_c[0] - 30 * sc, head_c[1] - 4 * sc)
    re, rh = (r_sh[0] + 32 * sc, r_sh[1] - 16 * sc), (head_c[0] + 30 * sc, head_c[1] - 4 * sc)
    for sp, ep, hp in ((l_sh, le, lh), (r_sh, re, rh)):
        _draw_3d_capsule(arr, sp, ep, 7.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
        _draw_3d_capsule(arr, ep, hp, 6.5 * sc, sh_bgr, mid_bgr, hi_bgr, rim_bgr)
        _draw_3d_joint(arr, sp, 8.6 * sc, j_dark, j_hi)
        _draw_3d_joint(arr, ep, 7.2 * sc, j_dark, j_hi)

    # Giant Glossy 3D Sculpted Faceless Head!
    _draw_3d_head(arr, head_c, 27.0 * sc, 34.0 * sc, -4.0, sh_bgr, mid_bgr, hi_bgr, rim_bgr)

    # Glowing Holographic AI Neural Orb orbiting upper-left of Mannequin!
    oc = (1155, 295)
    ov2 = arr.copy()
    cv2.circle(ov2, oc, 118, (247, 85, 168), -1, cv2.LINE_AA)
    cv2.addWeighted(ov2, 0.24, arr, 0.76, 0, arr)
    cv2.circle(arr, oc, 78, (64, 34, 110), -1, cv2.LINE_AA)
    cv2.circle(arr, oc, 78, (248, 189, 56), 5, cv2.LINE_AA)
    cv2.ellipse(arr, oc, (108, 34), -24, 0, 360, (247, 85, 168), 4, cv2.LINE_AA)
    cv2.ellipse(arr, oc, (108, 34), 28, 0, 360, (248, 189, 56), 3, cv2.LINE_AA)
    cv2.putText(arr, "AI", (oc[0] - 44, oc[1] + 28), cv2.FONT_HERSHEY_DUPLEX, 2.5, (255, 255, 255), 6, cv2.LINE_AA)

    im.paste(Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB), mode="RGB").convert("RGBA"), (0, 0))


def generate_thumbnails() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    im = _make_3d_studio_poster_bg(1920, 1080)
    _draw_hero_3d_mannequin(im)
    d = ImageDraw.Draw(im)

    # ── RIGHT HOLOGRAPHIC CHIPS AROUND 3D MANNEQUIN ──
    chips = [
        (1006, 476, "CURSOR", M3D_SKY),
        (1006, 566, "COPILOT", M3D_VIOLET),
        (1006, 656, "GEMINI", M3D_AMBER),
    ]
    for cx_c, cy_c, lbl, col in chips:
        d.rounded_rectangle((cx_c, cy_c, cx_c + 242, cy_c + 68), radius=18, fill=(24, 15, 44, 255), outline=col + (255,), width=4)
        f = load_font(32, bold=True)
        bb = d.textbbox((0, 0), lbl, font=f)
        d.text((cx_c + (242 - (bb[2] - bb[0])) // 2, cy_c + 14), lbl, font=f, fill=col + (255,))

    # Dramatic red warning badge above mannequin!
    d.rounded_rectangle((1324, 68, 1824, 152), radius=22, fill=M3D_CORAL + (255,), outline=(255, 255, 255, 255), width=4)
    fw = load_font(36, bold=True)
    bw = d.textbbox((0, 0), "BRAIN OFF = FAIL!", font=fw)
    d.text((1324 + (500 - (bw[2] - bw[0])) // 2, 88), "BRAIN OFF = FAIL!", font=fw, fill=(255, 255, 255, 255))

    # ── LEFT SIDE: BOLD 2027 DOCUMENTARY HEADLINE ──
    d.rounded_rectangle((72, 84, 636, 154), radius=35, fill=(28, 17, 50, 255), outline=M3D_GOLD + (255,), width=4)
    d.text((108, 102), "3D DOCUMENTARY  •  2027", font=load_font(30, bold=True), fill=M3D_GOLD + (255,))

    d.text((72, 186), "AI CODING", font=load_font(126, bold=True), fill=M3D_GOLD + (255,))

    km1 = render_khmer_png(
        "ធ្វើឲ្យ JUNIOR ថយចុះ?!",
        font_size=74, max_width=900, hex_color="FAF8FF",
        align="left", shadow=1, font_name="Battambang-Bold",
    )
    im.alpha_composite(km1, (72, 356))

    # Huge Mint-Emerald Action Pill: វិធីប្រើឲ្យឆ្លាត 10X!
    d.rounded_rectangle((72, 542, 846, 678), radius=24, fill=M3D_MINT + (255,), outline=(255, 255, 255, 240), width=5)
    km2 = render_khmer_png(
        "វិធីប្រើឲ្យឆ្លាត 10X!",
        font_size=60, max_width=740, hex_color="130D24",
        align="center", shadow=0, font_name="Battambang-Bold",
    )
    im.alpha_composite(km2, (72 + (774 - km2.width) // 2, 542 + (136 - km2.height) // 2 + 4))

    d.text((78, 728), "SEASON 1 FINALE (10/10)  •  MOBILE DEV CAMBODIA", font=load_font(25, bold=True), fill=(208, 194, 232, 255))

    for i, nm in enumerate(["flutter", "react", "swift", "android", "kotlin"]):
        cx_l = 128 + i * 134
        cy_l = 868
        d.ellipse((cx_l - 48, cy_l - 48, cx_l + 48, cy_l + 48), fill=(252, 249, 255, 255), outline=M3D_VIOLET + (255,), width=4)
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

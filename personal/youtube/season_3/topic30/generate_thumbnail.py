"""
Personal YouTube Season 3 — Topic 30 (Season 3 Finale — Bubu & Dudu Edition):
High-CTR Golden Sunset Finale Thumbnail (1920x1080 & 1280x720 < 2MB)
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_sunset_finale import (
    BERRY_ROSE,
    INK_DARK,
    OUT_DIR,
    PLUM_INK,
    SAGE_PEACE,
    SUNSET_GOLD,
    H,
    W,
    blend_bgra,
    draw_polaroid_image,
    draw_rounded_box,
    load_font,
    pil_to_bgra,
    render_khmer_png,
    rgb_to_bgr,
)

THUMB_1080 = OUT_DIR / "thumbnail_1920x1080.png"
THUMB_720 = OUT_DIR / "thumbnail_1280x720.png"


def build_thumbnail() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.11)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_rgb = np.array([254, 240, 224], dtype=np.float32) * (1.0 - t_y) + np.array([248, 218, 198], dtype=np.float32) * t_y
    right_rgb = np.array([246, 228, 234], dtype=np.float32) * (1.0 - t_y) + np.array([232, 200, 212], dtype=np.float32) * t_y
    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]
    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.11)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.11)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 16, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(SUNSET_GOLD), 7, cv2.LINE_AA)

    draw_polaroid_image(canvas, "scene_01_start_small.jpg", 130, 286, 460, 620, border_rgb=SUNSET_GOLD, caption_km="ចាប់ផ្តើមពីតូចៗ!")
    draw_polaroid_image(canvas, "scene_08_grow_together.jpg", 1330, 286, 460, 620, border_rgb=BERRY_ROSE, caption_km="រីកចម្រើនជាមួយគ្នា!")

    draw_rounded_box(canvas, 76, 68, 792, 182, radius=28, fill_rgb=SUNSET_GOLD, border_rgb=(255, 253, 249), border_w=8, shadow_alpha=0.22)
    tl = pil_to_bgra(render_khmer_png("មួយជំហានម្តងៗ!", font_size=58, max_width=760, hex_color="FFFDF9", align="center"))
    blend_bgra(canvas, tl, 76 + (792 - tl.shape[1]) // 2, 68 + (182 - tl.shape[0]) // 2)

    draw_rounded_box(canvas, 1052, 68, 792, 182, radius=28, fill_rgb=BERRY_ROSE, border_rgb=(255, 253, 249), border_w=8, shadow_alpha=0.22)
    tr = pil_to_bgra(render_khmer_png("រីកចម្រើនជាមួយគ្នា!", font_size=56, max_width=760, hex_color="FFFDF9", align="center"))
    blend_bgra(canvas, tr, 1052 + (792 - tr.shape[1]) // 2, 68 + (182 - tr.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(SUNSET_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(38, bold=True)
    vw = int(vd.textlength("EP30", font=vf))
    vd.text(((140 - vw) // 2, 47), "EP30", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 630, 440, 660, 320
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 253, 249), border_rgb=PLUM_INK, border_w=7,
        shadow_alpha=0.26, glow_rgb=SUNSET_GOLD, glow_strength=0.60,
    )
    draw_rounded_box(canvas, bx + 42, by + 34, bw - 84, 114, radius=22, fill_rgb=SAGE_PEACE, border_w=0, shadow_alpha=0.10)
    ht = pil_to_bgra(render_khmer_png("Season 3 Finale", font_size=48, max_width=bw - 100, hex_color="FFFDF9", align="center"))
    blend_bgra(canvas, ht, bx + (bw - ht.shape[1]) // 2, by + 34 + (114 - ht.shape[0]) // 2)

    hs = pil_to_bgra(render_khmer_png("Bubu & Dudu Edition\nក្តីសុខពិត គឺដើរជាមួយគ្នា!", font_size=24, max_width=bw - 40, hex_color="2E1E26", align="center"))
    blend_bgra(canvas, hs, bx + (bw - hs.shape[1]) // 2, by + 180)

    cv2.imwrite(str(THUMB_1080), canvas)
    thumb720 = cv2.resize(canvas, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(THUMB_720), thumb720)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size // 1024} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_thumbnail()

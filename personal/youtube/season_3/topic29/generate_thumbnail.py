"""
Personal YouTube Season 3 — Topic 29 (Bubu & Dudu Edition):
High-CTR Crimson-vs-Forest Asset vs Liability Thumbnail (1920x1080 & 1280x720 < 2MB)
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_olive_vault import (
    BULLION_GOLD,
    CRIMSON_DRAIN,
    FOREST_ASSET,
    INK_DARK,
    OLIVE_SLATE,
    OUT_DIR,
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

    left_rgb = np.array([250, 232, 230], dtype=np.float32) * (1.0 - t_y) + np.array([236, 206, 204], dtype=np.float32) * t_y
    right_rgb = np.array([228, 242, 232], dtype=np.float32) * (1.0 - t_y) + np.array([202, 226, 210], dtype=np.float32) * t_y
    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]
    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.11)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.11)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 16, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(BULLION_GOLD), 7, cv2.LINE_AA)

    draw_polaroid_image(canvas, "scene_03_heavy_weight.jpg", 130, 286, 460, 620, border_rgb=CRIMSON_DRAIN, caption_km="ដកលុយចេញរាល់ខែ!")
    draw_polaroid_image(canvas, "scene_08_compound_wealth.jpg", 1330, 286, 460, 620, border_rgb=FOREST_ASSET, caption_km="លុយធ្វើការជំនួស!")

    draw_rounded_box(canvas, 76, 68, 792, 182, radius=28, fill_rgb=CRIMSON_DRAIN, border_rgb=(255, 254, 250), border_w=8, shadow_alpha=0.22)
    tl = pil_to_bgra(render_khmer_png("ទិញ «បន្ទុក»!", font_size=60, max_width=760, hex_color="FFFEFA", align="center"))
    blend_bgra(canvas, tl, 76 + (792 - tl.shape[1]) // 2, 68 + (182 - tl.shape[0]) // 2)

    draw_rounded_box(canvas, 1052, 68, 792, 182, radius=28, fill_rgb=FOREST_ASSET, border_rgb=(255, 254, 250), border_w=8, shadow_alpha=0.22)
    tr = pil_to_bgra(render_khmer_png("ទិញ «ទ្រព្យ»!", font_size=60, max_width=760, hex_color="FFFEFA", align="center"))
    blend_bgra(canvas, tr, 1052 + (792 - tr.shape[1]) // 2, 68 + (182 - tr.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(BULLION_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 630, 440, 660, 320
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 254, 250), border_rgb=OLIVE_SLATE, border_w=7,
        shadow_alpha=0.26, glow_rgb=BULLION_GOLD, glow_strength=0.60,
    )
    draw_rounded_box(canvas, bx + 42, by + 34, bw - 84, 114, radius=22, fill_rgb=BULLION_GOLD, border_w=0, shadow_alpha=0.10)
    ht = pil_to_bgra(render_khmer_png("Bubu & Dudu", font_size=52, max_width=bw - 100, hex_color="FFFEFA", align="center"))
    blend_bgra(canvas, ht, bx + (bw - ht.shape[1]) // 2, by + 34 + (114 - ht.shape[0]) // 2)

    hs = pil_to_bgra(render_khmer_png("សំណួរ ១ មុនចាយលុយធំ\nទ្រព្យ (+ចូល) vs បន្ទុក (-ចេញ)!", font_size=24, max_width=bw - 40, hex_color="222C24", align="center"))
    blend_bgra(canvas, hs, bx + (bw - hs.shape[1]) // 2, by + 180)

    cv2.imwrite(str(THUMB_1080), canvas)
    thumb720 = cv2.resize(canvas, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(THUMB_720), thumb720)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size // 1024} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_thumbnail()

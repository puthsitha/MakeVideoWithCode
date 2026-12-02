"""
Personal YouTube Season 1 — Topic 2: High-CTR Dusk Cafe Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! • ពិធី ២០ នាទីស្តារស្នេហ៍
Outputs (inside personal/youtube/season_1/topic2/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

from engine_relationship import (
    H,
    INK_DARK,
    OUT_DIR,
    REL_AMBER,
    REL_ROSE,
    REL_SCREEN,
    REL_TEAL,
    W,
    CoupleStickman,
    blend_bgra,
    draw_couple_stickman,
    draw_heart,
    draw_rounded_box,
    pil_to_bgra,
    render_khmer_png,
    rgb_to_bgr,
)

THUMB_1080 = OUT_DIR / "thumbnail_1920x1080.png"
THUMB_720 = OUT_DIR / "thumbnail_1280x720.png"


def build_thumbnail() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Emotional Split Backdrop: Cold Midnight Phone-Blue (Left) vs Warm Rose-Candlelight Blush (Right)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50
    t_x = np.clip((xx - (split_x - 70)) / 140.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    # Left: Cold evening blue-slate (Phubbing loneliness)
    left_top = np.array([26, 40, 74], dtype=np.float32)
    left_bot = np.array([15, 23, 46], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    # Right: Warm rose-cream sunset candlelight
    right_top = np.array([254, 240, 236], dtype=np.float32)
    right_bot = np.array([245, 212, 214], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    # Subtle spotlight halos behind each partner
    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 590) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 2] += g_left * 55.0
    rgb[:, :, 1] += g_left * 24.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 590) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_right * 16.0
    rgb[:, :, 1] += g_right * 8.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Center glowing smartphone wall + cracked heart dividing the couple!
    cx, cy = W // 2, 468
    cv2.line(canvas, (cx, 250), (cx, 665), rgb_to_bgr((147, 197, 253)), 8, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 118, rgb_to_bgr((219, 234, 254)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 118, rgb_to_bgr(REL_SCREEN), 7, cv2.LINE_AA)
    # Giant phone icon + cracked rose heart badge in center
    cv2.rectangle(canvas, (cx - 40, cy - 68), (cx + 40, cy + 68), rgb_to_bgr(REL_SCREEN), -1)
    cv2.rectangle(canvas, (cx - 40, cy - 68), (cx + 40, cy + 68), rgb_to_bgr(INK_DARK), 5)
    draw_heart(canvas, cx, cy, 28, REL_ROSE, broken=True)

    # Left Character: Dara absorbed in phone (inside bright cool-ivory spotlight circle so dark ink pops!)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr((236, 244, 255)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr(REL_SCREEN), 9, cv2.LINE_AA)
    dara = CoupleStickman(
        name="0.5 m • អូសទូរស័ព្ទ", x=375, foot_y=805, scale=1.26, role="dara", default_pose="phone_scroll", facing=1
    )
    draw_couple_stickman(canvas, dara, t=0.4, active_slot=0, speaking=False)

    # Right Character: Bopha feeling lonely & waiting!
    bopha = CoupleStickman(
        name="ចិត្តឆ្ងាយ • 1,000 km", x=1545, foot_y=865, scale=1.34, role="bopha", default_pose="lonely_sigh", facing=-1
    )
    draw_couple_stickman(canvas, bopha, t=0.4, active_slot=0, speaking=False)

    # Top Giant High-CTR Banner (Full width clean editorial framing, solid fill, zero hollow stroke!)
    draw_rounded_box(
        canvas, 80, 62, 1760, 184, radius=30,
        fill_rgb=(255, 250, 248), border_rgb=REL_ROSE, border_w=8, shadow_alpha=0.28,
    )
    # Left half: អង្គុយជិតគ្នា | Right half: តែចិត្តនៅឆ្ងាយ!
    t_l = pil_to_bgra(render_khmer_png(
        "អង្គុយជិតគ្នា", font_size=88, max_width=820, hex_color="1E3A8A", align="center", shadow=0,
    ))
    t_r = pil_to_bgra(render_khmer_png(
        "តែចិត្តនៅឆ្ងាយ!", font_size=88, max_width=860, hex_color="E11D48", align="center", shadow=0,
    ))
    total_w = t_l.shape[1] + 54 + t_r.shape[1]
    x_start = (W - total_w) // 2
    blend_bgra(canvas, t_l, x_start, 62 + (184 - t_l.shape[0]) // 2)
    blend_bgra(canvas, t_r, x_start + t_l.shape[1] + 54, 62 + (184 - t_r.shape[0]) // 2)

    # Center-bottom Hero Solution Card: ពិធី 20 នាទីស្តារស្នេហ៍!
    bx, by, bw, bh = 560, 706, 800, 294
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 252, 250), border_rgb=REL_TEAL, border_w=8,
        shadow_alpha=0.34, glow_rgb=REL_TEAL, glow_strength=0.95,
    )
    # Warm highlight chip inside bottom card
    draw_rounded_box(canvas, bx + 44, by + 30, bw - 88, 114, radius=22, fill_rgb=REL_ROSE, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "ពិធី ២០ នាទី គ្មានទូរស័ព្ទ", font_size=56, max_width=bw - 120, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "៥ ទម្លាប់ស្តារក្តីស្រឡាញ់ឡើងវិញ", font_size=44, max_width=bw - 80, hex_color="2A1C24", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 178)

    # Save 1920x1080 and 1280x720 (< 2MB YouTube standard)
    rgb_final = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    im_1080 = Image.fromarray(rgb_final)
    im_1080.save(str(THUMB_1080), optimize=True)
    im_720 = im_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    im_720.save(str(THUMB_720), optimize=True)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

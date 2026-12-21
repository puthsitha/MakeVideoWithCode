"""
Personal YouTube Season 1 — Topic 10 (FINALE): High-CTR Dusk-Indigo vs Lantern-Gold Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: ទម្ងន់ស្ងាត់ៗ! • «កូនសុខសប្បាយទេម៉ែ!» vs ការពិតក្រោយទូរស័ព្ទ
Outputs (inside personal/youtube/season_1/topic10/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_home import (
    DUSK_ROSE,
    H,
    HOME_EMERALD,
    INK_DARK,
    LANTERN_GOLD,
    OUT_DIR,
    W,
    HomeStickman,
    blend_bgra,
    draw_home_stickman,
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

    # Diagonal Deep Dusk-Indigo (Left) vs Warm Golden-Parchment (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([36, 40, 62], dtype=np.float32)
    left_bot = np.array([18, 20, 34], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([252, 248, 242], dtype=np.float32)
    right_bot = np.array([242, 224, 198], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 2] += g_left * 28.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_right * 24.0
    rgb[:, :, 1] += g_right * 14.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Diagonal golden-amber divider
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(LANTERN_GOLD), 6, cv2.LINE_AA)

    # Left character (son) inside bright halo
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr((250, 246, 248)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr(DUSK_ROSE), 9, cv2.LINE_AA)
    son_mask = HomeStickman(
        name="ហត់តែម្នាក់ឯង", x=375, foot_y=808, scale=1.22, role="son", default_pose="silent_weight", facing=1
    )
    draw_home_stickman(canvas, son_mask, t=0.4, active_slot=0, speaking=False)

    # Right character (mom) waving warmly from home
    mom_home = HomeStickman(
        name="ម៉ែចាំកូននៅផ្ទះ", x=1545, foot_y=850, scale=1.28, role="mom", default_pose="warm_wave", facing=-1
    )
    draw_home_stickman(canvas, mom_home, t=0.4, active_slot=0, speaking=False)

    # Top-left & Top-right giant high-CTR headline banners
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=(253, 242, 248), border_rgb=DUSK_ROSE, border_w=8, shadow_alpha=0.25,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "«កូនសុខសប្បាយទេ!»", font_size=60, max_width=760, hex_color="9D174D", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=LANTERN_GOLD, border_rgb=(255, 248, 235), border_w=8, shadow_alpha=0.28,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "ម៉ែដឹងថាកូនហត់!", font_size=62, max_width=760, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing EP10 badge right on divider
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(LANTERN_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(42, bold=True)
    vw = int(vd.textlength("EP10", font=vf))
    vd.text(((140 - vw) // 2, 46), "EP10", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    # Center-bottom Hero Pill Card
    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 255, 255), border_rgb=HOME_EMERALD, border_w=8,
        shadow_alpha=0.35, glow_rgb=HOME_EMERALD, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=HOME_EMERALD, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "ទម្ងន់អ្នកផ្ទះមិនឃើញ!", font_size=56, max_width=bw - 110, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "Season 1 Finale • តេផ្ទះ 5 នាទី • 5 ពាក្យសន្យា", font_size=28, max_width=bw - 40, hex_color="1F2438", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 186)

    rgb_final = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    im_1080 = Image.fromarray(rgb_final)
    im_1080.save(str(THUMB_1080), optimize=True)
    im_720 = im_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    im_720.save(str(THUMB_720), optimize=True)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

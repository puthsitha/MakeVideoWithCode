"""
Personal YouTube Season 1 — Topic 7: High-CTR Rose-Plum vs Calm-Teal/Lavender Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: កុំប្រៀបធៀបជីវិត! • 1% លើឆាក vs 99% ពិត!
Outputs (inside personal/youtube/season_1/topic7/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_comparison import (
    CALM_TEAL,
    H,
    INK_DARK,
    IRIS_PLUM,
    OUT_DIR,
    ROSE_ENVY,
    SUNSET_AMBER,
    W,
    MindStickman,
    blend_bgra,
    draw_mind_stickman,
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

    # Diagonal Deep Rose-Plum (Left) vs Soft Lavender-Teal Ivory (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    # Left: Deep Rose-Plum (1% Highlight Reel Envy & Doom-Scroll)
    left_top = np.array([76, 22, 62], dtype=np.float32)
    left_bot = np.array([34, 16, 40], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    # Right: Soft Twilight-Lavender Mint (99% Real Life Peace & Bamboo Growth)
    right_top = np.array([247, 244, 252], dtype=np.float32)
    right_bot = np.array([218, 240, 238], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 34.0
    rgb[:, :, 2] += g_left * 24.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 1] += g_right * 18.0
    rgb[:, :, 2] += g_right * 16.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Diagonal golden-amber divider
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(SUNSET_AMBER), 6, cv2.LINE_AA)

    # Left character inside bright rose-ivory spotlight halo so dark ink pops cleanly
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr((254, 244, 250)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr(ROSE_ENVY), 9, cv2.LINE_AA)
    lina_sad = MindStickman(
        name="អូសមើលហើយតូចចិត្ត", x=375, foot_y=808, scale=1.22, role="lina", default_pose="phone_down", facing=1
    )
    draw_mind_stickman(canvas, lina_sad, t=0.4, active_slot=0, speaking=False)

    # Right character watering garden & finding calm peace!
    piseth_calm = MindStickman(
        name="ចិត្តស្ងប់ រីកតាមរដូវ", x=1545, foot_y=850, scale=1.28, role="piseth", default_pose="celebrate_peace", facing=-1
    )
    draw_mind_stickman(canvas, piseth_calm, t=0.4, active_slot=0, speaking=False)

    # Top-left & Top-right giant high-CTR headline banners
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=(255, 244, 250), border_rgb=ROSE_ENVY, border_w=8, shadow_alpha=0.25,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "1% លើឆាក (Highlight)", font_size=62, max_width=760, hex_color="9D174D", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=CALM_TEAL, border_rgb=(236, 253, 250), border_w=8, shadow_alpha=0.28,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "99% ជីវិតពិត!", font_size=68, max_width=760, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing VS badge right on divider
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(SUNSET_AMBER), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    # Center-bottom Hero Pill Card
    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 255, 255), border_rgb=IRIS_PLUM, border_w=8,
        shadow_alpha=0.35, glow_rgb=IRIS_PLUM, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=IRIS_PLUM, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "កុំប្រៀបធៀបជីវិត!", font_size=62, max_width=bw - 110, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "1% លើឆាក vs 99% ពិត! • Detox 3 ជំហាន", font_size=30, max_width=bw - 40, hex_color="241D30", align="center",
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

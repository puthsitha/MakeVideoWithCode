"""
Personal YouTube Season 2 — Topic 12: High-CTR Coral-vs-Emerald Walnut Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: ខំធ្វើការ តែអត់ឡើងប្រាក់ខែ?! • $400 vs $2,000+!
Outputs (inside personal/youtube/season_2/topic12/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_career_blueprint import (
    AMBER_LEVER,
    CORAL_BUSY,
    EMERALD_VAL,
    H,
    OUT_DIR,
    W,
    CareerStickman,
    blend_bgra,
    draw_career_stickman,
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

    # Diagonal Deep Walnut-Coral (Left) vs Rich Forest-Emerald (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([58, 28, 24], dtype=np.float32)
    left_bot = np.array([26, 14, 12], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([24, 42, 34], dtype=np.float32)
    right_bot = np.array([12, 26, 22], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 34.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 1] += g_right * 28.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(AMBER_LEVER), 6, cv2.LINE_AA)

    piseth_busy = CareerStickman(
        name="ជាប់គាំង $400", x=375, foot_y=848, scale=1.26, role="piseth", default_pose="tired_laptop", facing=1
    )
    draw_career_stickman(canvas, piseth_busy, t=0.4, active_slot=0, speaking=False)

    seth_up = CareerStickman(
        name="ឡើង $2,000+!", x=1545, foot_y=850, scale=1.28, role="seth", default_pose="celebrate_raise", facing=-1
    )
    draw_career_stickman(canvas, seth_up, t=0.4, active_slot=0, speaking=False)

    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=CORAL_BUSY, border_rgb=(255, 241, 242), border_w=8, shadow_alpha=0.30,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "ខំថែមម៉ោង ($400)", font_size=62, max_width=760, hex_color="1B140E", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=EMERALD_VAL, border_rgb=(236, 253, 245), border_w=8, shadow_alpha=0.30,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "បង្កើនតម្លៃ ($2K+)", font_size=62, max_width=760, hex_color="1B140E", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr((27, 20, 14)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(AMBER_LEVER), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(251, 191, 36, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(52, 39, 30), border_rgb=AMBER_LEVER, border_w=8,
        shadow_alpha=0.45, glow_rgb=AMBER_LEVER, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=AMBER_LEVER, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "អត់ឡើងប្រាក់ខែ?!", font_size=58, max_width=bw - 110, hex_color="1B140E", align="center", shadow=0,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "ជណ្តើរតម្លៃ 4 កាំ • ស្នើឡើង 2–3×", font_size=30, max_width=bw - 40, hex_color="FCF8F2", align="center",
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

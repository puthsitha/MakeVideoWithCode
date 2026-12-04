"""
Personal YouTube Season 1 — Topic 6: High-CTR Magenta-vs-Emerald Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: សម្បកក្រៅអ្នកមាន! vs អ្នកមានពិតប្រាកដ! • បំណុល -$15K vs ទ្រព្យ +$60K+
Outputs (inside personal/youtube/season_1/topic6/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_stealth_wealth import (
    ALERT_CRIMSON,
    CHAMPAGNE_GOLD,
    FLASHY_MAGENTA,
    H,
    INK_SLATE,
    OUT_DIR,
    REAL_EMERALD,
    W,
    WealthDualStickman,
    blend_bgra,
    draw_rounded_box,
    draw_wealth_dual_stickman,
    load_font,
    pil_to_bgra,
    render_khmer_png,
    rgb_to_bgr,
)

THUMB_1080 = OUT_DIR / "thumbnail_1920x1080.png"
THUMB_720 = OUT_DIR / "thumbnail_1280x720.png"


def build_thumbnail() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Diagonal Flashy Burgundy-Navy (Left) vs Crisp Alabaster-Emerald (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    # Left: Deep Midnight-Plum (Flashy status illusions & hidden bills)
    left_top = np.array([42, 24, 54], dtype=np.float32)
    left_bot = np.array([22, 14, 34], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    # Right: Alabaster Silver-Mint (Stealth wealth & compounding assets)
    right_top = np.array([244, 250, 249], dtype=np.float32)
    right_bot = np.array([212, 236, 232], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 34.0
    rgb[:, :, 2] += g_left * 28.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 1] += g_right * 18.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Diagonal champagne-gold divider
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(CHAMPAGNE_GOLD), 6, cv2.LINE_AA)

    # Left character inside bright alabaster spotlight halo so dark ink pops cleanly
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr((254, 244, 248)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr(FLASHY_MAGENTA), 9, cv2.LINE_AA)
    dara_debt = WealthDualStickman(
        name="ជាប់បំណុល -$15K!", x=375, foot_y=808, scale=1.22, role="dara", default_pose="debt_sweat", facing=1
    )
    draw_wealth_dual_stickman(canvas, dara_debt, t=0.4, active_slot=0, speaking=False)

    # Right character celebrating quiet compounding freedom!
    sokha_rich = WealthDualStickman(
        name="ទ្រព្យពិត +$60K+!", x=1545, foot_y=850, scale=1.28, role="sokha", default_pose="celebrate_freedom", facing=-1
    )
    draw_wealth_dual_stickman(canvas, sokha_rich, t=0.4, active_slot=0, speaking=False)

    # Top-left & Top-right giant high-CTR headline banners
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=(255, 244, 248), border_rgb=FLASHY_MAGENTA, border_w=8, shadow_alpha=0.25,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "សម្បកក្រៅអ្នកមាន!", font_size=74, max_width=760, hex_color="880E4F", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=REAL_EMERALD, border_rgb=(236, 253, 248), border_w=8, shadow_alpha=0.28,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "អ្នកមានពិតប្រាកដ!", font_size=74, max_width=760, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing VS badge right on divider
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_SLATE), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(CHAMPAGNE_GOLD), 6, cv2.LINE_AA)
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
        fill_rgb=(255, 255, 255), border_rgb=ALERT_CRIMSON, border_w=8,
        shadow_alpha=0.35, glow_rgb=ALERT_CRIMSON, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=ALERT_CRIMSON, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "ប្រើប្រ៊េនថ្លៃ តែជាប់បំណុល?!", font_size=54, max_width=bw - 110, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "ភ្នំទឹកកក 80% • $1K → $60K+ • ទម្លាប់ស្ងាត់ 4 យ៉ាង", font_size=30, max_width=bw - 40, hex_color="18202C", align="center",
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

"""
Personal YouTube Season 1 — Topic 3: High-CTR Night-vs-Morning Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: លេងតែ ៥ នាទីសោះ... ដឹងខ្លួនម៉ោង ២ យប់! • ក្បួន ៣ ជំហានស្តារការផ្តោតអារម្មណ៍
Outputs (inside personal/youtube/season_1/topic3/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_focus import (
    FOC_AMBER,
    FOC_EMERALD,
    FOC_RED,
    FOC_TEAL,
    FOC_VIOLET,
    H,
    INK_DARK,
    OUT_DIR,
    W,
    FocusStickman,
    blend_bgra,
    draw_focus_stickman,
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

    # Diagonal Night-vs-Morning Split Backdrop: Deep Midnight 2AM Violet-Indigo (Left) vs Calm Mint Sunrise (Right)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.12)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    # Left: Midnight Indigo-Violet (2 AM Doomscroll)
    left_top = np.array([24, 18, 56], dtype=np.float32)
    left_bot = np.array([15, 16, 38], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    # Right: Fresh Mint Sunrise (Calm Focus & Morning Energy)
    right_top = np.array([236, 250, 244], dtype=np.float32)
    right_bot = np.array([204, 236, 224], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    # Spotlight glow behind left character & sunrise glow behind right character
    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 24.0
    rgb[:, :, 2] += g_left * 52.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 1] += g_right * 18.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Diagonal bright divider beam
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.12)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.12)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(FOC_TEAL), 6, cv2.LINE_AA)

    # Left character inside bright cool-lavender circle halo so dark outlines pop clearly against midnight background!
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr((238, 240, 255)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (375, 610), 255, rgb_to_bgr(FOC_VIOLET), 9, cv2.LINE_AA)
    vichea_2am = FocusStickman(
        name="02:15 AM • អស់កម្លាំង", x=375, foot_y=808, scale=1.24, role="vichea", default_pose="zombie_tired", facing=1
    )
    draw_focus_stickman(canvas, vichea_2am, t=0.4, active_slot=0, speaking=False)

    # Right character: calm morning focus celebration!
    vichea_focus = FocusStickman(
        name="គេងស្កប់ • ផ្តោត 100%", x=1545, foot_y=850, scale=1.32, role="vichea", default_pose="celebrate_morning", facing=-1
    )
    draw_focus_stickman(canvas, vichea_focus, t=0.4, active_slot=0, speaking=False)

    # Top-left & Top-right giant high-CTR headline banners (solid fills, crisp CoreText — zero hollow stroke!)
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=(245, 240, 255), border_rgb=FOC_VIOLET, border_w=8, shadow_alpha=0.25,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "លេងតែ ៥ នាទីសោះ...", font_size=76, max_width=760, hex_color="4C1D95", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=FOC_RED, border_rgb=(255, 234, 234), border_w=8, shadow_alpha=0.28,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "ដឹងខ្លួនម៉ោង ២ យប់!", font_size=78, max_width=760, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing 2:00 AM clock badge right on divider
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(FOC_AMBER), 6, cv2.LINE_AA)
    ck_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    cd = ImageDraw.Draw(ck_im)
    cf = load_font(42, bold=True)
    cw = int(cd.textlength("2AM", font=cf))
    cd.text(((140 - cw) // 2, 44), "2AM", fill=(252, 211, 77, 255), font=cf)
    blend_bgra(canvas, pil_to_bgra(ck_im), cx - 70, cy - 70)

    # Center-bottom Hero Pill Card
    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(252, 254, 253), border_rgb=FOC_EMERALD, border_w=8,
        shadow_alpha=0.35, glow_rgb=FOC_EMERALD, glow_strength=0.95,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=FOC_TEAL, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "ក្បួន ៣ ជំហានស្តារការផ្តោតអារម្មណ៍", font_size=48, max_width=bw - 110, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "ឈ្នះអេក្រង់ • គេងស្កប់ • ផ្តោតជ្រៅ 25 នាទី", font_size=40, max_width=bw - 80, hex_color="1A2433", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 184)

    rgb_final = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    im_1080 = Image.fromarray(rgb_final)
    im_1080.save(str(THUMB_1080), optimize=True)
    im_720 = im_1080.resize((1280, 720), Image.Resampling.LANCZOS)
    im_720.save(str(THUMB_720), optimize=True)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size / 1024:.0f} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    build_thumbnail()

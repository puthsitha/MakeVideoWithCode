"""
Personal YouTube Season 1 — Topic 1: High-CTR Editorial VS Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: ដើមខែសេដ្ឋី vs ចុងខែមីកញ្ចប់ • ក្បួន ៥០/៣០/២០
Outputs (inside personal/youtube/season_1/topic1/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_finance import (
    FIN_BLUE,
    FIN_CRIMSON,
    FIN_EMERALD,
    FIN_GOLD,
    INK_DARK,
    OUT_DIR,
    W,
    H,
    FinanceStickman,
    blend_bgra,
    draw_finance_stickman,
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

    # Diagonal VS split backdrop: Warm Payday Gold Cream (Left) vs Dramatic Crimson-Slate (Right)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.16)
    mask_right = (xx > split_x).astype(np.float32)

    # Left side: Warm sunlit gold-ivory paper
    left_top = np.array([254, 245, 220], dtype=np.float32)
    left_bot = np.array([245, 223, 174], dtype=np.float32)
    t_y = (yy / H)[..., None]
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    # Right side: Moody deep slate-burgundy contrast
    right_top = np.array([42, 24, 32], dtype=np.float32)
    right_bot = np.array([22, 16, 26], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - mask_right[..., None]) + right_rgb * mask_right[..., None]

    # Subtle radial highlights behind each character
    g_left = np.clip(1.0 - np.hypot((xx - 450) / 520.0, (yy - 620) / 520.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 22.0
    rgb[:, :, 1] += g_left * 18.0
    g_right = np.clip(1.0 - np.hypot((xx - 1470) / 520.0, (yy - 620) / 520.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_right * 44.0
    rgb[:, :, 1] += g_right * 10.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Crisp diagonal lightning divider line
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.16)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.16)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(FIN_GOLD), 6, cv2.LINE_AA)

    # Left character: Sokha Payday King flexing cash!
    sokha_rich = FinanceStickman(
        name="ថ្ងៃទី ១ • $500", x=375, foot_y=890, scale=1.42, role="sokha", default_pose="flex", facing=1
    )
    draw_finance_stickman(canvas, sokha_rich, t=0.4, active_slot=0, speaking=False)

    # Right character: Sokha Month-End Noodles! (Soft cream spotlight circle so dark ink pops on dark right half!)
    cv2.circle(canvas, (1545, 625), 265, rgb_to_bgr((248, 240, 228)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (1545, 625), 265, rgb_to_bgr(FIN_CRIMSON), 9, cv2.LINE_AA)
    sokha_broke = FinanceStickman(
        name="ថ្ងៃទី ១២ • 2,500៛", x=1545, foot_y=820, scale=1.26, role="sokha", default_pose="sad_noodles", facing=-1
    )
    draw_finance_stickman(canvas, sokha_broke, t=0.4, active_slot=0, speaking=False)

    # Top giant high-CTR banners (Left: ដើមខែសេដ្ឋី | Right: ចុងខែមីកញ្ចប់!) — solid crisp fill, zero hollow stroke!
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=(254, 240, 180), border_rgb=FIN_GOLD, border_w=8, shadow_alpha=0.22,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "ដើមខែសេដ្ឋី!", font_size=88, max_width=760, hex_color="7C2D12", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=FIN_CRIMSON, border_rgb=(255, 232, 224), border_w=8, shadow_alpha=0.28,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "ចុងខែមីកញ្ចប់!", font_size=84, max_width=760, hex_color="FFFFFF", align="center", shadow=1,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing VS badge right between the two headline banners
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(FIN_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(54, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 36), "VS", fill=(255, 215, 90, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    # Center-bottom hero formula card: ក្បួន 50 / 30 / 20
    bx, by, bw, bh = 540, 682, 840, 318
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 253, 246), border_rgb=FIN_EMERALD, border_w=8,
        shadow_alpha=0.35, glow_rgb=FIN_EMERALD, glow_strength=1.0,
    )
    # 3 color pill chips inside hero formula card
    chips = [
        ("50%", FIN_BLUE, bx + 48),
        ("30%", FIN_GOLD, bx + 306),
        ("20%", FIN_EMERALD, bx + 564),
    ]
    cf = load_font(76, bold=True)
    for txt, col, px in chips:
        draw_rounded_box(canvas, px, by + 34, 228, 128, radius=22, fill_rgb=col, border_w=0, shadow_alpha=0.14)
        cim = Image.new("RGBA", (228, 128), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cim)
        cw = int(cd.textlength(txt, font=cf))
        cd.text(((228 - cw) // 2, 18), txt, fill=(255, 255, 255, 255), font=cf)
        blend_bgra(canvas, pil_to_bgra(cim), px, by + 34)

    sub_km = pil_to_bgra(render_khmer_png(
        "ក្បួនគ្រប់គ្រងលុយ ៥០/៣០/២០ នៅកម្ពុជា", font_size=44, max_width=790, hex_color="182822", align="center"
    ))
    blend_bgra(canvas, sub_km, bx + (bw - sub_km.shape[1]) // 2, by + 186)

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

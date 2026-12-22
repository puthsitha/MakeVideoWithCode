"""
Personal YouTube Season 2 — Topic 11 (SEASON 2 PREMIERE): High-CTR Coral-vs-Mint Dark Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: បង់រំលស់ 0% អន្ទាក់?! • បាត់ -$450/ខែ vs សល់ 100%!
Outputs (inside personal/youtube/season_2/topic11/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_audit_lab import (
    AMBER_FEE,
    CORAL_TRAP,
    H,
    MINT_SAFE,
    OUT_DIR,
    SKY_INFO,
    W,
    AuditStickman,
    blend_bgra,
    draw_audit_stickman,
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

    # Diagonal Deep Coral-Midnight (Left) vs Sleek Cobalt-Mint (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([56, 18, 34], dtype=np.float32)
    left_bot = np.array([22, 10, 20], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([15, 28, 52], dtype=np.float32)
    right_bot = np.array([16, 48, 52], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]

    g_left = np.clip(1.0 - np.hypot((xx - 375) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 0] += g_left * 38.0
    g_right = np.clip(1.0 - np.hypot((xx - 1545) / 480.0, (yy - 600) / 480.0), 0.0, 1.0) ** 2.0
    rgb[:, :, 1] += g_right * 24.0
    rgb[:, :, 2] += g_right * 18.0

    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    # Diagonal golden-amber divider
    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 14, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(AMBER_FEE), 6, cv2.LINE_AA)

    # Left character (rith shocked by -$450 bill)
    rith_bill = AuditStickman(
        name="បាត់ -$450/ខែ!", x=375, foot_y=848, scale=1.26, role="rith", default_pose="shocked_bill", facing=1
    )
    draw_audit_stickman(canvas, rith_bill, t=0.4, active_slot=0, speaking=False)

    # Right character (nita free with cash rule)
    nita_free = AuditStickman(
        name="សល់ 100%!", x=1545, foot_y=850, scale=1.28, role="nita", default_pose="celebrate_free", facing=-1
    )
    draw_audit_stickman(canvas, nita_free, t=0.4, active_slot=0, speaking=False)

    # Top-left & Top-right giant high-CTR headline banners
    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=CORAL_TRAP, border_rgb=(255, 241, 242), border_w=8, shadow_alpha=0.30,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "បង់រំលស់ 0%!", font_size=68, max_width=760, hex_color="0F172A", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=MINT_SAFE, border_rgb=(236, 253, 245), border_w=8, shadow_alpha=0.30,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "ទិញលុយសុទ្ធ!", font_size=68, max_width=760, hex_color="0F172A", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    # Center glowing S2 badge right on divider
    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr((15, 23, 42)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(AMBER_FEE), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(48, bold=True)
    vw = int(vd.textlength("S2", font=vf))
    vd.text(((140 - vw) // 2, 42), "S2", fill=(251, 191, 36, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    # Center-bottom Hero Pill Card
    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(30, 41, 59), border_rgb=SKY_INFO, border_w=8,
        shadow_alpha=0.45, glow_rgb=SKY_INFO, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=AMBER_FEE, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "ពិតជាចំណេញមែនឬ?!", font_size=56, max_width=bw - 110, hex_color="0F172A", align="center", shadow=0,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "បាត់ 45% ប្រាក់ខែ • ថ្លៃលាក់ 3 • ច្បាប់ ≤ 10%", font_size=28, max_width=bw - 40, hex_color="F8FAFC", align="center",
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

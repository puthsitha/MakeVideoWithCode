"""
Personal YouTube Season 2 — Topic 17: High-CTR Coral-vs-Emerald Vault Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: ប្រាក់ខែ $1,000 តែអត់លុយបម្រុង?! • $0 vs 6 ខែ!
Outputs (inside personal/youtube/season_2/topic17/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_vault_shield import (
    ALERT_CORAL,
    OUT_DIR,
    SHIELD_EMERALD,
    VAULT_GOLD,
    H,
    W,
    VaultStickman,
    blend_bgra,
    draw_rounded_box,
    draw_vault_stickman,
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
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([54, 24, 30], dtype=np.float32)
    left_bot = np.array([22, 10, 14], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([18, 46, 44], dtype=np.float32)
    right_bot = np.array([8, 24, 24], dtype=np.float32)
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
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(VAULT_GOLD), 6, cv2.LINE_AA)

    seth = VaultStickman(
        name="គ្មាន $0!", x=375, foot_y=848, scale=1.26, role="seth", default_pose="think_chin", facing=1
    )
    draw_vault_stickman(canvas, seth, t=0.4, active_slot=0, speaking=False)

    neary = VaultStickman(
        name="ខែល 6 ខែ!", x=1545, foot_y=850, scale=1.28, role="neary", default_pose="shield_up", facing=-1
    )
    draw_vault_stickman(canvas, neary, t=0.4, active_slot=0, speaking=False)

    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=ALERT_CORAL, border_rgb=(255, 241, 242), border_w=8, shadow_alpha=0.30,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "អត់បម្រុង ($0)", font_size=62, max_width=760, hex_color="0D1B20", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=SHIELD_EMERALD, border_rgb=(236, 253, 245), border_w=8, shadow_alpha=0.30,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "បម្រុង 6 ខែ ($3K)", font_size=60, max_width=760, hex_color="0D1B20", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr((13, 27, 32)), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(VAULT_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(250, 204, 21, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(28, 52, 60), border_rgb=VAULT_GOLD, border_w=8,
        shadow_alpha=0.45, glow_rgb=VAULT_GOLD, glow_strength=0.90,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=VAULT_GOLD, border_w=0, shadow_alpha=0.14)
    hero_top = pil_to_bgra(render_khmer_png(
        "នៅតែខ្លាចឈឺ?!", font_size=58, max_width=bw - 110, hex_color="0D1B20", align="center", shadow=0,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "កសាងមូលនិធិបម្រុង 6 ខែពី $0!", font_size=31, max_width=bw - 40, hex_color="F4F8F9", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 178)

    cv2.imwrite(str(THUMB_1080), canvas)
    thumb720 = cv2.resize(canvas, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(THUMB_720), thumb720)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size // 1024} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_thumbnail()

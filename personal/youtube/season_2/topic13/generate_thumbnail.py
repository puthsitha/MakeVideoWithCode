"""
Personal YouTube Season 2 — Topic 13: High-CTR Terracotta-vs-Sage Parchment Split Thumbnail (1920x1080 & 1280x720 < 2MB)
Subject: មិត្តភក្តិខ្ចីលុយ?! • ឲ្យខ្ចី vs បដិសេធ!
Outputs (inside personal/youtube/season_2/topic13/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_dialogue_table import (
    INK_DARK,
    OCHRE_GOLD,
    OUT_DIR,
    SAGE_OLIVE,
    TERRACOTTA,
    H,
    W,
    TableStickman,
    blend_bgra,
    draw_rounded_box,
    draw_table_stickman,
    load_font,
    pil_to_bgra,
    render_khmer_png,
    rgb_to_bgr,
)

THUMB_1080 = OUT_DIR / "thumbnail_1920x1080.png"
THUMB_720 = OUT_DIR / "thumbnail_1280x720.png"


def build_thumbnail() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Diagonal Warm Terracotta-Parchment (Left) vs Crisp Sage-Olive Parchment (Right) Split
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([248, 224, 214], dtype=np.float32)
    left_bot = np.array([232, 198, 186], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([224, 238, 226], dtype=np.float32)
    right_bot = np.array([202, 224, 206], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]
    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 16, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(OCHRE_GOLD), 7, cv2.LINE_AA)

    piseth_worry = TableStickman(
        name="បាត់ទាំងលុយ!", x=375, foot_y=848, scale=1.26, role="piseth", default_pose="phone_worry", facing=1
    )
    draw_table_stickman(canvas, piseth_worry, t=0.4, active_slot=0, speaking=False)

    neary_peace = TableStickman(
        name="រក្សាមិត្តភាព!", x=1545, foot_y=850, scale=1.28, role="neary", default_pose="celebrate_peace", facing=-1
    )
    draw_table_stickman(canvas, neary_peace, t=0.4, active_slot=0, speaking=False)

    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=TERRACOTTA, border_rgb=(252, 250, 246), border_w=8, shadow_alpha=0.22,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "ឲ្យខ្ចីព្រោះក្រែងចិត្ត", font_size=56, max_width=760, hex_color="FCFAF6", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=SAGE_OLIVE, border_rgb=(252, 250, 246), border_w=8, shadow_alpha=0.22,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "ព្រំដែន 3 ជំហាន", font_size=58, max_width=760, hex_color="FCFAF6", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(OCHRE_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 540, 692, 840, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(252, 250, 246), border_rgb=INK_DARK, border_w=7,
        shadow_alpha=0.28, glow_rgb=OCHRE_GOLD, glow_strength=0.60,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=OCHRE_GOLD, border_w=0, shadow_alpha=0.10)
    hero_top = pil_to_bgra(render_khmer_png(
        "មិត្តភក្តិខ្ចីលុយ?!", font_size=58, max_width=bw - 110, hex_color="FCFAF6", align="center", shadow=0,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "រក្សាទាំងលុយ & ទំនុកចិត្ត!", font_size=32, max_width=bw - 40, hex_color="2B251E", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 178)

    cv2.imwrite(str(THUMB_1080), canvas)
    thumb720 = cv2.resize(canvas, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(THUMB_720), thumb720)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size // 1024} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_thumbnail()

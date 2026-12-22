"""
Personal YouTube Season 2 — Topic 20 (FINALE): High-CTR Burgundy-vs-Gold Documentary Split Thumbnail
(1920x1080 & 1280x720 < 2MB)
Subject: អាយុ 20–30 ឆ្នាំ • រឿង 5 យ៉ាងស្ដាយក្រោយបំផុត!
Outputs (inside personal/youtube/season_2/topic20/output/):
  - thumbnail_1920x1080.png
  - thumbnail_1280x720.png
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw

from engine_golden_hour import (
    CYPRESS_EMERALD,
    DOC_BURGUNDY,
    INK_DARK,
    MIDNIGHT_NAVY,
    OUT_DIR,
    SUNSET_GOLD,
    H,
    W,
    DocStickman,
    blend_bgra,
    draw_doc_stickman,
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

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    split_x = W * 0.50 + (yy - H * 0.50) * (-0.13)
    t_x = np.clip((xx - (split_x - 36)) / 72.0, 0.0, 1.0)
    t_y = (yy / H)[..., None]

    left_top = np.array([248, 226, 226], dtype=np.float32)
    left_bot = np.array([232, 198, 200], dtype=np.float32)
    left_rgb = left_top * (1.0 - t_y) + left_bot * t_y

    right_top = np.array([252, 240, 212], dtype=np.float32)
    right_bot = np.array([238, 218, 178], dtype=np.float32)
    right_rgb = right_top * (1.0 - t_y) + right_bot * t_y

    rgb = left_rgb * (1.0 - t_x[..., None]) + right_rgb * t_x[..., None]
    canvas = cv2.cvtColor(np.clip(rgb, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)

    p_top = (int(W * 0.50 + (-H * 0.50) * (-0.13)), 0)
    p_bot = (int(W * 0.50 + (H * 0.50) * (-0.13)), H)
    cv2.line(canvas, p_top, p_bot, (255, 255, 255), 16, cv2.LINE_AA)
    cv2.line(canvas, p_top, p_bot, rgb_to_bgr(SUNSET_GOLD), 7, cv2.LINE_AA)

    visal = DocStickman(
        name="អាយុ 22 — ស្ទាក់ស្ទើរ", x=375, foot_y=848, scale=1.26, role="visal", default_pose="think_chin", facing=1
    )
    draw_doc_stickman(canvas, visal, t=0.4, active_slot=0, speaking=False)

    neary = DocStickman(
        name="អាយុ 32 — សេរីភាព!", x=1545, foot_y=850, scale=1.28, role="neary", default_pose="confident_up", facing=-1
    )
    draw_doc_stickman(canvas, neary, t=0.4, active_slot=0, speaking=False)

    draw_rounded_box(
        canvas, 76, 68, 792, 182, radius=28,
        fill_rgb=DOC_BURGUNDY, border_rgb=(255, 253, 248), border_w=8, shadow_alpha=0.22,
    )
    t_left = pil_to_bgra(render_khmer_png(
        "អាយុ 20–30 ស្ដាយ!", font_size=56, max_width=760, hex_color="FFFDF8", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_left, 76 + (792 - t_left.shape[1]) // 2, 68 + (182 - t_left.shape[0]) // 2)

    draw_rounded_box(
        canvas, 1052, 68, 792, 182, radius=28,
        fill_rgb=MIDNIGHT_NAVY, border_rgb=(255, 253, 248), border_w=8, shadow_alpha=0.22,
    )
    t_right = pil_to_bgra(render_khmer_png(
        "5 ជម្រើសប្តូរជីវិត!", font_size=56, max_width=760, hex_color="FFFDF8", align="center", shadow=0,
    ))
    blend_bgra(canvas, t_right, 1052 + (792 - t_right.shape[1]) // 2, 68 + (182 - t_right.shape[0]) // 2)

    cx, cy = W // 2, 160
    cv2.circle(canvas, (cx, cy), 68, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(INK_DARK), -1, cv2.LINE_AA)
    cv2.circle(canvas, (cx, cy), 60, rgb_to_bgr(SUNSET_GOLD), 6, cv2.LINE_AA)
    vs_im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vs_im)
    vf = load_font(50, bold=True)
    vw = int(vd.textlength("VS", font=vf))
    vd.text(((140 - vw) // 2, 40), "VS", fill=(252, 211, 77, 255), font=vf)
    blend_bgra(canvas, pil_to_bgra(vs_im), cx - 70, cy - 70)

    bx, by, bw, bh = 520, 692, 880, 308
    draw_rounded_box(
        canvas, bx, by, bw, bh, radius=32,
        fill_rgb=(255, 253, 248), border_rgb=INK_DARK, border_w=7,
        shadow_alpha=0.28, glow_rgb=SUNSET_GOLD, glow_strength=0.65,
    )
    draw_rounded_box(canvas, bx + 42, by + 30, bw - 84, 114, radius=22, fill_rgb=SUNSET_GOLD, border_w=0, shadow_alpha=0.10)
    hero_top = pil_to_bgra(render_khmer_png(
        "Season 2 Finale!", font_size=56, max_width=bw - 110, hex_color="FFFDF8", align="center", shadow=0,
    ))
    blend_bgra(canvas, hero_top, bx + (bw - hero_top.shape[1]) // 2, by + 30 + (114 - hero_top.shape[0]) // 2)

    hero_sub = pil_to_bgra(render_khmer_png(
        "ជំនាញ • លុយ • សុខភាព • មិត្តពិត • ក្លាហាន!", font_size=28, max_width=bw - 40, hex_color="1F2A44", align="center",
    ))
    blend_bgra(canvas, hero_sub, bx + (bw - hero_sub.shape[1]) // 2, by + 180)

    cv2.imwrite(str(THUMB_1080), canvas)
    thumb720 = cv2.resize(canvas, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(THUMB_720), thumb720)
    print(f"[THUMB] Saved {THUMB_1080} ({THUMB_1080.stat().st_size // 1024} KB)")
    print(f"[THUMB] Saved {THUMB_720} ({THUMB_720.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    build_thumbnail()

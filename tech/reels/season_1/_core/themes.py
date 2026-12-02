"""
Nine distinct visual themes & procedural 1080x1920 background + hero-motif painters
matching Tech YouTube Season 1 (Topics #2 through #10), adapted for vertical 9:16 Reels.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920


@dataclass(frozen=True)
class ReelTheme:
    key: str
    name: str
    is_dark: bool
    bg_hex: str
    card_bg: Tuple[int, int, int]          # RGB
    card_bg_done: Tuple[int, int, int]     # RGB
    card_border: Tuple[int, int, int]      # RGB
    accent: Tuple[int, int, int]           # Primary accent RGB
    accent_hex: str
    accent2: Tuple[int, int, int]          # Secondary accent RGB
    accent2_hex: str
    done_color: Tuple[int, int, int]       # Emerald/accent for checkbox/strikethrough RGB
    danger: Tuple[int, int, int]           # Crimson/warning RGB
    text_primary_hex: str
    text_secondary_hex: str
    text_muted_hex: str
    pill_bg: Tuple[int, int, int]
    pill_text_hex: str
    card_style: str                        # "glass", "ink", "vox", "comic", "whiteboard", "kraft", "doc", "diorama"
    bgm_style: str                         # BGM preset key
    bgm_bpm: float
    bgm_seed: int


THEMES: Dict[str, ReelTheme] = {
    "topic2": ReelTheme(
        key="topic2",
        name="Typography Lab (Dark Slate + Neon Cyan)",
        is_dark=True,
        bg_hex="#0B1220",
        card_bg=(20, 30, 50),
        card_bg_done=(16, 24, 38),
        card_border=(52, 74, 112),
        accent=(34, 211, 238),
        accent_hex="#22D3EE",
        accent2=(251, 191, 36),
        accent2_hex="#FBBF24",
        done_color=(52, 211, 153),
        danger=(248, 113, 113),
        text_primary_hex="#F8FAFC",
        text_secondary_hex="#CBD5E1",
        text_muted_hex="#94A3B8",
        pill_bg=(16, 48, 66),
        pill_text_hex="#67E8F9",
        card_style="glass",
        bgm_style="cyber_lofi",
        bgm_bpm=104.0,
        bgm_seed=202,
    ),
    "topic3": ReelTheme(
        key="topic3",
        name="Performance Profiler (Carbon + Amber-Crimson)",
        is_dark=True,
        bg_hex="#111318",
        card_bg=(26, 30, 39),
        card_bg_done=(20, 23, 30),
        card_border=(64, 72, 90),
        accent=(249, 115, 22),
        accent_hex="#F97316",
        accent2=(56, 189, 248),
        accent2_hex="#38BDF8",
        done_color=(34, 197, 94),
        danger=(239, 68, 68),
        text_primary_hex="#F9FAFB",
        text_secondary_hex="#D1D5DB",
        text_muted_hex="#9CA3AF",
        pill_bg=(56, 28, 14),
        pill_text_hex="#FDBA74",
        card_style="glass",
        bgm_style="tech_pulse",
        bgm_bpm=112.0,
        bgm_seed=303,
    ),
    "topic4": ReelTheme(
        key="topic4",
        name="Under The Hood (Cream Dot-Grid + Organic Ink)",
        is_dark=False,
        bg_hex="#FAF6EE",
        card_bg=(255, 253, 247),
        card_bg_done=(242, 237, 226),
        card_border=(30, 36, 48),
        accent=(37, 99, 235),
        accent_hex="#2563EB",
        accent2=(234, 88, 12),
        accent2_hex="#EA580C",
        done_color=(22, 163, 74),
        danger=(220, 38, 38),
        text_primary_hex="#1E2430",
        text_secondary_hex="#3E495C",
        text_muted_hex="#64748B",
        pill_bg=(224, 236, 255),
        pill_text_hex="#1D4ED8",
        card_style="ink",
        bgm_style="acoustic_groove",
        bgm_bpm=106.0,
        bgm_seed=404,
    ),
    "topic5": ReelTheme(
        key="topic5",
        name="Vox Cut-Paper Editorial (Archival Paper + Yellow Highlighter)",
        is_dark=False,
        bg_hex="#F2EFE9",
        card_bg=(255, 255, 255),
        card_bg_done=(238, 234, 226),
        card_border=(20, 22, 25),
        accent=(217, 43, 43),
        accent_hex="#D92B2B",
        accent2=(234, 179, 8),
        accent2_hex="#CA8A04",
        done_color=(21, 128, 61),
        danger=(217, 43, 43),
        text_primary_hex="#141619",
        text_secondary_hex="#374151",
        text_muted_hex="#6B7280",
        pill_bg=(255, 242, 0),
        pill_text_hex="#141619",
        card_style="vox",
        bgm_style="editorial_jazz",
        bgm_bpm=102.0,
        bgm_seed=505,
    ),
    "topic6": ReelTheme(
        key="topic6",
        name="Pop-Art Meme Comic (Halftone + Neo-Brutalist Hard Shadow)",
        is_dark=False,
        bg_hex="#FFF7D6",
        card_bg=(255, 255, 255),
        card_bg_done=(245, 241, 225),
        card_border=(18, 18, 22),
        accent=(124, 58, 237),
        accent_hex="#7C3AED",
        accent2=(236, 72, 153),
        accent2_hex="#EC4899",
        done_color=(16, 185, 129),
        danger=(239, 68, 68),
        text_primary_hex="#121216",
        text_secondary_hex="#312E40",
        text_muted_hex="#5B5770",
        pill_bg=(250, 204, 21),
        pill_text_hex="#121216",
        card_style="comic",
        bgm_style="indie_pop",
        bgm_bpm=118.0,
        bgm_seed=606,
    ),
    "topic7": ReelTheme(
        key="topic7",
        name="Dry-Erase Whiteboard Studio (Crisp White + Marker Sketch)",
        is_dark=False,
        bg_hex="#FCFDFD",
        card_bg=(255, 255, 255),
        card_bg_done=(241, 245, 249),
        card_border=(30, 41, 59),
        accent=(14, 165, 233),
        accent_hex="#0284C7",
        accent2=(245, 158, 11),
        accent2_hex="#D97706",
        done_color=(16, 185, 129),
        danger=(225, 29, 72),
        text_primary_hex="#0F172A",
        text_secondary_hex="#334155",
        text_muted_hex="#64748B",
        pill_bg=(224, 242, 254),
        pill_text_hex="#0369A1",
        card_style="whiteboard",
        bgm_style="acoustic_groove",
        bgm_bpm=110.0,
        bgm_seed=707,
    ),
    "topic8": ReelTheme(
        key="topic8",
        name="Kraft Sketchbook Stickman Explainer (Warm Kraft + Crimson Ink)",
        is_dark=False,
        bg_hex="#EFE5D1",
        card_bg=(252, 247, 237),
        card_bg_done=(232, 221, 200),
        card_border=(43, 35, 29),
        accent=(209, 52, 56),
        accent_hex="#D13438",
        accent2=(37, 99, 235),
        accent2_hex="#2563EB",
        done_color=(21, 128, 61),
        danger=(185, 28, 28),
        text_primary_hex="#261E18",
        text_secondary_hex="#4A3D33",
        text_muted_hex="#736355",
        pill_bg=(43, 35, 29),
        pill_text_hex="#FDE68A",
        card_style="kraft",
        bgm_style="indie_pop",
        bgm_bpm=116.0,
        bgm_seed=808,
    ),
    "topic9": ReelTheme(
        key="topic9",
        name="Modern Stickman Documentary (Midnight Obsidian + Emerald)",
        is_dark=True,
        bg_hex="#0B1117",
        card_bg=(17, 26, 36),
        card_bg_done=(13, 20, 28),
        card_border=(42, 66, 84),
        accent=(16, 185, 129),
        accent_hex="#10B981",
        accent2=(56, 189, 248),
        accent2_hex="#38BDF8",
        done_color=(52, 211, 153),
        danger=(244, 63, 94),
        text_primary_hex="#F1F5F9",
        text_secondary_hex="#CBD5E1",
        text_muted_hex="#94A3B8",
        pill_bg=(11, 46, 38),
        pill_text_hex="#6EE7B7",
        card_style="doc",
        bgm_style="cyber_lofi",
        bgm_bpm=106.0,
        bgm_seed=909,
    ),
    "topic10": ReelTheme(
        key="topic10",
        name="3D Mannequin Diorama (Velvet Plum-Indigo + Violet-Gold)",
        is_dark=True,
        bg_hex="#140F24",
        card_bg=(30, 23, 52),
        card_bg_done=(22, 17, 39),
        card_border=(78, 62, 126),
        accent=(168, 85, 247),
        accent_hex="#C084FC",
        accent2=(251, 191, 36),
        accent2_hex="#FBBF24",
        done_color=(52, 211, 153),
        danger=(244, 63, 94),
        text_primary_hex="#FAF5FF",
        text_secondary_hex="#DDD6FE",
        text_muted_hex="#A78BFA",
        pill_bg=(48, 28, 86),
        pill_text_hex="#E9D5FF",
        card_style="diorama",
        bgm_style="mystery_synth",
        bgm_bpm=108.0,
        bgm_seed=1010,
    ),
}


def build_background(theme: ReelTheme) -> np.ndarray:
    """Build a rich, distinct 1080x1920 RGB uint8 static background plate for the given theme."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = xx / float(W)
    ny = yy / float(H)

    if theme.key == "topic2":
        # Dark slate blueprint gradient + cyan radial halo + fine pixel grid
        r = 10.0 + 10.0 * (1.0 - ny) + 14.0 * np.exp(-((nx - 0.5) ** 2 / 0.28 + (ny - 0.20) ** 2 / 0.14))
        g = 17.0 + 18.0 * (1.0 - ny) + 46.0 * np.exp(-((nx - 0.5) ** 2 / 0.28 + (ny - 0.20) ** 2 / 0.14))
        b = 32.0 + 26.0 * (1.0 - ny) + 64.0 * np.exp(-((nx - 0.5) ** 2 / 0.28 + (ny - 0.20) ** 2 / 0.14))
        bg = np.stack([r, g, b], axis=-1)
        grid = ((yy.astype(np.int32) % 60 == 0) | (xx.astype(np.int32) % 60 == 0))
        bg[grid] += np.array([6.0, 14.0, 22.0], dtype=np.float32)

    elif theme.key == "topic3":
        # Carbon profiler studio + amber/crimson heat glow + diagonal micro-stripes
        r = 16.0 + 36.0 * np.exp(-((nx - 0.82) ** 2 / 0.30 + (ny - 0.18) ** 2 / 0.16)) + 16.0 * np.exp(-((nx - 0.18) ** 2 / 0.30 + (ny - 0.82) ** 2 / 0.18))
        g = 18.0 + 16.0 * np.exp(-((nx - 0.82) ** 2 / 0.30 + (ny - 0.18) ** 2 / 0.16)) + 20.0 * np.exp(-((nx - 0.18) ** 2 / 0.30 + (ny - 0.82) ** 2 / 0.18))
        b = 24.0 + 8.0 * np.exp(-((nx - 0.82) ** 2 / 0.30 + (ny - 0.18) ** 2 / 0.16)) + 34.0 * np.exp(-((nx - 0.18) ** 2 / 0.30 + (ny - 0.82) ** 2 / 0.18))
        bg = np.stack([r, g, b], axis=-1)
        stripes = (((xx.astype(np.int32) + yy.astype(np.int32)) % 44) < 2)
        bg[stripes] += np.array([5.0, 5.0, 7.0], dtype=np.float32)

    elif theme.key == "topic4":
        # Warm cream engineering dot-grid paper (#FAF6EE)
        r = 250.0 - 8.0 * ny + 4.0 * np.sin(nx * math.pi)
        g = 246.0 - 10.0 * ny + 3.0 * np.sin(nx * math.pi)
        b = 238.0 - 12.0 * ny
        bg = np.stack([r, g, b], axis=-1)
        dots = ((yy.astype(np.int32) % 36 < 3) & (xx.astype(np.int32) % 36 < 3))
        bg[dots] = np.array([204.0, 196.0, 182.0], dtype=np.float32)

    elif theme.key == "topic5":
        # Vox archival paper (#F2EFE9) with editorial column hairlines & warm vignette
        rng = np.random.default_rng(505)
        grain = rng.normal(0.0, 2.2, (H, W, 1)).astype(np.float32)
        r = 243.0 - 9.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        g = 239.0 - 9.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        b = 233.0 - 10.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        bg = np.stack([r, g, b], axis=-1) + grain
        for col_x in (84, 516, 948):
            bg[:, col_x : col_x + 2] = np.array([214.0, 208.0, 198.0], dtype=np.float32)
        # Subtle Vox yellow top accent bar
        bg[0:14, :] = np.array([255.0, 242.0, 0.0], dtype=np.float32)

    elif theme.key == "topic6":
        # Pop-art sunny comic cream + subtle Ben-Day halftone dots
        r = 255.0 - 6.0 * ny
        g = 246.0 - 16.0 * ny
        b = 212.0 - 22.0 * ny
        bg = np.stack([r, g, b], axis=-1)
        cy = (yy % 28) - 14.0
        cx = (xx % 28) - 14.0
        dot_mask = (cx * cx + cy * cy) < 11.0
        bg[dot_mask] -= np.array([8.0, 12.0, 24.0], dtype=np.float32)

    elif theme.key == "topic7":
        # Crisp dry-erase studio whiteboard (#FCFDFD) with subtle overhead gloss & faint tray edge
        gloss = 6.0 * np.exp(-((nx - 0.35) ** 2 / 0.25 + (ny - 0.15) ** 2 / 0.10))
        r = 250.0 + gloss - 6.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        g = 252.0 + gloss - 4.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        b = 254.0 + gloss - 3.0 * ((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
        bg = np.stack([r, g, b], axis=-1)
        # Soft dry-erase faint frame border
        bg[18:22, 18:W - 18] = np.array([218.0, 226.0, 234.0], dtype=np.float32)
        bg[H - 22:H - 18, 18:W - 18] = np.array([218.0, 226.0, 234.0], dtype=np.float32)

    elif theme.key == "topic8":
        # Warm sunlit kraft sketchbook (#EFE5D1) + paper fibers + subtle sketchbook margin line
        rng = np.random.default_rng(808)
        grain = rng.normal(0.0, 3.2, (H, W, 1)).astype(np.float32)
        r = 241.0 - 12.0 * ny + 7.0 * np.exp(-((nx - 0.25) ** 2 / 0.35 + (ny - 0.2) ** 2 / 0.2))
        g = 231.0 - 14.0 * ny + 6.0 * np.exp(-((nx - 0.25) ** 2 / 0.35 + (ny - 0.2) ** 2 / 0.2))
        b = 210.0 - 16.0 * ny + 4.0 * np.exp(-((nx - 0.25) ** 2 / 0.35 + (ny - 0.2) ** 2 / 0.2))
        bg = np.stack([r, g, b], axis=-1) + grain
        bg[:, 56:59] = np.array([218.0, 174.0, 162.0], dtype=np.float32)

    elif theme.key == "topic9":
        # Midnight Obsidian-Emerald Tech Documentary Studio + studio floor horizon
        r = 10.0 + 8.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.22) ** 2 / 0.16))
        g = 17.0 + 38.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.22) ** 2 / 0.16)) + 16.0 * np.exp(-((nx - 0.2) ** 2 / 0.25 + (ny - 0.85) ** 2 / 0.18))
        b = 24.0 + 30.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.22) ** 2 / 0.16)) + 26.0 * np.exp(-((nx - 0.2) ** 2 / 0.25 + (ny - 0.85) ** 2 / 0.18))
        bg = np.stack([r, g, b], axis=-1)
        grid = ((yy.astype(np.int32) % 72 == 0) | (xx.astype(np.int32) % 72 == 0))
        bg[grid] += np.array([4.0, 11.0, 12.0], dtype=np.float32)

    else:
        # topic10: Velvet Plum-Indigo 3D Perspective Studio Diorama
        r = 22.0 + 34.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.18) ** 2 / 0.16)) + 18.0 * np.exp(-((nx - 0.8) ** 2 / 0.28 + (ny - 0.78) ** 2 / 0.18))
        g = 15.0 + 18.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.18) ** 2 / 0.16)) + 10.0 * np.exp(-((nx - 0.8) ** 2 / 0.28 + (ny - 0.78) ** 2 / 0.18))
        b = 42.0 + 58.0 * np.exp(-((nx - 0.5) ** 2 / 0.32 + (ny - 0.18) ** 2 / 0.16)) + 34.0 * np.exp(-((nx - 0.8) ** 2 / 0.28 + (ny - 0.78) ** 2 / 0.18))
        bg = np.stack([r, g, b], axis=-1)
        # Subtle 3D perspective studio floor rays near bottom
        floor_mask = yy > 1480
        bg[floor_mask] -= np.array([6.0, 5.0, 12.0], dtype=np.float32)

    out = np.clip(bg, 0, 255).astype(np.uint8)

    # Add subtle perspective lines for topic10 diorama
    if theme.key == "topic10":
        cv2.line(out, (0, 1480), (W, 1480), (76, 58, 122), 2, cv2.LINE_AA)
        for dx in (-420, -210, 0, 210, 420):
            cv2.line(out, (W // 2 + dx // 2, 1480), (W // 2 + dx * 2, H), (52, 40, 88), 1, cv2.LINE_AA)

    return out


def draw_stickman_badge(
    img: Image.Image,
    cx: int,
    cy: int,
    scale: float,
    color: Tuple[int, int, int],
    t: float,
    pose: str = "point",
    style: str = "sketch",
) -> None:
    """Draw a sleek animated stickman or 3D porcelain mannequin inside a hero/scene zone."""
    draw = ImageDraw.Draw(img)
    bob = math.sin(t * 3.6) * 4.5 * scale
    arm_wave = math.sin(t * 4.8) * 14.0 * scale

    head_r = int(20 * scale)
    hx = int(cx)
    hy = int(cy - 44 * scale + bob)

    if style == "mannequin3d":
        # Glossy 3D porcelain/obsidian articulated mannequin
        body_col = color
        hi_col = tuple(min(255, c + 65) for c in body_col)
        # Torso capsule
        draw.rounded_rectangle(
            [hx - int(18 * scale), hy + head_r + int(6 * scale), hx + int(18 * scale), hy + head_r + int(62 * scale)],
            radius=int(14 * scale),
            fill=body_col,
        )
        # Specular highlight on torso
        draw.rounded_rectangle(
            [hx - int(11 * scale), hy + head_r + int(12 * scale), hx - int(3 * scale), hy + head_r + int(48 * scale)],
            radius=int(4 * scale),
            fill=hi_col,
        )
        # Head sphere + specular dot
        draw.ellipse([hx - head_r, hy - head_r, hx + head_r, hy + head_r], fill=body_col)
        draw.ellipse(
            [hx - int(head_r * 0.55), hy - int(head_r * 0.58), hx - int(head_r * 0.10), hy - int(head_r * 0.14)],
            fill=hi_col,
        )
        # Arms
        lw = max(4, int(10 * scale))
        sh_y = hy + head_r + int(16 * scale)
        if pose == "think":
            draw.line([(hx - int(16 * scale), sh_y), (hx - int(36 * scale), sh_y + int(24 * scale)), (hx - int(12 * scale), hy + int(8 * scale))], fill=body_col, width=lw, joint="curve")
            draw.line([(hx + int(16 * scale), sh_y), (hx + int(42 * scale), sh_y + int(12 * scale) - int(arm_wave * 0.5))], fill=body_col, width=lw)
        else:
            draw.line([(hx - int(16 * scale), sh_y), (hx - int(42 * scale), sh_y + int(26 * scale))], fill=body_col, width=lw)
            draw.line([(hx + int(16 * scale), sh_y), (hx + int(48 * scale), sh_y - int(10 * scale) + int(arm_wave * 0.6))], fill=body_col, width=lw)
        # Legs
        hip_y = hy + head_r + int(58 * scale)
        draw.line([(hx - int(8 * scale), hip_y), (hx - int(16 * scale), hip_y + int(44 * scale))], fill=body_col, width=lw)
        draw.line([(hx + int(8 * scale), hip_y), (hx + int(16 * scale), hip_y + int(44 * scale))], fill=body_col, width=lw)
        return

    # Crisp articulated stickman (sketch / documentary)
    lw = max(3, int(6 * scale))
    fill_head = None if style == "sketch" else tuple(max(0, c - 170) for c in color)
    draw.ellipse([hx - head_r, hy - head_r, hx + head_r, hy + head_r], fill=fill_head, outline=color, width=lw)
    neck_y = hy + head_r
    hip_y = neck_y + int(48 * scale)
    draw.line([(hx, neck_y), (hx, hip_y)], fill=color, width=lw)

    sh_y = neck_y + int(12 * scale)
    if pose == "shock":
        draw.line([(hx, sh_y), (hx - int(34 * scale), sh_y - int(22 * scale) + int(arm_wave * 0.4))], fill=color, width=lw)
        draw.line([(hx, sh_y), (hx + int(34 * scale), sh_y - int(22 * scale) - int(arm_wave * 0.4))], fill=color, width=lw)
    elif pose == "celebrate":
        draw.line([(hx, sh_y), (hx - int(36 * scale), sh_y - int(28 * scale) - int(arm_wave * 0.5))], fill=color, width=lw)
        draw.line([(hx, sh_y), (hx + int(36 * scale), sh_y - int(28 * scale) + int(arm_wave * 0.5))], fill=color, width=lw)
    else:
        draw.line([(hx, sh_y), (hx - int(32 * scale), sh_y + int(22 * scale))], fill=color, width=lw)
        draw.line([(hx, sh_y), (hx + int(42 * scale), sh_y - int(8 * scale) + int(arm_wave * 0.6))], fill=color, width=lw)

    draw.line([(hx, hip_y), (hx - int(20 * scale), hip_y + int(42 * scale))], fill=color, width=lw)
    draw.line([(hx, hip_y), (hx + int(20 * scale), hip_y + int(42 * scale))], fill=color, width=lw)

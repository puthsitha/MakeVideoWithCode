"""
Ten distinct visual themes & animated 1080x1920 vertical background painters
matching Tech YouTube Season 2 (`topic11` through `topic20`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import cv2
import numpy as np

W, H = 1080, 1920
_LOW_NX: Optional[np.ndarray] = None
_LOW_NY: Optional[np.ndarray] = None


@dataclass(frozen=True)
class ReelTheme:
    key: str
    name: str
    is_dark: bool
    bg_hex: str
    card_bg: Tuple[int, int, int]
    card_bg_done: Tuple[int, int, int]
    card_border: Tuple[int, int, int]
    accent: Tuple[int, int, int]
    accent_hex: str
    accent2: Tuple[int, int, int]
    accent2_hex: str
    done_color: Tuple[int, int, int]
    danger: Tuple[int, int, int]
    text_primary_hex: str
    text_secondary_hex: str
    text_muted_hex: str
    pill_bg: Tuple[int, int, int]
    pill_text_hex: str
    card_style: str  # "crime", "chalk", "noir", "papercut", "clay", "xray", "editorial", "map25d", "comic", "archival"
    bgm_style: str   # "crime_pulse", "chalk_lofi", "cyber_synth", "bright_pop", "archival_piano"
    bgm_bpm: float
    bgm_seed: int


THEMES: Dict[str, ReelTheme] = {
    "topic11": ReelTheme(
        key="topic11",
        name="Crime-Board Forensics (Dark Corkboard + Crimson Yarn)",
        is_dark=True,
        bg_hex="#18120E",
        card_bg=(34, 24, 19),
        card_bg_done=(24, 18, 14),
        card_border=(88, 62, 46),
        accent=(239, 68, 68),
        accent_hex="#EF4444",
        accent2=(245, 158, 11),
        accent2_hex="#F59E0B",
        done_color=(52, 211, 153),
        danger=(239, 68, 68),
        text_primary_hex="#FAF3E8",
        text_secondary_hex="#DFCBB8",
        text_muted_hex="#A8907A",
        pill_bg=(56, 20, 18),
        pill_text_hex="#FCA5A5",
        card_style="crime",
        bgm_style="crime_pulse",
        bgm_bpm=108.0,
        bgm_seed=1111,
    ),
    "topic12": ReelTheme(
        key="topic12",
        name="Classic Dark-Green Chalkboard (Slate Board + Pastel Chalk)",
        is_dark=True,
        bg_hex="#0F211B",
        card_bg=(20, 42, 34),
        card_bg_done=(14, 30, 24),
        card_border=(56, 98, 82),
        accent=(251, 191, 36),
        accent_hex="#FBBF24",
        accent2=(103, 232, 249),
        accent2_hex="#67E8F9",
        done_color=(74, 222, 128),
        danger=(248, 113, 113),
        text_primary_hex="#F7FAFC",
        text_secondary_hex="#D1FAE5",
        text_muted_hex="#86EFAC",
        pill_bg=(16, 48, 36),
        pill_text_hex="#FDE68A",
        card_style="chalk",
        bgm_style="chalk_lofi",
        bgm_bpm=98.0,
        bgm_seed=1212,
    ),
    "topic13": ReelTheme(
        key="topic13",
        name="Cyber-Noir Thriller (Obsidian Terminal + Neon Crimson)",
        is_dark=True,
        bg_hex="#090A0F",
        card_bg=(18, 20, 30),
        card_bg_done=(12, 14, 22),
        card_border=(56, 36, 52),
        accent=(244, 63, 94),
        accent_hex="#F43F5E",
        accent2=(34, 211, 238),
        accent2_hex="#22D3EE",
        done_color=(52, 211, 153),
        danger=(244, 63, 94),
        text_primary_hex="#F8FAFC",
        text_secondary_hex="#CBD5E1",
        text_muted_hex="#94A3B8",
        pill_bg=(48, 12, 24),
        pill_text_hex="#FDA4AF",
        card_style="noir",
        bgm_style="cyber_synth",
        bgm_bpm=118.0,
        bgm_seed=1313,
    ),
    "topic14": ReelTheme(
        key="topic14",
        name="3D Paper-Cut Craft Shadowbox (Layered Pastel Cardstock)",
        is_dark=False,
        bg_hex="#FDF4EA",
        card_bg=(255, 251, 245),
        card_bg_done=(245, 234, 220),
        card_border=(190, 148, 120),
        accent=(234, 88, 12),
        accent_hex="#EA580C",
        accent2=(13, 148, 136),
        accent2_hex="#0D9488",
        done_color=(13, 148, 136),
        danger=(220, 38, 38),
        text_primary_hex="#1F1916",
        text_secondary_hex="#4A3F38",
        text_muted_hex="#786A60",
        pill_bg=(255, 232, 214),
        pill_text_hex="#C2410C",
        card_style="papercut",
        bgm_style="bright_pop",
        bgm_bpm=112.0,
        bgm_seed=1414,
    ),
    "topic15": ReelTheme(
        key="topic15",
        name="3D Claymation Studio (Soft Sculpted Pastel Blocks)",
        is_dark=False,
        bg_hex="#EEF5FA",
        card_bg=(252, 253, 255),
        card_bg_done=(232, 241, 248),
        card_border=(148, 176, 204),
        accent=(79, 70, 229),
        accent_hex="#4F46E5",
        accent2=(236, 72, 153),
        accent2_hex="#EC4899",
        done_color=(16, 185, 129),
        danger=(239, 68, 68),
        text_primary_hex="#161C2C",
        text_secondary_hex="#3A4762",
        text_muted_hex="#64748B",
        pill_bg=(224, 231, 255),
        pill_text_hex="#4338CA",
        card_style="clay",
        bgm_style="bright_pop",
        bgm_bpm=114.0,
        bgm_seed=1515,
    ),
    "topic16": ReelTheme(
        key="topic16",
        name="3D X-Ray Cutaway Lab (Clinical Titanium-Blue Studio)",
        is_dark=True,
        bg_hex="#091524",
        card_bg=(16, 32, 52),
        card_bg_done=(12, 22, 38),
        card_border=(44, 92, 136),
        accent=(56, 189, 248),
        accent_hex="#38BDF8",
        accent2=(52, 211, 153),
        accent2_hex="#34D399",
        done_color=(52, 211, 153),
        danger=(244, 63, 94),
        text_primary_hex="#F0F9FF",
        text_secondary_hex="#BAE6FD",
        text_muted_hex="#7DD3FC",
        pill_bg=(12, 46, 76),
        pill_text_hex="#7DD3FC",
        card_style="xray",
        bgm_style="cyber_synth",
        bgm_bpm=120.0,
        bgm_seed=1616,
    ),
    "topic17": ReelTheme(
        key="topic17",
        name="Editorial Broadcast Telemetry (Ivory + Forest Green)",
        is_dark=False,
        bg_hex="#F7F4EC",
        card_bg=(255, 253, 248),
        card_bg_done=(240, 236, 224),
        card_border=(22, 101, 52),
        accent=(21, 128, 61),
        accent_hex="#15803D",
        accent2=(202, 138, 4),
        accent2_hex="#CA8A04",
        done_color=(21, 128, 61),
        danger=(220, 38, 38),
        text_primary_hex="#142218",
        text_secondary_hex="#364A3D",
        text_muted_hex="#5F7164",
        pill_bg=(220, 252, 231),
        pill_text_hex="#166534",
        card_style="editorial",
        bgm_style="chalk_lofi",
        bgm_bpm=110.0,
        bgm_seed=1717,
    ),
    "topic18": ReelTheme(
        key="topic18",
        name="2.5D Phnom Penh Map Parallax (Twilight Indigo + Neon Mint)",
        is_dark=True,
        bg_hex="#081224",
        card_bg=(14, 24, 42),
        card_bg_done=(10, 18, 32),
        card_border=(44, 68, 102),
        accent=(16, 212, 146),
        accent_hex="#34D399",
        accent2=(244, 63, 128),
        accent2_hex="#FB7185",
        done_color=(16, 212, 146),
        danger=(244, 63, 128),
        text_primary_hex="#F8FAFC",
        text_secondary_hex="#CBD5E1",
        text_muted_hex="#94A3B8",
        pill_bg=(10, 52, 54),
        pill_text_hex="#6EE7B7",
        card_style="map25d",
        bgm_style="cyber_synth",
        bgm_bpm=120.0,
        bgm_seed=1818,
    ),
    "topic19": ReelTheme(
        key="topic19",
        name="Hand-Inked True-Story Comic (Warm Sepia Sketchbook)",
        is_dark=False,
        bg_hex="#F2E8D6",
        card_bg=(252, 248, 238),
        card_bg_done=(240, 231, 212),
        card_border=(164, 148, 128),
        accent=(214, 38, 56),
        accent_hex="#D62638",
        accent2=(13, 122, 110),
        accent2_hex="#0D7A6E",
        done_color=(13, 122, 110),
        danger=(214, 38, 56),
        text_primary_hex="#1A1614",
        text_secondary_hex="#473F37",
        text_muted_hex="#6E6256",
        pill_bg=(26, 22, 20),
        pill_text_hex="#FFFFFF",
        card_style="comic",
        bgm_style="bright_pop",
        bgm_bpm=112.0,
        bgm_seed=1919,
    ),
    "topic20": ReelTheme(
        key="topic20",
        name="35mm Archival Prestige Documentary (Warm Charcoal + Gold)",
        is_dark=True,
        bg_hex="#16120E",
        card_bg=(28, 22, 18),
        card_bg_done=(20, 16, 13),
        card_border=(88, 72, 54),
        accent=(229, 169, 60),
        accent_hex="#E5A93C",
        accent2=(76, 195, 147),
        accent2_hex="#4CC393",
        done_color=(76, 195, 147),
        danger=(224, 109, 59),
        text_primary_hex="#FAF5EB",
        text_secondary_hex="#D6CBB8",
        text_muted_hex="#A89882",
        pill_bg=(44, 32, 16),
        pill_text_hex="#FDE68A",
        card_style="archival",
        bgm_style="archival_piano",
        bgm_bpm=88.0,
        bgm_seed=2020,
    ),
}


def render_animated_bg(theme: ReelTheme, global_t: float) -> np.ndarray:
    """Fast drifting gradient + style texture background at 1080x1920."""
    global _LOW_NX, _LOW_NY
    bw, bh = W // 4, H // 4
    if _LOW_NX is None or _LOW_NY is None:
        yy_l, xx_l = np.mgrid[0:bh, 0:bw].astype(np.float32)
        _LOW_NX = xx_l / float(bw)
        _LOW_NY = yy_l / float(bh)
    nx, ny = _LOW_NX, _LOW_NY

    p1 = global_t * 0.34
    p2 = global_t * 0.27
    c1x = 0.26 + 0.16 * math.sin(p1)
    c1y = 0.24 + 0.12 * math.cos(p1 * 0.85)
    c2x = 0.76 + 0.14 * math.cos(p2)
    c2y = 0.72 + 0.14 * math.sin(p2 * 0.90)
    h1 = np.exp(-((nx - c1x) ** 2 / 0.26 + (ny - c1y) ** 2 / 0.24))
    h2 = np.exp(-((nx - c2x) ** 2 / 0.26 + (ny - c2y) ** 2 / 0.24))

    hex_c = theme.bg_hex.lstrip("#")
    br0, bg0, bb0 = int(hex_c[0:2], 16), int(hex_c[2:4], 16), int(hex_c[4:6], 16)
    a1 = theme.accent
    a2 = theme.accent2
    if theme.is_dark:
        r = br0 + h1 * (a1[0] * 0.18) + h2 * (a2[0] * 0.14)
        g = bg0 + h1 * (a1[1] * 0.18) + h2 * (a2[1] * 0.14)
        b = bb0 + h1 * (a1[2] * 0.18) + h2 * (a2[2] * 0.14)
    else:
        r = br0 - h1 * 8.0 + h2 * 6.0
        g = bg0 - h1 * 8.0 + h2 * 5.0
        b = bb0 - h1 * 10.0 + h2 * 4.0

    low_rgb = np.clip(np.stack([r, g, b], axis=-1), 0, 255).astype(np.uint8)
    out = cv2.resize(low_rgb, (W, H), interpolation=cv2.INTER_LINEAR)

    # Distinct subtle visual signature per episode style
    if theme.card_style in ("chalk", "xray", "map25d"):
        dx = int((global_t * 10.0) % 72)
        dy = int((global_t * 6.0) % 72)
        step_col = np.array([6, 12, 16], dtype=np.uint8)
        out[dy::72, :] = cv2.add(out[dy::72, :], np.broadcast_to(step_col, out[dy::72, :].shape))
        out[:, dx::72] = cv2.add(out[:, dx::72], np.broadcast_to(step_col, out[:, dx::72].shape))
    elif theme.card_style == "crime":
        cv2.line(out, (36, 180), (W - 36, 420), (96, 26, 26), 1, cv2.LINE_AA)
        cv2.line(out, (W - 36, 1480), (42, 1740), (96, 26, 26), 1, cv2.LINE_AA)
    elif theme.card_style == "noir":
        out[::8, :] = (out[::8, :].astype(np.float32) * 0.92).astype(np.uint8)
    elif theme.card_style == "comic":
        for ry in range(96, H - 80, 72):
            cv2.line(out, (28, ry), (W - 28, ry), (214, 200, 180), 1)
        cv2.line(out, (62, 24), (62, H - 24), (218, 144, 144), 2)
    elif theme.card_style == "archival":
        scroll_y = int((global_t * 24.0) % 64)
        cv2.rectangle(out, (0, 0), (34, H), (14, 11, 9), -1)
        cv2.rectangle(out, (W - 34, 0), (W, H), (14, 11, 9), -1)
        for sy in range(-64 + scroll_y, H, 64):
            cv2.rectangle(out, (8, sy + 12), (24, sy + 40), (54, 42, 30), -1)
            cv2.rectangle(out, (W - 24, sy + 12), (W - 8, sy + 40), (54, 42, 30), -1)

    return out


def build_background(theme: ReelTheme) -> np.ndarray:
    """Static frame at t=1.8s (used for thumbnails)."""
    return render_animated_bg(theme, 1.8)

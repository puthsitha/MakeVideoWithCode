"""
YouTube Topic 6 — Pop-Art Meme & Expressive Cartoon Comedy Engine (100% Voice-Synced!)
Skills applied from `video-skill-links.txt`:
  - `templates.memes.com/skills/memes-video-director/SKILL.md`
  - `Matteoikarieth96/cartoon-shorts-skill`
Features:
  - Bright comic-pop backdrop (#FFFDF0) with Ben-Day halftone dots & cached 30fps speed!
  - Bold Neo-Brutalist Comic Panels (4px ink border + solid 9px comic hard shadow!)
  - Multi-point jagged Comic Starburst Stickers ('NO WAY!', '$0 FREE!', 'GALAXY BRAIN!')
  - LIVE TALKING CARTOON AVATARS (`kid_boy` with coder cap & `kid_girl` with headphones):
      Automatically bounce & animate mouth in 1:1 sync with whichever kid voice is speaking!
  - 100% VOICE-SYNCED ACTIVE FOCUS (`focus_timeline` from timings.json):
      Active rounded glow, scale-up zoom, comic starbursts, and pointer stay LOCKED on Item 1
      until the exact millisecond voice begins Item 2!
  - Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom text!
"""

from __future__ import annotations

import hashlib
import math
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
FPS = 30
SR = 48000

SAFE_X0, SAFE_X1 = 160, 1760
SAFE_Y0, SAFE_Y1 = 96, 984
SAFE_W = SAFE_X1 - SAFE_X0
SAFE_H = SAFE_Y1 - SAFE_Y0

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
LOGOS_DIR = ROOT_DIR / "assets/logos"
TEXT_CACHE_DIR = OUT_DIR / "text_cache"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

# Vibrant Pop-Art Meme & Cartoon Palette (RGB)
COMIC_BG = (255, 253, 240)       # #FFFDF0 playful comic cream
INK = (17, 24, 39)               # #111827 bold comic ink
MUTED = (75, 85, 99)             # #4B5563
POP_YELLOW = (255, 222, 33)      # #FFDE21 comic yellow
POP_YELLOW_TINT = (254, 249, 195)
POP_PINK = (236, 72, 153)        # #EC4899 hot meme magenta
POP_PINK_TINT = (253, 242, 248)
POP_CYAN = (6, 182, 212)         # #06B6D4 electric cyan
POP_CYAN_TINT = (236, 254, 255)
POP_BLUE = (37, 99, 235)         # #2563EB comic hero blue
POP_BLUE_TINT = (239, 246, 255)
POP_ORANGE = (249, 115, 22)      # #F97316 energetic orange
POP_ORANGE_TINT = (255, 247, 237)
POP_GREEN = (22, 163, 74)        # #16A34A money green
POP_GREEN_TINT = (240, 253, 244)
POP_RED = (239, 68, 68)          # #EF4444 panic red
POP_RED_TINT = (254, 242, 242)
POP_PURPLE = (139, 92, 246)      # #8B5CF6 galaxy brain violet
POP_PURPLE_TINT = (245, 243, 255)
CARD_WHITE = (255, 255, 255)

_LOGO_CACHE: Dict[Tuple[str, int], np.ndarray] = {}
_AVATAR_CACHE: Dict[Tuple[str, str, bool], np.ndarray] = {}


def ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1 = 1.65  # Extra bouncy cartoon spring!
    c3 = c1 + 1.0
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def load_font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["/System/Library/Fonts/SFNSMono.ttf", "/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"]
        if mono
        else (
            ["/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Avenir Next.ttc"]
            if bold
            else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]
        )
    )
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size, index=1 if (bold and p.endswith(".ttc")) else 0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def render_khmer_png(
    text: str,
    font_size: int = 40,
    max_width: int = 1320,
    hex_color: str = "111827",
    align: str = "left",
    shadow: int = 0,
    font_name: str = "Battambang-Bold",
    stroke_width: float = 0.0,
    stroke_hex: str = "000000",
) -> Image.Image:
    TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"meme|{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_png = TEXT_CACHE_DIR / f"km_{key}.png"
    if not out_png.exists():
        subprocess.check_call(
            [
                str(KHMER_FLEX_BIN), text, str(font_size), str(max_width), hex_color, str(out_png),
                align, str(shadow), font_name, str(stroke_width), stroke_hex,
            ],
            stdout=subprocess.DEVNULL,
        )
    return Image.open(out_png).convert("RGBA")


def pil_to_bgra(im: Image.Image) -> np.ndarray:
    rgba = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)


def load_logo_bgra(name: str, size: int) -> np.ndarray:
    key = (name, size)
    if key not in _LOGO_CACHE:
        p = LOGOS_DIR / f"{name}.png"
        im = Image.open(p).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
        _LOGO_CACHE[key] = pil_to_bgra(im)
    return _LOGO_CACHE[key]


def rotate_bgra(src: np.ndarray, angle_deg: float) -> np.ndarray:
    if abs(angle_deg % 360.0) < 0.2:
        return src
    h, w = src.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle_deg, 1.0)
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def paste_emoji(im: Image.Image, emoji: str, x: int, y: int, size: int = 44) -> None:
    em = render_khmer_png(emoji, font_size=size, max_width=size * 3, hex_color="111827", align="center", shadow=0)
    im.alpha_composite(em, (int(x - em.width // 2), int(y - em.height // 2)))


# ───────────────────────── NEO-BRUTALIST COMIC CARDS & BURSTS ─────────────────────────
def draw_comic_card(
    w: int,
    h: int,
    border_col: Tuple[int, int, int] = INK,
    fill: Tuple[int, int, int] = CARD_WHITE,
    shadow_col: Tuple[int, int, int] = INK,
    radius: int = 24,
    border_w: int = 4,
    shadow_offset: int = 9,
) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Pop-Art Neo-Brutalist comic panel with solid offset shadow & bold 4px ink border!"""
    im = Image.new("RGBA", (w + shadow_offset, h + shadow_offset), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (shadow_offset, shadow_offset, w + shadow_offset - 1, h + shadow_offset - 1),
        radius=radius,
        fill=shadow_col + (255,),
    )
    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=radius,
        fill=fill + (255,),
        outline=border_col + (255,),
        width=border_w,
    )
    return im, d


def draw_comic_burst(
    text: str,
    bg_rgb: Tuple[int, int, int] = POP_YELLOW,
    txt_rgb: Tuple[int, int, int] = INK,
    size: int = 164,
    font_size: int = 24,
    angle_deg: float = -8.0,
) -> Image.Image:
    """Multi-point jagged comic-book starburst sticker ('POW!', '$0 FREE!', 'NO WAY!')."""
    im = Image.new("RGBA", (size + 14, size + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = (size + 14) // 2, (size + 14) // 2
    pts = []
    n_spikes = 14
    r_out = size * 0.48
    r_in = size * 0.35
    for i in range(n_spikes * 2):
        ang = (i / (n_spikes * 2)) * 2 * math.pi
        rad = r_out if i % 2 == 0 else r_in
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    sh_pts = [(px + 6, py + 6) for px, py in pts]
    d.polygon(sh_pts, fill=INK + (255,))
    d.polygon(pts, fill=bg_rgb + (255,), outline=INK + (255,))
    d.line(pts + [pts[0]], fill=INK + (255,), width=4, joint="curve")

    f = load_font(font_size, bold=True)
    lines = text.split("\n")
    tot_h = len(lines) * (font_size + 4)
    y0 = cy - tot_h // 2 - 2
    for li, ln in enumerate(lines):
        tw = int(d.textlength(ln, font=f))
        d.text((cx - tw // 2, y0 + li * (font_size + 4)), ln, font=f, fill=txt_rgb + (255,))
    return im.rotate(angle_deg, expand=True, resample=Image.Resampling.BICUBIC)


# ───────────────────────── EXPRESSIVE CARTOON KID-CODER AVATARS ─────────────────────────
def get_kid_avatar_bgra(who: str, mood: str, mouth_open: bool) -> np.ndarray:
    """
    Draw cute, expressive Pop-Art cartoon avatars for `kid_boy` (coder cap) & `kid_girl` (headphones & glasses)!
    Rendered once per (who, mood, mouth_open) and cached at 184x184 RGBA -> zero runtime overhead!
    """
    key = (who, mood, mouth_open)
    if key in _AVATAR_CACHE:
        return _AVATAR_CACHE[key]

    S = 176
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Sticker circle backing with hard black ink shadow
    bg_col = POP_BLUE_TINT if who == "boy" else POP_PINK_TINT
    ring_col = POP_BLUE if who == "boy" else POP_PINK
    d.ellipse((14, 14, S - 4, S - 4), fill=INK + (255,))
    d.ellipse((6, 6, S - 12, S - 12), fill=bg_col + (255,), outline=INK + (255,), width=5)
    d.ellipse((12, 12, S - 18, S - 18), outline=ring_col + (255,), width=4)

    cx, cy = (S - 6) // 2, (S - 6) // 2 + 8

    # Shoulders / hoodie
    hoodie = POP_BLUE if who == "boy" else POP_PINK
    d.pieslice((cx - 48, cy + 28, cx + 48, cy + 96), 180, 360, fill=hoodie + (255,), outline=INK + (255,), width=4)

    # Girl ponytail behind head
    if who == "girl":
        d.ellipse((cx + 28, cy - 28, cx + 64, cy + 14), fill=(55, 36, 28, 255), outline=INK + (255,), width=4)

    # Head circle
    skin = (255, 224, 189)
    d.ellipse((cx - 40, cy - 42, cx + 40, cy + 36), fill=skin + (255,), outline=INK + (255,), width=4)

    # Hair / Cap / Headphones
    if who == "boy":
        # Cool backwards coder cap!
        d.pieslice((cx - 42, cy - 52, cx + 42, cy + 8), 180, 360, fill=POP_ORANGE + (255,), outline=INK + (255,), width=4)
        d.rounded_rectangle((cx + 20, cy - 26, cx + 56, cy - 12), radius=6, fill=POP_ORANGE + (255,), outline=INK + (255,), width=4)
        # Front hair tuft
        d.polygon([(cx - 20, cy - 22), (cx - 8, cy - 10), (cx + 4, cy - 22)], fill=(35, 28, 26, 255))
    else:
        # Bangs + cute headphones
        d.pieslice((cx - 42, cy - 46, cx + 42, cy + 6), 185, 355, fill=(55, 36, 28, 255), outline=INK + (255,), width=4)
        # Headphone band & earcups
        d.arc((cx - 48, cy - 54, cx + 48, cy + 26), 185, 355, fill=POP_PURPLE + (255,), width=7)
        d.rounded_rectangle((cx - 52, cy - 14, cx - 36, cy + 16), radius=7, fill=POP_PURPLE + (255,), outline=INK + (255,), width=3)
        d.rounded_rectangle((cx + 36, cy - 14, cx + 52, cy + 16), radius=7, fill=POP_PURPLE + (255,), outline=INK + (255,), width=3)

    # Eyes by mood!
    if mood == "shocked":
        for ex in (cx - 16, cx + 16):
            d.ellipse((ex - 9, cy - 12, ex + 9, cy + 6), fill=(255, 255, 255, 255), outline=INK + (255,), width=3)
            d.ellipse((ex - 3, cy - 6, ex + 3, cy), fill=INK + (255,))
        # Sweat drop!
        d.polygon([(cx + 30, cy - 24), (cx + 24, cy - 10), (cx + 36, cy - 10)], fill=POP_CYAN + (255,))
    elif mood == "rich":
        # Deal-with-it Meme Sunglasses!
        d.rounded_rectangle((cx - 32, cy - 13, cx - 4, cy + 5), radius=5, fill=INK + (255,))
        d.rounded_rectangle((cx + 4, cy - 13, cx + 32, cy + 5), radius=5, fill=INK + (255,))
        d.line((cx - 4, cy - 5, cx + 4, cy - 5), fill=INK + (255,), width=4)
        d.line((cx - 26, cy - 8, cx - 18, cy - 2), fill=(255, 255, 255, 220), width=3)
        d.line((cx + 10, cy - 8, cx + 18, cy - 2), fill=(255, 255, 255, 220), width=3)
    else:
        for ex in (cx - 15, cx + 15):
            d.ellipse((ex - 5, cy - 10, ex + 5, cy + 2), fill=INK + (255,))
            d.ellipse((ex - 3, cy - 9, ex, cy - 6), fill=(255, 255, 255, 255))
        if who == "girl":
            # Cute round smart coder glasses
            d.ellipse((cx - 27, cy - 16, cx - 3, cy + 8), outline=INK + (255,), width=3)
            d.ellipse((cx + 3, cy - 16, cx + 27, cy + 8), outline=INK + (255,), width=3)
            d.line((cx - 3, cy - 4, cx + 3, cy - 4), fill=INK + (255,), width=3)

    # Blush cheeks
    d.ellipse((cx - 32, cy + 4, cx - 20, cy + 12), fill=(255, 165, 175, 190))
    d.ellipse((cx + 20, cy + 4, cx + 32, cy + 12), fill=(255, 165, 175, 190))

    # Animated Talking Mouth!
    if mouth_open:
        if mood == "shocked":
            d.ellipse((cx - 10, cy + 10, cx + 10, cy + 28), fill=(185, 28, 28, 255), outline=INK + (255,), width=3)
        else:
            d.chord((cx - 14, cy + 8, cx + 14, cy + 28), 0, 180, fill=(220, 60, 80, 255), outline=INK + (255,), width=3)
    else:
        if mood == "shocked":
            d.arc((cx - 10, cy + 14, cx + 10, cy + 26), 190, 350, fill=INK + (255,), width=3)
        else:
            d.arc((cx - 12, cy + 8, cx + 12, cy + 24), 15, 165, fill=INK + (255,), width=3)

    # Name tag badge at bottom of avatar sticker
    lbl = "DEV BOY" if who == "boy" else "DEV GIRL"
    f_tag = load_font(15, bold=True)
    tw = int(d.textlength(lbl, font=f_tag)) + 18
    bx0 = (S - 6 - tw) // 2
    d.rounded_rectangle((bx0, S - 36, bx0 + tw, S - 10), radius=10, fill=ring_col + (255,), outline=INK + (255,), width=3)
    d.text((bx0 + 9, S - 32), lbl, font=f_tag, fill=(255, 255, 255, 255))

    arr = pil_to_bgra(im)
    _AVATAR_CACHE[key] = arr
    return arr


def build_pointer_sprite() -> np.ndarray:
    im = Image.new("RGBA", (64, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(8, 6), (8, 52), (20, 41), (28, 58), (36, 54), (28, 37), (44, 37)]
    sh = [(px + 4, py + 5) for px, py in poly]
    d.polygon(sh, fill=INK + (110,))
    d.polygon(poly, fill=INK + (255,))
    inner = [(12, 14), (12, 44), (21, 36), (29, 52), (32, 50), (24, 34), (37, 34)]
    d.polygon(inner, fill=POP_YELLOW + (255,))
    return pil_to_bgra(im)


POINTER_SPRITE = build_pointer_sprite()


# ───────────────────────── DATA STRUCTURES ─────────────────────────
@dataclass
class MotionLayer:
    img_bgra: np.ndarray
    x: int
    y: int
    delay: float = 0.0
    dur: float = 0.40
    anim: str = "pop_spring"
    slide_dist: int = 40
    float_amp: float = 0.0
    float_speed: float = 1.8
    float_phase: float = 0.0
    focus_slot: int = -1
    glow_rgb: Tuple[int, int, int] = POP_BLUE
    pointer_anchor: Tuple[float, float] = (0.80, 0.56)
    caret_color_bgr: Tuple[int, int, int] = (33, 222, 255)
    border_radius: int = 24
    content_pad_br: int = 9
    rotate_speed: float = 0.0
    wobble_deg: float = 0.0
    inner_logo: Optional[Tuple[str, int, int, int, str]] = None
    reveal_on_focus: bool = False


@dataclass
class MemeScene:
    accent_rgb: Tuple[int, int, int]
    layers: List[MotionLayer] = field(default_factory=list)
    boy_mood: str = "happy"     # happy, shocked, rich
    girl_mood: str = "smart"    # smart, shocked, rich
    show_avatars: bool = True
    pan_dir: int = 1


# ───────────────────────── REUSABLE POP-COMIC BUILDERS ─────────────────────────
def make_meme_header(
    badge_text: str,
    badge_col: Tuple[int, int, int],
    khmer_title: str,
    en_subtitle: str = "",
) -> List[MotionLayer]:
    """Header leaves top-right X=[1540..1760] open so our Talking Kid Avatar sits cleanly inside Safe Area!"""
    out: List[MotionLayer] = []
    b_im = render_khmer_png(badge_text, 20, 900, "FFFFFF", "left", 0, "Battambang-Bold")
    bb = b_im.getbbox()
    if bb:
        b_im = b_im.crop(bb)
    bw, bh = b_im.width + 38, 44
    pill = Image.new("RGBA", (bw + 6, bh + 6), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((5, 5, bw + 4, bh + 4), radius=14, fill=INK + (255,))
    pd.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=14, fill=badge_col + (255,), outline=INK + (255,), width=3)
    pill.alpha_composite(b_im, (19, (bh - b_im.height) // 2))
    out.append(MotionLayer(pil_to_bgra(pill), SAFE_X0, SAFE_Y0, delay=0.0, dur=0.34, anim="pop_spring", content_pad_br=6))

    # Headline constrained to max_width=1330 so it NEVER collides with the talking Kid Avatar at top-right!
    km = render_khmer_png(khmer_title, font_size=40, max_width=1330, hex_color="111827", align="left", shadow=0, font_name="Battambang-Bold")
    out.append(
        MotionLayer(
            pil_to_bgra(km), SAFE_X0 - 16, SAFE_Y0 + 46,
            delay=0.08, dur=0.72, anim="typewriter",
            caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]), content_pad_br=0,
        )
    )

    if en_subtitle:
        fs = load_font(22, bold=True)
        tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        sw = min(1330, int(tmp.textlength(en_subtitle, font=fs)) + 24)
        sub_im = Image.new("RGBA", (sw, 36), (0, 0, 0, 0))
        ImageDraw.Draw(sub_im).text((2, 4), en_subtitle, font=fs, fill=MUTED + (255,))
        out.append(
            MotionLayer(
                pil_to_bgra(sub_im), SAFE_X0, SAFE_Y0 + 132,
                delay=0.28, dur=0.58, anim="typewriter",
                caret_color_bgr=(badge_col[2], badge_col[1], badge_col[0]), content_pad_br=0,
            )
        )
    return out


def make_floating_logo(name: str, x: int, y: int, size: int = 62, delay: float = 0.20, spin: bool = False, phase: float = 0.0) -> MotionLayer:
    return MotionLayer(
        img_bgra=load_logo_bgra(name, size),
        x=x, y=y, delay=delay, dur=0.42, anim="pop_spring",
        float_amp=5.0, float_speed=2.4, float_phase=phase,
        rotate_speed=46.0 if spin else 0.0,
        wobble_deg=0.0 if spin else 8.0,
        content_pad_br=0,
    )


# ───────────────────────── FAST 30FPS POP-ART COMIC HALFTONE BACKDROP ─────────────────────────
class ComicPopBackground:
    """Bright pop-art halftone comic backdrop (#FFFDF0) with cached per-accent corner washes (~30fps!)."""
    def __init__(self) -> None:
        self.base_bgr = np.full((H, W, 3), (240, 253, 255), dtype=np.uint8)
        self.qh, self.qw = H // 4, W // 4
        self.qy = np.linspace(0.0, 1.0, self.qh, dtype=np.float32)[:, None]
        self.qx = np.linspace(0.0, 1.0, self.qw, dtype=np.float32)[None, :]
        self._cache: Dict[Tuple[int, int, int], np.ndarray] = {}

    def _get_base(self, accent_rgb: Tuple[int, int, int]) -> np.ndarray:
        if accent_rgb not in self._cache:
            # Vibrant pop-art corner bursts (Comic Yellow top-left + Accent bottom-right)
            g1 = np.exp(-(((self.qx - 0.12) * 1.45) ** 2 + (self.qy - 0.14) ** 2) * 4.2) * 0.14
            g2 = np.exp(-(((self.qx - 0.88) * 1.45) ** 2 + (self.qy - 0.86) ** 2) * 4.2) * 0.12
            g1_f = cv2.resize(g1, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            g2_f = cv2.resize(g2, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
            yel_bgr = np.array([33, 222, 255], dtype=np.float32)
            acc_bgr = np.array([accent_rgb[2], accent_rgb[1], accent_rgb[0]], dtype=np.float32)
            out = np.clip(self.base_bgr.astype(np.float32) * (1.0 - g1_f - g2_f) + yel_bgr * g1_f + acc_bgr * g2_f, 0, 255).astype(np.uint8)
            self._cache[accent_rgb] = out
        return self._cache[accent_rgb]

    def render_frame(self, t: float, accent_rgb: Tuple[int, int, int], cam_x: float = 0.0) -> np.ndarray:
        frame = self._get_base(accent_rgb).copy()
        # Playful drifting Ben-Day comic halftone dots (38px grid)
        step = 38
        ox = int((-cam_x - t * 14.0)) % step
        oy = int((-t * 8.0)) % step
        dot_bgr = (182, 208, 222)
        for dy in (0, 1, 2):
            for dx in (0, 1, 2):
                frame[oy + dy :: step, ox + dx :: step] = dot_bgr
        return frame


# ───────────────────────── ROUNDED ACTIVE GLOW + VOICE-SYNCED CUE ENGINE ─────────────────────────
def rounded_rect_polyline(x0: float, y0: float, x1: float, y1: float, radius: float, arc_steps: int = 10) -> np.ndarray:
    r = max(2.0, min(radius, (x1 - x0) * 0.48, (y1 - y0) * 0.48))
    pts: List[Tuple[float, float]] = []
    corners = [
        (x1 - r, y0 + r, -math.pi / 2.0, 0.0),
        (x1 - r, y1 - r, 0.0, math.pi / 2.0),
        (x0 + r, y1 - r, math.pi / 2.0, math.pi),
        (x0 + r, y0 + r, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for k in range(arc_steps + 1):
            ang = a0 + (a1 - a0) * (k / arc_steps)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return np.asarray(pts, dtype=np.float32)


def draw_rounded_active_highlight(
    frame_bgr: np.ndarray,
    rect: Tuple[int, int, int, int],
    glow_rgb: Tuple[int, int, int],
    strength: float,
    t: float,
    border_radius: int = 24,
) -> None:
    if strength <= 0.04:
        return
    x0, y0, x1, y1 = rect
    x0, y0 = max(6, x0), max(6, y0)
    x1, y1 = min(W - 6, x1), min(H - 6, y1)
    if x1 - x0 < 30 or y1 - y0 < 30:
        return

    b, g, r_c = glow_rgb[2], glow_rgb[1], glow_rgb[0]
    pulse = 0.78 + 0.22 * math.sin(t * 5.6)
    a = min(1.0, strength * pulse)
    rad = float(max(4, border_radius))

    pad = 16
    gx0, gy0, gx1, gy1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    roi = frame_bgr[gy0:gy1, gx0:gx1]
    mask_l = np.zeros((gy1 - gy0, gx1 - gx0), dtype=np.float32)
    rx0, ry0, rx1, ry1 = float(x0 - gx0), float(y0 - gy0), float(x1 - gx0), float(y1 - gy0)
    poly_loc = rounded_rect_polyline(rx0 - 2, ry0 - 2, rx1 + 2, ry1 + 2, rad + 2, arc_steps=10).astype(np.int32)
    cv2.polylines(mask_l, [poly_loc], isClosed=True, color=1.0, thickness=10, lineType=cv2.LINE_AA)
    mask_l = cv2.GaussianBlur(mask_l, (17, 17), 0) * (0.62 * a)
    col_arr = np.array([b, g, r_c], dtype=np.float32)
    frame_bgr[gy0:gy1, gx0:gx1] = np.clip(
        roi.astype(np.float32) * (1.0 - mask_l[:, :, None]) + col_arr * mask_l[:, :, None],
        0, 255,
    ).astype(np.uint8)

    full_poly = rounded_rect_polyline(float(x0), float(y0), float(x1), float(y1), rad, arc_steps=12)
    cv2.polylines(frame_bgr, [full_poly.astype(np.int32)], isClosed=True, color=(b, g, r_c), thickness=5, lineType=cv2.LINE_AA)

    closed = np.vstack([full_poly, full_poly[:1]])
    diffs = np.diff(closed, axis=0)
    seg_lens = np.hypot(diffs[:, 0], diffs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    perim = float(cum[-1])
    if perim < 20.0:
        return
    head = (t * 600.0) % perim

    def pt_at(d: float) -> Tuple[int, int]:
        d = d % perim
        idx = max(0, min(int(np.searchsorted(cum, d, side="right")) - 1, len(seg_lens) - 1))
        sl = float(seg_lens[idx])
        frac = (d - float(cum[idx])) / sl if sl > 1e-5 else 0.0
        return (int(round(float(closed[idx, 0] + diffs[idx, 0] * frac))), int(round(float(closed[idx, 1] + diffs[idx, 1] * frac))))

    steps = 16
    tail_len = min(140.0, perim * 0.22)
    for si in range(steps):
        frac = 1.0 - si / steps
        p_a = pt_at(head - si * (tail_len / steps))
        p_b = pt_at(head - (si + 1) * (tail_len / steps))
        col = (
            min(255, int(b + (255 - b) * (frac ** 2))),
            min(255, int(g + (255 - g) * (frac ** 2))),
            min(255, int(r_c + (255 - r_c) * (frac ** 2))),
        )
        cv2.line(frame_bgr, p_a, p_b, col, max(2, int(round(5 * frac * a))), cv2.LINE_AA)


def blit_bgra(
    dst_bgr: np.ndarray,
    src_bgra: np.ndarray,
    x0: int,
    y0: int,
    opacity: float = 1.0,
    clip_right_px: Optional[int] = None,
    scale: float = 1.0,
) -> Tuple[int, int, int, int]:
    oh, ow = src_bgra.shape[:2]
    if opacity <= 0.01 or scale <= 0.05:
        return (x0, y0, x0 + ow, y0 + oh)

    if abs(scale - 1.0) > 0.004:
        nw, nh = max(2, int(round(ow * scale))), max(2, int(round(oh * scale)))
        src = cv2.resize(src_bgra, (nw, nh), interpolation=cv2.INTER_LINEAR)
        x0 = x0 + (ow - nw) // 2
        y0 = y0 + (oh - nh) // 2
    else:
        src = src_bgra

    rect = (x0, y0, x0 + src.shape[1], y0 + src.shape[0])
    if clip_right_px is not None:
        if clip_right_px <= 1:
            return rect
        src = src[:, : min(src.shape[1], clip_right_px)]

    sh, sw = src.shape[:2]
    fx0, fy0 = max(0, x0), max(0, y0)
    fx1, fy1 = min(W, x0 + sw), min(H, y0 + sh)
    if fx1 <= fx0 or fy1 <= fy0:
        return rect
    sx0, sy0 = fx0 - x0, fy0 - y0
    sx1, sy1 = sx0 + (fx1 - fx0), sy0 + (fy1 - fy0)

    patch = src[sy0:sy1, sx0:sx1]
    alpha = patch[:, :, 3:4].astype(np.float32) * (opacity / 255.0)
    dst = dst_bgr[fy0:fy1, fx0:fx1].astype(np.float32)
    dst_bgr[fy0:fy1, fx0:fx1] = np.clip(patch[:, :, :3].astype(np.float32) * alpha + dst * (1.0 - alpha), 0, 255).astype(np.uint8)
    return rect


def eval_voice_cue_state(focus_timeline: List[Dict], local_t: float) -> Tuple[int, int, float, str, Dict[int, float]]:
    """Returns (cur_slot, prev_slot, slot_elapsed, cur_voice, first_active_map) locked 1:1 to audio cues!"""
    if not focus_timeline:
        return -1, -1, 0.0, "boy", {}
    first_active: Dict[int, float] = {}
    for entry in focus_timeline:
        s = int(entry["focus_slot"])
        if s >= 0 and s not in first_active:
            first_active[s] = float(entry["local_start"])
    ci = 0
    for idx, entry in enumerate(focus_timeline):
        if local_t >= float(entry["local_start"]):
            ci = idx
        else:
            break
    cur_entry = focus_timeline[ci]
    cur_slot = int(cur_entry["focus_slot"])
    prev_slot = int(focus_timeline[ci - 1]["focus_slot"]) if ci > 0 else -1
    slot_elapsed = max(0.0, local_t - float(cur_entry["local_start"]))
    cur_voice = str(cur_entry.get("voice", "boy"))
    return cur_slot, prev_slot, slot_elapsed, cur_voice, first_active


def compute_voice_focus_strength(slot: int, cur_slot: int, prev_slot: int, slot_elapsed: float) -> float:
    if slot < 0:
        return 0.0
    ramp = 0.26
    if slot == cur_slot:
        return ease_out_cubic(min(1.0, slot_elapsed / ramp))
    if slot == prev_slot and prev_slot != cur_slot and slot_elapsed < ramp:
        return 1.0 - ease_out_cubic(slot_elapsed / ramp)
    return 0.0


def draw_cue_pointer(
    frame_bgr: np.ndarray,
    anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
    cur_slot: int,
    prev_slot: int,
    slot_elapsed: float,
    local_t: float,
    exit_progress: float,
) -> None:
    if not anchors or cur_slot not in anchors or exit_progress > 0.15 or local_t < 0.20:
        return
    tx, ty, glow_rgb = anchors[cur_slot]
    if prev_slot >= 0 and prev_slot in anchors and prev_slot != cur_slot:
        sx, sy, _ = anchors[prev_slot]
        travel_dur = 0.42
    else:
        sx, sy = SAFE_X1 - 70, SAFE_Y1 - 50
        travel_dur = 0.46
    u = min(1.0, slot_elapsed / travel_dur)
    e = ease_in_out_cubic(u)
    arc = math.sin(e * math.pi) * (-40.0 if (cur_slot % 2 == 0) else 34.0)
    px = int(round(sx + (tx - sx) * e))
    py = int(round(sy + (ty - sy) * e + arc))

    click_t = slot_elapsed - travel_dur
    ptr_scale = 1.0
    if 0.0 <= click_t <= 0.24:
        ptr_scale = 1.0 - 0.20 * math.sin((click_t / 0.24) * math.pi)
    if 0.0 <= click_t <= 0.68:
        ru = click_t / 0.68
        rad1 = int(10 + 50 * ease_out_cubic(ru))
        rad2 = int(4 + 30 * ease_out_cubic(max(0.0, (click_t - 0.08) / 0.60)))
        alpha_r = max(0.0, 1.0 - ru)
        col_bgr = (glow_rgb[2], glow_rgb[1], glow_rgb[0])
        overlay = frame_bgr.copy()
        cv2.circle(overlay, (tx, ty), rad1, col_bgr, 4, cv2.LINE_AA)
        if rad2 > 6:
            cv2.circle(overlay, (tx, ty), rad2, (39, 24, 17), 2, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.80 * alpha_r, frame_bgr, 1.0 - 0.80 * alpha_r, 0.0, dst=frame_bgr)
    if u >= 1.0:
        px += int(round(math.sin(local_t * 2.8) * 3.0))
        py += int(round(math.cos(local_t * 2.2) * 3.0))
    op = min(1.0, (local_t - 0.20) / 0.20) * (1.0 - exit_progress * 4.0)
    blit_bgra(frame_bgr, POINTER_SPRITE, px - 8, py - 6, opacity=max(0.0, op), scale=ptr_scale)


def draw_meme_scene(
    frame_bgr: np.ndarray,
    scene: MemeScene,
    focus_timeline: List[Dict],
    local_t: float,
    global_t: float,
    exit_progress: float = 0.0,
    enter_pan_dx: int = 0,
) -> None:
    exit_dx = int(-exit_progress * 260.0 * scene.pan_dir) + enter_pan_dx
    exit_op = max(0.0, 1.0 - exit_progress * 1.15)
    if exit_op <= 0.01:
        return

    cur_slot, prev_slot, slot_elapsed, cur_voice, first_active = eval_voice_cue_state(focus_timeline, local_t)
    distinct_slots = {ly.focus_slot for ly in scene.layers if ly.focus_slot >= 0 and not ly.reveal_on_focus}
    n_slots = len(distinct_slots)

    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]] = {}
    active_queue: List[Tuple[MotionLayer, float, float]] = []
    overlay_queue: List[Tuple[MotionLayer, float, float]] = []

    for ly in scene.layers:
        eff_delay = first_active.get(ly.focus_slot, ly.delay) if (ly.reveal_on_focus and ly.focus_slot >= 0) else ly.delay
        if local_t < eff_delay:
            continue
        fs = compute_voice_focus_strength(ly.focus_slot, cur_slot, prev_slot, slot_elapsed)
        if ly.reveal_on_focus or ly.rotate_speed != 0.0 or ly.wobble_deg != 0.0:
            overlay_queue.append((ly, eff_delay, fs))
            continue
        if fs > 0.25 and exit_progress == 0.0:
            active_queue.append((ly, eff_delay, fs))
            continue
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    for ly, eff_delay, fs in active_queue:
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    for ly, eff_delay, fs in overlay_queue:
        _render_layer(frame_bgr, ly, eff_delay, n_slots, fs, local_t, global_t, exit_dx, exit_op, pointer_anchors)

    # LIVE TALKING CARTOON KID AVATAR in top-right Safe Area (bounces & animates mouth with active speaker!)
    if scene.show_avatars and exit_progress < 0.35:
        mood = scene.boy_mood if cur_voice == "boy" else scene.girl_mood
        mouth_open = (int(global_t * 7.5) % 2 == 0)
        av = get_kid_avatar_bgra(cur_voice, mood, mouth_open)
        bounce_y = int(round(abs(math.sin(global_t * 6.5)) * -10.0))
        pop_sc = 0.92 + 0.08 * ease_out_back(min(1.0, slot_elapsed / 0.30))
        blit_bgra(frame_bgr, av, SAFE_X1 - 182 + exit_dx, SAFE_Y0 - 6 + bounce_y, opacity=exit_op, scale=pop_sc)

    draw_cue_pointer(frame_bgr, pointer_anchors, cur_slot, prev_slot, slot_elapsed, local_t, exit_progress)


def _render_layer(
    frame_bgr: np.ndarray,
    ly: MotionLayer,
    eff_delay: float,
    n_slots: int,
    f_str: float,
    local_t: float,
    global_t: float,
    exit_dx: int,
    exit_op: float,
    pointer_anchors: Dict[int, Tuple[int, int, Tuple[int, int, int]]],
) -> None:
    u = min(1.0, (local_t - eff_delay) / max(0.01, ly.dur))
    dx, dy, sc_f, op = 0, 0, 1.0, exit_op
    clip_w: Optional[int] = None
    draw_caret = False

    if ly.anim == "slide_up":
        e = ease_out_cubic(u)
        dy = int(round((1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "slide_left":
        e = ease_out_cubic(u)
        dx = int(round(-(1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "slide_right":
        e = ease_out_cubic(u)
        dx = int(round((1.0 - e) * ly.slide_dist))
        op *= min(1.0, u * 2.2)
    elif ly.anim == "pop_spring":
        e = ease_out_back(u)
        sc_f = 0.78 + 0.22 * e
        dy = int(round((1.0 - min(1.0, u)) * 16))
        op *= min(1.0, u * 3.0)
    elif ly.anim == "typewriter":
        e = ease_out_cubic(u)
        steps = 26
        quant = min(1.0, math.floor(e * steps + 0.4) / steps) if u < 0.96 else 1.0
        clip_w = max(4, int(round(ly.img_bgra.shape[1] * quant)))
        op *= min(1.0, u * 4.0)
        if local_t - eff_delay < ly.dur + 0.65:
            draw_caret = (u < 0.98) or (int(global_t * 5.5) % 2 == 0)
    else:
        op *= ease_out_cubic(u)

    if ly.focus_slot >= 0 and not ly.reveal_on_focus and n_slots > 1 and u >= 0.85:
        sc_f *= (0.985 + 0.058 * f_str)
        op *= (0.84 + 0.16 * f_str)
    elif ly.focus_slot >= 0 and not ly.reveal_on_focus and n_slots == 1 and u >= 0.85:
        sc_f *= (1.0 + 0.032 * f_str)

    if ly.float_amp > 0.0 and u >= 0.85:
        settle = min(1.0, (u - 0.85) / 0.15)
        dy += int(round(math.sin(global_t * ly.float_speed + ly.float_phase) * ly.float_amp * settle))

    src_img = ly.img_bgra
    if ly.rotate_speed != 0.0:
        src_img = rotate_bgra(src_img, -(global_t * ly.rotate_speed))
    elif ly.wobble_deg != 0.0:
        src_img = rotate_bgra(src_img, math.sin(global_t * 2.8 + ly.float_phase) * ly.wobble_deg)

    rect = blit_bgra(frame_bgr, src_img, ly.x + dx + exit_dx, ly.y + dy, opacity=op, clip_right_px=clip_w, scale=sc_f)

    if ly.inner_logo is not None:
        lname, lsize, rcx, rcy, lmode = ly.inner_logo
        logo = load_logo_bgra(lname, lsize)
        if lmode == "spin":
            logo = rotate_bgra(logo, -(global_t * (54.0 + 36.0 * f_str)))
        else:
            logo = rotate_bgra(logo, math.sin(global_t * 2.8 + ly.float_phase) * (6.5 + 4.0 * f_str))
        rx0_l, ry0_l, _, _ = rect
        lcx = int(round(rx0_l + rcx * sc_f))
        lcy = int(round(ry0_l + rcy * sc_f))
        blit_bgra(frame_bgr, logo, lcx - lsize // 2, lcy - lsize // 2, opacity=op, scale=sc_f * (1.0 + 0.08 * f_str))

    if draw_caret and clip_w is not None and exit_dx == 0:
        cx = min(W - 10, ly.x + clip_w + 2)
        cy0 = max(0, ly.y + int(ly.img_bgra.shape[0] * 0.20))
        cy1 = min(H - 1, ly.y + int(ly.img_bgra.shape[0] * 0.78))
        if cy1 > cy0:
            cv2.rectangle(frame_bgr, (cx, cy0), (cx + 4, cy1), ly.caret_color_bgr, -1)

    if ly.focus_slot >= 0 and not ly.reveal_on_focus:
        pad_s = int(round(ly.content_pad_br * sc_f))
        card_rect = (rect[0], rect[1], rect[2] - pad_s, rect[3] - pad_s)
        ax = int(card_rect[0] + (card_rect[2] - card_rect[0]) * ly.pointer_anchor[0])
        ay = int(card_rect[1] + (card_rect[3] - card_rect[1]) * ly.pointer_anchor[1])
        pointer_anchors[ly.focus_slot] = (ax, ay, ly.glow_rgb)
        if f_str > 0.05 and exit_dx == 0:
            draw_rounded_active_highlight(frame_bgr, card_rect, ly.glow_rgb, f_str, global_t, border_radius=int(round(ly.border_radius * sc_f)))

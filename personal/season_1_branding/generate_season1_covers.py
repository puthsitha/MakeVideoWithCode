"""
Season 1 Cover & Banner Generator for Personal Channel (My Experience | បទពិសោធន៍ខ្ញុំ)

Generates three upload-ready branding covers from the Season 1 zero-text hero artwork,
transparent channel logo, and CoreText Khmer typography (`bin/khmer_text_render_flex`):
  1. facebook_season1_cover_1640x924.png
  2. youtube_season1_banner_2560x1440.png
  3. youtube_season1_playlist_cover_1280x720.png
"""

from __future__ import annotations

import hashlib
import subprocess
import tempfile
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parents[2]
BRAND_DIR = Path(__file__).resolve().parent
CAST_ARTWORK = BRAND_DIR / "season1_cast_artwork.png"
LOGO_PATH = ROOT_DIR / "assets" / "logos" / "personal" / "my_experience_logo.png"
KHMER_RENDER_FLEX = ROOT_DIR / "bin" / "khmer_text_render_flex"
KHMER_RENDER = ROOT_DIR / "bin" / "khmer_text_render"

NAVY_DARK = (12, 24, 36)
NAVY_MID = (18, 36, 52)
GOLD_HEX = "F2B632"
GOLD_BRIGHT_HEX = "FFE066"
TEAL_HEX = "229A8A"
WHITE_HEX = "FFFFFF"
MUTED_HEX = "B8C8D8"


def render_text_sprite(
    text: str,
    cache_dir: Path,
    *,
    font_size: int,
    max_width: int,
    hex_color: str = WHITE_HEX,
    align: str = "left",
    shadow: int = 1,
    font_name: str = "Battambang-Black",
    stroke_width: float = 0.0,
    stroke_hex: str = "0B1520",
) -> Image.Image:
    """Render tight-cropped RGBA text sprite via native macOS CoreText binary."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(
        f"{text}|{font_size}|{max_width}|{hex_color}|{align}|{shadow}|{font_name}|{stroke_width}|{stroke_hex}".encode("utf-8")
    ).hexdigest()[:16]
    out_png = cache_dir / f"txt_{key}.png"
    if not out_png.exists():
        if KHMER_RENDER_FLEX.exists():
            cmd = [
                str(KHMER_RENDER_FLEX),
                text,
                str(font_size),
                str(max_width),
                hex_color.lstrip("#"),
                str(out_png),
                align,
                str(shadow),
                font_name,
            ]
            if stroke_width > 0:
                cmd.extend([f"{stroke_width:.1f}", stroke_hex.lstrip("#")])
            subprocess.check_call(cmd, stdout=subprocess.DEVNULL)
        else:
            subprocess.check_call(
                [str(KHMER_RENDER), text, str(font_size), str(max_width), hex_color.lstrip("#"), str(out_png)],
                stdout=subprocess.DEVNULL,
            )
    im = Image.open(out_png).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        pad = 4
        im = im.crop((
            max(0, bbox[0] - pad),
            max(0, bbox[1] - pad),
            min(im.width, bbox[2] + pad),
            min(im.height, bbox[3] + pad),
        ))
    return im


def load_logo_scaled(target_h: int) -> Image.Image:
    logo = Image.open(LOGO_PATH).convert("RGBA")
    bbox = logo.getbbox()
    if bbox:
        logo = logo.crop(bbox)
    w = max(8, int(round(logo.width * (target_h / logo.height))))
    return logo.resize((w, target_h), Image.Resampling.LANCZOS)


def make_radial_navy_canvas(w: int, h: int) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * 0.56, h * 0.48
    dist = np.sqrt(((xx - cx) / (w * 0.60)) ** 2 + ((yy - cy) / (h * 0.65)) ** 2)
    t = np.clip(dist, 0.0, 1.0)
    c_inner = np.array([22.0, 42, 60], dtype=np.float32)
    c_outer = np.array([10.0, 20, 31], dtype=np.float32)
    rgb = c_inner * (1.0 - t[..., None]) + c_outer * t[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def draw_wing_lotus_arcs(canvas: Image.Image) -> None:
    """Draw subtle gold & teal decorative geometric lotus-arc motifs on outer wings."""
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cy = h // 2
    for side in (-1, 1):
        edge_x = 0 if side == -1 else w
        inward = -side  # +1 on left edge, -1 on right edge
        for r, alpha in [(290, 58), (345, 44), (405, 32)]:
            draw.ellipse(
                [edge_x - r, cy - r, edge_x + r, cy + r],
                outline=(34, 154, 138, alpha),
                width=3,
            )
        # Radiating lotus-like overlapping arcs around outer mid-edge
        for angle_deg in (-54, -27, 0, 27, 54):
            rad = np.deg2rad(angle_deg)
            dist = 155
            cx_p = edge_x + int(round(inward * np.cos(rad) * dist))
            cy_p = cy + int(round(np.sin(rad) * dist))
            rx, ry = 88, 62
            draw.ellipse(
                [cx_p - rx, cy_p - ry, cx_p + rx, cy_p + ry],
                outline=(242, 182, 50, 56),
                width=2,
            )
    canvas.alpha_composite(overlay)


def aspect_fill(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sc = max(target_w / img.width, target_h / img.height)
    nw, nh = int(round(img.width * sc)), int(round(img.height * sc))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - target_w) // 2, (nh - target_h) // 2
    return resized.crop((x0, y0, x0 + target_w, y0 + target_h))


def apply_left_scrim(base_rgba: Image.Image, x_solid_end: int, x_fade_end: int, max_alpha: float = 0.90) -> Image.Image:
    w, h = base_rgba.size
    xs = np.arange(w, dtype=np.float32)[None, :]
    t = np.clip((xs - x_solid_end) / max(1, x_fade_end - x_solid_end), 0.0, 1.0)
    alpha = ((1.0 - t) ** 1.35) * max_alpha
    scrim_arr = np.zeros((h, w, 4), dtype=np.uint8)
    scrim_arr[:, :, 0] = NAVY_DARK[0]
    scrim_arr[:, :, 1] = NAVY_DARK[1]
    scrim_arr[:, :, 2] = NAVY_DARK[2]
    scrim_arr[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    out = base_rgba.copy()
    out.alpha_composite(Image.fromarray(scrim_arr, mode="RGBA"))
    return out


def draw_brand_row(
    canvas: Image.Image,
    cache_dir: Path,
    *,
    x: int,
    y: int,
    logo_h: int,
    en_size: int,
    km_size: int,
) -> int:
    """Composite logo + MY EXPERIENCE | បទពិសោធន៍ខ្ញុំ row, returning bottom y."""
    logo = load_logo_scaled(logo_h)
    en_txt = render_text_sprite(
        "MY EXPERIENCE",
        cache_dir,
        font_size=en_size,
        max_width=620,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="AvenirNext-Bold",
    )
    km_txt = render_text_sprite(
        "បទពិសោធន៍ខ្ញុំ",
        cache_dir,
        font_size=km_size,
        max_width=520,
        hex_color=GOLD_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    row_h = max(logo.height, en_txt.height, km_txt.height)
    canvas.alpha_composite(logo, (x, y + (row_h - logo.height) // 2))

    cur_x = x + logo.width + max(14, logo_h // 4)
    canvas.alpha_composite(en_txt, (cur_x, y + (row_h - en_txt.height) // 2 + 1))
    cur_x += en_txt.width + 16

    bar_h = max(24, int(row_h * 0.62))
    bar_y = y + (row_h - bar_h) // 2
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([cur_x, bar_y, cur_x + 3, bar_y + bar_h], fill=(34, 154, 138, 255))
    cur_x += 18

    canvas.alpha_composite(km_txt, (cur_x, y + (row_h - km_txt.height) // 2))
    return y + row_h


def draw_pill(
    canvas: Image.Image,
    text: str,
    cache_dir: Path,
    *,
    x: int,
    y: int,
    font_size: int,
    font_name: str = "Battambang-Bold",
    hex_color: str = GOLD_BRIGHT_HEX,
    fill_rgba: Tuple[int, int, int, int] = (20, 66, 62, 238),
    outline_rgba: Tuple[int, int, int, int] = (242, 182, 50, 235),
    pad_x: int = 24,
    pad_y: int = 10,
    max_width: int = 760,
) -> Tuple[int, int]:
    txt = render_text_sprite(
        text,
        cache_dir,
        font_size=font_size,
        max_width=max_width,
        hex_color=hex_color,
        shadow=0,
        font_name=font_name,
    )
    pw, ph = txt.width + pad_x * 2, txt.height + pad_y * 2
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=ph // 2, fill=fill_rgba, outline=outline_rgba, width=2)
    canvas.alpha_composite(txt, (x + pad_x, y + (ph - txt.height) // 2))
    return x + pw, y + ph


def generate_facebook_cover(cast_rgb: Image.Image, cache_dir: Path) -> Path:
    w, h = 1640, 924
    base = aspect_fill(cast_rgb, w, h).convert("RGBA")
    # Smooth left scrim so the left 56% text block has crisp contrast while right cast shines
    canvas = apply_left_scrim(base, x_solid_end=640, x_fade_end=1080, max_alpha=0.88)

    # Frame the left text column cleanly inside Desktop (y: 150..774) & Mobile (x: 180..1460) safe zones
    # stopping accent lines before the cast area so they never cross through characters
    draw = ImageDraw.Draw(canvas)
    x0 = 225
    draw.rectangle([x0, 184, 860, 187], fill=(34, 154, 138, 165))

    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=206, logo_h=64, en_size=32, km_size=34)
    cur_y += 22

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  10 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=22,
        pad_x=22,
        pad_y=8,
    )
    cur_y = pill_bottom + 20

    title_l1 = render_text_sprite(
        "មេរៀនជីវិតពិត",
        cache_dir,
        font_size=62,
        max_width=720,
        hex_color=GOLD_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(title_l1, (x0, cur_y))
    cur_y += title_l1.height + 4

    title_l2 = render_text_sprite(
        "ដើម្បីអភិវឌ្ឍខ្លួន",
        cache_dir,
        font_size=60,
        max_width=720,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(title_l2, (x0, cur_y))
    cur_y += title_l2.height + 20

    pillars = render_text_sprite(
        "ហិរញ្ញវត្ថុ   •   ទំនាក់ទំនង   •   ផ្នត់គំនិត   •   គ្រួសារ",
        cache_dir,
        font_size=28,
        max_width=740,
        hex_color=GOLD_HEX,
        shadow=1,
        font_name="Battambang-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 14

    tag = render_text_sprite(
        "LEARNING  •  PRACTICE  •  PURPOSE  •  GROWTH",
        cache_dir,
        font_size=19,
        max_width=720,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(tag, (x0, cur_y))
    draw.rectangle([x0, cur_y + tag.height + 20, 860, cur_y + tag.height + 23], fill=(242, 182, 50, 165))

    out_path = BRAND_DIR / "facebook_season1_cover_1640x924.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)
    return out_path


def make_feathered_cast_patch(cast_rgb: Image.Image, target_w: int, target_h: int) -> Image.Image:
    # Crop strictly around the right-side cast group + 4 icons, excluding left empty area & right outer lotus
    cw, ch = cast_rgb.size
    crop_box = (int(cw * 0.495), int(ch * 0.135), int(cw * 0.945), int(ch * 0.945))
    patch = cast_rgb.crop(crop_box).convert("RGBA")

    sc = min(target_w / patch.width, target_h / patch.height)
    nw, nh = int(round(patch.width * sc)), int(round(patch.height * sc))
    patch = patch.resize((nw, nh), Image.Resampling.LANCZOS)

    arr = np.asarray(patch, dtype=np.float32)
    yy, xx = np.mgrid[0:nh, 0:nw].astype(np.float32)
    nx = xx / max(1, nw - 1)
    ny = yy / max(1, nh - 1)

    fade_l = np.clip(nx / 0.16, 0.0, 1.0)
    fade_r = np.clip((1.0 - nx) / 0.12, 0.0, 1.0)
    fade_t = np.clip(ny / 0.08, 0.0, 1.0)
    fade_b = np.clip((1.0 - ny) / 0.18, 0.0, 1.0)
    alpha = (fade_l * fade_r * fade_t * fade_b) ** 1.15 * 255.0
    arr[:, :, 3] = np.clip(alpha, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def generate_youtube_banner(cast_rgb: Image.Image, cache_dir: Path) -> Tuple[Path, Path]:
    w, h = 2560, 1440
    # Strict YouTube all-device safe zone: 1546x423 centered => x: 507..2053, y: 508..931
    sz_x0, sz_y0, sz_x1, sz_y1 = 507, 508, 2053, 931

    canvas = make_radial_navy_canvas(w, h)
    draw_wing_lotus_arcs(canvas)

    draw = ImageDraw.Draw(canvas)
    # Subtle horizontal gold/teal hairline bands framing desktop view
    draw.rectangle([380, 488, 2180, 490], fill=(34, 154, 138, 95))
    draw.rectangle([380, 950, 2180, 952], fill=(242, 182, 50, 95))

    # Place feathered cast inside the right portion of the all-device safe band (x: 1475..2038, y: 510..928)
    cast_patch = make_feathered_cast_patch(cast_rgb, target_w=585, target_h=418)
    cast_x = sz_x1 - cast_patch.width - 12
    cast_y = sz_y0 + (423 - cast_patch.height) // 2 + 4
    canvas.alpha_composite(cast_patch, (cast_x, cast_y))

    # Left brand + Season 1 text stack strictly inside x: 540..1495, y: 528..912
    x0 = sz_x0 + 38
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=sz_y0 + 26, logo_h=56, en_size=30, km_size=32)
    cur_y += 18

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  10 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=21,
        pad_x=20,
        pad_y=7,
    )
    cur_y = pill_bottom + 18

    title_im = render_text_sprite(
        "មេរៀនជីវិតពិត ដើម្បីអភិវឌ្ឍខ្លួន",
        cache_dir,
        font_size=50,
        max_width=920,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(title_im, (x0, cur_y))
    cur_y += title_im.height + 16

    pillars = render_text_sprite(
        "ហិរញ្ញវត្ថុ   •   ទំនាក់ទំនង   •   ផ្នត់គំនិត   •   គ្រួសារ",
        cache_dir,
        font_size=26,
        max_width=900,
        hex_color=GOLD_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 12

    tag = render_text_sprite(
        "LEARNING  •  PRACTICE  •  PURPOSE  •  GROWTH",
        cache_dir,
        font_size=18,
        max_width=900,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(tag, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season1_banner_2560x1440.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)

    # Save visual safe-zone verification overlay in scratch artifact folder
    scratch_dir = Path("/Users/puthsithamoeurn/.gemini/antigravity/brain/a1ac0c41-1d23-42be-afcf-bc8706e33e8a/scratch")
    scratch_dir.mkdir(parents=True, exist_ok=True)
    verify_im = canvas.copy()
    vdraw = ImageDraw.Draw(verify_im)
    vdraw.rectangle([sz_x0, sz_y0, sz_x1, sz_y1], outline=(0, 255, 255, 255), width=4)
    # Desktop outer edge marker: 2560x423 -> y: 508..931
    vdraw.rectangle([0, sz_y0, w - 1, sz_y1], outline=(255, 180, 0, 180), width=2)
    verify_path = scratch_dir / "verify_yt_banner_safezone.png"
    verify_im.convert("RGB").save(str(verify_path), format="PNG")
    return out_path, verify_path


def generate_playlist_cover(cast_rgb: Image.Image, cache_dir: Path) -> Path:
    w, h = 1280, 720
    base = aspect_fill(cast_rgb, w, h).convert("RGBA")
    canvas = apply_left_scrim(base, x_solid_end=450, x_fade_end=840, max_alpha=0.88)

    # Crisp subtle frame border accents
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, w - 1, 5], fill=(34, 154, 138, 220))
    draw.rectangle([0, h - 6, w - 1, h - 1], fill=(242, 182, 50, 220))

    x0 = 64
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=68, logo_h=58, en_size=28, km_size=30)
    cur_y += 28

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  10 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=22,
        pad_x=22,
        pad_y=9,
    )
    cur_y = pill_bottom + 26

    title_l1 = render_text_sprite(
        "មេរៀនជីវិតពិត",
        cache_dir,
        font_size=64,
        max_width=660,
        hex_color=GOLD_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(title_l1, (x0, cur_y))
    cur_y += title_l1.height + 6

    title_l2 = render_text_sprite(
        "ដើម្បីអភិវឌ្ឍខ្លួន",
        cache_dir,
        font_size=62,
        max_width=660,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(title_l2, (x0, cur_y))
    cur_y += title_l2.height + 28

    # 4 compact pillar chips in a single row
    chip_x = x0
    for pillar in ("ហិរញ្ញវត្ថុ", "ទំនាក់ទំនង", "ផ្នត់គំនិត", "គ្រួសារ"):
        right_x, chip_b = draw_pill(
            canvas,
            pillar,
            cache_dir,
            x=chip_x,
            y=cur_y,
            font_size=20,
            hex_color=WHITE_HEX,
            fill_rgba=(22, 52, 68, 232),
            outline_rgba=(34, 154, 138, 235),
            pad_x=18,
            pad_y=7,
            max_width=240,
        )
        chip_x = right_x + 12

    cur_y += 66
    tag = render_text_sprite(
        "LEARNING  •  PRACTICE  •  PURPOSE  •  GROWTH",
        cache_dir,
        font_size=18,
        max_width=640,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(tag, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season1_playlist_cover_1280x720.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)
    return out_path


def main() -> None:
    if not CAST_ARTWORK.exists():
        raise FileNotFoundError(f"Missing cast artwork: {CAST_ARTWORK}")
    if not LOGO_PATH.exists():
        raise FileNotFoundError(f"Missing channel logo: {LOGO_PATH}")

    cast_rgb = Image.open(CAST_ARTWORK).convert("RGB")
    with tempfile.TemporaryDirectory() as td:
        cache_dir = Path(td)
        fb = generate_facebook_cover(cast_rgb, cache_dir)
        yt_banner, yt_verify = generate_youtube_banner(cast_rgb, cache_dir)
        yt_playlist = generate_playlist_cover(cast_rgb, cache_dir)

    for p in (fb, yt_banner, yt_playlist, yt_verify):
        with Image.open(p) as im:
            mb = p.stat().st_size / (1024 * 1024)
            print(f"[DONE] {p} -> {im.size} {im.mode} ({mb:.2f} MB)")


if __name__ == "__main__":
    main()

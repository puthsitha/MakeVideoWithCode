"""
Season 1 Cover & Banner Generator for Tech Channel (Tech Time° — Anything about tech!)

Stage A: Renders a 2x supersampled (3840x2160 -> 1920x1080) zero-text dark-slate/cyan/amber
         procedural mobile-dev studio hero illustration using real transparent stack logos.
Stage B: Generates three upload-ready RGB PNG covers using tight-cropped `tech_time_transparent.png`
         and native macOS CoreText typography (`bin/khmer_text_render_flex`):
  1. facebook_season1_cover_1640x924.png
  2. youtube_season1_banner_2560x1440.png
  3. youtube_season1_playlist_cover_1280x720.png
"""

from __future__ import annotations

import hashlib
import subprocess
import tempfile
from pathlib import Path
from typing import Iterable, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT_DIR = Path(__file__).resolve().parents[2]
BRAND_DIR = Path(__file__).resolve().parent
ARTWORK_PATH = BRAND_DIR / "season1_tech_artwork.png"
LOGO_PATH = ROOT_DIR / "assets" / "logos" / "tech" / "tech_time_transparent.png"
STACK_LOGOS = {
    "flutter": ROOT_DIR / "assets" / "logos" / "flutter.png",
    "react": ROOT_DIR / "assets" / "logos" / "react.png",
    "swift": ROOT_DIR / "assets" / "logos" / "swift.png",
    "android": ROOT_DIR / "assets" / "logos" / "android.png",
}
KHMER_RENDER_FLEX = ROOT_DIR / "bin" / "khmer_text_render_flex"
KHMER_RENDER = ROOT_DIR / "bin" / "khmer_text_render"

SLATE_DARK = (10, 18, 32)
SLATE_MID = (18, 35, 59)
CYAN_HEX = "1DB9E8"
CYAN_BRIGHT_HEX = "38BDF8"
AMBER_HEX = "F5B727"
GOLD_BRIGHT_HEX = "FCD34D"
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
    stroke_hex: str = "070E1A",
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


def load_logo_tight(path: Path, target_h: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    # Ignore stray alpha=1 pixels from exports so logo scales to true visual height
    alpha_mask = im.split()[-1].point(lambda a: 255 if a > 16 else 0)
    bbox = alpha_mask.getbbox() or im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w = max(8, int(round(im.width * (target_h / im.height))))
    return im.resize((w, target_h), Image.Resampling.LANCZOS)


def make_radial_slate_canvas(w: int, h: int, cx_frac: float = 0.72, cy_frac: float = 0.50) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * cx_frac, h * cy_frac
    dist = np.sqrt(((xx - cx) / (w * 0.58)) ** 2 + ((yy - cy) / (h * 0.65)) ** 2)
    t = np.clip(dist, 0.0, 1.0)
    c_inner = np.array([20.0, 38, 64], dtype=np.float32)
    c_outer = np.array([9.0, 16, 29], dtype=np.float32)
    rgb = c_inner * (1.0 - t[..., None]) + c_outer * t[..., None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def add_ambient_glow(
    canvas: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: Tuple[int, int, int],
    max_alpha: float,
) -> None:
    w, h = canvas.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    glow = np.exp(-1.8 * d2) * max_alpha
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, 0] = color[0]
    arr[:, :, 1] = color[1]
    arr[:, :, 2] = color[2]
    arr[:, :, 3] = np.clip(glow * 255.0, 0, 255).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(arr, mode="RGBA"))


def draw_wing_network_nodes(canvas: Image.Image, scale: float = 1.0) -> None:
    """Draw connected cyan & amber circular network node motifs near far outer edges."""
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cy = h * 0.50

    for side in (-1, 1):
        inward = -side  # +1 on left, -1 on right
        hub_x = int(round((w * 0.035) if side == -1 else (w * 0.965)))
        hub_y = int(round(cy))
        satellites = [
            (hub_x + int(round(inward * 120 * scale)), hub_y - int(round(230 * scale)), int(round(26 * scale)), (245, 183, 39, 95)),
            (hub_x + int(round(inward * 175 * scale)), hub_y - int(round(85 * scale)), int(round(16 * scale)), (29, 185, 232, 105)),
            (hub_x + int(round(inward * 190 * scale)), hub_y + int(round(90 * scale)), int(round(18 * scale)), (29, 185, 232, 95)),
            (hub_x + int(round(inward * 115 * scale)), hub_y + int(round(235 * scale)), int(round(28 * scale)), (245, 183, 39, 90)),
        ]
        # Subtle concentric edge arcs
        for rad, alpha in [(250, 42), (320, 28)]:
            r_px = int(round(rad * scale))
            ex = 0 if side == -1 else w
            draw.ellipse([ex - r_px, hub_y - r_px, ex + r_px, hub_y + r_px], outline=(29, 185, 232, alpha), width=max(2, int(round(2 * scale))))

        for sx, sy, sr, col in satellites:
            draw.line([(hub_x, hub_y), (sx, sy)], fill=(195, 224, 238, 65), width=max(2, int(round(4 * scale))))
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=col, width=max(3, int(round(6 * scale))))
        hr = int(round(20 * scale))
        draw.ellipse([hub_x - hr, hub_y - hr, hub_x + hr, hub_y + hr], outline=(210, 232, 245, 95), width=max(3, int(round(5 * scale))))

    canvas.alpha_composite(overlay)


def draw_dot_grid(canvas: Image.Image, step: int) -> None:
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    r = max(1, step // 24)
    for y in range(step // 2, h, step):
        for x in range(step // 2, w, step):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(120, 175, 220, 26))
    canvas.alpha_composite(overlay)


def draw_shadow_rect(
    canvas: Image.Image,
    box: Tuple[int, int, int, int],
    radius: int,
    blur: int = 36,
    offset: Tuple[int, int] = (0, 24),
    alpha: int = 165,
) -> None:
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    x0, y0, x1, y1 = box
    ox, oy = offset
    d.rounded_rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=radius, fill=(2, 6, 14, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh)


def build_season1_tech_artwork() -> Path:
    """Render 2x supersampled 3840x2160 procedural mobile-dev hero artwork -> 1920x1080."""
    w2, h2 = 3840, 2160
    canvas = make_radial_slate_canvas(w2, h2, cx_frac=0.73, cy_frac=0.50)
    draw_dot_grid(canvas, step=84)
    add_ambient_glow(canvas, cx=w2 * 0.74, cy=h2 * 0.46, rx=820, ry=680, color=(29, 185, 232), max_alpha=0.22)
    add_ambient_glow(canvas, cx=w2 * 0.80, cy=h2 * 0.62, rx=640, ry=520, color=(245, 183, 39), max_alpha=0.14)
    draw_wing_network_nodes(canvas, scale=2.0)

    # Right-side mobile dev hero cluster (bounded comfortably inside x: 54%..95%, y: 15%..85%)
    phone_cx, phone_cy = 2790, 1080

    # Faint circuit connectors linking orbiting tech badges behind IDE & phone
    conn = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    cd = ImageDraw.Draw(conn)
    badge_specs = [
        ("flutter", 2240, 560, (56, 189, 248, 220)),
        ("react", 3440, 540, (29, 185, 232, 220)),
        ("swift", 2220, 1580, (245, 183, 39, 220)),
        ("android", 3460, 1560, (52, 211, 153, 220)),
    ]
    for _, bx, by, col in badge_specs:
        cd.line([(phone_cx, phone_cy), (bx, by)], fill=(col[0], col[1], col[2], 95), width=6)
        mid_x, mid_y = (phone_cx + bx) // 2, (phone_cy + by) // 2
        cd.ellipse([mid_x - 10, mid_y - 10, mid_x + 10, mid_y + 10], fill=(col[0], col[1], col[2], 180))
    canvas.alpha_composite(conn)

    # 1. Translucent dark-glass Code Editor card behind phone
    ide_box = (2310, 490, 3410, 1520)
    draw_shadow_rect(canvas, ide_box, radius=44, blur=44, offset=(0, 28), alpha=170)
    ide_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(ide_layer)
    idraw.rounded_rectangle(ide_box, radius=44, fill=(14, 28, 48, 228), outline=(56, 189, 248, 125), width=4)
    # IDE top title bar strip & macOS window dots
    idraw.rounded_rectangle([ide_box[0], ide_box[1], ide_box[2], ide_box[1] + 84], radius=44, fill=(20, 38, 64, 240))
    idraw.rectangle([ide_box[0], ide_box[1] + 44, ide_box[2], ide_box[1] + 86], fill=(20, 38, 64, 240))
    for i, dot_col in enumerate(((255, 95, 86, 255), (255, 189, 46, 255), (39, 201, 63, 255))):
        dx = ide_box[0] + 54 + i * 44
        dy = ide_box[1] + 42
        idraw.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=dot_col)

    # Abstract geometric syntax-colored bars inside IDE (zero letters/numbers)
    bar_rows = [
        (0, [(180, (56, 189, 248, 235)), (240, (245, 183, 39, 220))]),
        (1, [(140, (167, 139, 250, 220)), (320, (148, 163, 184, 180))]),
        (2, [(220, (52, 211, 153, 225)), (170, (56, 189, 248, 200)), (130, (245, 183, 39, 210))]),
        (2, [(290, (148, 163, 184, 165)), (210, (56, 189, 248, 215))]),
        (3, [(160, (245, 183, 39, 225)), (340, (52, 211, 153, 210))]),
        (3, [(260, (56, 189, 248, 210)), (180, (167, 139, 250, 200))]),
        (2, [(190, (245, 183, 39, 210)), (250, (148, 163, 184, 170))]),
        (1, [(160, (56, 189, 248, 220))]),
        (0, [(210, (52, 211, 153, 215)), (260, (148, 163, 184, 175))]),
        (1, [(310, (56, 189, 248, 225)), (180, (245, 183, 39, 215))]),
        (2, [(240, (167, 139, 250, 210)), (220, (52, 211, 153, 200))]),
        (0, [(140, (148, 163, 184, 165))]),
    ]
    ry = ide_box[1] + 132
    for indent, segs in bar_rows:
        rx = ide_box[0] + 64 + indent * 54
        for seg_w, seg_col in segs:
            if rx + seg_w < ide_box[2] - 48:
                idraw.rounded_rectangle([rx, ry, rx + seg_w, ry + 26], radius=13, fill=seg_col)
                rx += seg_w + 24
        ry += 68
    canvas.alpha_composite(ide_layer)

    # 2. Modern Smartphone Mockup in foreground
    ph_w, ph_h = 620, 1260
    ph_x0, ph_y0 = phone_cx - ph_w // 2, phone_cy - ph_h // 2
    ph_box = (ph_x0, ph_y0, ph_x0 + ph_w, ph_y0 + ph_h)
    draw_shadow_rect(canvas, ph_box, radius=88, blur=56, offset=(0, 36), alpha=210)

    ph = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ph)
    # Metallic outer chassis + highlight rim
    pd.rounded_rectangle(ph_box, radius=88, fill=(28, 43, 68, 255), outline=(120, 195, 235, 190), width=6)
    scr = (ph_x0 + 24, ph_y0 + 24, ph_box[2] - 24, ph_box[3] - 24)
    pd.rounded_rectangle(scr, radius=68, fill=(10, 20, 36, 255), outline=(30, 52, 82, 255), width=3)

    # Dynamic Island pill
    di_w, di_h = 176, 44
    di_x0 = phone_cx - di_w // 2
    di_y0 = scr[1] + 24
    pd.rounded_rectangle([di_x0, di_y0, di_x0 + di_w, di_y0 + di_h], radius=22, fill=(4, 8, 16, 255))

    # Top app header abstract pill + avatar circle
    pd.ellipse([scr[0] + 40, scr[1] + 102, scr[0] + 104, scr[1] + 166], fill=(29, 185, 232, 220))
    pd.rounded_rectangle([scr[0] + 128, scr[1] + 114, scr[0] + 340, scr[1] + 138], radius=12, fill=(226, 236, 248, 215))
    pd.rounded_rectangle([scr[0] + 128, scr[1] + 148, scr[0] + 255, scr[1] + 164], radius=8, fill=(148, 163, 184, 150))

    # Hero cyan/teal gradient-feel card inside phone
    hero_card = (scr[0] + 36, scr[1] + 204, scr[2] - 36, scr[1] + 540)
    pd.rounded_rectangle(hero_card, radius=40, fill=(17, 74, 104, 245), outline=(56, 189, 248, 200), width=4)
    # Mini bar-chart bars + smooth gold trend line inside hero card
    bar_heights = [90, 145, 115, 195, 165, 230]
    bw = 44
    bx_start = hero_card[0] + 54
    base_y = hero_card[3] - 46
    pts = []
    for idx, bh in enumerate(bar_heights):
        bx = bx_start + idx * 68
        bar_col = (245, 183, 39, 235) if idx == len(bar_heights) - 1 else (56, 189, 248, 215)
        pd.rounded_rectangle([bx, base_y - bh, bx + bw, base_y], radius=12, fill=bar_col)
        pts.append((bx + bw // 2, base_y - bh - 20))
    pd.line(pts, fill=(252, 211, 77, 245), width=8, joint="curve")
    for px, py in pts:
        pd.ellipse([px - 9, py - 9, px + 9, py + 9], fill=(255, 255, 255, 255), outline=(245, 183, 39, 255), width=4)

    # Two sleek UI metric cards below hero card
    tile_y0 = hero_card[3] + 32
    tile_h = 220
    mid_gap = 24
    tile_w = (scr[2] - scr[0] - 72 - mid_gap) // 2
    for t_idx, accent in enumerate(((56, 189, 248, 235), (245, 183, 39, 235))):
        tx0 = scr[0] + 36 + t_idx * (tile_w + mid_gap)
        pd.rounded_rectangle([tx0, tile_y0, tx0 + tile_w, tile_y0 + tile_h], radius=34, fill=(19, 36, 62, 238), outline=(56, 189, 248, 80), width=3)
        pd.ellipse([tx0 + 28, tile_y0 + 28, tx0 + 76, tile_y0 + 76], fill=accent)
        pd.rounded_rectangle([tx0 + 28, tile_y0 + 108, tx0 + tile_w - 34, tile_y0 + 134], radius=13, fill=(226, 236, 248, 210))
        pd.rounded_rectangle([tx0 + 28, tile_y0 + 152, tx0 + tile_w - 78, tile_y0 + 172], radius=10, fill=(148, 163, 184, 150))

    # Wide progress row card
    prog_y0 = tile_y0 + tile_h + 30
    prog_box = (scr[0] + 36, prog_y0, scr[2] - 36, prog_y0 + 146)
    pd.rounded_rectangle(prog_box, radius=32, fill=(19, 36, 62, 238), outline=(245, 183, 39, 95), width=3)
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 34, prog_box[0] + 270, prog_box[1] + 58], radius=12, fill=(226, 236, 248, 210))
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 84, prog_box[2] - 32, prog_box[1] + 108], radius=12, fill=(12, 24, 42, 255))
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 84, prog_box[0] + 350, prog_box[1] + 108], radius=12, fill=(29, 185, 232, 240))

    # Floating bottom navigation capsule with 4 dots
    nav_y0 = scr[3] - 122
    nav_box = (scr[0] + 64, nav_y0, scr[2] - 64, nav_y0 + 82)
    pd.rounded_rectangle(nav_box, radius=41, fill=(18, 34, 58, 245), outline=(56, 189, 248, 100), width=3)
    for n_i in range(4):
        nx = nav_box[0] + 86 + n_i * 90
        ny = (nav_box[1] + nav_box[3]) // 2
        ncol = (29, 185, 232, 255) if n_i == 0 else (148, 163, 184, 160)
        nr = 16 if n_i == 0 else 12
        pd.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=ncol)

    canvas.alpha_composite(ph)

    # 3. 4 Orbiting Glassmorphic Tech Stack Badges (real transparent PNGs)
    for key, bx, by, ring_col in badge_specs:
        add_ambient_glow(canvas, cx=bx, cy=by, rx=165, ry=165, color=ring_col[:3], max_alpha=0.22)
        card_r = 96
        box = (bx - card_r, by - card_r, bx + card_r, by + card_r)
        draw_shadow_rect(canvas, box, radius=44, blur=26, offset=(0, 14), alpha=170)
        b_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b_layer)
        bd.rounded_rectangle(box, radius=44, fill=(14, 28, 48, 242), outline=ring_col, width=5)
        canvas.alpha_composite(b_layer)

        logo_im = load_logo_tight(STACK_LOGOS[key], target_h=112)
        if logo_im.width > 122:
            sc = 122 / logo_im.width
            logo_im = logo_im.resize((122, max(8, int(round(logo_im.height * sc)))), Image.Resampling.LANCZOS)
        canvas.alpha_composite(logo_im, (bx - logo_im.width // 2, by - logo_im.height // 2))

    # 4. Crisp 4-point Amber AI Sparkle Star + Cyan Lightning Accent
    sp = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    sx, sy = 3190, 390
    star_pts = [
        (sx, sy - 64), (sx + 18, sy - 18), (sx + 64, sy), (sx + 18, sy + 18),
        (sx, sy + 64), (sx - 18, sy + 18), (sx - 64, sy), (sx - 18, sy - 18),
    ]
    sd.polygon(star_pts, fill=(252, 211, 77, 245))
    # Tiny secondary sparkle
    sx2, sy2 = 3275, 330
    star2 = [
        (sx2, sy2 - 28), (sx2 + 8, sy2 - 8), (sx2 + 28, sy2), (sx2 + 8, sy2 + 8),
        (sx2, sy2 + 28), (sx2 - 8, sy2 + 8), (sx2 - 28, sy2), (sx2 - 8, sy2 - 8),
    ]
    sd.polygon(star2, fill=(56, 189, 248, 240))

    # Lightning bolt icon inside circular cyan pill at right-center
    lx, ly = 3570, 1050
    sd.ellipse([lx - 58, ly - 58, lx + 58, ly + 58], fill=(14, 34, 58, 238), outline=(56, 189, 248, 230), width=5)
    bolt = [(lx + 6, ly - 32), (lx - 18, ly + 4), (lx + 0, ly + 4), (lx - 10, ly + 32), (lx + 20, ly - 4), (lx + 2, ly - 4)]
    sd.polygon(bolt, fill=(252, 211, 77, 255))
    canvas.alpha_composite(sp)

    # Downsample 2x -> 1920x1080 RGB PNG
    out_1080 = canvas.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS)
    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    out_1080.save(str(ARTWORK_PATH), format="PNG", optimize=True)
    return ARTWORK_PATH


def aspect_fill(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sc = max(target_w / img.width, target_h / img.height)
    nw, nh = int(round(img.width * sc)), int(round(img.height * sc))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - target_w) // 2, (nh - target_h) // 2
    return resized.crop((x0, y0, x0 + target_w, y0 + target_h))


def apply_left_scrim(base_rgba: Image.Image, x_solid_end: int, x_fade_end: int, max_alpha: float = 0.88) -> Image.Image:
    w, h = base_rgba.size
    xs = np.arange(w, dtype=np.float32)[None, :]
    t = np.clip((xs - x_solid_end) / max(1, x_fade_end - x_solid_end), 0.0, 1.0)
    alpha = ((1.0 - t) ** 1.35) * max_alpha
    scrim_arr = np.zeros((h, w, 4), dtype=np.uint8)
    scrim_arr[:, :, 0] = SLATE_DARK[0]
    scrim_arr[:, :, 1] = SLATE_DARK[1]
    scrim_arr[:, :, 2] = SLATE_DARK[2]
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
    tag_size: int,
) -> int:
    """Composite tight-cropped Tech Time° logo + vertical bar + Anything about tech!."""
    logo = load_logo_tight(LOGO_PATH, target_h=logo_h)
    sub_txt = render_text_sprite(
        "Anything about tech!",
        cache_dir,
        font_size=tag_size,
        max_width=520,
        hex_color=AMBER_HEX,
        shadow=1,
        font_name="AvenirNext-DemiBold",
    )
    row_h = max(logo.height, sub_txt.height)
    canvas.alpha_composite(logo, (x, y + (row_h - logo.height) // 2))

    cur_x = x + logo.width + max(16, logo_h // 3)
    bar_h = max(24, int(row_h * 0.64))
    bar_y = y + (row_h - bar_h) // 2
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([cur_x, bar_y, cur_x + 3, bar_y + bar_h], fill=(29, 185, 232, 255))
    cur_x += 18

    canvas.alpha_composite(sub_txt, (cur_x, y + (row_h - sub_txt.height) // 2 + 2))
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
    fill_rgba: Tuple[int, int, int, int] = (14, 52, 76, 238),
    outline_rgba: Tuple[int, int, int, int] = (29, 185, 232, 235),
    pad_x: int = 22,
    pad_y: int = 9,
    max_width: int = 780,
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


def generate_facebook_cover(art_rgb: Image.Image, cache_dir: Path) -> Path:
    w, h = 1640, 924
    base = aspect_fill(art_rgb, w, h).convert("RGBA")
    canvas = apply_left_scrim(base, x_solid_end=640, x_fade_end=1040, max_alpha=0.86)

    draw = ImageDraw.Draw(canvas)
    x0 = 225
    # Accent lines framed strictly over left text column inside Desktop/Mobile Safe Zone
    draw.rectangle([x0, 184, 880, 187], fill=(29, 185, 232, 180))

    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=208, logo_h=62, tag_size=26)
    cur_y += 22

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  9 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=22,
        pad_x=22,
        pad_y=8,
    )
    cur_y = pill_bottom + 20

    t1 = render_text_sprite(
        "អភិវឌ្ឍន៍កម្មវិធីទូរស័ព្ទ",
        cache_dir,
        font_size=56,
        max_width=720,
        hex_color=CYAN_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t1, (x0, cur_y))
    cur_y += t1.height + 4

    t2 = render_text_sprite(
        "សម្រាប់ Junior Mobile Devs",
        cache_dir,
        font_size=48,
        max_width=720,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t2, (x0, cur_y))
    cur_y += t2.height + 22

    pillars = render_text_sprite(
        "Flutter  •  React Native  •  iOS  •  Android  •  AI Coding",
        cache_dir,
        font_size=24,
        max_width=720,
        hex_color=AMBER_HEX,
        shadow=1,
        font_name="AvenirNext-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 12

    sub = render_text_sprite(
        "KHMER FONTS  •  KHQR  •  PERFORMANCE  •  ARCHITECTURE",
        cache_dir,
        font_size=18,
        max_width=720,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(sub, (x0, cur_y))
    draw.rectangle([x0, cur_y + sub.height + 20, 880, cur_y + sub.height + 23], fill=(245, 183, 39, 180))

    out_path = BRAND_DIR / "facebook_season1_cover_1640x924.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)
    return out_path


def make_feathered_tech_patch(art_rgb: Image.Image, target_w: int, target_h: int) -> Image.Image:
    aw, ah = art_rgb.size
    crop_box = (int(aw * 0.525), int(ah * 0.13), int(aw * 0.96), int(ah * 0.875))
    patch = art_rgb.crop(crop_box).convert("RGBA")

    sc = min(target_w / patch.width, target_h / patch.height)
    nw, nh = int(round(patch.width * sc)), int(round(patch.height * sc))
    patch = patch.resize((nw, nh), Image.Resampling.LANCZOS)

    arr = np.asarray(patch, dtype=np.float32)
    yy, xx = np.mgrid[0:nh, 0:nw].astype(np.float32)
    nx = xx / max(1, nw - 1)
    ny = yy / max(1, nh - 1)

    fade_l = np.clip(nx / 0.14, 0.0, 1.0)
    fade_r = np.clip((1.0 - nx) / 0.10, 0.0, 1.0)
    fade_t = np.clip(ny / 0.08, 0.0, 1.0)
    fade_b = np.clip((1.0 - ny) / 0.10, 0.0, 1.0)
    alpha = (fade_l * fade_r * fade_t * fade_b) ** 1.1 * 255.0
    arr[:, :, 3] = np.clip(alpha, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def generate_youtube_banner(art_rgb: Image.Image, cache_dir: Path) -> Tuple[Path, Path]:
    w, h = 2560, 1440
    # Strict YouTube all-device safe zone: 1546x423 centered => x: 507..2053, y: 508..931
    sz_x0, sz_y0, sz_x1, sz_y1 = 507, 508, 2053, 931

    canvas = make_radial_slate_canvas(w, h, cx_frac=0.58, cy_frac=0.50)
    draw_dot_grid(canvas, step=72)
    add_ambient_glow(canvas, cx=1780, cy=720, rx=420, ry=260, color=(29, 185, 232), max_alpha=0.16)
    draw_wing_network_nodes(canvas, scale=1.15)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([380, 488, 2180, 490], fill=(29, 185, 232, 110))
    draw.rectangle([380, 950, 2180, 952], fill=(245, 183, 39, 110))

    # Feathered tech hero cluster strictly inside right side of safe band
    tech_patch = make_feathered_tech_patch(art_rgb, target_w=565, target_h=416)
    px = sz_x1 - tech_patch.width - 12
    py = sz_y0 + (423 - tech_patch.height) // 2
    canvas.alpha_composite(tech_patch, (px, py))

    # Left brand & Season 1 text stack strictly inside safe band (x: 545..1465, y: 530..910)
    x0 = sz_x0 + 38
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=sz_y0 + 26, logo_h=54, tag_size=24)
    cur_y += 18

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  9 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=21,
        pad_x=20,
        pad_y=7,
    )
    cur_y = pill_bottom + 18

    headline = render_text_sprite(
        "អភិវឌ្ឍន៍កម្មវិធីទូរស័ព្ទ និងបច្ចេកវិទ្យា",
        cache_dir,
        font_size=46,
        max_width=900,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(headline, (x0, cur_y))
    cur_y += headline.height + 16

    pillars = render_text_sprite(
        "Flutter  •  React Native  •  iOS  •  Android  •  AI Coding",
        cache_dir,
        font_size=23,
        max_width=880,
        hex_color=CYAN_BRIGHT_HEX,
        shadow=1,
        font_name="AvenirNext-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 12

    sub = render_text_sprite(
        "KHQR  •  PERFORMANCE  •  ARCHITECTURE  •  INTERVIEWS",
        cache_dir,
        font_size=18,
        max_width=880,
        hex_color=AMBER_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(sub, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season1_banner_2560x1440.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)

    scratch_dir = Path("/Users/puthsithamoeurn/.gemini/antigravity/brain/a1ac0c41-1d23-42be-afcf-bc8706e33e8a/scratch")
    scratch_dir.mkdir(parents=True, exist_ok=True)
    verify_im = canvas.copy()
    vd = ImageDraw.Draw(verify_im)
    vd.rectangle([sz_x0, sz_y0, sz_x1, sz_y1], outline=(0, 255, 255, 255), width=4)
    vd.rectangle([0, sz_y0, w - 1, sz_y1], outline=(255, 180, 0, 185), width=2)
    verify_path = scratch_dir / "verify_tech_yt_banner_safezone.png"
    verify_im.convert("RGB").save(str(verify_path), format="PNG")
    return out_path, verify_path


def generate_playlist_cover(art_rgb: Image.Image, cache_dir: Path) -> Path:
    w, h = 1280, 720
    base = aspect_fill(art_rgb, w, h).convert("RGBA")
    canvas = apply_left_scrim(base, x_solid_end=460, x_fade_end=820, max_alpha=0.88)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, w - 1, 5], fill=(29, 185, 232, 230))
    draw.rectangle([0, h - 6, w - 1, h - 1], fill=(245, 183, 39, 230))

    x0 = 64
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=68, logo_h=56, tag_size=24)
    cur_y += 28

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 1  •  រដូវកាលទី ១  •  9 EPISODES",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=21,
        pad_x=22,
        pad_y=9,
    )
    cur_y = pill_bottom + 26

    t1 = render_text_sprite(
        "អភិវឌ្ឍន៍កម្មវិធីទូរស័ព្ទ",
        cache_dir,
        font_size=58,
        max_width=660,
        hex_color=CYAN_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t1, (x0, cur_y))
    cur_y += t1.height + 6

    t2 = render_text_sprite(
        "សម្រាប់ Junior Devs",
        cache_dir,
        font_size=54,
        max_width=660,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t2, (x0, cur_y))
    cur_y += t2.height + 30

    chip_x = x0
    for chip in ("Flutter & RN", "iOS & Android", "KHQR & Perf", "AI Coding"):
        right_x, _ = draw_pill(
            canvas,
            chip,
            cache_dir,
            x=chip_x,
            y=cur_y,
            font_size=18,
            font_name="AvenirNext-Bold",
            hex_color=WHITE_HEX,
            fill_rgba=(16, 40, 66, 235),
            outline_rgba=(29, 185, 232, 230),
            pad_x=16,
            pad_y=8,
            max_width=240,
        )
        chip_x = right_x + 12

    cur_y += 66
    footer = render_text_sprite(
        "KHMER TECH EXPLAINERS  •  EVERY SATURDAY 8:00 PM",
        cache_dir,
        font_size=18,
        max_width=650,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(footer, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season1_playlist_cover_1280x720.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)
    return out_path


def main() -> None:
    if not LOGO_PATH.exists():
        raise FileNotFoundError(f"Missing Tech Time logo: {LOGO_PATH}")
    for k, p in STACK_LOGOS.items():
        if not p.exists():
            raise FileNotFoundError(f"Missing stack logo ({k}): {p}")

    art_path = build_season1_tech_artwork()
    art_rgb = Image.open(art_path).convert("RGB")
    with tempfile.TemporaryDirectory() as td:
        cache_dir = Path(td)
        fb = generate_facebook_cover(art_rgb, cache_dir)
        yt_banner, yt_verify = generate_youtube_banner(art_rgb, cache_dir)
        yt_playlist = generate_playlist_cover(art_rgb, cache_dir)

    for p in (art_path, fb, yt_banner, yt_playlist, yt_verify):
        with Image.open(p) as im:
            mb = p.stat().st_size / (1024 * 1024)
            print(f"[DONE] {p} -> {im.size} {im.mode} ({mb:.2f} MB)")


if __name__ == "__main__":
    main()

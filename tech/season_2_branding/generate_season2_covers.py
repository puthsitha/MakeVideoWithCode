"""
Season 2 Cover & Banner Generator for Tech Channel (Tech Time° — Anything about tech!)

Stage A: Renders a 2x supersampled (3840x2160 -> 1920x1080) zero-text obsidian-emerald/mint/gold
         production-engineering hero illustration using real transparent stack logos (Flutter, React, Kotlin, Swift).
Stage B: Generates three upload-ready RGB PNG covers using tight-cropped `tech_time_transparent.png`
         and native macOS CoreText typography (`bin/khmer_text_render_flex`):
  1. facebook_season2_cover_1640x924.png
  2. youtube_season2_banner_2560x1440.png
  3. youtube_season2_playlist_cover_1280x720.png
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
ARTWORK_PATH = BRAND_DIR / "season2_tech_artwork.png"
LOGO_PATH = ROOT_DIR / "assets" / "logos" / "tech" / "tech_time_transparent.png"
STACK_LOGOS = {
    "flutter": ROOT_DIR / "assets" / "logos" / "flutter.png",
    "react": ROOT_DIR / "assets" / "logos" / "react.png",
    "kotlin": ROOT_DIR / "assets" / "logos" / "kotlin.png",
    "swift": ROOT_DIR / "assets" / "logos" / "swift.png",
}
KHMER_RENDER_FLEX = ROOT_DIR / "bin" / "khmer_text_render_flex"
KHMER_RENDER = ROOT_DIR / "bin" / "khmer_text_render"

OBSIDIAN_DARK = (9, 17, 24)
EMERALD_MID = (16, 40, 44)
MINT_HEX = "10B981"
MINT_BRIGHT_HEX = "34D399"
AMBER_HEX = "F5B727"
GOLD_BRIGHT_HEX = "FCD34D"
CORAL_HEX = "F43F5E"
WHITE_HEX = "FFFFFF"
MUTED_HEX = "B4D2CB"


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
    stroke_hex: str = "071216",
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
    alpha_mask = im.split()[-1].point(lambda a: 255 if a > 16 else 0)
    bbox = alpha_mask.getbbox() or im.getbbox()
    if bbox:
        im = im.crop(bbox)
    w = max(8, int(round(im.width * (target_h / im.height))))
    return im.resize((w, target_h), Image.Resampling.LANCZOS)


def make_radial_emerald_canvas(w: int, h: int, cx_frac: float = 0.72, cy_frac: float = 0.50) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w * cx_frac, h * cy_frac
    dist = np.sqrt(((xx - cx) / (w * 0.58)) ** 2 + ((yy - cy) / (h * 0.65)) ** 2)
    t = np.clip(dist, 0.0, 1.0)
    c_inner = np.array([16.0, 44.0, 46.0], dtype=np.float32)
    c_outer = np.array([9.0, 17.0, 24.0], dtype=np.float32)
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
    """Draw connected mint & gold outer-wing circuit nodes."""
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    cy = h * 0.50

    for side in (-1, 1):
        inward = -side
        hub_x = int(round((w * 0.035) if side == -1 else (w * 0.965)))
        hub_y = int(round(cy))
        satellites = [
            (hub_x + int(round(inward * 120 * scale)), hub_y - int(round(230 * scale)), int(round(26 * scale)), (245, 183, 39, 95)),
            (hub_x + int(round(inward * 175 * scale)), hub_y - int(round(85 * scale)), int(round(16 * scale)), (52, 211, 153, 110)),
            (hub_x + int(round(inward * 190 * scale)), hub_y + int(round(90 * scale)), int(round(18 * scale)), (16, 185, 129, 100)),
            (hub_x + int(round(inward * 115 * scale)), hub_y + int(round(235 * scale)), int(round(28 * scale)), (245, 183, 39, 90)),
        ]
        for rad, alpha in [(250, 44), (320, 28)]:
            r_px = int(round(rad * scale))
            ex = 0 if side == -1 else w
            draw.ellipse([ex - r_px, hub_y - r_px, ex + r_px, hub_y + r_px], outline=(52, 211, 153, alpha), width=max(2, int(round(2 * scale))))

        for sx, sy, sr, col in satellites:
            draw.line([(hub_x, hub_y), (sx, sy)], fill=(180, 224, 214, 65), width=max(2, int(round(4 * scale))))
            draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=col, width=max(3, int(round(6 * scale))))
        hr = int(round(20 * scale))
        draw.ellipse([hub_x - hr, hub_y - hr, hub_x + hr, hub_y + hr], outline=(200, 238, 228, 95), width=max(3, int(round(5 * scale))))

    canvas.alpha_composite(overlay)


def draw_dot_grid(canvas: Image.Image, step: int) -> None:
    w, h = canvas.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    r = max(1, step // 24)
    for y in range(step // 2, h, step):
        for x in range(step // 2, w, step):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(90, 195, 168, 26))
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
    d.rounded_rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=radius, fill=(2, 8, 12, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh)


def build_season2_tech_artwork() -> Path:
    """Render 2x supersampled 3840x2160 Season 2 hero artwork -> 1920x1080."""
    w2, h2 = 3840, 2160
    canvas = make_radial_emerald_canvas(w2, h2, cx_frac=0.73, cy_frac=0.50)
    draw_dot_grid(canvas, step=84)
    add_ambient_glow(canvas, cx=w2 * 0.74, cy=h2 * 0.46, rx=840, ry=680, color=(16, 185, 129), max_alpha=0.22)
    add_ambient_glow(canvas, cx=w2 * 0.80, cy=h2 * 0.62, rx=640, ry=520, color=(245, 183, 39), max_alpha=0.14)
    add_ambient_glow(canvas, cx=w2 * 0.66, cy=h2 * 0.36, rx=460, ry=380, color=(244, 63, 94), max_alpha=0.07)
    draw_wing_network_nodes(canvas, scale=2.0)

    phone_cx, phone_cy = 2790, 1080

    # Circuit connectors linking 4 orbiting Season 2 stack badges
    conn = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    cd = ImageDraw.Draw(conn)
    badge_specs = [
        ("flutter", 2240, 560, (56, 189, 248, 225)),
        ("react", 3440, 540, (52, 211, 153, 225)),
        ("kotlin", 2220, 1580, (168, 85, 247, 225)),
        ("swift", 3460, 1560, (249, 115, 22, 225)),
    ]
    for _, bx, by, col in badge_specs:
        cd.line([(phone_cx, phone_cy), (bx, by)], fill=(col[0], col[1], col[2], 95), width=6)
        mid_x, mid_y = (phone_cx + bx) // 2, (phone_cy + by) // 2
        cd.ellipse([mid_x - 10, mid_y - 10, mid_x + 10, mid_y + 10], fill=(col[0], col[1], col[2], 185))
    canvas.alpha_composite(conn)

    # 1. Back Glassmorphic CI/CD & Production Telemetry Card
    ide_box = (2300, 480, 3420, 1530)
    draw_shadow_rect(canvas, ide_box, radius=44, blur=44, offset=(0, 28), alpha=175)
    ide_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(ide_layer)
    idraw.rounded_rectangle(ide_box, radius=44, fill=(13, 29, 34, 232), outline=(52, 211, 153, 130), width=4)
    idraw.rounded_rectangle([ide_box[0], ide_box[1], ide_box[2], ide_box[1] + 84], radius=44, fill=(18, 42, 46, 242))
    idraw.rectangle([ide_box[0], ide_box[1] + 44, ide_box[2], ide_box[1] + 86], fill=(18, 42, 46, 242))
    for i, dot_col in enumerate(((244, 63, 94, 255), (245, 183, 39, 255), (16, 185, 129, 255))):
        dx = ide_box[0] + 54 + i * 44
        dy = ide_box[1] + 42
        idraw.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=dot_col)

    # CI/CD Green Stage Pipeline strip inside IDE top band (far right side so visible next to phone)
    pipe_y = ide_box[1] + 150
    stage_xs = [ide_box[0] + 84, ide_box[0] + 280, ide_box[2] - 280, ide_box[2] - 94]
    idraw.line([(stage_xs[0], pipe_y), (stage_xs[-1], pipe_y)], fill=(52, 211, 153, 165), width=6)
    for si, sx in enumerate(stage_xs):
        scol = (245, 183, 39, 240) if si == len(stage_xs) - 1 else (16, 185, 129, 240)
        idraw.ellipse([sx - 20, pipe_y - 20, sx + 20, pipe_y + 20], fill=(13, 29, 34, 255), outline=scol, width=5)
        idraw.ellipse([sx - 7, pipe_y - 7, sx + 7, pipe_y + 7], fill=scol)

    # Syntax & Telemetry bars below pipeline row
    bar_rows = [
        (0, [(170, (52, 211, 153, 235)), (250, (245, 183, 39, 220))]),
        (1, [(150, (56, 189, 248, 220)), (310, (148, 178, 174, 180))]),
        (2, [(210, (16, 185, 129, 225)), (170, (245, 183, 39, 210)), (130, (244, 63, 94, 210))]),
        (2, [(290, (148, 178, 174, 165)), (210, (52, 211, 153, 215))]),
        (3, [(160, (245, 183, 39, 225)), (340, (52, 211, 153, 210))]),
        (2, [(260, (56, 189, 248, 210)), (180, (168, 85, 247, 200))]),
        (1, [(220, (52, 211, 153, 220)), (230, (148, 178, 174, 175))]),
        (0, [(190, (245, 183, 39, 215)), (280, (52, 211, 153, 200))]),
        (1, [(260, (56, 189, 248, 215)), (180, (244, 63, 94, 195))]),
        (0, [(140, (148, 178, 174, 165))]),
    ]
    ry = ide_box[1] + 224
    for indent, segs in bar_rows:
        rx = ide_box[0] + 64 + indent * 54
        for seg_w, seg_col in segs:
            if rx + seg_w < ide_box[2] - 48:
                idraw.rounded_rectangle([rx, ry, rx + seg_w, ry + 26], radius=13, fill=seg_col)
                rx += seg_w + 24
        ry += 72
    canvas.alpha_composite(ide_layer)

    # 2. Modern Smartphone Mockup in foreground (2.5D Live Tracking Route + Telemetry)
    ph_w, ph_h = 620, 1260
    ph_x0, ph_y0 = phone_cx - ph_w // 2, phone_cy - ph_h // 2
    ph_box = (ph_x0, ph_y0, ph_x0 + ph_w, ph_y0 + ph_h)
    draw_shadow_rect(canvas, ph_box, radius=88, blur=56, offset=(0, 36), alpha=215)

    ph = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    pd = ImageDraw.Draw(ph)
    pd.rounded_rectangle(ph_box, radius=88, fill=(24, 48, 52, 255), outline=(96, 224, 190, 200), width=6)
    scr = (ph_x0 + 24, ph_y0 + 24, ph_box[2] - 24, ph_box[3] - 24)
    pd.rounded_rectangle(scr, radius=68, fill=(10, 21, 26, 255), outline=(28, 60, 64, 255), width=3)

    # Dynamic Island
    di_w, di_h = 176, 44
    di_x0 = phone_cx - di_w // 2
    di_y0 = scr[1] + 24
    pd.rounded_rectangle([di_x0, di_y0, di_x0 + di_w, di_y0 + di_h], radius=22, fill=(4, 10, 12, 255))

    # Header abstract user avatar + pills
    pd.ellipse([scr[0] + 40, scr[1] + 102, scr[0] + 104, scr[1] + 166], fill=(16, 185, 129, 230))
    pd.rounded_rectangle([scr[0] + 128, scr[1] + 114, scr[0] + 350, scr[1] + 138], radius=12, fill=(226, 244, 238, 220))
    pd.rounded_rectangle([scr[0] + 128, scr[1] + 148, scr[0] + 265, scr[1] + 164], radius=8, fill=(148, 178, 174, 155))

    # Hero Live Map & Route Polyline card (reflects Ep 18 Live Tracking + Ep 12 Offline Cache)
    hero_card = (scr[0] + 36, scr[1] + 204, scr[2] - 36, scr[1] + 540)
    pd.rounded_rectangle(hero_card, radius=40, fill=(15, 58, 56, 248), outline=(52, 211, 153, 210), width=4)
    # Map street grid hints inside card
    for gy in range(hero_card[1] + 56, hero_card[3] - 30, 56):
        pd.line([(hero_card[0] + 28, gy), (hero_card[2] - 28, gy)], fill=(52, 211, 153, 42), width=2)
    for gx in range(hero_card[0] + 64, hero_card[2] - 40, 74):
        pd.line([(gx, hero_card[1] + 28), (gx, hero_card[3] - 28)], fill=(52, 211, 153, 42), width=2)
    # Live tracking curved route polyline
    route_pts = [
        (hero_card[0] + 58, hero_card[3] - 62),
        (hero_card[0] + 148, hero_card[3] - 96),
        (hero_card[0] + 216, hero_card[3] - 184),
        (hero_card[0] + 332, hero_card[3] - 208),
        (hero_card[2] - 66, hero_card[1] + 74),
    ]
    pd.line(route_pts, fill=(16, 185, 129, 255), width=12, joint="curve")
    pd.line(route_pts, fill=(252, 211, 77, 235), width=5, joint="curve")
    for r_i, (rx, ry) in enumerate(route_pts):
        if r_i == 0:
            pd.ellipse([rx - 14, ry - 14, rx + 14, ry + 14], fill=(56, 189, 248, 255), outline=(255, 255, 255, 245), width=4)
        elif r_i == len(route_pts) - 1:
            pd.ellipse([rx - 22, ry - 22, rx + 22, ry + 22], fill=(245, 183, 39, 95))
            pd.ellipse([rx - 14, ry - 14, rx + 14, ry + 14], fill=(245, 183, 39, 255), outline=(255, 255, 255, 255), width=4)
        else:
            pd.ellipse([rx - 8, ry - 8, rx + 8, ry + 8], fill=(255, 255, 255, 235))

    # Two Telemetry Cards below Hero Card (Security Guard Mint + Crashlytics Watch Gold)
    tile_y0 = hero_card[3] + 32
    tile_h = 220
    mid_gap = 24
    tile_w = (scr[2] - scr[0] - 72 - mid_gap) // 2
    for t_idx, accent in enumerate(((52, 211, 153, 240), (245, 183, 39, 240))):
        tx0 = scr[0] + 36 + t_idx * (tile_w + mid_gap)
        pd.rounded_rectangle([tx0, tile_y0, tx0 + tile_w, tile_y0 + tile_h], radius=34, fill=(18, 38, 44, 240), outline=(52, 211, 153, 85), width=3)
        pd.ellipse([tx0 + 28, tile_y0 + 28, tx0 + 76, tile_y0 + 76], fill=accent)
        pd.rounded_rectangle([tx0 + 28, tile_y0 + 108, tx0 + tile_w - 34, tile_y0 + 134], radius=13, fill=(226, 244, 238, 215))
        pd.rounded_rectangle([tx0 + 28, tile_y0 + 152, tx0 + tile_w - 78, tile_y0 + 172], radius=10, fill=(148, 178, 174, 150))

    # Wide Cold-Start & Size Shrink progress bar card
    prog_y0 = tile_y0 + tile_h + 30
    prog_box = (scr[0] + 36, prog_y0, scr[2] - 36, prog_y0 + 146)
    pd.rounded_rectangle(prog_box, radius=32, fill=(18, 38, 44, 240), outline=(245, 183, 39, 100), width=3)
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 34, prog_box[0] + 290, prog_box[1] + 58], radius=12, fill=(226, 244, 238, 215))
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 84, prog_box[2] - 32, prog_box[1] + 108], radius=12, fill=(10, 22, 26, 255))
    pd.rounded_rectangle([prog_box[0] + 32, prog_box[1] + 84, prog_box[0] + 380, prog_box[1] + 108], radius=12, fill=(16, 185, 129, 245))

    # Bottom capsule nav
    nav_y0 = scr[3] - 122
    nav_box = (scr[0] + 64, nav_y0, scr[2] - 64, nav_y0 + 82)
    pd.rounded_rectangle(nav_box, radius=41, fill=(18, 38, 44, 245), outline=(52, 211, 153, 105), width=3)
    for n_i in range(4):
        nx = nav_box[0] + 86 + n_i * 90
        ny = (nav_box[1] + nav_box[3]) // 2
        ncol = (52, 211, 153, 255) if n_i == 1 else (148, 178, 174, 160)
        nr = 16 if n_i == 1 else 12
        pd.ellipse([nx - nr, ny - nr, nx + nr, ny + nr], fill=ncol)

    canvas.alpha_composite(ph)

    # 3. 4 Orbiting Stack Badges (Flutter, React, Kotlin, Swift)
    for key, bx, by, ring_col in badge_specs:
        add_ambient_glow(canvas, cx=bx, cy=by, rx=165, ry=165, color=ring_col[:3], max_alpha=0.22)
        card_r = 96
        box = (bx - card_r, by - card_r, bx + card_r, by + card_r)
        draw_shadow_rect(canvas, box, radius=44, blur=26, offset=(0, 14), alpha=170)
        b_layer = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
        bd = ImageDraw.Draw(b_layer)
        bd.rounded_rectangle(box, radius=44, fill=(13, 29, 34, 244), outline=ring_col, width=5)
        canvas.alpha_composite(b_layer)

        logo_im = load_logo_tight(STACK_LOGOS[key], target_h=112)
        if logo_im.width > 122:
            sc = 122 / logo_im.width
            logo_im = logo_im.resize((122, max(8, int(round(logo_im.height * sc)))), Image.Resampling.LANCZOS)
        canvas.alpha_composite(logo_im, (bx - logo_im.width // 2, by - logo_im.height // 2))

    # 4. Gold Sparkles + Right-Center Vector Security Shield Icon
    sp = Image.new("RGBA", (w2, h2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sp)
    sx, sy = 3190, 390
    sd.polygon(
        [(sx, sy - 64), (sx + 18, sy - 18), (sx + 64, sy), (sx + 18, sy + 18),
         (sx, sy + 64), (sx - 18, sy + 18), (sx - 64, sy), (sx - 18, sy - 18)],
        fill=(252, 211, 77, 245),
    )
    sx2, sy2 = 3275, 330
    sd.polygon(
        [(sx2, sy2 - 28), (sx2 + 8, sy2 - 8), (sx2 + 28, sy2), (sx2 + 8, sy2 + 8),
         (sx2, sy2 + 28), (sx2 - 8, sy2 + 8), (sx2 - 28, sy2), (sx2 - 8, sy2 - 8)],
        fill=(52, 211, 153, 240),
    )

    lx, ly = 3570, 1050
    sd.ellipse([lx - 58, ly - 58, lx + 58, ly + 58], fill=(13, 34, 38, 240), outline=(52, 211, 153, 235), width=5)
    shield_pts = [(lx, ly - 32), (lx + 26, ly - 20), (lx + 24, ly + 8), (lx, ly + 32), (lx - 24, ly + 8), (lx - 26, ly - 20)]
    sd.polygon(shield_pts, outline=(252, 211, 77, 255), fill=(16, 185, 129, 90), width=4)
    sd.line([(lx - 10, ly + 2), (lx - 2, ly + 11), (lx + 14, ly - 9)], fill=(252, 211, 77, 255), width=5)
    canvas.alpha_composite(sp)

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
    scrim_arr[:, :, 0] = OBSIDIAN_DARK[0]
    scrim_arr[:, :, 1] = OBSIDIAN_DARK[1]
    scrim_arr[:, :, 2] = OBSIDIAN_DARK[2]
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
    draw.rectangle([cur_x, bar_y, cur_x + 3, bar_y + bar_h], fill=(52, 211, 153, 255))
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
    fill_rgba: Tuple[int, int, int, int] = (14, 54, 48, 240),
    outline_rgba: Tuple[int, int, int, int] = (52, 211, 153, 235),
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
    canvas = apply_left_scrim(base, x_solid_end=640, x_fade_end=1040, max_alpha=0.88)

    draw = ImageDraw.Draw(canvas)
    x0 = 225
    draw.rectangle([x0, 184, 880, 187], fill=(52, 211, 153, 185))

    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=208, logo_h=60, tag_size=26)
    cur_y += 22

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 2  •  រដូវកាលទី ២  •  10 EPISODES  •  2027",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=20,
        pad_x=20,
        pad_y=8,
        max_width=650,
    )
    cur_y = pill_bottom + 20

    t1 = render_text_sprite(
        "វិស្វកម្ម Mobile App កម្រិតផលិតកម្ម",
        cache_dir,
        font_size=37,
        max_width=675,
        hex_color=MINT_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t1, (x0, cur_y))
    cur_y += t1.height + 6

    t2 = render_text_sprite(
        "ពី Junior ទៅ Senior 2027",
        cache_dir,
        font_size=44,
        max_width=660,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t2, (x0, cur_y))
    cur_y += t2.height + 22

    pillars = render_text_sprite(
        "Crashlytics  •  System Design  •  Security  •  CI/CD",
        cache_dir,
        font_size=22,
        max_width=660,
        hex_color=AMBER_HEX,
        shadow=1,
        font_name="AvenirNext-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 12

    sub = render_text_sprite(
        "PUSH & DEEP LINKS  •  CLEAN ARCH  •  WEBSOCKETS  •  ROADMAP",
        cache_dir,
        font_size=16,
        max_width=660,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(sub, (x0, cur_y))
    draw.rectangle([x0, cur_y + sub.height + 20, 880, cur_y + sub.height + 23], fill=(245, 183, 39, 185))

    out_path = BRAND_DIR / "facebook_season2_cover_1640x924.png"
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

    canvas = make_radial_emerald_canvas(w, h, cx_frac=0.58, cy_frac=0.50)
    draw_dot_grid(canvas, step=72)
    add_ambient_glow(canvas, cx=1780, cy=720, rx=420, ry=260, color=(16, 185, 129), max_alpha=0.17)
    draw_wing_network_nodes(canvas, scale=1.15)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([380, 488, 2180, 490], fill=(52, 211, 153, 115))
    draw.rectangle([380, 950, 2180, 952], fill=(245, 183, 39, 115))

    tech_patch = make_feathered_tech_patch(art_rgb, target_w=565, target_h=416)
    px = sz_x1 - tech_patch.width - 12
    py = sz_y0 + (423 - tech_patch.height) // 2
    canvas.alpha_composite(tech_patch, (px, py))

    x0 = sz_x0 + 38
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=sz_y0 + 26, logo_h=54, tag_size=24)
    cur_y += 18

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 2  •  រដូវកាលទី ២  •  10 EPISODES  •  2027",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=20,
        pad_x=20,
        pad_y=7,
    )
    cur_y = pill_bottom + 18

    headline = render_text_sprite(
        "វិស្វកម្ម Mobile App ពី Junior ទៅ Senior",
        cache_dir,
        font_size=40,
        max_width=890,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(headline, (x0, cur_y))
    cur_y += headline.height + 16

    pillars = render_text_sprite(
        "System Design  •  Security  •  CI/CD  •  WebSockets",
        cache_dir,
        font_size=22,
        max_width=880,
        hex_color=MINT_BRIGHT_HEX,
        shadow=1,
        font_name="AvenirNext-Bold",
    )
    canvas.alpha_composite(pillars, (x0, cur_y))
    cur_y += pillars.height + 12

    sub = render_text_sprite(
        "CRASHLYTICS  •  CLEAN ARCH  •  PERFORMANCE  •  2027 ROADMAP",
        cache_dir,
        font_size=17,
        max_width=880,
        hex_color=AMBER_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(sub, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season2_banner_2560x1440.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)

    scratch_dir = Path("/Users/htb/.gemini/antigravity/brain/9d66b260-8539-47a8-ab37-4528af09012e/scratch")
    scratch_dir.mkdir(parents=True, exist_ok=True)
    verify_im = canvas.copy()
    vd = ImageDraw.Draw(verify_im)
    vd.rectangle([sz_x0, sz_y0, sz_x1, sz_y1], outline=(52, 211, 153, 255), width=4)
    vd.rectangle([0, sz_y0, w - 1, sz_y1], outline=(255, 180, 0, 185), width=2)
    verify_path = scratch_dir / "verify_tech_s2_yt_banner_safezone.png"
    verify_im.convert("RGB").save(str(verify_path), format="PNG")
    return out_path, verify_path


def generate_playlist_cover(art_rgb: Image.Image, cache_dir: Path) -> Path:
    w, h = 1280, 720
    base = aspect_fill(art_rgb, w, h).convert("RGBA")
    canvas = apply_left_scrim(base, x_solid_end=460, x_fade_end=820, max_alpha=0.88)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([0, 0, w - 1, 5], fill=(16, 185, 129, 235))
    draw.rectangle([0, h - 6, w - 1, h - 1], fill=(245, 183, 39, 235))

    x0 = 64
    cur_y = draw_brand_row(canvas, cache_dir, x=x0, y=64, logo_h=56, tag_size=24)
    cur_y += 28

    _, pill_bottom = draw_pill(
        canvas,
        "SEASON 2  •  រដូវកាលទី ២  •  10 EPISODES  •  2027",
        cache_dir,
        x=x0,
        y=cur_y,
        font_size=20,
        pad_x=22,
        pad_y=9,
    )
    cur_y = pill_bottom + 26

    t1 = render_text_sprite(
        "វិស្វកម្ម Mobile App",
        cache_dir,
        font_size=56,
        max_width=650,
        hex_color=MINT_BRIGHT_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t1, (x0, cur_y))
    cur_y += t1.height + 6

    t2 = render_text_sprite(
        "ពី Junior ទៅ Senior",
        cache_dir,
        font_size=52,
        max_width=650,
        hex_color=WHITE_HEX,
        shadow=1,
        font_name="Battambang-Black",
    )
    canvas.alpha_composite(t2, (x0, cur_y))
    cur_y += t2.height + 30

    chip_x = x0
    for chip in ("System Design", "App Security", "CI/CD & Perf", "2027 Roadmap"):
        right_x, _ = draw_pill(
            canvas,
            chip,
            cache_dir,
            x=chip_x,
            y=cur_y,
            font_size=17,
            font_name="AvenirNext-Bold",
            hex_color=WHITE_HEX,
            fill_rgba=(14, 48, 44, 238),
            outline_rgba=(52, 211, 153, 230),
            pad_x=15,
            pad_y=8,
            max_width=240,
        )
        chip_x = right_x + 12

    cur_y += 66
    footer = render_text_sprite(
        "KHMER TECH EXPLAINERS  •  EP 11–EP 20  •  EVERY SATURDAY 8:00 PM",
        cache_dir,
        font_size=17,
        max_width=650,
        hex_color=MUTED_HEX,
        shadow=0,
        font_name="AvenirNext-DemiBold",
    )
    canvas.alpha_composite(footer, (x0, cur_y))

    out_path = BRAND_DIR / "youtube_season2_playlist_cover_1280x720.png"
    canvas.convert("RGB").save(str(out_path), format="PNG", optimize=True)
    return out_path


def main() -> None:
    if not LOGO_PATH.exists():
        raise FileNotFoundError(f"Missing Tech Time logo: {LOGO_PATH}")
    for k, p in STACK_LOGOS.items():
        if not p.exists():
            raise FileNotFoundError(f"Missing stack logo ({k}): {p}")

    art_path = build_season2_tech_artwork()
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

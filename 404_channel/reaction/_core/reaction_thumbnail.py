"""
404 Channel Thumbnail Generator (YouTube 16:9 & Reels 4:5)
Location: 404_channel/reaction/_core/reaction_thumbnail.py

Generates Universe 404 style thumbnails matching the reference layouts
(ref_01_2lip, ref_02_kwan, ref_03_vanthan) using textured backgrounds from
assets/background/, bold white sticker outlines around Reaksa (Alex) & Sitha,
official MV still framing, and tilted CoreText Khmer punchlines.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
ROOT_DIR = CHANNEL_DIR.parent

if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from character_sprites import load_character_sprites
from reaction_engine import render_khmer_flex


def _load_bg_cover(bg_path: Path, w: int, h: int, tint_rgb: Tuple[int, int, int], strength: float = 0.52) -> Image.Image:
    if bg_path.exists():
        bgr = cv2.imread(str(bg_path))
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        sh, sw = rgb.shape[:2]
        sc = max(w / sw, h / sh)
        nw, nh = int(round(sw * sc)), int(round(sh * sc))
        res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
        x0, y0 = (nw - w) // 2, (nh - h) // 2
        arr = res[y0 : y0 + h, x0 : x0 + w].astype(np.float32)
    else:
        arr = np.full((h, w, 3), 120.0, dtype=np.float32)
    tint = np.array(tint_rgb, dtype=np.float32)[None, None, :]
    blended = arr * (1.0 - strength) + tint * strength
    return Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")


def _pil_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in [
        "/System/Library/Fonts/Supplemental/Impact.ttf",
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        str(ROOT_DIR / "assets" / "fonts" / "Battambang-Black.ttf"),
    ]:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def _add_sticker_outline(
    im: Image.Image,
    outline_px: int = 10,
    outline_rgba: Tuple[int, int, int, int] = (255, 255, 255, 255),
    shadow: bool = True,
) -> Image.Image:
    """Add crisp sticker-style thick white/gold outline + optional drop shadow."""
    pad = outline_px + (16 if shadow else 4)
    cw, ch = im.width + pad * 2, im.height + pad * 2
    padded = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    padded.alpha_composite(im, (pad, pad))

    alpha = np.asarray(padded.getchannel("A"), dtype=np.uint8)
    ksize = outline_px * 2 + 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
    dilated = cv2.dilate(alpha, kernel, iterations=1)

    outline_layer = Image.new("RGBA", (cw, ch), outline_rgba)
    outline_layer.putalpha(Image.fromarray(dilated, mode="L"))

    out = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    if shadow:
        sh_alpha = (dilated.astype(np.float32) * 0.55).astype(np.uint8)
        sh_im = Image.new("RGBA", (cw, ch), (8, 10, 16, 255))
        sh_im.putalpha(Image.fromarray(sh_alpha, mode="L"))
        sh_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sh_layer.paste(sh_im, (6, 8))
        sh_layer = sh_layer.filter(ImageFilter.GaussianBlur(radius=4.5))
        out.alpha_composite(sh_layer)

    out.alpha_composite(outline_layer)
    out.alpha_composite(padded)
    return out


def _render_outlined_text_pil(
    text: str,
    size: int,
    fill: Tuple[int, int, int, int],
    outline_px: int = 8,
    outline_rgba: Tuple[int, int, int, int] = (255, 255, 255, 255),
) -> Image.Image:
    font = _pil_font(size)
    tmp = Image.new("RGBA", (10, 10), (0, 0, 0, 0))
    dtmp = ImageDraw.Draw(tmp)
    bb = dtmp.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad = 20
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad - bb[0], pad - bb[1]), text, font=font, fill=fill)
    return _add_sticker_outline(im, outline_px=outline_px, outline_rgba=outline_rgba, shadow=True)


def _draw_host_bust(
    canvas: Image.Image,
    sprite: Image.Image,
    cx: int,
    bottom_y: int,
    head_size: int,
    shoulder_color: Tuple[int, int, int, int],
    vest_color: Tuple[int, int, int, int],
) -> None:
    """Compose cartoon host with clean rounded streetwear torso + white sticker outline."""
    bw = int(round(head_size * 1.16))
    bh = int(round(head_size * 1.24))
    unit = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ud = ImageDraw.Draw(unit)

    ucx = bw // 2
    sh_top = int(round(head_size * 0.72))
    # Clean solid rounded streetwear hoodie/tee upper-body bust (no dangling polygons)
    ud.pieslice([18, sh_top, bw - 18, bh + 55], start=180, end=360, fill=shoulder_color)
    # Clean V-collar trim strictly inside the torso
    ud.polygon(
        [(ucx - 42, sh_top + 4), (ucx, sh_top + 48), (ucx + 42, sh_top + 4)],
        fill=vest_color,
    )
    # Subtle neckline highlight
    ud.line(
        [(ucx - 42, sh_top + 4), (ucx, sh_top + 48), (ucx + 42, sh_top + 4)],
        fill=(255, 255, 255, 160),
        width=4,
    )
    # Neck
    ud.rounded_rectangle([ucx - 24, sh_top - 16, ucx + 24, sh_top + 22], radius=12, fill=(214, 158, 120, 255))

    sp = sprite.resize((head_size, head_size), Image.Resampling.LANCZOS)
    unit.alpha_composite(sp, (ucx - head_size // 2, 0))

    outlined = _add_sticker_outline(unit, outline_px=7, outline_rgba=(255, 255, 255, 255), shadow=True)
    canvas.alpha_composite(outlined, (cx - outlined.width // 2, bottom_y - outlined.height + 20))


def _load_mv_still(mv_still_path: Path, target_w: int, target_h: int) -> Image.Image:
    bgr = cv2.imread(str(mv_still_path))
    if bgr is None:
        raise FileNotFoundError(f"MV still not found: {mv_still_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sh, sw = rgb.shape[:2]
    sc = max(target_w / sw, target_h / sh)
    nw, nh = int(round(sw * sc)), int(round(sh * sc))
    res = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (nw - target_w) // 2, (nh - target_h) // 2
    return Image.fromarray(res[y0 : y0 + target_h, x0 : x0 + target_w], mode="RGB").convert("RGBA")


def generate_thumbnails(ep_dir: Path) -> Dict[str, Path]:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "thumb_text_cache"

    reaksa = load_character_sprites("reaksa")
    sitha = load_character_sprites("sitha")

    mv_frames_dir = out_dir / "mv_frames"
    still_main = mv_frames_dir / str(ep.get("thumb_mv_still", "03_khat_sokhim.png"))
    still_alt = mv_frames_dir / str(ep.get("thumb_mv_still_alt", "07_band_jam.png"))
    if not still_main.exists():
        still_main = out_dir / "source_mv.png"
    if not still_alt.exists():
        still_alt = still_main

    bg_left_path = ROOT_DIR / str(ep.get("thumb_bg_left", "assets/background/img022.jpg"))
    bg_right_path = ROOT_DIR / str(ep.get("thumb_bg_right", "assets/background/img034.jpg"))
    bg_reel_path = ROOT_DIR / str(ep.get("thumb_bg_reel", "assets/background/img023.jpg"))

    hook_km = str(ep.get("thumb_hook_km", "ញាក់សាច់!"))
    artist_line = str(ep.get("thumb_artist_line", "ALL3RGY ft. SONGHA & KHAT SOKHIM"))
    song_title = str(ep.get("thumb_song_title", "2000s"))

    # ==================== 1. YOUTUBE 16:9 THUMBNAIL (1280x720) ====================
    W16, H16 = 1280, 720
    split_x = 584
    left_panel = _load_bg_cover(bg_left_path, split_x, H16, tint_rgb=(218, 178, 172), strength=0.44)
    right_panel = _load_bg_cover(bg_right_path, W16 - split_x, H16, tint_rgb=(24, 24, 34), strength=0.72)

    yt = Image.new("RGBA", (W16, H16), (20, 20, 28, 255))
    yt.alpha_composite(left_panel, (0, 0))
    yt.alpha_composite(right_panel, (split_x, 0))

    # Giant faded "404" background stencil behind left hosts (matching ref_01_2lip)
    f_giant = _pil_font(290)
    ghost = Image.new("RGBA", (split_x, H16), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ghost)
    gd.text((22, 165), "404", font=f_giant, fill=(22, 72, 68, 95))
    yt.alpha_composite(ghost, (0, 0))

    # Crisp split seam
    yd = ImageDraw.Draw(yt)
    yd.rectangle([split_x - 3, 0, split_x + 3, H16], fill=(255, 255, 255, 240))

    # Top-left 404 bold logo
    logo_404 = _render_outlined_text_pil("404", 76, fill=(255, 255, 255, 255), outline_px=5, outline_rgba=(20, 22, 32, 240))
    yt.alpha_composite(logo_404, (24, 16))

    # Right half top: Artist & song banner (matching ref_02_kwan)
    art_im = _render_outlined_text_pil(artist_line, 33, fill=(255, 138, 28, 255), outline_px=5, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(art_im, (split_x + (W16 - split_x - art_im.width) // 2, 18))

    # Right half framed MV still (Khat Sokhim + bandage lead) + inset mini jam still
    mv_w, mv_h = 636, 358
    mv_box = Image.new("RGBA", (mv_w + 16, mv_h + 16), (255, 255, 255, 255))
    mv_still = _load_mv_still(still_main, mv_w, mv_h)
    mv_box.alpha_composite(mv_still, (8, 8))
    # Subtle drop shadow
    mv_sh = Image.new("RGBA", (mv_box.width + 24, mv_box.height + 24), (0, 0, 0, 0))
    msd = ImageDraw.Draw(mv_sh)
    msd.rectangle([14, 16, 14 + mv_box.width, 16 + mv_box.height], fill=(0, 0, 0, 155))
    mv_sh = mv_sh.filter(ImageFilter.GaussianBlur(radius=6))
    mv_sh.alpha_composite(mv_box, (8, 8))
    yt.alpha_composite(mv_sh, (split_x + 22, 92))

    # Bottom-right: Big song title + "REACTION" stamp (auto-stack if title is longer than "2000s")
    rw = W16 - split_x
    song_im = _render_outlined_text_pil(f"\"{song_title}\"", 56, fill=(255, 220, 55, 255), outline_px=6, outline_rgba=(20, 20, 28, 255))
    if song_im.width <= 172:
        react_im = _render_outlined_text_pil("REACTION", 92, fill=(240, 42, 30, 255), outline_px=8, outline_rgba=(255, 255, 255, 255))
        yt.alpha_composite(song_im, (split_x + 28, 492))
        yt.alpha_composite(react_im, (split_x + 206, 514))
    else:
        sz_s = 42
        while sz_s >= 24:
            song_im = _render_outlined_text_pil(f"\"{song_title}\"", sz_s, fill=(255, 220, 55, 255), outline_px=5, outline_rgba=(20, 20, 28, 255))
            if song_im.width <= rw - 48:
                break
            sz_s -= 3
        react_im = _render_outlined_text_pil("REACTION", 82, fill=(240, 42, 30, 255), outline_px=8, outline_rgba=(255, 255, 255, 255))
        yt.alpha_composite(song_im, (split_x + (rw - song_im.width) // 2, 470))
        yt.alpha_composite(react_im, (split_x + (rw - react_im.width) // 2, 528))

    # Bottom-right subtle Khmer credit strip
    km_sub = render_khmer_flex("Alex & ស៊ីថា • 404 CHANNEL", cache_dir, "yt_sub_alex", font_size=26, max_width=640, hex_color="E8ECF5", align="center", shadow=1, font_name="Battambang-Bold")
    yt.alpha_composite(km_sub, (split_x + (rw - km_sub.width) // 2, 650))

    # Left half foreground: Reaksa (AMAZING) & Sitha (LAUGH) busts (clean lower-left)
    _draw_host_bust(yt, reaksa["amazing"], cx=168, bottom_y=692, head_size=268, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(yt, sitha["laugh"], cx=404, bottom_y=692, head_size=268, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    # Left bottom host tag
    hosts_im = _render_outlined_text_pil("ALEX & SITHA", 42, fill=(255, 118, 24, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    yt.alpha_composite(hosts_im, ((split_x - hosts_im.width) // 2, 612))

    # Upper-seam tilted Khmer hook word ("ញាក់សាច់!") above Sitha's head (100% unobstructed)
    kh_hook_raw = render_khmer_flex(hook_km, cache_dir, "yt_hook_km", font_size=76, max_width=460, hex_color="FF5500", align="center", shadow=0, font_name="Battambang-Black")
    kh_hook_stk = _add_sticker_outline(kh_hook_raw, outline_px=9, outline_rgba=(255, 255, 255, 255), shadow=True)
    kh_hook_rot = kh_hook_stk.rotate(12, resample=Image.Resampling.BICUBIC, expand=True)
    yt.alpha_composite(kh_hook_rot, (split_x - kh_hook_rot.width // 2 - 48, 44))

    yt_path = out_dir / "thumbnail_youtube_16x9.png"
    yt.convert("RGB").save(yt_path, format="PNG", optimize=True)

    # ==================== 2. REELS / YOUTUBE 4:5 THUMBNAIL (1080x1350) ====================
    W45, H45 = 1080, 1350
    r45 = _load_bg_cover(bg_reel_path, W45, H45, tint_rgb=(36, 30, 38), strength=0.48)
    r_top_tint = _load_bg_cover(bg_left_path, W45, 580, tint_rgb=(218, 174, 166), strength=0.40)
    r45.alpha_composite(r_top_tint, (0, 0))
    rd = ImageDraw.Draw(r45)
    rd.rectangle([0, 578, W45, 584], fill=(255, 255, 255, 240))

    # Top header: 404 + REACTION
    r_404 = _render_outlined_text_pil("404", 74, fill=(255, 255, 255, 255), outline_px=5, outline_rgba=(20, 22, 32, 245))
    r_react = _render_outlined_text_pil("REACTION", 86, fill=(242, 42, 30, 255), outline_px=8, outline_rgba=(255, 255, 255, 255))
    r45.alpha_composite(r_404, (44, 34))
    r45.alpha_composite(r_react, (W45 - r_react.width - 42, 26))

    # Artist & Song banner
    r_art = _render_outlined_text_pil(artist_line, 36, fill=(255, 132, 28, 255), outline_px=6, outline_rgba=(255, 255, 255, 255))
    r_song = _render_outlined_text_pil(f"{song_title}  •  OFFICIAL MV", 44, fill=(255, 222, 65, 255), outline_px=6, outline_rgba=(18, 20, 28, 255))
    r45.alpha_composite(r_art, ((W45 - r_art.width) // 2, 138))
    r45.alpha_composite(r_song, ((W45 - r_song.width) // 2, 198))

    # Center framed MV hero shot (16:9 card)
    rmv_w, rmv_h = 960, 540
    rmv_box = Image.new("RGBA", (rmv_w + 18, rmv_h + 18), (255, 255, 255, 255))
    rmv_box.alpha_composite(_load_mv_still(still_alt, rmv_w, rmv_h), (9, 9))
    rmv_sh = Image.new("RGBA", (rmv_box.width + 24, rmv_box.height + 24), (0, 0, 0, 0))
    rmsd = ImageDraw.Draw(rmv_sh)
    rmsd.rectangle([14, 16, 14 + rmv_box.width, 16 + rmv_box.height], fill=(0, 0, 0, 175))
    rmv_sh = rmv_sh.filter(ImageFilter.GaussianBlur(radius=7))
    rmv_sh.alpha_composite(rmv_box, (8, 8))
    r45.alpha_composite(rmv_sh, ((W45 - rmv_sh.width) // 2, 284))

    # Bottom dual hosts Reaksa (AMAZING) & Sitha (LAUGH)
    _draw_host_bust(r45, reaksa["amazing"], cx=306, bottom_y=1306, head_size=304, shoulder_color=(42, 46, 58, 255), vest_color=(28, 32, 44, 255))
    _draw_host_bust(r45, sitha["laugh"], cx=774, bottom_y=1306, head_size=304, shoulder_color=(36, 48, 62, 255), vest_color=(24, 34, 46, 255))

    # Tilted Khmer hook drawn AFTER hosts, centered cleanly across bottom edge of MV card
    r_hook_raw = render_khmer_flex(hook_km, cache_dir, "r45_hook_km", font_size=84, max_width=520, hex_color="FF5500", align="center", shadow=0, font_name="Battambang-Black")
    r_hook_stk = _add_sticker_outline(r_hook_raw, outline_px=10, outline_rgba=(255, 255, 255, 255), shadow=True)
    r_hook_rot = r_hook_stk.rotate(8, resample=Image.Resampling.BICUBIC, expand=True)
    r45.alpha_composite(r_hook_rot, ((W45 - r_hook_rot.width) // 2, 762))

    r_hosts = _render_outlined_text_pil("ALEX  ft.  SITHA", 54, fill=(255, 118, 24, 255), outline_px=7, outline_rgba=(255, 255, 255, 255))
    r45.alpha_composite(r_hosts, ((W45 - r_hosts.width) // 2, 1236))

    r45_path = out_dir / "thumbnail_reel_4x5.png"
    r45.convert("RGB").save(r45_path, format="PNG", optimize=True)

    print(f"[THUMB DONE] YouTube 16:9 -> {yt_path.name} ({W16}x{H16})")
    print(f"[THUMB DONE] Reel 4:5     -> {r45_path.name} ({W45}x{H45})")
    return {"youtube_16x9": yt_path, "reel_4x5": r45_path}

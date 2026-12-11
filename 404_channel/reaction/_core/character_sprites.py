"""
404 Channel Character Sprite Extractor & Loader
Location: 404_channel/reaction/_core/character_sprites.py

Extracts the 3x3 expression sheets (`reaksa_sheet.jpg` and `sitha_sheet.jpg`)
into clean, aligned 440x440 transparent RGBA PNGs (normal, happy, laugh, sad,
cry, mad, shy, amazing, cool), removing the bottom label text while keeping
interior whites (eyes, teeth, tears) 100% opaque and defringed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

CHANNEL_DIR = Path(__file__).resolve().parents[2]
CHAR_ASSETS_DIR = CHANNEL_DIR / "assets" / "characters"
SPRITE_SIZE = 440

EXPRESSIONS: List[str] = [
    "normal", "happy", "laugh",
    "sad", "cry", "mad",
    "shy", "amazing", "cool",
]

SHEET_FILES: Dict[str, str] = {
    "reaksa": "reaksa_sheet.jpg",
    "sitha": "sitha_sheet.jpg",
}


def _extract_cell_head(cell_rgb: np.ndarray) -> Tuple[Image.Image, Tuple[int, int, int, int]]:
    """Extract head RGBA from a single 3x3 cell, discarding bottom text label."""
    h, w = cell_rgb.shape[:2]

    # Sample background color from outer corners of the cell
    m = max(12, min(h, w) // 24)
    corners = np.vstack([
        cell_rgb[:m, :m].reshape(-1, 3),
        cell_rgb[:m, -m:].reshape(-1, 3),
        cell_rgb[-m:, :m].reshape(-1, 3),
        cell_rgb[-m:, -m:].reshape(-1, 3),
    ]).astype(np.float32)
    bg_rgb = np.median(corners, axis=0)

    diff = np.linalg.norm(cell_rgb.astype(np.float32) - bg_rgb[None, None, :], axis=2)

    # Identify main head component (strong distance mask)
    fg_mask = (diff > 20.0).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)

    if num_labels <= 1:
        raise RuntimeError("No foreground head found in character sheet cell")

    # Largest component in upper 85% of cell is the head
    best_lbl = 1
    best_area = -1
    for lbl in range(1, num_labels):
        x, y, bw, bh, area = stats[lbl]
        cy = y + bh * 0.5
        if cy < h * 0.82 and area > best_area:
            best_area = int(area)
            best_lbl = lbl

    hx, hy, hw, hh, _ = stats[best_lbl]
    head_bottom = int(hy + hh)

    # Cut off everything below the head+gap (the label text sits below a clear horizontal gap)
    # and also mask any stray text pixels from the row above near the top edge of the cell.
    cutoff_y = min(h, head_bottom + max(6, h // 45))
    row_fg_counts = fg_mask.sum(axis=1)
    max_noise = max(2, w // 120)
    for r in range(max(0, head_bottom - 4), min(h, head_bottom + max(18, h // 12))):
        if row_fg_counts[r] <= max_noise:
            cutoff_y = r
            break

    top_cut_y = 0
    for r in range(max(0, int(hy) - 2), -1, -1):
        if row_fg_counts[r] <= max_noise:
            top_cut_y = r
            break

    work_rgb = cell_rgb.copy()
    if top_cut_y > 0:
        work_rgb[:top_cut_y, :] = bg_rgb.astype(np.uint8)
    if cutoff_y < h:
        work_rgb[cutoff_y:, :] = bg_rgb.astype(np.uint8)

    # Recompute difference on text-free image and flood-fill background from cell borders
    work_diff = np.linalg.norm(work_rgb.astype(np.float32) - bg_rgb[None, None, :], axis=2)
    is_bg_candidate = (work_diff <= 18.0).astype(np.uint8)

    # Ensure border pixels are treated as background seed
    is_bg_candidate[0, :] = 1
    is_bg_candidate[-1, :] = 1
    is_bg_candidate[:, 0] = 1
    is_bg_candidate[:, -1] = 1

    # Connected components of background candidates; keep only components touching borders
    bg_num, bg_labels = cv2.connectedComponents(is_bg_candidate, connectivity=4)
    border_labels = set(np.unique(bg_labels[0, :])) | set(np.unique(bg_labels[-1, :])) | set(np.unique(bg_labels[:, 0])) | set(np.unique(bg_labels[:, -1]))
    border_labels.discard(0)
    outside_bg = np.isin(bg_labels, list(border_labels))

    # Build smooth anti-aliased alpha around the exterior boundary
    alpha = np.where(outside_bg, 0.0, 255.0).astype(np.float32)

    # Soften 1.5px transition on pixels directly bordering outside_bg that have low color diff
    dilated_fg = cv2.dilate((~outside_bg).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
    edge_band = dilated_fg & (~outside_bg) & (work_diff < 52.0)
    # Smoothly map diff [16..52] -> alpha [0..255] on the outer 1px rim
    eroded_fg = cv2.erode((~outside_bg).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1) > 0
    rim = (~outside_bg) & (~eroded_fg)
    rim_alpha = np.clip((work_diff - 14.0) / 34.0, 0.0, 1.0) * 255.0
    alpha[rim] = np.where(work_diff[rim] < 48.0, rim_alpha[rim], 255.0)

    # Defringe rim pixels against off-white bg_rgb so dark backgrounds show no light halo
    out_rgb = work_rgb.astype(np.float32)
    a_norm = np.clip(alpha / 255.0, 0.05, 1.0)[..., None]
    defringed = np.clip((out_rgb - (1.0 - a_norm) * bg_rgb[None, None, :]) / a_norm, 0, 255)
    out_rgb = np.where(rim[..., None] & (alpha[..., None] < 245.0), defringed, out_rgb)

    rgba = np.dstack([out_rgb.astype(np.uint8), np.clip(alpha, 0, 255).astype(np.uint8)])

    # Crop tightly around non-zero alpha
    ys, xs = np.where(rgba[..., 3] > 8)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    cropped = Image.fromarray(rgba[y0:y1, x0:x1], mode="RGBA")
    return cropped, (x0, y0, x1, y1)


def extract_character_sheet(character: str, force: bool = False) -> Dict[str, Path]:
    char = character.lower()
    if char not in SHEET_FILES:
        raise ValueError(f"Unknown character '{character}'. Expected one of {list(SHEET_FILES)}")

    sheet_path = CHAR_ASSETS_DIR / SHEET_FILES[char]
    if not sheet_path.exists():
        raise FileNotFoundError(f"Character sheet not found: {sheet_path}")

    out_dir = CHAR_ASSETS_DIR / char
    out_dir.mkdir(parents=True, exist_ok=True)

    existing = {expr: out_dir / f"{expr}.png" for expr in EXPRESSIONS}
    if not force and all(p.exists() for p in existing.values()):
        return existing

    bgr = cv2.imread(str(sheet_path))
    if bgr is None:
        raise RuntimeError(f"Failed to read sheet image: {sheet_path}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    sh, sw = rgb.shape[:2]
    cw, ch = sw / 3.0, sh / 3.0

    raw_crops: List[Tuple[str, Image.Image]] = []
    max_h = 1
    max_w = 1
    for idx, expr in enumerate(EXPRESSIONS):
        r, c = divmod(idx, 3)
        x0 = int(round(c * cw))
        x1 = int(round((c + 1) * cw))
        y0 = int(round(r * ch))
        y1 = int(round((r + 1) * ch))
        cell = rgb[y0:y1, x0:x1]
        crop_im, _ = _extract_cell_head(cell)
        raw_crops.append((expr, crop_im))
        max_w = max(max_w, crop_im.width)
        max_h = max(max_h, crop_im.height)

    # Consistent scale across all 9 expressions so head size never jumps
    target_box = SPRITE_SIZE - 44  # 396px max dimension inside 440x440
    scale = min(target_box / float(max_w), target_box / float(max_h))
    bottom_anchor = SPRITE_SIZE - 22  # align bottom of chin/neck consistently

    saved: Dict[str, Path] = {}
    for expr, crop_im in raw_crops:
        nw = max(8, int(round(crop_im.width * scale)))
        nh = max(8, int(round(crop_im.height * scale)))
        resized = crop_im.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (SPRITE_SIZE, SPRITE_SIZE), (0, 0, 0, 0))
        px = (SPRITE_SIZE - nw) // 2
        py = max(8, bottom_anchor - nh)
        canvas.alpha_composite(resized, (px, py))
        out_p = out_dir / f"{expr}.png"
        canvas.save(out_p, format="PNG")
        saved[expr] = out_p

    print(f"[SPRITES:{char.upper()}] Extracted {len(saved)} expressions -> {out_dir}")
    return saved


def load_character_sprites(character: str) -> Dict[str, Image.Image]:
    paths = extract_character_sheet(character, force=False)
    return {expr: Image.open(p).convert("RGBA") for expr, p in paths.items()}


def build_contact_sheet(out_path: Path) -> Path:
    """Render all 18 extracted sprites onto a dark studio slate to verify edges."""
    reaksa = load_character_sprites("reaksa")
    sitha = load_character_sprites("sitha")

    cell = 200
    cols = 3
    pad = 24
    gap = 16
    w = pad * 2 + (cols * cell) * 2 + 48
    h = pad * 2 + 60 + 3 * (cell + gap)
    bg = Image.new("RGBA", (w, h), (22, 24, 34, 255))
    draw = ImageDraw.Draw(bg)

    for block_idx, (name, sprites) in enumerate([("REAKSA (ALEX)", reaksa), ("SITHA", sitha)]):
        ox = pad + block_idx * (cols * cell + 48)
        draw.text((ox, pad), name, fill=(255, 200, 90, 255))
        for i, expr in enumerate(EXPRESSIONS):
            r, c = divmod(i, cols)
            x = ox + c * cell
            y = pad + 44 + r * (cell + gap)
            draw.rounded_rectangle([x, y, x + cell - 8, y + cell - 8], radius=16, fill=(36, 40, 56, 255), outline=(70, 76, 102, 255), width=2)
            sp = sprites[expr].resize((cell - 28, cell - 28), Image.Resampling.LANCZOS)
            bg.alpha_composite(sp, (x + 10, y + 4))
            draw.text((x + 12, y + cell - 26), expr.upper(), fill=(220, 226, 240, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, format="PNG")
    print(f"[SPRITES] Saved verification contact sheet -> {out_path}")
    return out_path


if __name__ == "__main__":
    extract_character_sheet("reaksa", force=True)
    extract_character_sheet("sitha", force=True)
    sheet_out = CHANNEL_DIR / "reaction" / "ep01_all3rgy_2000s" / "output" / "sprites_contact_sheet.png"
    build_contact_sheet(sheet_out)

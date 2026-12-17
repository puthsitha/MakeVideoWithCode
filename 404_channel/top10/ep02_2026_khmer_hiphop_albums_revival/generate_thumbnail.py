"""
Generate 404 Channel Top 10 EP2 Thumbnails (16:9 YouTube & 4:5 Reels)
+ Mid-Segment Animated Poster Card & Flash/Spark Transition Previews for QA
Location: 404_channel/top10/ep02_2026_khmer_hiphop_albums_revival/generate_thumbnail.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

EP_DIR = Path(__file__).resolve().parent
CORE_DIR = EP_DIR.parent / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from top10_engine import (
    MEDIA_BOX_H,
    MEDIA_BOX_W,
    _apply_flash_spark_fx,
    _build_rounded_mask,
    _load_album_revival_assets,
    _load_artist_media_pack,
    _overlay_animated_poster,
    _render_rank_poster_card,
)
from top10_thumbnail import generate_top10_thumbnails


def generate_card_previews() -> None:
    ep = json.loads((EP_DIR / "episode.json").read_text(encoding="utf-8"))
    out_prev = EP_DIR / "output" / "previews"
    out_prev.mkdir(parents=True, exist_ok=True)
    cache_dir = EP_DIR / "output" / "preview_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    media_mask = _build_rounded_mask(MEDIA_BOX_W, MEDIA_BOX_H, radius=18)

    preview_specs = [
        ("01_rank10_legendary", 0.0, 4.0, "card_rank10_legendary_playlist.png"),
        ("03_rank08_omega", 0.0, 2.8, "card_rank08_omega_p1.png"),
        ("03_rank08_omega", 0.0, 7.8, "card_rank08_omega_p2.png"),
        ("04_rank07_legacycode", 0.0, 2.8, "card_rank07_legacy_p1.png"),
        ("04_rank07_legacycode", 0.0, 13.6, "card_rank07_legacy_p3.png"),
        ("05_rank06_93album", 0.0, 6.2, "card_rank06_93album_page2.png"),
        ("08_rank03_playtowin", 0.0, 3.0, "card_rank03_playtowin_solo.png"),
    ]
    seg_map = {str(s["id"]): s for s in ep["segments"]}

    for sid, seg_start, t_in_seg, fname in preview_specs:
        seg = dict(seg_map[sid])
        rev_times = []
        if seg.get("playlist_tracks"):
            n_tr = min(6, len(seg["playlist_tracks"]))
            rev_times = [seg_start + 0.60 + i * 0.42 for i in range(n_tr)]
        seg["start"] = seg_start
        accent = tuple(int(c) for c in seg.get("accent_rgb", [255, 90, 31]))
        card, vinyl, bar_y = _render_rank_poster_card(seg, cache_dir)
        m_dir = EP_DIR / "output" / "artist_media" / sid
        m_pack = _load_artist_media_pack(m_dir, MEDIA_BOX_W, MEDIA_BOX_H)
        alb_fx = _load_album_revival_assets(EP_DIR, seg, m_dir, cache_dir, MEDIA_BOX_W, MEDIA_BOX_H)
        comp_rgb = _overlay_animated_poster(
            card,
            vinyl,
            t_local=t_in_seg,
            t=seg_start + t_in_seg,
            beat=0.65,
            accent=accent,
            stats=seg.get("stats"),
            bar_y_base=bar_y,
            media_pack=m_pack,
            media_mask=media_mask,
            rank_num=int(seg["rank"]),
            album_assets=alb_fx,
            playlist_reveal_times=rev_times,
            highlight_window=None,
        )
        Image.fromarray(comp_rgb, mode="RGB").save(out_prev / fname, quality=92)
        print(f"[PREVIEW] Saved {out_prev / fname}")

    # Simulate mid-flash + spark particle burst entering Highlight clip on #8 Omega
    rgb = np.asarray(Image.open(out_prev / "card_rank08_omega_p2.png").convert("RGB"), dtype=np.uint8).copy()
    hl_box = np.full((344, 396, 3), (38, 42, 68), dtype=np.uint8)
    ev2 = EP_DIR / "output" / "artist_media" / "03_rank08_omega" / "evidence_02.png"
    if ev2.exists():
        bgr = cv2.imread(str(ev2))
        if bgr is not None:
            hl_box = cv2.resize(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), (396, 344))
    flashed_box = _apply_flash_spark_fx(hl_box, 0.22, is_exit=False, beat=0.78, seed=31)
    rgb[98 : 98 + 344, 586 : 586 + 396] = flashed_box
    Image.fromarray(rgb, mode="RGB").save(out_prev / "card_rank08_flash_sparks.png", quality=92)
    print(f"[PREVIEW] Saved {out_prev / 'card_rank08_flash_sparks.png'}")


if __name__ == "__main__":
    generate_top10_thumbnails(EP_DIR)
    generate_card_previews()

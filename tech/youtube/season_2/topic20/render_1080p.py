"""
Full-HD 1080p Renderer for Season 2 Finale Topic #20 (35mm Archival Prestige Documentary Edition)
- Pipes 1920x1080 30fps RGB24 frames to ffmpeg (`libx264`, `yuv420p`, `bt709`, `AAC 256k 48kHz`)
- Composites animated bottom 35mm documentary strip + top-right Tech Time watermark
- `--preview-only` saves multi-slot verification PNGs in `output/preview_frames/`
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict

import numpy as np
from PIL import Image

from engine_archival import FPS, H, W, PrebuiltArchivalScene, build_archival_bg, load_watermark
from scenes import SCENES

TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def render_video(preview_only: bool = False) -> Path:
    timings_p = OUT_DIR / "timings.json"
    audio_p = OUT_DIR / "audio_master.wav"
    if not timings_p.exists() or not audio_p.exists():
        raise FileNotFoundError("Run generate_vo.py first to produce timings.json and audio_master.wav!")

    timings = json.loads(timings_p.read_text(encoding="utf-8"))
    total_sec = float(timings["total_duration_sec"])
    total_frames = int(math.ceil(total_sec * FPS))

    cache_dir = OUT_DIR / "text_cache"
    base_bg = build_archival_bg()
    watermark_rgba = load_watermark(136)

    spec_map = {str(s["visual"]): s for s in SCENES}
    prebuilt: Dict[str, PrebuiltArchivalScene] = {}
    for sc_t in timings["scenes"]:
        vis = str(sc_t["visual"])
        prebuilt[vis] = PrebuiltArchivalScene(spec_map[vis], cache_dir)

    preview_dir = OUT_DIR / "preview_frames"
    preview_dir.mkdir(parents=True, exist_ok=True)
    for idx, sc_t in enumerate(timings["scenes"]):
        vis = str(sc_t["visual"])
        s0, s1 = float(sc_t["scene_start"]), float(sc_t["scene_end"])
        tl = sc_t["focus_timeline"]
        is_split = spec_map[vis].get("layout") == "split_stage" or vis == "fl_cold_open"
        if is_split and tl:
            for slot_e in tl:
                sl = int(slot_e["focus_slot"])
                ls, le = float(slot_e["local_start"]), float(slot_e["local_end"])
                mid_local = ls + max(0.35, min(2.2, (le - ls) * 0.62))
                img_rgb = prebuilt[vis].render_frame(base_bg, watermark_rgba, mid_local, tl, s0 + mid_local)
                Image.fromarray(img_rgb).save(preview_dir / f"scene_{idx:02d}_{vis}_s{sl}.png")
        else:
            if len(tl) >= 2:
                mid_local = float(tl[1]["local_start"]) + min(
                    1.0, (float(tl[1]["local_end"]) - float(tl[1]["local_start"])) * 0.55
                )
            else:
                mid_local = (s1 - s0) * 0.55
            img_rgb = prebuilt[vis].render_frame(base_bg, watermark_rgba, mid_local, tl, s0 + mid_local)
            Image.fromarray(img_rgb).save(preview_dir / f"scene_{idx:02d}_{vis}.png")

    print(f"[PREVIEW SAVED] keyframes -> {preview_dir}")
    if preview_only:
        return preview_dir

    out_mp4 = OUT_DIR / "video_1080p.mp4"
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-",
        "-i", str(audio_p),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(out_mp4),
    ]

    t0 = time.time()
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    scenes_t = timings["scenes"]
    sc_cursor = 0
    for f_idx in range(total_frames):
        gt = f_idx / float(FPS)
        while sc_cursor + 1 < len(scenes_t) and gt >= float(scenes_t[sc_cursor + 1]["scene_start"]):
            sc_cursor += 1
        sc_t = scenes_t[sc_cursor]
        vis = str(sc_t["visual"])
        local_t = max(0.0, gt - float(sc_t["scene_start"]))
        frame = prebuilt[vis].render_frame(base_bg, watermark_rgba, local_t, sc_t["focus_timeline"], gt)

        if f_idx < 8:
            frame = (frame.astype(np.float32) * (f_idx / 8.0)).astype(np.uint8)
        elif f_idx > total_frames - 12:
            rem = max(0.0, (total_frames - 1 - f_idx) / 11.0)
            frame = (frame.astype(np.float32) * rem).astype(np.uint8)

        proc.stdin.write(frame.tobytes())
        if f_idx > 0 and f_idx % 900 == 0:
            pct = 100.0 * f_idx / max(1, total_frames)
            elapsed = time.time() - t0
            print(f"[RENDER] {f_idx}/{total_frames} ({pct:.1f}%) — elapsed {elapsed:.1f}s")

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {rc}")
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[VIDEO OK] {out_mp4} ({size_mb:.1f} MB, {total_sec:.2f}s) in {time.time() - t0:.1f}s")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-only", action="store_true", help="Only save multi-slot preview PNGs")
    args = parser.parse_args()
    render_video(preview_only=args.preview_only)


if __name__ == "__main__":
    main()

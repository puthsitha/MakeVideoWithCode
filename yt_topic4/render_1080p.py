"""
YouTube Topic 4 — 1920x1080 Full HD 30fps Renderer (`under-the-hood` Cream Paper + Camera Pans)
Outputs:
  yt_topic4/output/yt_topic4_khqr_payment_1080p.mp4
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

from engine_uth import (
    FFMPEG,
    FPS,
    H,
    OUT_DIR,
    W,
    CreamDotPaperBackground,
    UTHScene,
    draw_uth_scene,
    ease_in_out_cubic,
)
from scenes import build_topic4_scene

TIMINGS_PATH = OUT_DIR / "timings.json"
AUDIO_PATH = OUT_DIR / "audio_master.wav"
FINAL_MP4 = OUT_DIR / "yt_topic4_khqr_payment_1080p.mp4"


def render_video(max_seconds: float | None = None) -> Path:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run yt_topic4/generate_vo.py first.")
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {AUDIO_PATH}. Run yt_topic4/generate_vo.py first.")

    data = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    segments: List[Dict] = data["segments"]
    total_dur = float(data["total_duration_sec"])
    if max_seconds is not None:
        total_dur = min(total_dur, max_seconds)

    # Pre-build all 23 unique scenes
    print(f"[SCENE] Pre-building {len(segments)} under-the-hood scenes...")
    t0 = time.time()
    scenes_by_key: Dict[str, UTHScene] = {}
    for seg in segments:
        vk = str(seg["visual"])
        if vk not in scenes_by_key:
            scenes_by_key[vk] = build_topic4_scene(vk)
    print(f"[SCENE] Built {len(scenes_by_key)} scenes in {time.time() - t0:.2f}s")

    # Compute continuous timeline spans per segment directly from timings.json
    spans = []
    for idx, seg in enumerate(segments):
        s_t = float(seg["scene_start"])
        e_t = total_dur if idx == len(segments) - 1 else float(seg["scene_end"])
        spans.append((s_t, e_t, seg, scenes_by_key[str(seg["visual"])]))

    bg = CreamDotPaperBackground()
    total_frames = int(round(total_dur * FPS))
    out_path = FINAL_MP4 if max_seconds is None else OUT_DIR / "preview_topic4.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        FFMPEG,
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(AUDIO_PATH),
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        str(out_path),
    ]
    print(f"[RENDER] Encoding {total_frames} frames ({total_dur:.1f}s @ {FPS}fps) -> {out_path}")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    trans_dur = 0.36
    cur_idx = 0
    cam_base_x = 0.0
    t_start = time.time()

    try:
        for fi in range(total_frames):
            t = fi / FPS
            while cur_idx < len(spans) - 1 and t >= spans[cur_idx][1]:
                cam_base_x += 260.0 * spans[cur_idx][3].pan_dir
                cur_idx += 1

            s_t, e_t, seg, scene = spans[cur_idx]
            local_t = max(0.0, t - s_t)
            cam_x = cam_base_x

            # Smooth horizontal camera pan transition into the current scene
            enter_pan_dx = 0
            prev_pair = None
            if cur_idx > 0 and local_t < trans_dur:
                p_u = ease_in_out_cubic(local_t / trans_dur)
                prev_st, _, _, prev_scene = spans[cur_idx - 1]
                cam_x = cam_base_x - (1.0 - p_u) * 260.0 * prev_scene.pan_dir
                enter_pan_dx = int(round((1.0 - p_u) * 260.0 * prev_scene.pan_dir))
                prev_pair = (prev_scene, t - prev_st, p_u)

            frame = bg.render_frame(t, scene.accent_rgb, cam_x=cam_x)

            if prev_pair is not None:
                p_scene, p_local_t, p_exit = prev_pair
                draw_uth_scene(frame, p_scene, p_local_t, t, exit_progress=p_exit)

            draw_uth_scene(frame, scene, local_t, t, exit_progress=0.0, enter_pan_dx=enter_pan_dx)

            proc.stdin.write(frame.tobytes())

            if (fi + 1) % (FPS * 30) == 0 or fi + 1 == total_frames:
                elapsed = time.time() - t_start
                fps_eff = (fi + 1) / max(0.01, elapsed)
                eta = (total_frames - fi - 1) / max(0.01, fps_eff)
                print(f"  [FRAME {fi + 1:5d}/{total_frames}] t={t:5.1f}s | {fps_eff:5.1f} fps | ETA {eta:5.1f}s")
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg exited with code {ret}")

    print(f"[DONE] Rendered {out_path} ({out_path.stat().st_size / (1024 * 1024):.1f} MB) in {time.time() - t_start:.1f}s")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-sec", type=float, default=None, help="Optional preview duration in seconds")
    args = parser.parse_args()
    render_video(max_seconds=args.preview_sec)


if __name__ == "__main__":
    main()

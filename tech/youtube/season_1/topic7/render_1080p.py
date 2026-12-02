"""
YouTube Topic 7 — 1920x1080 Full HD 30fps Whiteboard Renderer (100% Voice-Synced Marker Focus)
Skill: https://github.com/Matteoikarieth96/whiteboard-video-skill
Outputs:
  yt_topic7/output/yt_topic7_portfolio_whiteboard_1080p.mp4
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List

from engine_whiteboard import (
    FFMPEG,
    FPS,
    H,
    OUT_DIR,
    W,
    WhiteboardBackdrop,
    WhiteboardScene,
    draw_wb_scene,
    ease_in_out_cubic,
)
from scenes import build_topic7_scene

TIMINGS_PATH = OUT_DIR / "timings.json"
AUDIO_PATH = OUT_DIR / "audio_master.wav"
FINAL_MP4 = OUT_DIR / "yt_topic7_portfolio_whiteboard_1080p.mp4"


def render_video(max_seconds: float | None = None) -> Path:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run yt_topic7/generate_vo.py first.")
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {AUDIO_PATH}. Run yt_topic7/generate_vo.py first.")

    data = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    scene_blocks: List[Dict] = data["scenes"]
    total_dur = float(data["total_duration_sec"])
    if max_seconds is not None:
        total_dur = min(total_dur, max_seconds)

    print(f"[SCENE] Pre-building {len(scene_blocks)} Whiteboard Sketch scenes...")
    t0 = time.time()
    scenes_by_key: Dict[str, WhiteboardScene] = {}
    for sb in scene_blocks:
        vk = str(sb["visual"])
        if vk not in scenes_by_key:
            scenes_by_key[vk] = build_topic7_scene(vk)
    print(f"[SCENE] Built {len(scenes_by_key)} scenes in {time.time() - t0:.2f}s")

    spans = []
    for idx, sb in enumerate(scene_blocks):
        s_t = float(sb["scene_start"])
        e_t = total_dur if idx == len(scene_blocks) - 1 else float(sb["scene_end"])
        spans.append((s_t, e_t, sb["focus_timeline"], scenes_by_key[str(sb["visual"])]))

    bg = WhiteboardBackdrop()
    total_frames = int(round(total_dur * FPS))
    out_path = FINAL_MP4 if max_seconds is None else OUT_DIR / "preview_topic7.mp4"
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
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-c:a", "aac",
        "-b:a", "256k",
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

            s_t, e_t, f_tl, scene = spans[cur_idx]
            local_t = max(0.0, t - s_t)
            cam_x = cam_base_x

            enter_pan_dx = 0
            prev_pack = None
            if cur_idx > 0 and local_t < trans_dur:
                p_u = ease_in_out_cubic(local_t / trans_dur)
                p_st, _, p_tl, p_scene = spans[cur_idx - 1]
                cam_x = cam_base_x - (1.0 - p_u) * 260.0 * p_scene.pan_dir
                enter_pan_dx = int(round((1.0 - p_u) * 260.0 * p_scene.pan_dir))
                prev_pack = (p_scene, p_tl, t - p_st, p_u)

            frame = bg.render_frame(t, scene.accent_rgb, cam_x=cam_x)

            if prev_pack is not None:
                p_scene, p_tl, p_lt, p_exit = prev_pack
                draw_wb_scene(frame, p_scene, p_tl, p_lt, t, exit_progress=p_exit)

            draw_wb_scene(frame, scene, f_tl, local_t, t, exit_progress=0.0, enter_pan_dx=enter_pan_dx)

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
    parser.add_argument("--preview-sec", type=float, default=None)
    args = parser.parse_args()
    render_video(max_seconds=args.preview_sec)


if __name__ == "__main__":
    main()

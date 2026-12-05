"""
Personal YouTube Season 1 — Topic 2: Full HD 1920x1080 @ 30fps Warm Dusk Cafe Editorial Renderer
Topic: អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ
Outputs:
  personal/youtube/season_1/topic2/output/yt_topic2_sitting_close_1080p.mp4
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List

ROOT_DIR = Path(__file__).resolve().parents[4]
if str(ROOT_DIR / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "tools"))
from watermark import apply_watermark, prepare_watermark

from engine_relationship import (
    FFMPEG,
    FPS,
    H,
    OUT_DIR,
    W,
    CafeBackdrop,
    RelationshipScene,
    draw_relationship_scene,
    ease_in_out_cubic,
)
from scenes import build_topic2_scene

TIMINGS_PATH = OUT_DIR / "timings.json"
AUDIO_PATH = OUT_DIR / "audio_master.wav"
FINAL_MP4 = OUT_DIR / "yt_topic2_sitting_close_1080p.mp4"


def render_video(max_seconds: float | None = None) -> Path:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run generate_vo.py first.")
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {AUDIO_PATH}. Run generate_vo.py first.")

    data = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    scene_blocks: List[Dict] = data["scenes"]
    total_dur = float(data["total_duration_sec"])
    if max_seconds is not None:
        total_dur = min(total_dur, max_seconds)

    print(f"[SCENE] Pre-building {len(scene_blocks)} Warm Dusk Cafe Relationship scenes...")
    t0 = time.time()
    scenes_by_key: Dict[str, RelationshipScene] = {}
    for sb in scene_blocks:
        vk = str(sb["visual"])
        if vk not in scenes_by_key:
            scenes_by_key[vk] = build_topic2_scene(vk)
    print(f"[SCENE] Built {len(scenes_by_key)} scenes in {time.time() - t0:.2f}s")

    spans = []
    for idx, sb in enumerate(scene_blocks):
        s_t = float(sb["scene_start"])
        e_t = total_dur if idx == len(scene_blocks) - 1 else float(sb["scene_end"])
        spans.append((s_t, e_t, sb["focus_timeline"], scenes_by_key[str(sb["visual"])]))

    bg = CafeBackdrop()
    total_frames = int(round(total_dur * FPS))
    out_path = FINAL_MP4 if max_seconds is None else OUT_DIR / "preview_topic2.mp4"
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

    trans_dur = 0.34
    cur_idx = 0
    t_start = time.time()
    watermark = prepare_watermark(W, H, is_bgr=True)

    try:
        for fi in range(total_frames):
            t = fi / FPS
            while cur_idx < len(spans) - 1 and t >= spans[cur_idx][1]:
                cur_idx += 1

            s_t, e_t, f_tl, scene = spans[cur_idx]
            local_t = max(0.0, t - s_t)
            frame = bg.render_frame(t, scene.accent_rgb)

            if cur_idx > 0 and local_t < trans_dur:
                p_u = ease_in_out_cubic(local_t / trans_dur)
                p_st, _, p_tl, p_scene = spans[cur_idx - 1]
                draw_relationship_scene(frame, p_scene, p_tl, t - p_st, t, exit_progress=p_u)

            draw_relationship_scene(frame, scene, f_tl, local_t, t, exit_progress=0.0)
            apply_watermark(frame, watermark)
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

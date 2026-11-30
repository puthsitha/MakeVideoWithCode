"""
YouTube Topic 3 — 1920x1080 (16:9, 30fps) Pro Kinetic Studio Renderer
Topic: App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច!

Reuses the proven Pro Kinetic compositor from `render_yt_topic2_1080p.py`:
- Authentic Google Font `Battambang` + Apple Color Emojis + official transparent animated brand logos
- Exact rounded-corner neon outer glows + curved perimeter racing comet + active focus zoom (1.045x)
- Typewriter text-typing effect + live line-by-line IDE typing + curved-path animated vector pointer
- Strict invisible Safe Area X=[160..1760], Y=[96..984] — NO top bar, NO bottom audio bar, NO bottom text!
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
TOPIC_DIR = Path(__file__).resolve().parent
OUT_DIR = TOPIC_DIR / "output"

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(TOPIC_DIR) not in sys.path:
    sys.path.insert(0, str(TOPIC_DIR))

import render_yt_topic2_1080p as engine
from scenes import build_topic3_scene

# Point shared engine paths to Topic 3 & workspace root assets so it works from any cwd
engine.KHMER_FLEX_BIN = ROOT_DIR / "bin/khmer_text_render_flex"
engine.LOGOS_DIR = ROOT_DIR / "assets/logos"
engine.TEXT_CACHE_DIR = OUT_DIR / "text_cache"

TIMINGS_PATH = OUT_DIR / "timings.json"
MASTER_AUDIO_PATH = OUT_DIR / "audio_master.wav"
OUT_VIDEO_PATH = OUT_DIR / "yt_topic3_android_lag_1080p.mp4"


def render_video() -> None:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run yt_topic3/generate_vo.py first.")
    if not MASTER_AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {MASTER_AUDIO_PATH}. Run yt_topic3/generate_vo.py first.")

    meta = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    segments: List[Dict[str, object]] = meta["segments"]
    total_sec = float(meta["total_duration_sec"])
    total_frames = int(round(total_sec * engine.FPS))

    print(f"[TOPIC 3 RENDER] Pro Kinetic 1920x1080 @ {engine.FPS}fps — {total_sec:.1f}s ({total_frames} frames)...")
    t0 = time.time()

    unique_visuals = sorted({str(s["visual"]) for s in segments})
    scenes = {vk: build_topic3_scene(vk, engine) for vk in unique_visuals}
    print(f"[CACHE] Built {len(scenes)} choreographed Topic 3 kinetic scenes in {time.time()-t0:.1f}s")

    bg_engine = engine.LivingStudioBackground()

    OUT_VIDEO_PATH.parent.mkdir(parents=True, exist_ok=True)
    enc_args = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
    cmd = [
        engine.FFMPEG, "-hide_banner", "-loglevel", "warning", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{engine.W}x{engine.H}", "-pix_fmt", "bgr24", "-r", str(engine.FPS),
        "-i", "pipe:0",
        "-i", str(MASTER_AUDIO_PATH),
        "-map", "0:v:0", "-map", "1:a:0",
        *enc_args,
        "-c:a", "aac", "-b:a", "192k", "-ar", str(engine.SR), "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(OUT_VIDEO_PATH),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    seg_idx = 0
    prev_vis = str(segments[0]["visual"])
    prev_switch_t = -10.0
    vis_switch_t = 0.0
    trans_dur = 0.36

    for fi in range(total_frames):
        cur_t = fi / engine.FPS
        while seg_idx + 1 < len(segments) and cur_t >= float(segments[seg_idx]["scene_end"]):
            old_vis = str(segments[seg_idx]["visual"])
            seg_idx += 1
            new_vis = str(segments[seg_idx]["visual"])
            if new_vis != old_vis:
                prev_vis = old_vis
                prev_switch_t = vis_switch_t
                vis_switch_t = cur_t

        seg = segments[seg_idx]
        cur_vis = str(seg["visual"])
        cur_scene = scenes[cur_vis]
        local_t = max(0.0, cur_t - vis_switch_t)

        if cur_vis != prev_vis and local_t < trans_dur:
            a = engine.ease_out_cubic(local_t / trans_dur)
            pa = scenes[prev_vis].accent_rgb
            ca = cur_scene.accent_rgb
            accent = (
                int(pa[0] * (1 - a) + ca[0] * a),
                int(pa[1] * (1 - a) + ca[1] * a),
                int(pa[2] * (1 - a) + ca[2] * a),
            )
        else:
            accent = cur_scene.accent_rgb

        frame = bg_engine.render_frame(cur_t, accent)

        if cur_vis != prev_vis and local_t < trans_dur:
            ex_p = engine.ease_out_cubic(local_t / trans_dur)
            engine.draw_motion_scene(frame, scenes[prev_vis], max(0.0, cur_t - prev_switch_t), cur_t, exit_progress=ex_p)

        engine.draw_motion_scene(frame, cur_scene, local_t, cur_t, exit_progress=0.0)

        if cur_t < 0.45:
            frame = (frame.astype(np.float32) * (cur_t / 0.45)).astype(np.uint8)
        elif total_sec - cur_t < 1.2:
            frame = (frame.astype(np.float32) * max(0.0, (total_sec - cur_t) / 1.2)).astype(np.uint8)

        proc.stdin.write(frame.tobytes())
        if fi % (engine.FPS * 30) == 0 and fi > 0:
            pct = 100.0 * fi / total_frames
            print(f"  [PROGRESS] {fi}/{total_frames} frames ({pct:.0f}%) — elapsed {time.time()-t0:.1f}s")

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    print(f"\n[DONE] Rendered Topic 3 Full HD 1920x1080 video -> {OUT_VIDEO_PATH} in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    render_video()

"""
Personal YouTube Season 3 — Topic 21 (Bubu & Dudu Edition):
Full HD 1920x1080 @ 30fps Renderer with automatic NVIDIA `h264_nvenc` (Colab T4 GPU)
and `libx264` fallback (local CPU).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List

from engine_matcha_boba import (
    FFMPEG,
    FPS,
    H,
    OUT_DIR,
    W,
    BubuScene,
    MatchaBobaBackdrop,
    draw_bubu_scene,
    ease_in_out_cubic,
)
from scenes import build_topic21_scene

TIMINGS_PATH = OUT_DIR / "timings.json"
AUDIO_PATH = OUT_DIR / "audio_master.wav"
FINAL_MP4 = OUT_DIR / "yt_topic21_lifestyle_inflation_1080p.mp4"


def _detect_nvenc() -> bool:
    try:
        out = subprocess.check_output([FFMPEG, "-hide_banner", "-encoders"], text=True, stderr=subprocess.DEVNULL)
        if "h264_nvenc" not in out:
            return False
        # Verify NVENC actually initializes on this GPU
        test = subprocess.run(
            [FFMPEG, "-y", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return test.returncode == 0
    except Exception:
        return False


def render_video(max_seconds: float | None = None, force_cpu: bool = False) -> Path:
    if not TIMINGS_PATH.exists():
        raise FileNotFoundError(f"Missing {TIMINGS_PATH}. Run generate_vo.py first.")
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Missing {AUDIO_PATH}. Run generate_vo.py first.")

    data = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    scene_blocks: List[Dict] = data["scenes"]
    total_dur = float(data["total_duration_sec"])
    if max_seconds is not None:
        total_dur = min(total_dur, max_seconds)

    print(f"[SCENE] Pre-building {len(scene_blocks)} Bubu & Dudu Matcha Boba scenes...")
    t0 = time.time()
    scenes_by_key: Dict[str, BubuScene] = {}
    for sb in scene_blocks:
        vk = str(sb["visual"])
        if vk not in scenes_by_key:
            scenes_by_key[vk] = build_topic21_scene(vk)
    print(f"[SCENE] Built {len(scenes_by_key)} scenes in {time.time() - t0:.2f}s")

    spans = []
    for idx, sb in enumerate(scene_blocks):
        s_t = float(sb["scene_start"])
        e_t = total_dur if idx == len(scene_blocks) - 1 else float(sb["scene_end"])
        spans.append((s_t, e_t, sb["focus_timeline"], scenes_by_key[str(sb["visual"])]))

    bg = MatchaBobaBackdrop()
    total_frames = int(round(total_dur * FPS))
    out_path = FINAL_MP4 if max_seconds is None else OUT_DIR / "preview_topic21.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    use_nvenc = (not force_cpu) and _detect_nvenc()
    if use_nvenc:
        print("[ENCODER] Using NVIDIA GPU `h264_nvenc`!")
        v_args = ["-c:v", "h264_nvenc", "-preset", "p4", "-rc", "vbr", "-cq", "19", "-b:v", "0"]
    else:
        print("[ENCODER] Using CPU `libx264` fallback.")
        v_args = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"]

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(AUDIO_PATH),
        "-t", f"{total_dur:.3f}",
        *v_args,
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(out_path),
    ]
    print(f"[RENDER] Encoding {total_frames} frames ({total_dur:.1f}s @ {FPS}fps) -> {out_path}")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    trans_dur = 0.34
    cur_idx = 0
    t_start = time.time()

    try:
        for f_idx in range(total_frames):
            t = f_idx / float(FPS)
            while cur_idx + 1 < len(spans) and t >= spans[cur_idx][1]:
                cur_idx += 1

            s0, s1, ftl, sc_cur = spans[cur_idx]
            local_t = max(0.0, t - s0)
            frame = bg.render_frame(t, sc_cur.accent_rgb)

            next_scene = spans[cur_idx + 1] if cur_idx + 1 < len(spans) else None
            if next_scene is not None and (s1 - t) < trans_dur:
                u = ease_in_out_cubic(1.0 - (s1 - t) / trans_dur)
                draw_bubu_scene(frame, sc_cur, ftl, local_t, t, exit_progress=u)
                if u > 0.30:
                    ns0, _, nftl, nsc = next_scene
                    draw_bubu_scene(frame, nsc, nftl, max(0.0, t - ns0 + 0.15), t, exit_progress=(1.0 - u) * 0.6)
            else:
                draw_bubu_scene(frame, sc_cur, ftl, local_t, t, exit_progress=0.0)

            proc.stdin.write(frame.tobytes())

            if (f_idx + 1) % 300 == 0 or f_idx + 1 == total_frames:
                elapsed = time.time() - t_start
                fps_now = (f_idx + 1) / max(1e-6, elapsed)
                eta = (total_frames - (f_idx + 1)) / max(1e-6, fps_now)
                print(f"  [FRAME {f_idx + 1:5d}/{total_frames}] t={t:5.1f}s | {fps_now:5.1f} fps | ETA {eta:5.1f}s")
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")

    mb = out_path.stat().st_size / (1024 * 1024)
    print(f"[DONE] Rendered {out_path} ({mb:.1f} MB) in {time.time() - t_start:.1f}s")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-seconds", type=float, default=None)
    parser.add_argument("--force-cpu", action="store_true")
    args = parser.parse_args()
    render_video(max_seconds=args.max_seconds, force_cpu=args.force_cpu)


if __name__ == "__main__":
    main()

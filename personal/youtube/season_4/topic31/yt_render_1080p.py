"""
Personal YouTube Season 4 — Topic #31 (Doomsday Mindset):
Full HD 1920x1080 @ 30fps Renderer (Obsidian-Emerald War-Room Evidence Board)
"""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List

from yt_engine_warroom import (
    FFMPEG,
    FPS,
    H,
    OUT_DIR,
    W,
    AnimatedWarRoomBackdrop,
    WarRoomScene,
    apply_watermark,
    draw_warroom_scene,
    ease_in_out_cubic,
    prepare_watermark,
)
from yt_scenes import build_topic31_yt_scene

TIMINGS_PATH = OUT_DIR / "yt_timings.json"
AUDIO_PATH = OUT_DIR / "yt_audio_master.wav"
FINAL_MP4 = OUT_DIR / "yt_topic31_doomsday_plan_1080p.mp4"


def main() -> None:
    data = json.loads(TIMINGS_PATH.read_text(encoding="utf-8"))
    scene_blocks: List[Dict] = data["scenes"]
    total_dur = float(data["total_duration_sec"])

    scenes_by_key: Dict[str, WarRoomScene] = {}
    for sb in scene_blocks:
        vk = str(sb["visual"])
        if vk not in scenes_by_key:
            scenes_by_key[vk] = build_topic31_yt_scene(vk)

    spans = []
    for idx, sb in enumerate(scene_blocks):
        s_t = float(sb["scene_start"])
        e_t = total_dur if idx == len(scene_blocks) - 1 else float(sb["scene_end"])
        spans.append((s_t, e_t, sb["focus_timeline"], scenes_by_key[str(sb["visual"])]))

    bg = AnimatedWarRoomBackdrop()
    wm = prepare_watermark(W, H, position="top-right", is_bgr=True, channel="personal")
    total_frames = int(round(total_dur * FPS))

    cmd = [
        FFMPEG, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(AUDIO_PATH),
        "-t", f"{total_dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(FINAL_MP4),
    ]
    print(f"[RENDER] Encoding {total_frames} frames ({total_dur:.1f}s @ {FPS}fps) -> {FINAL_MP4}", flush=True)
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
            nxt = spans[cur_idx + 1] if cur_idx + 1 < len(spans) else None
            if nxt is not None and (s1 - t) < trans_dur:
                u = ease_in_out_cubic(1.0 - (s1 - t) / trans_dur)
                draw_warroom_scene(frame, sc_cur, ftl, local_t, t, exit_progress=u)
                if u > 0.30:
                    ns0, _, nftl, nsc = nxt
                    draw_warroom_scene(frame, nsc, nftl, max(0.0, t - ns0 + 0.15), t, exit_progress=(1.0 - u) * 0.6)
            else:
                draw_warroom_scene(frame, sc_cur, ftl, local_t, t, exit_progress=0.0)
            if wm is not None:
                apply_watermark(frame, wm)
            proc.stdin.write(frame.tobytes())
            if (f_idx + 1) % 300 == 0 or f_idx + 1 == total_frames:
                el = time.time() - t_start
                fps_now = (f_idx + 1) / max(1e-6, el)
                eta = (total_frames - (f_idx + 1)) / max(1e-6, fps_now)
                print(f"  [FRAME {f_idx+1:5d}/{total_frames}] t={t:5.1f}s | {fps_now:5.1f} fps | ETA {eta:5.1f}s", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg exited with code {rc}")
    mb = FINAL_MP4.stat().st_size / (1024 * 1024)
    print(f"[DONE] {FINAL_MP4} ({mb:.1f} MB) in {time.time() - t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()

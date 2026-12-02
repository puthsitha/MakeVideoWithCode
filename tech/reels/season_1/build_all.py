"""
Tech Reels Season 1 Orchestrator & Episode Scaffolder
- Scaffolds standalone `topic2/` .. `topic10/` directories (each with generate_vo.py,
  generate_thumbnail.py, render_1080p.py, README.md)
- Runs single-load MLX VoxCPM2 voice synthesis across all requested topics
- Generates 1080x1920 vertical Reels thumbnails & renders 1080x1920 30fps master MP4s
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

SEASON_DIR = Path(__file__).resolve().parent
CORE_DIR = SEASON_DIR / "_core"
if str(CORE_DIR) not in sys.path:
    sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_audio import build_reel_audio, load_shared_tts_model
from reel_engine import render_reel_video
from reel_thumbnail import generate_reel_thumbnail
from themes import THEMES

TOPIC_ORDER = [f"topic{i}" for i in range(2, 11)]


def scaffold_topic_dirs() -> None:
    for tid in TOPIC_ORDER:
        ep = EPISODES[tid]
        theme = THEMES[tid]
        tdir = SEASON_DIR / tid
        tdir.mkdir(parents=True, exist_ok=True)

        (tdir / "generate_vo.py").write_text(
            f'''"""Standalone VO + BGM + SFX + SRT generator for Tech Reels Season 1 {tid}."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_audio import build_reel_audio
from themes import THEMES


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()
    build_reel_audio(EPISODES["{tid}"], THEMES["{tid}"], TOPIC_DIR / "output", force_tts=args.force_tts)


if __name__ == "__main__":
    main()
''',
            encoding="utf-8",
        )

        (tdir / "generate_thumbnail.py").write_text(
            f'''"""Standalone 1080x1920 Vertical Reels Thumbnail generator for Tech Reels Season 1 {tid}."""
from __future__ import annotations
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_thumbnail import generate_reel_thumbnail
from themes import THEMES


def main() -> None:
    generate_reel_thumbnail(EPISODES["{tid}"], THEMES["{tid}"], TOPIC_DIR / "output")


if __name__ == "__main__":
    main()
''',
            encoding="utf-8",
        )

        (tdir / "render_1080p.py").write_text(
            f'''"""Standalone 1080x1920 30fps Vertical Reels Renderer for Tech Reels Season 1 {tid}."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[4]
TOPIC_DIR = Path(__file__).resolve().parent
CORE_DIR = TOPIC_DIR.parent / "_core"
sys.path.insert(0, str(CORE_DIR))

from episodes_catalog import EPISODES
from reel_engine import render_reel_video
from themes import THEMES


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-only", action="store_true")
    args = parser.parse_args()
    render_reel_video(EPISODES["{tid}"], THEMES["{tid}"], TOPIC_DIR / "output", preview_only=args.preview_only)


if __name__ == "__main__":
    main()
''',
            encoding="utf-8",
        )

        voices_md = ", ".join(f"`{v}`" for v in ep["voices"].values())
        modes = [
            f"{sc['scene_id']}=`{sc['completion_mode']}`"
            for sc in ep["scenes"]
            if sc.get("is_checklist")
        ]
        (tdir / "README.md").write_text(
            f"""# Tech Reels Season 1 — Topic #{ep['ep_num']}

**{ep['title_en']}**
*{ep['title_km']}*

## Specs
- **Format:** `1080×1920` Vertical Reels (`9:16`), `30 fps`, `H.264` (`bt709`), `AAC 256k 48kHz`, `-16 LUFS`
- **Safe Area:** Strictly inside `X: 84..948`, `Y: 216..1580` (clears Reels/TikTok/Shorts UI overlays)
- **Visual Theme:** {theme.name}
- **Voices:** {voices_md}
- **Checklist Effects (Blur-Reveal + Randomized Completion):** {', '.join(modes)}
- **Outro Order:** Teases exact next episode in Season 1 YouTube order (no topic-voting prompt)

## Run Standalone
```bash
.venv/bin/python tech/reels/season_1/{tid}/generate_vo.py
.venv/bin/python tech/reels/season_1/{tid}/generate_thumbnail.py
.venv/bin/python tech/reels/season_1/{tid}/render_1080p.py
```
""",
            encoding="utf-8",
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topics", nargs="*", default=TOPIC_ORDER)
    parser.add_argument("--scaffold-only", action="store_true")
    parser.add_argument("--preview-only", action="store_true")
    parser.add_argument("--skip-tts", action="store_true")
    parser.add_argument("--force-tts", action="store_true")
    args = parser.parse_args()

    scaffold_topic_dirs()
    if args.scaffold_only:
        print(f"[SCAFFOLD DONE] Created standalone scripts for {len(TOPIC_ORDER)} topics.")
        return

    selected = [t for t in args.topics if t in EPISODES]
    tts_model = None
    if not args.skip_tts:
        # Check if any selected topic needs TTS synthesis
        need_tts = False
        for tid in selected:
            out_dir = SEASON_DIR / tid / "output"
            seg_dir = out_dir / "vo_segments"
            for cue in EPISODES[tid]["cues"]:
                if args.force_tts or not (seg_dir / f"{cue['id']}.wav").exists():
                    need_tts = True
                    break
            if need_tts:
                break
        if need_tts:
            tts_model = load_shared_tts_model()

    for tid in selected:
        ep = EPISODES[tid]
        theme = THEMES[tid]
        out_dir = SEASON_DIR / tid / "output"
        print(f"\n==================== {tid.upper()} (EP {ep['ep_num']:02d}) ====================")
        if not args.skip_tts:
            build_reel_audio(ep, theme, out_dir, force_tts=args.force_tts, tts_model=tts_model)
        generate_reel_thumbnail(ep, theme, out_dir)
        render_reel_video(ep, theme, out_dir, preview_only=args.preview_only)


if __name__ == "__main__":
    main()

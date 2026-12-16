from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List

SEASON_DIR = Path(__file__).resolve().parent
if str(SEASON_DIR) not in sys.path:
    sys.path.insert(0, str(SEASON_DIR))

from _core.episodes_catalog import EPISODES  # noqa: E402
from _core.reel_audio import build_reel_audio, load_shared_tts_model  # noqa: E402
from _core.reel_engine import render_reel_video  # noqa: E402
from _core.reel_thumbnail import generate_reel_thumbnail  # noqa: E402
from _core.themes import THEMES  # noqa: E402

TOPIC_ORDER: List[str] = [f"topic{i}" for i in range(11, 21)]


def _write_topic_scripts(topic_id: str, ep: dict, theme) -> None:
    tdir = SEASON_DIR / topic_id
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / "output").mkdir(parents=True, exist_ok=True)

    header = f'''from __future__ import annotations

import sys
from pathlib import Path

TOPIC_ID = "{topic_id}"
TOPIC_DIR = Path(__file__).resolve().parent
SEASON_DIR = TOPIC_DIR.parent
if str(SEASON_DIR) not in sys.path:
    sys.path.insert(0, str(SEASON_DIR))

from _core.episodes_catalog import EPISODES
from _core.themes import THEMES
'''

    vo_py = header + '''from _core.reel_audio import build_reel_audio

if __name__ == "__main__":
    force = "--force" in sys.argv
    build_reel_audio(EPISODES[TOPIC_ID], THEMES[TOPIC_ID], TOPIC_DIR / "output", force_tts=force)
'''

    thumb_py = header + '''from _core.reel_thumbnail import generate_reel_thumbnail

if __name__ == "__main__":
    generate_reel_thumbnail(EPISODES[TOPIC_ID], THEMES[TOPIC_ID], TOPIC_DIR / "output")
'''

    render_py = header + '''from _core.reel_engine import render_reel_video

if __name__ == "__main__":
    preview = "--preview-only" in sys.argv
    render_reel_video(EPISODES[TOPIC_ID], THEMES[TOPIC_ID], TOPIC_DIR / "output", preview_only=preview)
'''

    next_ep = ep["ep_num"] + 1
    next_label = f"EP {next_ep:02d}" if next_ep <= 20 else "Season 3"
    voices_desc = ", ".join(f"{k}: `{v}`" for k, v in ep["voices"].items())
    readme = f"""# Tech Time Reels — Season 2 EP {ep["ep_num"]:02d} ({topic_id})

- **Title (EN):** {ep["title_en"]}
- **Title (KM):** {ep["title_km"]}
- **Theme:** {theme.name} (`{theme.key}`, `{theme.card_style}` / `{theme.bgm_style}`)
- **Voices:** {voices_desc}
- **Next Episode Tease:** {next_label}

## Quick Run

```bash
.venv/bin/python tech/reels/season_2/{topic_id}/generate_vo.py
.venv/bin/python tech/reels/season_2/{topic_id}/generate_thumbnail.py
.venv/bin/python tech/reels/season_2/{topic_id}/render_1080p.py
```
"""

    (tdir / "generate_vo.py").write_text(vo_py, encoding="utf-8")
    (tdir / "generate_thumbnail.py").write_text(thumb_py, encoding="utf-8")
    (tdir / "render_1080p.py").write_text(render_py, encoding="utf-8")
    (tdir / "README.md").write_text(readme, encoding="utf-8")


def scaffold_topic_dirs() -> None:
    for tid in TOPIC_ORDER:
        _write_topic_scripts(tid, EPISODES[tid], THEMES[tid])
    print(f"[build_all] Scaffolded {len(TOPIC_ORDER)} standalone topic directories.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Tech Season 2 Reels (topic11..topic20)")
    parser.add_argument("--topics", nargs="+", default=TOPIC_ORDER, help="Subset of topics to run")
    parser.add_argument("--scaffold-only", action="store_true", help="Only create standalone scripts")
    parser.add_argument("--skip-tts", action="store_true", help="Skip VO synthesis & audio mastering")
    parser.add_argument("--force-tts", action="store_true", help="Force re-synthesis of cached TTS segments")
    parser.add_argument("--preview-only", action="store_true", help="Write preview PNG frames instead of full MP4")
    parser.add_argument("--skip-render", action="store_true", help="Skip MP4/preview rendering")
    args = parser.parse_args()

    invalid = [t for t in args.topics if t not in EPISODES]
    if invalid:
        raise SystemExit(f"Unknown topic ids: {invalid}")

    scaffold_topic_dirs()
    if args.scaffold_only:
        return

    tts_model = None
    if not args.skip_tts:
        print("[build_all] Loading shared MLX VoxCPM2-8bit TTS model once...")
        tts_model = load_shared_tts_model()

    for tid in args.topics:
        ep = EPISODES[tid]
        theme = THEMES[tid]
        out_dir = SEASON_DIR / tid / "output"
        print(f"\n=== [{tid}] EP {ep['ep_num']:02d}: {ep['title_en']} ===")
        if not args.skip_tts:
            build_reel_audio(ep, theme, out_dir, force_tts=args.force_tts, tts_model=tts_model)
        generate_reel_thumbnail(ep, theme, out_dir)
        if not args.skip_render:
            render_reel_video(ep, theme, out_dir, preview_only=args.preview_only)


if __name__ == "__main__":
    main()

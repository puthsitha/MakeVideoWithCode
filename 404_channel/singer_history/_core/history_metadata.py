"""
404 Channel Singer History Publishing Metadata Generator
Location: 404_channel/singer_history/_core/history_metadata.py

Generates output/topic_metadata.md with YouTube/Reels titles, chronological
chapter timestamps, Comment CTA, hashtags, and tags.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import List

CORE_DIR = Path(__file__).resolve().parent
REACTION_CORE = CORE_DIR.parents[1] / "reaction" / "_core"
if str(REACTION_CORE) not in sys.path:
    sys.path.insert(0, str(REACTION_CORE))

from reaction_metadata import _fmt_mmss


def generate_history_metadata(ep_dir: Path) -> Path:
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / "topic_metadata.md"

    timeline_path = out_dir / "resolved_timeline.json"
    if timeline_path.exists():
        tl = json.loads(timeline_path.read_text(encoding="utf-8"))
        dur_s = float(tl["duration_sec"])
        segments = tl["segments"]
    else:
        dur_s = 0.0
        segments = ep.get("segments", [])

    chapter_lines: List[str] = []
    for seg in segments:
        ts = _fmt_mmss(float(seg.get("start", 0.0)))
        lbl = str(seg.get("chapter_title") or seg.get("section_label") or seg["id"])
        chapter_lines.append(f"{ts} {lbl}")

    meta = ep.get("metadata", {})
    title_options: List[str] = list(meta.get("title_options", [ep["title"]]))
    hashtags: List[str] = list(meta.get("hashtags", []))
    tags: List[str] = list(meta.get("tags", []))

    desc_intro = str(meta.get("description_intro", "")).strip()
    cta_line = str(
        meta.get("cta_line", "តើបទចម្រៀងមួយណារបស់ RuthKo ដែលអ្នកចងចាំជាងគេ? Comment ខាងក្រោមផង!")
    ).strip()

    desc_parts = [
        desc_intro,
        "",
        "📖 ជំពូកប្រវត្តិតាមដំណាក់កាល (Chapters):",
        *chapter_lines,
        "",
        f"💬 {cta_line}",
        "🔔 Subscribe & Follow 404 Channel (Universe 404) សម្រាប់ Reaction, Singer History និង Top 10 ភ្លេងខ្មែរ & អន្តរជាតិ!",
        "",
        " ".join(hashtags),
    ]
    description_block = "\n".join(desc_parts)

    lines = [
        f"# 404 Channel — {ep['episode_id']} Publishing Metadata",
        "",
        "## Topic",
        *[f"{i}. `{opt}`" for i, opt in enumerate(title_options, start=1)],
        "",
        "### Episode Info",
        "- **Channel:** 404 Channel (Universe 404)",
        "- **Series:** Singer History Documentary",
        f"- **Subject:** {ep.get('artist_name', ep.get('track_display', ''))}",
        "- **Hosts:** Reaksa (Alex) & Sitha",
        f"- **Format:** `1080×1350` (`4:5`, `30fps`, `{_fmt_mmss(dur_s)}` — Reels & YouTube compatible)",
        "",
        "---",
        "",
        "## Description (Copy-Paste)",
        "",
        "```text",
        description_block,
        "```",
        "",
        "---",
        "",
        "## Hashtags",
        "",
        "```text",
        " ".join(hashtags),
        "```",
        "",
        "---",
        "",
        "## Tags (YouTube / Facebook / TikTok)",
        "",
        "```text",
        ", ".join(tags),
        "```",
        "",
        "---",
        "",
        "## Thumbnail & Output Files",
        f"- YouTube `16:9` Thumbnail: `output/thumbnail_youtube_16x9.png`",
        f"- Reels/Shorts `4:5` Cover: `output/thumbnail_reel_4x5.png`",
        f"- `1080p` Master Video: `output/{ep['episode_id']}_4x5_1080p.mp4`",
        f"- Subtitles (SRT): `output/{ep['episode_id']}_subtitles.srt`",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[METADATA] Saved -> {md_path}")
    return md_path

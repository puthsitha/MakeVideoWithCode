"""
404 Channel Top 10 Publishing Metadata Generator
Location: 404_channel/top10/_core/top10_metadata.py

Generates output/topic_metadata.md with YouTube/Reels titles, timestamped
#10 -> #1 chapters, Comment CTA, hashtags, and tags.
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


def generate_top10_metadata(ep_dir: Path) -> Path:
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
    cta_line = str(meta.get("cta_line", "តើចំណាត់ថ្នាក់ Top 10 របស់អ្នកយ៉ាងណាដែរ? Comment ខាងក្រោមផង!")).strip()

    desc_parts = [
        desc_intro,
        "",
        "🏆 លំដាប់ចំណាត់ថ្នាក់តាមវិនាទី (#10 ដល់ #1):",
        *chapter_lines,
        "",
        f"💬 {cta_line}",
        "🔔 Subscribe & Follow 404 Channel (Universe 404) សម្រាប់ Reaction, Singer History និង Top 10 ភ្លេងថ្មីៗ!",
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
        "- **Hosts:** Reaksa (Alex) & Sitha",
        f"- **Topic:** {ep['track_display']}",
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
    ]

    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[METADATA DONE] Saved -> {md_path}")
    return md_path

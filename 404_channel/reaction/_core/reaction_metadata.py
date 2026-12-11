"""
404 Channel Publishing Metadata Generator
Location: 404_channel/reaction/_core/reaction_metadata.py

Generates output/topic_metadata.md compatible with
fb-page-scheduler-extension/shared/metadata-parser.js and YouTube upload.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List


def _fmt_mmss(seconds: float) -> str:
    sec_i = max(0, int(round(seconds)))
    return f"{sec_i // 60:02d}:{sec_i % 60:02d}"


def generate_metadata(ep_dir: Path) -> Path:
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
    mv_credit = str(meta.get("original_mv_credit", "")).strip()
    cta_line = str(meta.get("cta_line", "តើអ្នកទាំងអស់គ្នាចង់ឱ្យរក្សា (Alex) & ស៊ីថា Reaction បទណាបន្ទាប់ទៀត? Comment ខាងក្រោមផង!")).strip()

    desc_parts = [
        desc_intro,
        "",
        "📌 ខ្លឹមសារតាមវិនាទី (Timestamps):",
        *chapter_lines,
    ]
    if mv_credit:
        desc_parts.extend(["", mv_credit])
    desc_parts.extend([
        "",
        f"💬 {cta_line}",
        "🔔 Subscribe & Follow 404 Channel (Universe 404) សម្រាប់ Reaction, Singer History និង Top 10 ភ្លេងថ្មីៗ!",
        "",
        " ".join(hashtags),
    ])
    description_block = "\n".join(desc_parts)

    lines = [
        f"# 404 Channel — {ep['episode_id']} Publishing Metadata",
        "",
        "## Topic",
        *[f"{i}. `{opt}`" for i, opt in enumerate(title_options, start=1)],
        "",
        "### Episode Info",
        f"- **Channel:** 404 Channel (Universe 404)",
        f"- **Hosts:** Reaksa (Alex) & Sitha",
        f"- **Track:** {ep['track_display']}",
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

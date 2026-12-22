#!/usr/bin/env python3
"""
Local CLI Orchestrator & Reusable Helper for Rendering VoxCPM2 on Google Colab T4 GPU
via `google-colab-cli`.

Usage examples:
  # 1. Start a T4 GPU session & preload VoxCPM2 (first time / after stop)
  .venv/bin/python tools/colab_voxcpm2.py setup

  # 2. Synthesize one quick line (great for testing)
  .venv/bin/python tools/colab_voxcpm2.py render-line \
      --text "សួស្តីអ្នកទាំងអស់គ្នា! នេះជាសំឡេងពី Colab T4 GPU!" \
      --ref assets/voices/stories/king_male.wav \
      --out /tmp/test_t4.wav

  # 3. Render missing cues for any workspace generate_vo.py / S3 manifest, then mix locally
  .venv/bin/python tools/colab_voxcpm2.py render-script \
      personal/youtube/season_2/topic20/generate_vo.py --mix

  # 4. Dry-run parser check (no Colab connection needed)
  .venv/bin/python tools/colab_voxcpm2.py render-script \
      tech/reels/season_2/topic20/generate_vo.py --dry-run

  # 5. Render a generic JSON batch manifest
  .venv/bin/python tools/colab_voxcpm2.py render-batch \
      --manifest job.json --out-dir ./out_wavs

  # 6. Check status / stop VM to save quota
  .venv/bin/python tools/colab_voxcpm2.py status
  .venv/bin/python tools/colab_voxcpm2.py stop
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

ROOT_DIR = Path(__file__).resolve().parents[1]
WORKER_SCRIPT = Path(__file__).resolve().parent / "colab_voxcpm2_worker.py"
DEFAULT_SESSION = "voxcpm2-t4"
DEFAULT_MODEL_ID = "openbmb/VoxCPM2"
REMOTE_WORK_DIR = "/content/voxcpm2_work"
REMOTE_REFS_DIR = f"{REMOTE_WORK_DIR}/refs"
REMOTE_OUT_DIR = f"{REMOTE_WORK_DIR}/out"
REMOTE_JOB_PATH = f"{REMOTE_WORK_DIR}/job.json"
REMOTE_OUT_TAR = f"{REMOTE_WORK_DIR}/out.tar"


def find_colab_bin() -> str:
    """Prefer workspace `.venv/bin/colab`, fall back to PATH."""
    venv_colab = ROOT_DIR / ".venv" / "bin" / "colab"
    if venv_colab.exists() and os.access(venv_colab, os.X_OK):
        return str(venv_colab)
    found = shutil.which("colab")
    if found:
        return found
    raise FileNotFoundError(
        "Could not find `colab` CLI. Install it with:\n"
        "  .venv/bin/pip install google-colab-cli"
    )


def find_ffmpeg_bin() -> str:
    found = shutil.which("ffmpeg")
    if found:
        return found
    mac_default = "/opt/homebrew/bin/ffmpeg"
    if os.path.exists(mac_default):
        return mac_default
    raise FileNotFoundError("Could not find `ffmpeg`. Install it via `brew install ffmpeg`.")


def find_local_python() -> str:
    venv_py = ROOT_DIR / ".venv" / "bin" / "python"
    if venv_py.exists():
        return str(venv_py)
    return sys.executable


@dataclass
class ColabConfig:
    session: str = DEFAULT_SESSION
    gpu: str = "T4"
    high_mem: bool = False
    auth: str = "oauth2"
    timeout: float = 0.0
    model_id: str = DEFAULT_MODEL_ID
    optimize: bool = False
    allow_cpu: bool = False


@dataclass
class ParsedJob:
    fmt: str
    target_path: Path
    segments_dir: Path
    voices: Dict[str, Path]
    items: List[Dict[str, Any]] = field(default_factory=list)
    norm_mode: str = "peak"
    target_sr: int = 48000


def _colab_base_cmd(cfg: ColabConfig) -> List[str]:
    return [find_colab_bin(), "--auth", cfg.auth]


def _run_cmd(
    cmd: Sequence[str],
    *,
    capture: bool = False,
    check: bool = True,
    input_text: Optional[str] = None,
) -> subprocess.CompletedProcess[str]:
    if capture:
        return subprocess.run(
            list(cmd),
            input=input_text,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=check,
        )
    return subprocess.run(
        list(cmd),
        input=input_text,
        text=True,
        check=check,
    )


def list_active_sessions(cfg: ColabConfig) -> str:
    cmd = [*_colab_base_cmd(cfg), "sessions"]
    res = _run_cmd(cmd, capture=True, check=False)
    if res.returncode != 0:
        msg = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(
            f"`colab sessions` failed (exit {res.returncode}).\n"
            f"If you haven't signed in yet, run this interactively in your terminal:\n"
            f"  {find_colab_bin()} --auth {cfg.auth} sessions\n\n"
            f"Output:\n{msg}"
        )
    return (res.stdout or "") + (res.stderr or "")


def ensure_session(cfg: ColabConfig) -> None:
    """Create the Colab GPU session if it is not already active."""
    sessions_out = list_active_sessions(cfg)
    # Match session name as a whole token in `colab sessions` output (handles `[name]`)
    cleaned = sessions_out
    for ch in ("|", ":", ",", "[", "]", "(", ")"):
        cleaned = cleaned.replace(ch, " ")
    active_tokens = set(cleaned.split())
    if cfg.session in active_tokens:
        print(f"[COLAB] Reusing active session '{cfg.session}'.")
        return

    cmd = [*_colab_base_cmd(cfg), "new", "-s", cfg.session]
    if cfg.gpu:
        cmd.extend(["--gpu", cfg.gpu])
    if cfg.high_mem:
        cmd.append("--high-mem")
    print(f"[COLAB] Creating session '{cfg.session}' (gpu={cfg.gpu or 'CPU'}, high_mem={cfg.high_mem})...")
    _run_cmd(cmd, check=True)


def ensure_remote_dirs(cfg: ColabConfig) -> None:
    code = (
        "import os\n"
        f"os.makedirs({REMOTE_REFS_DIR!r}, exist_ok=True)\n"
        f"os.makedirs({REMOTE_OUT_DIR!r}, exist_ok=True)\n"
        f"print('[COLAB] Remote dirs ready:', {REMOTE_WORK_DIR!r})\n"
    )
    cmd = [*_colab_base_cmd(cfg), "exec", "-s", cfg.session, "--timeout", str(cfg.timeout)]
    _run_cmd(cmd, input_text=code, check=True)


def upload_file(cfg: ColabConfig, local_path: Path, remote_path: str) -> None:
    cmd = [*_colab_base_cmd(cfg), "upload", "-s", cfg.session, str(local_path), remote_path]
    _run_cmd(cmd, check=True)


def download_file(cfg: ColabConfig, remote_path: str, local_path: Path) -> None:
    local_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [*_colab_base_cmd(cfg), "download", "-s", cfg.session, remote_path, str(local_path)]
    _run_cmd(cmd, check=True)


def exec_worker(cfg: ColabConfig) -> None:
    if not WORKER_SCRIPT.exists():
        raise FileNotFoundError(f"Missing worker script: {WORKER_SCRIPT}")
    cmd = [
        *_colab_base_cmd(cfg),
        "exec",
        "-s", cfg.session,
        "--timeout", str(cfg.timeout),
        "-f", str(WORKER_SCRIPT),
    ]
    _run_cmd(cmd, check=True)


def stop_session(cfg: ColabConfig) -> None:
    cmd = [*_colab_base_cmd(cfg), "stop", "-s", cfg.session]
    print(f"[COLAB] Stopping session '{cfg.session}'...")
    _run_cmd(cmd, check=True)


def prepare_trimmed_ref(src: Path, dst: Path, max_sec: float = 14.0, sr: int = 24000) -> Path:
    """Trim & downsample reference audio to mono 24kHz for fast upload (~650 KB per 14s)."""
    if not src.exists():
        raise FileNotFoundError(f"Missing reference voice file: {src}")
    ffmpeg = find_ffmpeg_bin()
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src), "-t", str(max_sec), "-ac", "1", "-ar", str(sr), str(dst),
    ])
    return dst


def _safe_extract_tar(tar_path: Path, dest_dir: Path) -> List[Path]:
    dest_dir = dest_dir.resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted: List[Path] = []
    with tarfile.open(str(tar_path), mode="r") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            target = (dest_dir / member.name).resolve()
            if not str(target).startswith(str(dest_dir) + os.sep) and target != dest_dir:
                raise RuntimeError(f"Refusing unsafe tar member path: {member.name}")
            if member.name == "results.json":
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            src_f = tf.extractfile(member)
            if src_f is None:
                continue
            with src_f, open(target, "wb") as out_f:
                shutil.copyfileobj(src_f, out_f)
            extracted.append(target)
    return extracted


def _read_tar_results(tar_path: Path) -> Optional[Dict[str, Any]]:
    with tarfile.open(str(tar_path), mode="r") as tf:
        try:
            member = tf.getmember("results.json")
        except KeyError:
            return None
        f = tf.extractfile(member)
        if f is None:
            return None
        with f:
            return json.loads(f.read().decode("utf-8"))


def run_setup(cfg: ColabConfig) -> None:
    ensure_session(cfg)
    ensure_remote_dirs(cfg)
    with tempfile.TemporaryDirectory(prefix="voxcpm2_setup_") as td:
        job_path = Path(td) / "job.json"
        job = {
            "mode": "setup",
            "model_id": cfg.model_id,
            "optimize": cfg.optimize,
            "allow_cpu": cfg.allow_cpu,
        }
        job_path.write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
        upload_file(cfg, job_path, REMOTE_JOB_PATH)
    exec_worker(cfg)


def render_cues_on_colab(
    items: Sequence[Dict[str, Any]],
    out_dir: Path,
    voices: Optional[Dict[str, Path]] = None,
    *,
    cfg: Optional[ColabConfig] = None,
    cfg_value: float = 2.0,
    inference_timesteps: int = 10,
    target_sr: int = 48000,
    trim_silence: bool = True,
    norm_mode: str = "peak",
    keep_session: bool = True,
    force: bool = False,
) -> Dict[str, Any]:
    """
    Reusable API for synthesizing a batch of cues on a Google Colab T4 GPU and
    downloading all generated WAV files into `out_dir`.

    Each item in `items` should contain:
      - id: unique identifier
      - text: text to synthesize (Khmer / multilingual)
      - voice: optional key in `voices` (None for voice design mode)
      - filename: optional output filename relative to `out_dir` (default: `<id>.wav`)
      - optional overrides: cfg_value, inference_timesteps, seed
    """
    cfg = cfg or ColabConfig()
    voices = dict(voices or {})
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    pending: List[Dict[str, Any]] = []
    for raw in items:
        cid = str(raw["id"])
        filename = str(raw.get("filename") or f"{cid}.wav")
        local_wav = out_dir / filename
        if not force and local_wav.exists() and local_wav.stat().st_size > 2000:
            continue
        item = {
            "id": cid,
            "voice": raw.get("voice"),
            "text": str(raw["text"]),
            "filename": filename,
        }
        if "cfg_value" in raw:
            item["cfg_value"] = float(raw["cfg_value"])
        if "inference_timesteps" in raw:
            item["inference_timesteps"] = int(raw["inference_timesteps"])
        if "seed" in raw and raw["seed"] is not None:
            item["seed"] = int(raw["seed"])
        pending.append(item)

    if not pending:
        print(f"[CACHE] All {len(items)} WAV file(s) already exist in {out_dir}. Nothing to render.")
        return {"skipped": len(items), "rendered": 0, "out_dir": str(out_dir)}

    used_voice_keys = sorted({str(it["voice"]) for it in pending if it.get("voice")})
    for vkey in used_voice_keys:
        if vkey not in voices:
            raise KeyError(f"Item references voice '{vkey}', which is missing from voices map: {list(voices)}")
        if not Path(voices[vkey]).exists():
            raise FileNotFoundError(f"Missing voice reference file for '{vkey}': {voices[vkey]}")

    t_all0 = time.perf_counter()
    ensure_session(cfg)
    try:
        ensure_remote_dirs(cfg)
        with tempfile.TemporaryDirectory(prefix="voxcpm2_job_") as td:
            td_path = Path(td)
            ref_files_remote: Dict[str, str] = {}
            for vkey in used_voice_keys:
                local_ref = td_path / f"ref_{vkey}.wav"
                prepare_trimmed_ref(Path(voices[vkey]), local_ref, max_sec=14.0, sr=24000)
                remote_ref = f"{REMOTE_REFS_DIR}/ref_{vkey}.wav"
                size_kb = local_ref.stat().st_size / 1024.0
                print(f"[UPLOAD] Reference '{vkey}' ({size_kb:.0f} KB) -> {remote_ref}")
                upload_file(cfg, local_ref, remote_ref)
                ref_files_remote[vkey] = remote_ref

            job_payload = {
                "mode": "render",
                "model_id": cfg.model_id,
                "optimize": cfg.optimize,
                "allow_cpu": cfg.allow_cpu,
                "cfg_value": float(cfg_value),
                "inference_timesteps": int(inference_timesteps),
                "target_sr": int(target_sr),
                "trim_silence": bool(trim_silence),
                "norm_mode": str(norm_mode),
                "ref_files": ref_files_remote,
                "items": pending,
            }
            local_job = td_path / "job.json"
            local_job.write_text(json.dumps(job_payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[UPLOAD] Job manifest ({len(pending)}/{len(items)} pending cue(s)) -> {REMOTE_JOB_PATH}")
            upload_file(cfg, local_job, REMOTE_JOB_PATH)

            exec_worker(cfg)

            local_tar = td_path / "out.tar"
            print(f"[DOWNLOAD] Fetching {REMOTE_OUT_TAR}...")
            download_file(cfg, REMOTE_OUT_TAR, local_tar)
            results = _read_tar_results(local_tar) or {}
            extracted = _safe_extract_tar(local_tar, out_dir)
            total_wall = time.perf_counter() - t_all0
            print(
                f"[DONE] Extracted {len(extracted)} WAV file(s) -> {out_dir} "
                f"(end-to-end {total_wall:.1f}s)"
            )
            results["extracted_count"] = len(extracted)
            results["end_to_end_sec"] = round(total_wall, 3)
            results["out_dir"] = str(out_dir)
            return results
    finally:
        if not keep_session:
            stop_session(cfg)


def _resolve_path(raw: Any, base_dir: Path) -> Path:
    p = Path(str(raw))
    if p.is_absolute():
        return p
    cand_root = ROOT_DIR / p
    if cand_root.exists():
        return cand_root
    return (base_dir / p).resolve()


def _load_python_module(path: Path, mod_name: str) -> Any:
    spec = importlib.util.spec_from_file_location(mod_name, str(path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load Python module: {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def parse_target(target_path: Path) -> ParsedJob:
    """Auto-detect and parse any supported workspace VO script or S3 JSON manifest."""
    target = target_path.resolve()
    if not target.exists():
        raise FileNotFoundError(f"Target not found: {target}")

    # Case 1: Personal Reels Season 3 manifest (`topicN_prompts.json`)
    if target.suffix.lower() == ".json":
        data = json.loads(target.read_text(encoding="utf-8"))
        if "scenes" in data and "voice_samples" in data:
            topic_num = int(data["topic_num"])
            topic_dir = target.parent.parent if target.parent.name.endswith("_scenes") else target.parent
            seg_dir = topic_dir / "output" / f"topic{topic_num}_vo_segments_km"
            voices = {str(k): _resolve_path(v, ROOT_DIR) for k, v in data["voice_samples"].items()}
            default_role = next(iter(voices.keys()))
            items: List[Dict[str, Any]] = []
            for scene in data["scenes"]:
                sid = str(scene["id"])
                role = str(scene.get("vo_voice", default_role))
                text = str(scene["vo_text"])
                items.append({
                    "id": sid,
                    "voice": role,
                    "text": text,
                    "filename": f"{sid}_{role}_raw.wav",
                })
            return ParsedJob(
                fmt="personal_reels_s3_manifest",
                target_path=target,
                segments_dir=seg_dir,
                voices=voices,
                items=items,
                norm_mode="rms",
                target_sr=48000,
            )
        raise ValueError(f"Unrecognized JSON VO manifest schema in {target}")

    # Case 2: Python generate_vo.py (Standalone YT OR Tech Reels catalog)
    if target.suffix.lower() != ".py":
        raise ValueError(f"Unsupported target file type: {target} (expected .py or .json)")

    topic_dir = target.parent
    season_dir = topic_dir.parent
    added_sys_path = False
    if str(season_dir) not in sys.path:
        sys.path.insert(0, str(season_dir))
        added_sys_path = True
    try:
        mod = _load_python_module(target, f"_colab_vo_parse_{abs(hash(str(target)))}")
    finally:
        if added_sys_path and str(season_dir) in sys.path:
            sys.path.remove(str(season_dir))

    # Case 2a: Tech Reels S1/S2 wrapper (has TOPIC_ID + `_core/episodes_catalog.py`)
    if hasattr(mod, "TOPIC_ID") and (season_dir / "_core" / "episodes_catalog.py").exists():
        topic_id = str(getattr(mod, "TOPIC_ID"))
        catalog_path = season_dir / "_core" / "episodes_catalog.py"
        cat_mod = _load_python_module(catalog_path, f"_colab_vo_catalog_{abs(hash(str(catalog_path)))}")
        ep = cat_mod.EPISODES[topic_id]
        voices = {str(k): _resolve_path(v, ROOT_DIR) for k, v in ep["voices"].items()}
        default_spk = next(iter(voices.keys()))
        seg_dir = topic_dir / "output" / "vo_segments"
        items = [
            {
                "id": str(c["id"]),
                "voice": str(c.get("speaker") or c.get("voice") or default_spk),
                "text": str(c["tts_text"]),
                "filename": f"{c['id']}.wav",
            }
            for c in ep["cues"]
        ]
        return ParsedJob(
            fmt="tech_reels_catalog",
            target_path=target,
            segments_dir=seg_dir,
            voices=voices,
            items=items,
            norm_mode="rms",
            target_sr=48000,
        )

    # Case 2b: Standalone generate_vo.py (Personal YT S1/S2, Tech YT S1/S2)
    raw_voices = getattr(mod, "VOICE_SAMPLES", None) or getattr(mod, "VOICES", None)
    raw_cues = getattr(mod, "CUES", None)
    if raw_voices is not None and raw_cues is not None:
        voices = {str(k): _resolve_path(v, topic_dir) for k, v in dict(raw_voices).items()}
        seg_dir_attr = getattr(mod, "SEGMENTS_DIR", None)
        seg_dir = Path(seg_dir_attr) if seg_dir_attr is not None else (topic_dir / "output" / "vo_segments")
        default_voice = next(iter(voices.keys())) if voices else None
        items = []
        for c in raw_cues:
            cid = str(c["id"])
            vkey = c.get("voice") or c.get("speaker") or default_voice
            text = str(c.get("tts_text") or c.get("vo_text") or c["text"])
            items.append({
                "id": cid,
                "voice": str(vkey) if vkey is not None else None,
                "text": text,
                "filename": f"{cid}.wav",
            })
        return ParsedJob(
            fmt="standalone_generate_vo",
            target_path=target,
            segments_dir=seg_dir,
            voices=voices,
            items=items,
            norm_mode="peak",
            target_sr=int(getattr(mod, "TARGET_SAMPLE_RATE", 48000)),
        )

    raise ValueError(
        f"Could not detect VO schema in {target}. Expected either:\n"
        "  - Standalone generate_vo.py with VOICE_SAMPLES/VOICES + CUES\n"
        "  - Tech Reels generate_vo.py with TOPIC_ID + _core/episodes_catalog.py\n"
        "  - Personal Reels S3 JSON manifest with voice_samples + scenes"
    )


def _build_cfg(args: argparse.Namespace) -> ColabConfig:
    return ColabConfig(
        session=str(args.session),
        gpu=str(args.gpu),
        high_mem=bool(args.high_mem),
        auth=str(args.auth),
        timeout=float(args.timeout),
        model_id=str(getattr(args, "model_id", DEFAULT_MODEL_ID)),
        optimize=bool(getattr(args, "optimize", False)),
        allow_cpu=bool(getattr(args, "allow_cpu", False)),
    )


def cmd_setup(args: argparse.Namespace) -> int:
    cfg = _build_cfg(args)
    run_setup(cfg)
    return 0


def cmd_render_script(args: argparse.Namespace) -> int:
    parsed = parse_target(Path(args.target_path))
    pending = [
        it for it in parsed.items
        if args.force
        or not (parsed.segments_dir / it["filename"]).exists()
        or (parsed.segments_dir / it["filename"]).stat().st_size <= 2000
    ]

    print(f"[PARSE] Format:       {parsed.fmt}")
    print(f"[PARSE] Target:       {parsed.target_path}")
    print(f"[PARSE] Segments dir: {parsed.segments_dir}")
    print(f"[PARSE] Sample rate:  {parsed.target_sr} Hz (norm={parsed.norm_mode})")
    print(f"[PARSE] Voices ({len(parsed.voices)}):")
    for k, p in parsed.voices.items():
        status = "OK" if p.exists() else "MISSING"
        print(f"          - {k}: {p} [{status}]")
    print(f"[PARSE] Cues:         {len(parsed.items)} total, {len(pending)} pending (force={args.force})")
    if parsed.items:
        sample = parsed.items[0]
        print(f"[PARSE] First cue:    {sample['id']} ({sample['voice']}) -> {sample['filename']}")

    if args.dry_run:
        return 0

    cfg = _build_cfg(args)
    render_cues_on_colab(
        items=parsed.items,
        out_dir=parsed.segments_dir,
        voices=parsed.voices,
        cfg=cfg,
        cfg_value=args.cfg,
        inference_timesteps=args.steps,
        target_sr=parsed.target_sr,
        norm_mode=parsed.norm_mode,
        keep_session=args.keep_session,
        force=args.force,
    )

    if args.mix:
        if parsed.target_path.suffix.lower() != ".py":
            print("[MIX] Skipping --mix because target is a JSON manifest, not a .py script.")
        else:
            py = find_local_python()
            print(f"[MIX] Running local mix/timeline builder: {py} {parsed.target_path}")
            _run_cmd([py, str(parsed.target_path)], check=True)
    return 0


def cmd_render_line(args: argparse.Namespace) -> int:
    cfg = _build_cfg(args)
    out_path = Path(args.out).resolve()
    voices: Dict[str, Path] = {}
    voice_key: Optional[str] = None
    if args.ref:
        ref_path = _resolve_path(args.ref, Path.cwd())
        voice_key = "ref"
        voices[voice_key] = ref_path
    item: Dict[str, Any] = {
        "id": out_path.stem,
        "voice": voice_key,
        "text": str(args.text),
        "filename": out_path.name,
    }
    if args.seed is not None:
        item["seed"] = int(args.seed)

    render_cues_on_colab(
        items=[item],
        out_dir=out_path.parent,
        voices=voices,
        cfg=cfg,
        cfg_value=args.cfg,
        inference_timesteps=args.steps,
        target_sr=args.sr,
        keep_session=args.keep_session,
        force=True,
    )
    print(f"[DONE] Saved WAV -> {out_path}")
    return 0


def cmd_render_batch(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw_voices = data.get("voices", {})
    voices = {str(k): _resolve_path(v, manifest_path.parent) for k, v in raw_voices.items()}
    items = list(data.get("items", []))
    if not items:
        raise ValueError(f"No 'items' found in manifest: {manifest_path}")

    cfg = _build_cfg(args)
    render_cues_on_colab(
        items=items,
        out_dir=Path(args.out_dir).resolve(),
        voices=voices,
        cfg=cfg,
        cfg_value=args.cfg,
        inference_timesteps=args.steps,
        target_sr=int(data.get("target_sr", args.sr)),
        norm_mode=str(data.get("norm_mode", "peak")),
        keep_session=args.keep_session,
        force=args.force,
    )
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    cfg = _build_cfg(args)
    print("=== colab sessions ===")
    _run_cmd([*_colab_base_cmd(cfg), "sessions"], check=False)
    print(f"\n=== colab status -s {cfg.session} ===")
    _run_cmd([*_colab_base_cmd(cfg), "status", "-s", cfg.session], check=False)
    return 0


def cmd_stop(args: argparse.Namespace) -> int:
    cfg = _build_cfg(args)
    stop_session(cfg)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="colab_voxcpm2.py",
        description="Render VoxCPM2 Khmer/multilingual audio on a Google Colab T4 GPU via google-colab-cli.",
    )
    parser.add_argument("-s", "--session", default=DEFAULT_SESSION, help=f"Colab session name (default: {DEFAULT_SESSION})")
    parser.add_argument("--gpu", default="T4", help="Colab GPU type (default: T4; options: T4, L4, G4, H100, A100)")
    parser.add_argument("--high-mem", action="store_true", help="Request high-RAM machine shape (requires Colab Pro/Pro+)")
    parser.add_argument("--auth", default="oauth2", choices=["oauth2", "adc"], help="Colab CLI auth provider (default: oauth2)")
    parser.add_argument("--timeout", type=float, default=0.0, help="Idle timeout seconds for `colab exec` (default: 0 = unlimited)")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help=f"Hugging Face model ID (default: {DEFAULT_MODEL_ID})")
    parser.add_argument("--allow-cpu", action="store_true", help="Allow CPU fallback if CUDA GPU is unavailable")

    sub = parser.add_subparsers(dest="command", required=True)

    p_setup = sub.add_parser("setup", help="Create/reuse T4 session, install voxcpm, and preload VoxCPM2 onto GPU")
    p_setup.add_argument("--optimize", action="store_true", help="Enable torch.compile (slower warmup, faster long batches)")
    p_setup.set_defaults(func=cmd_setup)

    p_script = sub.add_parser("render-script", help="Auto-parse a workspace generate_vo.py or S3 manifest and render on Colab T4")
    p_script.add_argument("target_path", help="Path to generate_vo.py or topicN_prompts.json")
    p_script.add_argument("--force", action="store_true", help="Re-render all cues even if cached WAVs exist")
    p_script.add_argument("--mix", action="store_true", help="After downloading WAVs, run target script locally to build master mix/SRT")
    p_script.add_argument("--dry-run", action="store_true", help="Only parse and print job summary without connecting to Colab")
    p_script.add_argument("--cfg", type=float, default=2.0, help="Guidance scale cfg_value (default: 2.0)")
    p_script.add_argument("--steps", type=int, default=10, help="Diffusion inference_timesteps (default: 10)")
    p_script.add_argument("--optimize", action="store_true", help="Enable torch.compile on remote worker")
    p_script.add_argument("--keep-session", action=argparse.BooleanOptionalAction, default=True, help="Keep T4 VM warm after job (default: True; use --no-keep-session to auto-stop)")
    p_script.set_defaults(func=cmd_render_script)

    p_line = sub.add_parser("render-line", help="Render a single utterance on Colab T4 GPU")
    p_line.add_argument("--text", required=True, help="Text to synthesize")
    p_line.add_argument("--out", required=True, help="Output WAV file path")
    p_line.add_argument("--ref", default=None, help="Optional reference WAV for zero-shot voice cloning")
    p_line.add_argument("--cfg", type=float, default=2.0, help="Guidance scale cfg_value (default: 2.0)")
    p_line.add_argument("--steps", type=int, default=10, help="Diffusion inference_timesteps (default: 10)")
    p_line.add_argument("--sr", type=int, default=48000, help="Output sample rate (default: 48000)")
    p_line.add_argument("--seed", type=int, default=None, help="Optional random seed")
    p_line.add_argument("--optimize", action="store_true", help="Enable torch.compile on remote worker")
    p_line.add_argument("--keep-session", action=argparse.BooleanOptionalAction, default=True, help="Keep T4 VM warm after job (default: True; use --no-keep-session to auto-stop)")
    p_line.set_defaults(func=cmd_render_line)

    p_batch = sub.add_parser("render-batch", help="Render a generic JSON batch manifest on Colab T4 GPU")
    p_batch.add_argument("--manifest", required=True, help="JSON manifest with {voices: {k: path}, items: [{id, voice, text}]}")
    p_batch.add_argument("--out-dir", required=True, help="Directory to save generated WAVs")
    p_batch.add_argument("--force", action="store_true", help="Re-render existing WAVs")
    p_batch.add_argument("--cfg", type=float, default=2.0, help="Guidance scale cfg_value (default: 2.0)")
    p_batch.add_argument("--steps", type=int, default=10, help="Diffusion inference_timesteps (default: 10)")
    p_batch.add_argument("--sr", type=int, default=48000, help="Default output sample rate (default: 48000)")
    p_batch.add_argument("--optimize", action="store_true", help="Enable torch.compile on remote worker")
    p_batch.add_argument("--keep-session", action=argparse.BooleanOptionalAction, default=True, help="Keep T4 VM warm after job (default: True; use --no-keep-session to auto-stop)")
    p_batch.set_defaults(func=cmd_render_batch)

    p_status = sub.add_parser("status", help="List active Colab sessions and inspect this session")
    p_status.set_defaults(func=cmd_status)

    p_stop = sub.add_parser("stop", help="Stop the Colab session and release the T4 VM")
    p_stop.set_defaults(func=cmd_stop)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())

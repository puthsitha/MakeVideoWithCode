"""
Remote Google Colab T4 GPU Worker for OpenBMB VoxCPM2 synthesis.

Executed remotely on the Colab Jupyter kernel via:
    colab exec -s <session> --timeout 0 -f tools/colab_voxcpm2_worker.py

Reads job specification from /content/voxcpm2_work/job.json:
  - mode: "setup" | "render" (default: "render")
  - model_id: HF repo ID (default: "openbmb/VoxCPM2")
  - optimize: bool (default: False; torch.compile adds warmup cost)
  - allow_cpu: bool (default: False)
  - cfg_value: float (default: 2.0)
  - inference_timesteps: int (default: 10)
  - target_sr: int (default: 48000)
  - trim_silence: bool (default: True)
  - trim_thresh: float (default: 0.010)
  - trim_pad_sec: float (default: 0.06)
  - norm_mode: "peak" | "rms" | "none" (default: "peak")
  - norm_peak: float (default: 0.88)
  - norm_rms: float (default: 0.145)
  - items: list of {"id", "voice", "text", "filename", optional overrides}
  - ref_files: dict of voice_key -> remote wav path (e.g. /content/voxcpm2_work/refs/...)

Keeps the loaded VoxCPM2 model warm in the persistent Jupyter kernel globals
across multiple `colab exec` calls.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tarfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORK_DIR = Path("/content/voxcpm2_work")
JOB_PATH = WORK_DIR / "job.json"
OUT_DIR = WORK_DIR / "out"
OUT_TAR_PATH = WORK_DIR / "out.tar"
RESULTS_PATH = OUT_DIR / "results.json"


def _ensure_dependencies() -> None:
    """Install VoxCPM without overwriting Colab's preinstalled CUDA PyTorch."""
    need_voxcpm = False
    try:
        import voxcpm  # noqa: F401
    except ImportError:
        need_voxcpm = True

    if need_voxcpm:
        print("[SETUP] Installing voxcpm (--no-deps) and runtime dependencies...", flush=True)
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q", "--no-deps", "voxcpm",
        ])
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-q",
            "einops", "pydantic", "safetensors", "soundfile", "librosa",
            "huggingface-hub", "transformers", "tqdm", "scipy",
        ])
        print("[SETUP] Dependencies installed.", flush=True)
    else:
        print("[SETUP] voxcpm already installed in kernel environment.", flush=True)


def _check_device(allow_cpu: bool = False) -> str:
    import torch

    cuda_ok = bool(torch.cuda.is_available())
    if cuda_ok:
        name = torch.cuda.get_device_name(0)
        props = torch.cuda.get_device_properties(0)
        vram_gb = props.total_memory / (1024 ** 3)
        print(f"[GPU] CUDA available: {name} ({vram_gb:.1f} GB VRAM), torch={torch.__version__}", flush=True)
        return "cuda"

    if allow_cpu:
        print("[GPU] WARNING: CUDA unavailable; falling back to CPU (allow_cpu=True).", flush=True)
        return "cpu"

    raise RuntimeError(
        "CUDA GPU is NOT available in this Colab session. "
        "Recreate the session with `--gpu T4` (or pass --allow-cpu)."
    )


def _resolve_target_dtype(device: str, requested_dtype: Optional[str]) -> Optional[str]:
    """Select float16 automatically on pre-Ampere CUDA GPUs (e.g. T4 sm_75)."""
    if requested_dtype and requested_dtype.lower() != "auto":
        return requested_dtype.lower()
    if device.startswith("cuda"):
        import torch

        if torch.cuda.is_available():
            major, _ = torch.cuda.get_device_capability(0)
            if major < 8:
                # Tesla T4 (7.5) lacks hardware bf16 Tensor Cores; fp16 is much faster.
                return "float16"
    return None


def _get_or_load_model(
    model_id: str,
    optimize: bool,
    device: str,
    requested_dtype: Optional[str] = "auto",
) -> Any:
    """Reuse warm VoxCPM2 model across `colab exec` calls in the same kernel."""
    target_dtype = _resolve_target_dtype(device, requested_dtype)
    cached_key = globals().get("_VOXCPM2_MODEL_KEY")
    cached_model = globals().get("_VOXCPM2_MODEL")
    target_key = (model_id, bool(optimize), device, target_dtype)

    if cached_model is not None and cached_key == target_key:
        active_dtype = getattr(getattr(getattr(cached_model, "tts_model", None), "config", None), "dtype", "unknown")
        print(
            f"[MODEL] Reusing warm VoxCPM2 model in memory "
            f"({model_id}, device={device}, dtype={active_dtype}).",
            flush=True,
        )
        return cached_model

    # Drop previous model before allocating a new one (important on 15GB T4)
    if cached_model is not None:
        print(f"[MODEL] Reloading VoxCPM2 (old_key={cached_key} -> new_key={target_key})...", flush=True)
        globals().pop("_VOXCPM2_MODEL", None)
        globals().pop("_VOXCPM2_MODEL_KEY", None)
        globals().pop("_VOXCPM2_PROMPT_CACHE", None)
        del cached_model
        import gc
        import torch

        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    from voxcpm import VoxCPM
    from voxcpm.model import voxcpm2 as voxcpm2_mod

    orig_pick = voxcpm2_mod.pick_runtime_dtype
    if target_dtype is not None:
        def _patched_pick(dev: str, configured_dtype: str) -> str:
            if dev == device:
                return target_dtype
            return orig_pick(dev, configured_dtype)

        voxcpm2_mod.pick_runtime_dtype = _patched_pick

    t0 = time.perf_counter()
    print(
        f"[MODEL] Loading {model_id} on {device} "
        f"(optimize={optimize}, target_dtype={target_dtype or 'default'}, load_denoiser=False)...",
        flush=True,
    )
    try:
        # Do NOT pass torch_dtype — VoxCPM.from_pretrained doesn't accept it;
        # VoxCPM2Model reads pick_runtime_dtype() to initialize weights + KV cache.
        model = VoxCPM.from_pretrained(
            model_id,
            load_denoiser=False,
            optimize=bool(optimize),
            device=device,
        )
    finally:
        voxcpm2_mod.pick_runtime_dtype = orig_pick

    elapsed = time.perf_counter() - t0
    sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", 48000))
    dtype = getattr(getattr(getattr(model, "tts_model", None), "config", None), "dtype", "unknown")
    print(f"[MODEL] Ready in {elapsed:.1f}s (native_sr={sr}Hz, dtype={dtype}).", flush=True)

    globals()["_VOXCPM2_MODEL"] = model
    globals()["_VOXCPM2_MODEL_KEY"] = target_key
    globals()["_VOXCPM2_PROMPT_CACHE"] = {}
    return model


def _get_or_build_prompt_cache(model: Any, ref_path: str, dtype_label: str) -> Tuple[Any, bool]:
    """Cache encoded reference audio prompt embeddings across cues in the warm kernel."""
    cache_store: Dict[Any, Any] = globals().setdefault("_VOXCPM2_PROMPT_CACHE", {})
    st = os.stat(ref_path)
    cache_key = (ref_path, st.st_mtime_ns, st.st_size, dtype_label)
    if cache_key in cache_store:
        return cache_store[cache_key], True
    prompt_cache = model.tts_model.build_prompt_cache(
        prompt_text=None,
        prompt_wav_path=None,
        reference_wav_path=ref_path,
    )
    cache_store[cache_key] = prompt_cache
    return prompt_cache, False


def _generate_with_cache(
    model: Any,
    text: str,
    ref_path: Optional[str],
    cfg_val: float,
    steps_val: int,
    seed_val: Optional[int],
    dtype_label: str,
) -> Tuple[Any, bool, float, float]:
    """
    Generate audio using cached reference prompt embeddings when available.
    Returns (wav_numpy_1d, cache_hit, prompt_sec, gen_sec).
    """
    import numpy as np
    import torch

    use_cached_api = (
        ref_path is not None
        and hasattr(model, "tts_model")
        and hasattr(model.tts_model, "build_prompt_cache")
        and hasattr(model.tts_model, "_generate_with_prompt_cache")
    )

    if use_cached_api:
        t_p0 = time.perf_counter()
        prompt_cache, cache_hit = _get_or_build_prompt_cache(model, ref_path, dtype_label)
        prompt_sec = time.perf_counter() - t_p0

        if seed_val is not None:
            torch.manual_seed(int(seed_val))
            if torch.cuda.is_available():
                torch.cuda.manual_seed_all(int(seed_val))

        clean_text = " ".join(text.replace("\n", " ").split())
        t_g0 = time.perf_counter()
        gen = model.tts_model._generate_with_prompt_cache(
            target_text=clean_text,
            prompt_cache=prompt_cache,
            min_len=2,
            max_len=4096,
            inference_timesteps=steps_val,
            cfg_value=cfg_val,
            retry_badcase=True,
            retry_badcase_max_times=3,
            retry_badcase_ratio_threshold=6.0,
            streaming=False,
        )
        try:
            out = next(gen)
        finally:
            gen.close()
        gen_sec = time.perf_counter() - t_g0

        wav_tensor = out[0] if isinstance(out, tuple) else out
        wav = wav_tensor.detach().float().cpu().numpy().squeeze()
        return np.asarray(wav, dtype=np.float32), cache_hit, prompt_sec, gen_sec

    gen_kwargs: Dict[str, Any] = {
        "text": text,
        "cfg_value": cfg_val,
        "inference_timesteps": steps_val,
    }
    if ref_path is not None:
        gen_kwargs["reference_wav_path"] = ref_path
    if seed_val is not None:
        gen_kwargs["seed"] = int(seed_val)
    t_g0 = time.perf_counter()
    raw_wav = model.generate(**gen_kwargs)
    gen_sec = time.perf_counter() - t_g0
    return np.asarray(raw_wav, dtype=np.float32).squeeze(), False, 0.0, gen_sec


def _resample_linear(wav, src_sr: int, dst_sr: int):
    import numpy as np

    if src_sr == dst_sr or wav.size == 0:
        return wav.astype(np.float32)
    n_out = max(1, int(round(len(wav) * float(dst_sr) / float(src_sr))))
    x_old = np.linspace(0.0, 1.0, len(wav), dtype=np.float64)
    x_new = np.linspace(0.0, 1.0, n_out, dtype=np.float64)
    return np.interp(x_new, x_old, wav).astype(np.float32)


def _trim_silence(wav, sr: int, thresh: float = 0.010, pad_sec: float = 0.06):
    import numpy as np
    from scipy.ndimage import maximum_filter1d

    if wav.size == 0:
        return wav
    env = maximum_filter1d(np.abs(wav), size=max(1, int(0.02 * sr)))
    idx = np.where(env > thresh)[0]
    if idx.size == 0:
        return wav
    pad = int(pad_sec * sr)
    return wav[max(0, int(idx[0]) - pad) : min(len(wav), int(idx[-1]) + pad)]


def _normalize(wav, mode: str, target_peak: float = 0.88, target_rms: float = 0.145):
    import numpy as np

    if wav.size == 0 or mode == "none":
        return wav.astype(np.float32)
    if mode == "rms":
        rms = float(np.sqrt(np.mean(wav ** 2) + 1e-12))
        if rms > 1e-6:
            wav = wav * (target_rms / rms)
        peak = float(np.max(np.abs(wav)) + 1e-8)
        if peak > 0.92:
            wav = wav * (0.92 / peak)
        return wav.astype(np.float32)
    # Default: peak normalization
    peak = float(np.max(np.abs(wav)) + 1e-8)
    return ((wav / peak) * target_peak).astype(np.float32)


def _clear_old_outputs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for p in OUT_DIR.iterdir():
        if p.is_file():
            p.unlink(missing_ok=True)
    if OUT_TAR_PATH.exists():
        OUT_TAR_PATH.unlink(missing_ok=True)


def run_job() -> None:
    if not JOB_PATH.exists():
        raise FileNotFoundError(f"Missing job file on remote VM: {JOB_PATH}")

    job: Dict[str, Any] = json.loads(JOB_PATH.read_text(encoding="utf-8"))
    mode = str(job.get("mode", "render")).lower()
    model_id = str(job.get("model_id", "openbmb/VoxCPM2"))
    optimize = bool(job.get("optimize", False))
    allow_cpu = bool(job.get("allow_cpu", False))
    requested_dtype = str(job.get("dtype", "auto"))

    _ensure_dependencies()
    device = _check_device(allow_cpu=allow_cpu)
    model = _get_or_load_model(
        model_id=model_id,
        optimize=optimize,
        device=device,
        requested_dtype=requested_dtype,
    )
    active_dtype = str(getattr(getattr(getattr(model, "tts_model", None), "config", None), "dtype", "unknown"))

    if mode == "setup":
        print("[SETUP] Colab T4 VoxCPM2 environment is warm and ready!", flush=True)
        return

    import numpy as np
    import soundfile as sf

    items: List[Dict[str, Any]] = list(job.get("items", []))
    ref_files: Dict[str, str] = dict(job.get("ref_files", {}))
    default_cfg = float(job.get("cfg_value", 2.0))
    default_steps = int(job.get("inference_timesteps", 10))
    target_sr = int(job.get("target_sr", 48000))
    do_trim = bool(job.get("trim_silence", True))
    trim_thresh = float(job.get("trim_thresh", 0.010))
    trim_pad_sec = float(job.get("trim_pad_sec", 0.06))
    norm_mode = str(job.get("norm_mode", "peak"))
    norm_peak = float(job.get("norm_peak", 0.88))
    norm_rms = float(job.get("norm_rms", 0.145))

    native_sr = int(getattr(getattr(model, "tts_model", None), "sample_rate", 48000))

    _clear_old_outputs()
    total = len(items)
    if total == 0:
        print("[RENDER] No items to synthesize.", flush=True)
        return

    # Verify all referenced voice files exist up front
    for vkey, rpath in ref_files.items():
        if not os.path.exists(rpath):
            raise FileNotFoundError(f"Missing uploaded reference WAV for voice '{vkey}': {rpath}")

    print(
        f"[RENDER] Synthesizing {total} item(s) "
        f"(cfg={default_cfg}, steps={default_steps}, native_sr={native_sr}Hz -> target_sr={target_sr}Hz)...",
        flush=True,
    )

    summary_items: List[Dict[str, Any]] = []
    t_batch0 = time.perf_counter()
    total_audio_sec = 0.0

    for idx, item in enumerate(items, start=1):
        cid = str(item["id"])
        voice_key: Optional[str] = item.get("voice")
        ref_path = ref_files.get(voice_key) if voice_key else None
        text = str(item["text"])
        filename = str(item.get("filename") or f"{cid}.wav")
        cfg_val = float(item.get("cfg_value", default_cfg))
        steps_val = int(item.get("inference_timesteps", default_steps))
        seed_val = item.get("seed")

        t0 = time.perf_counter()
        raw_wav, cache_hit, prompt_sec, gen_sec = _generate_with_cache(
            model=model,
            text=text,
            ref_path=ref_path,
            cfg_val=cfg_val,
            steps_val=steps_val,
            seed_val=seed_val,
            dtype_label=active_dtype,
        )
        wall_sec = time.perf_counter() - t0

        wav = np.asarray(raw_wav, dtype=np.float32).squeeze()
        if wav.ndim > 1:
            wav = np.mean(wav, axis=-1)
        if wav.size == 0:
            wav = np.zeros(int(0.5 * native_sr), dtype=np.float32)

        if do_trim:
            wav = _trim_silence(wav, native_sr, thresh=trim_thresh, pad_sec=trim_pad_sec)
        wav = _normalize(wav, mode=norm_mode, target_peak=norm_peak, target_rms=norm_rms)
        if native_sr != target_sr:
            wav = _resample_linear(wav, native_sr, target_sr)

        out_path = OUT_DIR / filename
        out_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out_path), wav, target_sr, subtype="PCM_16")

        audio_dur = len(wav) / float(target_sr)
        total_audio_sec += audio_dur
        rtf = wall_sec / max(audio_dur, 1e-6)
        voice_label = voice_key or "design"
        cache_tag = "cache-hit" if cache_hit else "cache-miss"
        print(
            f"  [{idx:02d}/{total:02d}] {cid} ({voice_label}, {active_dtype}, {cache_tag}) -> "
            f"{audio_dur:.2f}s audio in {wall_sec:.2f}s (prompt={prompt_sec:.2f}s, gen={gen_sec:.2f}s, RTF={rtf:.2f})",
            flush=True,
        )
        summary_items.append({
            "id": cid,
            "voice": voice_key,
            "filename": filename,
            "sample_rate": target_sr,
            "dtype": active_dtype,
            "prompt_cache_hit": bool(cache_hit),
            "prompt_sec": round(prompt_sec, 3),
            "gen_sec": round(gen_sec, 3),
            "audio_sec": round(audio_dur, 3),
            "wall_sec": round(wall_sec, 3),
            "rtf": round(rtf, 3),
        })

    batch_wall = time.perf_counter() - t_batch0
    avg_rtf = batch_wall / max(total_audio_sec, 1e-6)
    summary = {
        "model_id": model_id,
        "device": device,
        "dtype": active_dtype,
        "native_sr": native_sr,
        "target_sr": target_sr,
        "count": total,
        "total_audio_sec": round(total_audio_sec, 3),
        "total_wall_sec": round(batch_wall, 3),
        "avg_rtf": round(avg_rtf, 3),
        "items": summary_items,
    }
    RESULTS_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    # Pack all WAVs + results.json into one uncompressed tar for single-request download
    with tarfile.open(str(OUT_TAR_PATH), mode="w") as tf:
        tf.add(str(RESULTS_PATH), arcname="results.json")
        for info in summary_items:
            fpath = OUT_DIR / info["filename"]
            if fpath.exists():
                tf.add(str(fpath), arcname=info["filename"])

    tar_mb = OUT_TAR_PATH.stat().st_size / (1024 ** 2)
    print(
        f"[DONE] Rendered {total} cue(s) ({total_audio_sec:.1f}s audio) in {batch_wall:.1f}s "
        f"(avg RTF={avg_rtf:.2f}). Archive: {OUT_TAR_PATH} ({tar_mb:.2f} MB)",
        flush=True,
    )


if __name__ == "__main__":
    run_job()

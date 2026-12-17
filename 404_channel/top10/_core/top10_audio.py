"""
404 Channel Dual-Host Khmer Top 10 Countdown Audio Engine
Location: 404_channel/top10/_core/top10_audio.py

Reuses voice cloning, 37-tune expressive vocal profiles (404_channel/voice_tunes.py),
and symmetrical -14.2 dBFS loudness leveling from reaction_audio.py, layered with:
  - 92 BPM Hip-Hop Boom-Bap / Trap countdown beat scaling in energy from #10 -> #1
  - Mood-adaptive talk beds for intro & outro
  - Rank-reveal meme SFX & subscribe green-screen SFX hits
  - -16 LUFS mastering + resolved_timeline.json + subtitles.srt
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

CORE_DIR = Path(__file__).resolve().parent
CHANNEL_DIR = CORE_DIR.parents[1]
REACTION_CORE = CHANNEL_DIR / "reaction" / "_core"
for p in (CHANNEL_DIR, REACTION_CORE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from voice_tunes import resolve_tune_key
from reaction_audio import (
    FFMPEG,
    FPS,
    ROOT_DIR,
    SR,
    _apply_vocal_tune,
    _compute_fps_rms,
    _equalize_voice_loudness,
    _fmt_srt_time,
    _load_sfx_clip,
    _load_tts_model,
    _resample_mono,
    _split_khmer_sentences,
    _synth_click_sfx,
    _synth_mood_stinger,
    _synth_mood_studio_bed,
    _synthesize_line,
    prepare_reference_voice,
)


def _synth_hiphop_countdown_bed(n_samples: int, intensity: float = 0.65) -> np.ndarray:
    """92 BPM Hip-Hop Boom-Bap / Trap instrumental countdown bed (~-22.5 dBFS RMS)."""
    if n_samples <= 0:
        return np.zeros((0, 2), dtype=np.float32)

    bpm = 92.0
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0
    chords = [
        (55.00,  (220.00, 261.63, 329.63, 392.00)),  # A1 + Am7
        (43.65,  (174.61, 220.00, 261.63, 329.63)),  # F1 + Fmaj7
        (73.42,  (146.83, 174.61, 220.00, 261.63)),  # D2 + Dm7
        (82.41,  (164.81, 220.00, 246.94, 329.63)),  # E2 + E7sus4
    ]
    loop_bars = len(chords)
    loop_s = bar_s * loop_bars
    loop_n = int(round(loop_s * SR))
    t = np.arange(loop_n, dtype=np.float32) / SR

    sig_l = np.zeros(loop_n, dtype=np.float32)
    sig_r = np.zeros(loop_n, dtype=np.float32)
    rng = np.random.default_rng(40410)
    inten = float(np.clip(intensity, 0.35, 1.0))

    for b_idx, (bass_f, notes) in enumerate(chords):
        i0 = int(round(b_idx * bar_s * SR))
        i1 = loop_n if b_idx == loop_bars - 1 else int(round((b_idx + 1) * bar_s * SR))
        lt = t[i0:i1] - b_idx * bar_s

        # Rhodes / synth chord stab on beat 1 and syncopated beat 2.5
        stab_env = np.clip(lt / 0.018, 0.0, 1.0) * np.exp(-lt * 1.45)
        lt2 = np.maximum(0.0, lt - 1.5 * beat_s)
        stab2 = (lt >= 1.5 * beat_s).astype(np.float32) * np.clip(lt2 / 0.015, 0.0, 1.0) * np.exp(-lt2 * 2.1)
        chord_w = np.zeros_like(lt)
        for ni, f in enumerate(notes):
            chord_w += (np.sin(2.0 * np.pi * f * lt) + 0.22 * np.sin(4.0 * np.pi * f * lt)) * (0.28 / (1.0 + 0.14 * ni))
        chord_env = stab_env + 0.55 * stab2

        # Deep 808 bass pulse on beats 1 and 3.5
        b_env1 = np.clip(lt / 0.015, 0.0, 1.0) * np.exp(-lt * 1.25)
        lt_b2 = np.maximum(0.0, lt - 2.5 * beat_s)
        b_env2 = (lt >= 2.5 * beat_s).astype(np.float32) * np.clip(lt_b2 / 0.015, 0.0, 1.0) * np.exp(-lt_b2 * 1.65)
        bass_w = (
            np.sin(2.0 * np.pi * bass_f * lt)
            + (0.20 + 0.15 * inten) * np.sin(4.0 * np.pi * bass_f * lt)
        ) * (b_env1 * 0.48 + b_env2 * 0.34)

        sig_l[i0:i1] += chord_w * chord_env + bass_w
        sig_r[i0:i1] += chord_w * chord_env * 0.92 + bass_w

    # 16th-note Hip-Hop drum grid (16 steps/bar)
    drum_mono = np.zeros(loop_n, dtype=np.float32)
    step_s = beat_s * 0.25
    total_steps = loop_bars * 16
    for s in range(total_steps):
        pos = int(round(s * step_s * SR))
        sib = s % 16
        # Boom-bap / trap kick pattern: steps 0, 3, 10 (and 6 on higher intensity)
        if sib in (0, 3, 10) or (inten > 0.65 and sib == 6):
            klen = min(loop_n - pos, int(0.20 * SR))
            if klen > 0:
                kt = np.arange(klen, dtype=np.float32) / SR
                kf = 46.0 + 98.0 * np.exp(-kt * 32.0)
                kgain = 0.46 + 0.14 * inten
                drum_mono[pos : pos + klen] += np.sin(2.0 * np.pi * np.cumsum(kf) / SR) * np.exp(-kt * 14.0) * kgain
        # Crisp snare on beats 2 & 4 (steps 4, 12)
        if sib in (4, 12):
            slen = min(loop_n - pos, int(0.14 * SR))
            if slen > 0:
                st = np.arange(slen, dtype=np.float32) / SR
                noise = uniform_filter1d(rng.normal(0.0, 1.0, slen).astype(np.float32), size=3)
                body = np.sin(2.0 * np.pi * 215.0 * st) * np.exp(-st * 36.0)
                drum_mono[pos : pos + slen] += noise * np.exp(-st * 26.0) * (0.20 + 0.08 * inten) + body * 0.24
        # Hi-hat on 8th notes + trap 16th rolls at bar end when intensity is high
        is_hat = (sib % 2 == 0) or (inten > 0.72 and sib in (13, 14, 15) and (s // 16) % 2 == 1)
        if is_hat:
            hlen = min(loop_n - pos, int(0.042 * SR))
            if hlen > 0:
                ht = np.arange(hlen, dtype=np.float32) / SR
                hn = rng.normal(0.0, 1.0, hlen).astype(np.float32)
                hn = hn - uniform_filter1d(hn, size=4)
                acc = (0.075 if sib % 4 == 0 else 0.045) * (0.85 + 0.35 * inten)
                drum_mono[pos : pos + hlen] += hn * np.exp(-ht * 68.0) * acc

    loop_st = np.stack([sig_l + drum_mono, sig_r + drum_mono], axis=1)
    rms = float(np.sqrt(np.mean(loop_st ** 2)))
    if rms > 1e-6:
        target_db = -23.0 + 1.2 * inten  # -22.6 to -21.8 dBFS subtly growing toward #1
        loop_st = loop_st * ((10 ** (target_db / 20.0)) / rms)

    reps = (n_samples // loop_n) + 1
    return np.tile(loop_st, (reps, 1))[:n_samples].astype(np.float32)


def _probe_audio_duration(path: Path) -> float:
    try:
        out = subprocess.check_output(
            [FFMPEG.replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        return float(out)
    except Exception:
        return 0.0


def _load_bgm_file_loop(
    rel_path: str,
    n_samples: int,
    start_sec: float = 12.0,
    target_dbfs: float = -22.5,
) -> np.ndarray:
    """Decode custom album/EP background instrument MP3/WAV at 48kHz stereo and normalize cleanly."""
    if n_samples <= 0:
        return np.zeros((0, 2), dtype=np.float32)
    src = Path(rel_path) if Path(rel_path).is_absolute() else (ROOT_DIR / rel_path)
    if not src.exists():
        return _synth_hiphop_countdown_bed(n_samples, intensity=0.65)
    dur = _probe_audio_duration(src)
    need_sec = max(12.0, n_samples / float(SR) + 2.0)
    eff_start = start_sec if (dur <= 0 or dur > start_sec + 12.0) else 0.0
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-ss", f"{eff_start:.2f}",
        "-i", str(src),
        "-t", f"{need_sec:.2f}",
        "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    st = np.frombuffer(raw, dtype=np.float32).reshape((-1, 2)).copy()
    if st.shape[0] == 0:
        return _synth_hiphop_countdown_bed(n_samples, intensity=0.65)
    rms = float(np.sqrt(np.mean(st ** 2)))
    if rms > 1e-6:
        st = st * ((10 ** (target_dbfs / 20.0)) / rms)
    if st.shape[0] < n_samples:
        reps = (n_samples // st.shape[0]) + 1
        st = np.tile(st, (reps, 1))
    out = st[:n_samples].astype(np.float32)
    return out


def _load_highlight_audio_clip(ep_dir: Path, rel_path: str, max_dur: float, target_dbfs: float = -14.2) -> np.ndarray:
    """Decode highlight song audio snippet at 48kHz stereo, normalized for clean showcase playback."""
    src = Path(rel_path)
    if not src.is_absolute():
        src = (ep_dir / rel_path) if (ep_dir / rel_path).exists() else (ROOT_DIR / rel_path)
    if not src.exists():
        return np.zeros((0, 2), dtype=np.float32)
    cmd = [
        FFMPEG, "-hide_banner", "-loglevel", "error",
        "-i", str(src),
        "-t", f"{max_dur:.2f}",
        "-ar", str(SR), "-ac", "2", "-f", "f32le", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    st = np.frombuffer(raw, dtype=np.float32).reshape((-1, 2)).copy()
    if st.shape[0] == 0:
        return st
    rms = float(np.sqrt(np.mean(st ** 2)))
    if rms > 1e-6:
        st = st * ((10 ** (target_dbfs / 20.0)) / rms)
    fi = min(int(0.14 * SR), st.shape[0] // 5)
    fo = min(int(0.28 * SR), st.shape[0] // 4)
    if fi > 0:
        st[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 0:
        st[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return st.astype(np.float32)


def build_top10_audio(ep_dir: Path, reuse_vo: bool = False) -> Dict[str, Any]:
    ep_path = ep_dir / "episode.json"
    if not ep_path.exists():
        raise FileNotFoundError(f"episode.json not found: {ep_path}")
    ep = json.loads(ep_path.read_text(encoding="utf-8"))
    ep_id = str(ep["episode_id"])

    out_dir = ep_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    vo_seg_dir = out_dir / "vo_segments"
    vo_seg_dir.mkdir(parents=True, exist_ok=True)
    ref_dir = out_dir / "ref_voices"

    voice_samples = {role: (ROOT_DIR / rel) for role, rel in ep["voice_samples"].items()}
    ref_map = {role: prepare_reference_voice(role, p, ref_dir) for role, p in voice_samples.items()}

    tts_bundle: Optional[Tuple[str, Any, int]] = None

    def get_voice_line(
        cache_key: str,
        speaker: str,
        text: str,
        tune: str = "normal",
        is_unison: bool = False,
    ) -> np.ndarray:
        nonlocal tts_bundle
        tune_key = resolve_tune_key(tune)
        raw_p = vo_seg_dir / f"{cache_key}_{speaker}_raw.wav"
        wav_p = vo_seg_dir / f"{cache_key}_{speaker}.wav"
        if reuse_vo and (raw_p.exists() or wav_p.exists()):
            src_p = raw_p if raw_p.exists() else wav_p
            data, sr_file = sf.read(str(src_p), dtype="float32")
            if sr_file != SR:
                data = _resample_mono(data.flatten(), sr_file, SR)
            raw_wav = data.flatten().astype(np.float32)
            if not raw_p.exists():
                sf.write(str(raw_p), raw_wav, samplerate=SR, subtype="PCM_16")
        else:
            if tts_bundle is None:
                tts_bundle = _load_tts_model()
            print(f"[TTS:{speaker.upper()}] {cache_key} [tune={tune_key}] -> {text}")
            raw_wav = _synthesize_line(tts_bundle, text, ref_map[speaker], tune=tune_key)
            if len(text.strip()) <= 20 and (len(raw_wav) / float(SR)) > 3.2:
                best_wav = raw_wav
                for _ in range(2):
                    cand = _synthesize_line(tts_bundle, text, ref_map[speaker], tune=tune_key)
                    if 0.45 * SR <= len(cand) < len(best_wav):
                        best_wav = cand
                    if (len(best_wav) / float(SR)) <= 2.6:
                        break
                raw_wav = best_wav
                if (len(raw_wav) / float(SR)) > 3.2:
                    abs_w = np.abs(raw_wav)
                    thr = max(0.015, float(np.max(abs_w)) * 0.08)
                    idx_hi = np.where(abs_w > thr)[0]
                    i_start = int(idx_hi[0]) if len(idx_hi) > 0 else 0
                    win = int(0.35 * SR)
                    cut_i = min(len(raw_wav), i_start + int(2.2 * SR))
                    for p in range(i_start + int(0.45 * SR), cut_i - win, int(0.05 * SR)):
                        if float(np.mean(abs_w[p : p + win])) < thr * 0.45:
                            cut_i = p + int(0.08 * SR)
                            break
                    raw_wav = raw_wav[:cut_i].copy()
                    fo = min(int(0.08 * SR), len(raw_wav) // 3)
                    if fo > 0:
                        raw_wav[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
            sf.write(str(raw_p), raw_wav, samplerate=SR, subtype="PCM_16")

        tuned_wav = _apply_vocal_tune(raw_wav, SR, tune=tune_key, is_unison=is_unison)
        tuned_wav = _equalize_voice_loudness(
            tuned_wav,
            SR,
            target_dbfs=(-15.4 if is_unison else -14.2),
        )
        sf.write(str(wav_p), tuned_wav, samplerate=SR, subtype="PCM_16")
        return tuned_wav

    # First pass: synthesize & build exact segment timeline
    resolved_segments: List[dict] = []
    cur_t = 0.0
    turn_gap = 0.26
    n_segments = len(ep["segments"])

    for seg_idx, seg in enumerate(ep["segments"]):
        sid = str(seg["id"])
        stype = str(seg["type"])
        seg_start = cur_t
        is_last = seg_idx == n_segments - 1

        if stype == "rank":
            lead_pad = float(seg.get("lead_pad", 0.85))
            tail_pad = float(seg.get("tail_pad", 0.55))
        elif is_last:
            lead_pad = float(seg.get("lead_pad", 0.40))
            tail_pad = 2.80
        else:
            lead_pad = float(seg.get("lead_pad", 0.35))
            tail_pad = float(seg.get("tail_pad", 0.50))

        turns = []
        local_t = lead_pad
        hl_spec = seg.get("highlight_clip") if stype == "rank" else None
        hl_after_idx = int(hl_spec.get("after_turn_idx", max(0, len(seg.get("dialogue", [])) - 1))) if isinstance(hl_spec, dict) else -99
        hl_window: Optional[Dict[str, Any]] = None

        for idx, d in enumerate(seg.get("dialogue", [])):
            spk = str(d["speaker"])
            txt = str(d["text"])
            tune_key = resolve_tune_key(str(d.get("tune", seg.get("bgm_mood", "normal"))))
            if spk == "both":
                wav_r = get_voice_line(f"{sid}_d{idx:02d}", "reaksa", txt, tune=tune_key, is_unison=True)
                wav_s = get_voice_line(f"{sid}_d{idx:02d}", "sitha", txt, tune=tune_key, is_unison=True)
                dur_s = max(len(wav_r), len(wav_s)) / float(SR)
                t_start = seg_start + local_t
                turns.append({
                    "speaker": "both",
                    "tune": tune_key,
                    "emotion": str(d.get("emotion", "laugh")),
                    "react_emotion": str(d.get("react_emotion", "laugh")),
                    "text": txt,
                    "caption": str(d.get("caption", txt)),
                    "wav_files": {
                        "reaksa": str(vo_seg_dir / f"{sid}_d{idx:02d}_reaksa.wav"),
                        "sitha": str(vo_seg_dir / f"{sid}_d{idx:02d}_sitha.wav"),
                    },
                    "start": round(t_start, 4),
                    "end": round(t_start + dur_s, 4),
                    "duration": round(dur_s, 4),
                    "sfx": d.get("sfx"),
                })
            else:
                wav = get_voice_line(f"{sid}_d{idx:02d}", spk, txt, tune=tune_key, is_unison=False)
                dur_s = len(wav) / float(SR)
                t_start = seg_start + local_t
                turns.append({
                    "speaker": spk,
                    "tune": tune_key,
                    "emotion": str(d.get("emotion", "happy")),
                    "react_emotion": str(d.get("react_emotion", "happy")),
                    "text": txt,
                    "caption": str(d.get("caption", txt)),
                    "wav_file": str(vo_seg_dir / f"{sid}_d{idx:02d}_{spk}.wav"),
                    "start": round(t_start, 4),
                    "end": round(t_start + dur_s, 4),
                    "duration": round(dur_s, 4),
                    "sfx": d.get("sfx"),
                })
            local_t += dur_s + turn_gap

            if isinstance(hl_spec, dict) and idx == hl_after_idx:
                hl_dur_req = float(hl_spec.get("dur", 7.5))
                hl_aud_p = str(hl_spec.get("audio", ""))
                hl_resolved = (ep_dir / hl_aud_p) if not Path(hl_aud_p).is_absolute() else Path(hl_aud_p)
                if hl_aud_p and hl_resolved.exists():
                    real_hl_d = _probe_audio_duration(hl_resolved)
                    eff_hl_dur = min(hl_dur_req, real_hl_d) if real_hl_d > 0.5 else hl_dur_req
                else:
                    eff_hl_dur = hl_dur_req
                if eff_hl_dur >= 1.5:
                    hl_s = seg_start + local_t + 0.12
                    hl_e = hl_s + eff_hl_dur
                    hl_window = {
                        "start": round(hl_s, 4),
                        "end": round(hl_e, 4),
                        "duration": round(eff_hl_dur, 4),
                        "title": str(hl_spec.get("title", "")),
                        "artist": str(hl_spec.get("artist", "")),
                        "audio": hl_aud_p,
                        "video": str(hl_spec.get("video", "")),
                        "entry_sfx": str(hl_spec.get("entry_sfx", "assets/sound_meme/capture_sound.mp3")),
                    }
                    local_t += eff_hl_dur + 0.42

        seg_dur = max(2.2, local_t - turn_gap + tail_pad)
        resolved_seg: Dict[str, Any] = {
            "id": sid,
            "type": stype,
            "bgm_mood": str(seg.get("bgm_mood", "hiphop" if stype == "rank" else "greeting")),
            "section_label": str(seg.get("section_label", "")),
            "chapter_title": str(seg.get("chapter_title", seg.get("section_label", sid))),
            "accent_rgb": seg.get("accent_rgb", [255, 90, 31]),
            "start": round(seg_start, 4),
            "end": round(seg_start + seg_dur, 4),
            "duration": round(seg_dur, 4),
            "sfx_cues": seg.get("sfx_cues", []),
            "subscribe_overlay": seg.get("subscribe_overlay"),
            "turns": turns,
        }
        if stype == "rank":
            for k in (
                "rank",
                "artist_en",
                "artist_km",
                "monogram",
                "era_label",
                "signature_track",
                "milestone",
                "stats",
                "card_bg",
                "bgm_file",
                "playlist_tracks",
                "collab_artists",
                "is_solo",
                "solo_note",
            ):
                if k in seg:
                    resolved_seg[k] = seg[k]
            if seg.get("playlist_tracks"):
                n_tr = min(6, len(seg["playlist_tracks"]))
                gap_pop = min(0.62, max(0.38, (seg_dur - 2.4) / max(1, n_tr)))
                resolved_seg["playlist_reveal_times"] = [round(seg_start + 0.60 + i * gap_pop, 4) for i in range(n_tr)]
            if hl_window is not None:
                resolved_seg["highlight_window"] = hl_window
        resolved_segments.append(resolved_seg)
        cur_t = seg_start + seg_dur

    total_dur = cur_t
    total_samples = int(round(total_dur * SR))
    total_frames = int(math.ceil(total_dur * FPS))

    # Second pass: assemble stems
    reaksa_mono = np.zeros(total_samples, dtype=np.float32)
    sitha_mono = np.zeros(total_samples, dtype=np.float32)
    sfx_stereo = np.zeros((total_samples, 2), dtype=np.float32)
    music_hl_stereo = np.zeros((total_samples, 2), dtype=np.float32)
    bgm_raw = np.zeros((total_samples, 2), dtype=np.float32)
    bgm_weight = np.zeros(total_samples, dtype=np.float32)
    hl_duck_mask = np.zeros(total_samples, dtype=np.float32)

    pop_sfx = _synth_click_sfx("pop")
    click_sfx = _load_sfx_clip("assets/sound_meme/click.mp3", max_dur=0.40, gain=0.48)
    if len(click_sfx) == 0:
        click_sfx = _synth_click_sfx("resume")

    def add_sfx(at_sec: float, sfx: np.ndarray) -> None:
        if len(sfx) == 0:
            return
        i0 = max(0, int(round(at_sec * SR)))
        i1 = min(total_samples, i0 + len(sfx))
        if i1 > i0:
            sfx_stereo[i0:i1] += sfx[: i1 - i0]

    xfade_n = int(0.35 * SR)
    first_rank_seen = False

    for seg in resolved_segments:
        stype = seg["type"]
        # Countdown rank transition sound
        if stype == "rank":
            rank_num = int(seg.get("rank", 10))
            if not first_rank_seen:
                add_sfx(max(0.0, seg["start"] - 0.15), click_sfx)
                first_rank_seen = True
            else:
                add_sfx(seg["start"], pop_sfx)
            bgm_file = seg.get("bgm_file")
            if bgm_file:
                seg_bed_fn = lambda n, bf=str(bgm_file): _load_bgm_file_loop(bf, n, start_sec=14.0, target_dbfs=-22.5)
                print(f"  [BGM:INSTRUMENT] {seg['id']} <- {Path(str(bgm_file)).name}")
            else:
                intensity = 0.50 + 0.50 * ((10.0 - max(1, min(10, rank_num))) / 9.0)
                seg_bed_fn = lambda n, it=intensity: _synth_hiphop_countdown_bed(n, intensity=it)

            # In-order playlist track pop SFX cues
            for p_i, p_t in enumerate(seg.get("playlist_reveal_times", [])):
                add_sfx(float(p_t), pop_sfx * (0.45 if p_i % 2 == 0 else 0.34))

            # Highlight favorite song audio + flash transition SFX + full BGM ducking
            hw = seg.get("highlight_window")
            if isinstance(hw, dict) and hw.get("audio"):
                hl_audio = _load_highlight_audio_clip(ep_dir, str(hw["audio"]), max_dur=float(hw["duration"]), target_dbfs=-14.2)
                if len(hl_audio) > 0:
                    hi0 = max(0, int(round(float(hw["start"]) * SR)))
                    hi1 = min(total_samples, hi0 + len(hl_audio))
                    if hi1 > hi0:
                        music_hl_stereo[hi0:hi1] += hl_audio[: hi1 - hi0]
                        hl_duck_mask[max(0, hi0 - int(0.18 * SR)) : min(total_samples, hi1 + int(0.18 * SR))] = 1.0
                        entry_sfx = _load_sfx_clip(str(hw.get("entry_sfx", "assets/sound_meme/capture_sound.mp3")), max_dur=0.9, gain=0.48)
                        add_sfx(float(hw["start"]) - 0.08, entry_sfx)
                        add_sfx(float(hw["end"]) - 0.05, click_sfx * 0.85)
                        print(f"  [HIGHLIGHT:SONG] {seg['id']} {hw['title']} @{hw['start']:.2f}s-{hw['end']:.2f}s")
        else:
            mood = str(seg.get("bgm_mood", "greeting"))
            bgm_file = seg.get("bgm_file")
            if bgm_file:
                seg_bed_fn = lambda n, bf=str(bgm_file): _load_bgm_file_loop(bf, n, start_sec=10.0, target_dbfs=-23.5)
            else:
                seg_bed_fn = lambda n, m=mood: _synth_mood_studio_bed(n, mood=m)

        s0_b = max(0, int(round(seg["start"] * SR)) - xfade_n // 2)
        s1_b = min(total_samples, int(round(seg["end"] * SR)) + xfade_n // 2)
        seg_n = s1_b - s0_b
        if seg_n > 0:
            seg_bed = seg_bed_fn(seg_n)
            win = np.ones(seg_n, dtype=np.float32)
            edge = min(xfade_n, seg_n // 3)
            if edge > 0:
                ramp = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, edge, dtype=np.float32)))
                win[:edge] = ramp
                win[-edge:] = ramp[::-1]
            bgm_raw[s0_b:s1_b] += seg_bed * win[:, None]
            bgm_weight[s0_b:s1_b] += win

        for sfx_cue in seg.get("sfx_cues", []):
            cue_file = str(sfx_cue.get("file", ""))
            if cue_file:
                clip = _load_sfx_clip(
                    cue_file,
                    max_dur=float(sfx_cue.get("max_dur", 2.0)),
                    gain=float(sfx_cue.get("gain", 0.52)),
                )
                add_sfx(seg["start"] + float(sfx_cue.get("at_sec", 0.0)), clip)
                print(f"  [SFX:SEG] {seg['id']} +{float(sfx_cue.get('at_sec', 0.0)):.2f}s -> {Path(cue_file).name}")

        sub_ov = seg.get("subscribe_overlay")
        if isinstance(sub_ov, dict) and sub_ov.get("video"):
            t_idx = int(sub_ov.get("at_turn_idx", 0))
            if 0 <= t_idx < len(seg["turns"]):
                ov_start = float(seg["turns"][t_idx]["start"]) + float(sub_ov.get("offset_sec", 0.35))
                ov_clip = _load_sfx_clip(str(sub_ov["video"]), max_dur=4.0, gain=0.40, fade_out=0.20)
                add_sfx(ov_start, ov_clip)
                print(f"  [SFX:SUB-CLIP] {seg['id']} @{ov_start:.2f}s -> {Path(str(sub_ov['video'])).name}")
                for hit in sub_ov.get("sfx_hits", []):
                    hf = str(hit.get("file", ""))
                    if hf:
                        h_clip = _load_sfx_clip(hf, max_dur=float(hit.get("max_dur", 1.2)), gain=float(hit.get("gain", 0.62)))
                        add_sfx(ov_start + float(hit.get("at_sec", 0.0)), h_clip)

        stinger_greeting_done = False
        for t_idx, turn in enumerate(seg["turns"]):
            if turn["speaker"] == "both":
                for role in ("reaksa", "sitha"):
                    w, _ = sf.read(turn["wav_files"][role], dtype="float32")
                    w = w.flatten()
                    i0 = int(round(turn["start"] * SR))
                    i1 = min(total_samples, i0 + len(w))
                    if i1 > i0:
                        if role == "reaksa":
                            reaksa_mono[i0:i1] += w[: i1 - i0]
                        else:
                            sitha_mono[i0:i1] += w[: i1 - i0]
            else:
                wav, _ = sf.read(turn["wav_file"], dtype="float32")
                wav = wav.flatten()
                i0 = int(round(turn["start"] * SR))
                i1 = min(total_samples, i0 + len(wav))
                if i1 > i0:
                    if turn["speaker"] == "reaksa":
                        reaksa_mono[i0:i1] += wav[: i1 - i0]
                    else:
                        sitha_mono[i0:i1] += wav[: i1 - i0]

            t_sfx = turn.get("sfx")
            sfx_list = t_sfx if isinstance(t_sfx, list) else ([t_sfx] if isinstance(t_sfx, dict) else [])
            turn_tune = str(turn.get("tune", "normal"))
            if turn_tune == "greeting" and not stinger_greeting_done and t_idx == 0:
                add_sfx(float(turn["start"]), _synth_mood_stinger("greeting"))
                stinger_greeting_done = True
            elif turn_tune == "byebye" and turn["speaker"] == "both":
                add_sfx(float(turn["start"]), _synth_mood_stinger("byebye"))

            for sfx_item in sfx_list:
                if isinstance(sfx_item, dict) and sfx_item.get("file"):
                    clip = _load_sfx_clip(
                        str(sfx_item["file"]),
                        max_dur=float(sfx_item.get("max_dur", 2.0)),
                        gain=float(sfx_item.get("gain", 0.55)),
                    )
                    anchor = float(turn["end"]) if sfx_item.get("at_end") else float(turn["start"])
                    add_sfx(anchor + float(sfx_item.get("offset_sec", 0.0)), clip)

    def _act_db(m: np.ndarray) -> float:
        sq = m.astype(np.float64) ** 2
        act = sq[sq > 10.0 ** (-4.5)]
        rms = float(np.sqrt(np.mean(act))) if act.size else float(np.sqrt(np.mean(sq) + 1e-12))
        return 20.0 * math.log10(max(rms, 1e-9))

    r_db, s_db = _act_db(reaksa_mono), _act_db(sitha_mono)
    print(f"[VOICE SYMMETRY] Reaksa active={r_db:.2f} dBFS | Sitha active={s_db:.2f} dBFS | diff={abs(r_db - s_db):.2f} dB")

    bgm_stereo = bgm_raw / np.maximum(bgm_weight, 1.0)[:, None]

    # Voice-synced ducking + full BGM mute during highlight song playback
    vo_mono = reaksa_mono + sitha_mono
    vo_env = maximum_filter1d(np.abs(vo_mono), size=int(0.24 * SR))
    vo_env = uniform_filter1d(vo_env, size=int(0.28 * SR))
    duck = np.clip(vo_env / 0.025, 0.0, 1.0)
    hl_smooth = uniform_filter1d(hl_duck_mask, size=int(0.22 * SR)) if np.any(hl_duck_mask > 0) else hl_duck_mask
    bgm_gain = (1.0 - 0.34 * duck) * (1.0 - 0.96 * np.clip(hl_smooth, 0.0, 1.0))

    vo_stereo = np.stack([vo_mono, vo_mono], axis=1)
    mixed = vo_stereo * 1.32 + bgm_stereo * bgm_gain[:, None] + music_hl_stereo + sfx_stereo

    # Smooth 2.6s outro audio fade-out matching fade-to-black
    outro_fade_n = min(total_samples, int(round(2.6 * SR)))
    if outro_fade_n > 0:
        fade_curve = (np.linspace(1.0, 0.0, outro_fade_n, dtype=np.float32) ** 1.5)[:, None]
        mixed[-outro_fade_n:] *= fade_curve

    peak = float(np.max(np.abs(mixed))) if mixed.size else 0.0
    if peak > 0.912:
        mixed = np.tanh(mixed / peak * 1.15) * 0.912 / np.tanh(1.15)

    raw_mix_wav = out_dir / f"{ep_id}_audio_raw.wav"
    master_wav = out_dir / f"{ep_id}_audio_master.wav"
    sf.write(str(raw_mix_wav), mixed, samplerate=SR, subtype="PCM_16")

    subprocess.check_call([
        FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(raw_mix_wav),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le",
        str(master_wav),
    ])

    beat_env_src = bgm_stereo + music_hl_stereo * 0.85 + sfx_stereo * 0.65
    timeline = {
        "episode_id": ep_id,
        "title": ep["title"],
        "fps": FPS,
        "sample_rate": SR,
        "duration_sec": round(total_dur, 4),
        "total_frames": total_frames,
        "segments": resolved_segments,
        "envelopes": {
            "reaksa_rms": _compute_fps_rms(reaksa_mono, total_frames),
            "sitha_rms": _compute_fps_rms(sitha_mono, total_frames),
            "beat_rms": _compute_fps_rms(beat_env_src, total_frames),
        },
    }
    timeline_path = out_dir / "resolved_timeline.json"
    timeline_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export subtitles.srt
    srt_path = out_dir / f"{ep_id}_subtitles.srt"
    blocks: List[str] = []
    cue_idx = 1
    for seg in resolved_segments:
        for turn in seg["turns"]:
            spk_label = "រក្សា & ស៊ីថា" if turn["speaker"] == "both" else ("រក្សា" if turn["speaker"] == "reaksa" else "ស៊ីថា")
            sents = _split_khmer_sentences(turn["text"])
            if not sents:
                continue
            if len(sents) == 1:
                blocks.append(f"{cue_idx}\n{_fmt_srt_time(turn['start'])} --> {_fmt_srt_time(turn['end'])}\n[{spk_label}] {sents[0]}\n")
                cue_idx += 1
            else:
                tot_c = sum(max(1, len(x)) for x in sents)
                cur_s = float(turn["start"])
                dur_t = max(0.3, float(turn["end"]) - cur_s)
                for i, sent in enumerate(sents):
                    sd = dur_t * (max(1, len(sent)) / tot_c)
                    nxt_s = float(turn["end"]) if i == len(sents) - 1 else min(float(turn["end"]), cur_s + sd)
                    blocks.append(f"{cue_idx}\n{_fmt_srt_time(cur_s)} --> {_fmt_srt_time(nxt_s)}\n[{spk_label}] {sent}\n")
                    cue_idx += 1
                    cur_s = nxt_s
    srt_path.write_text("\n".join(blocks), encoding="utf-8")

    print(f"[AUDIO DONE] {ep_id} -> {master_wav.name} ({total_dur:.2f}s, {total_frames} frames @ {FPS}fps)")
    print(f"[TIMELINE] Saved -> {timeline_path}")
    print(f"[SUBTITLES] Saved -> {srt_path} ({cue_idx - 1} cues)")
    return timeline

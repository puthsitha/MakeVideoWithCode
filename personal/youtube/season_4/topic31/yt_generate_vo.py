"""
Personal YouTube Season 4 — Topic #31 (Doomsday Mindset):
Ensemble Khmer VO (VoxCPM2-8bit MLX): doom, architect, heroine, captain
+ Atmospheric Obsidian-Emerald War-Room Synth Bed (-16 LUFS) + Tactical UI SFX
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d

TOPIC_DIR = Path(__file__).resolve().parent
ROOT_DIR = TOPIC_DIR.parents[3]
OUT_DIR = TOPIC_DIR / "output"

HF_MLX_REPO_ID = "mlx-community/VoxCPM2-8bit"
SR = 48000
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

VOICE_SAMPLES = {
    "doom": ROOT_DIR / "assets/voices/stories/king_male.wav",
    "architect": ROOT_DIR / "assets/voices/stories/aba_male.wav",
    "heroine": ROOT_DIR / "assets/voices/stories/khunneary_female.wav",
    "captain": ROOT_DIR / "assets/voices/stories/chavchet_male.wav",
}

SEG_DIR = OUT_DIR / "yt_vo_segments"
TIMINGS_PATH = OUT_DIR / "yt_timings.json"
AUDIO_MASTER = OUT_DIR / "yt_audio_master.wav"
SRT_PATH = OUT_DIR / "yt_subtitles.srt"

CUES: List[Dict[str, object]] = [
    # SCENE 1: COLD OPEN
    {"id": "00a_cold_q", "voice": "doom", "visual": "yt_cold_open_warroom", "focus_slot": 0, "gap_before": 0.40,
     "tts_text": "បើថ្ងៃស្អែកក្រុមហ៊ុនកាត់បុគ្គលិក តើលុយសន្សំរបស់អ្នក ទប់ទល់បានប៉ុន្មានខែ?",
     "subtitle": "បើស្អែកបាត់ប្រាក់ខែ តើអ្នករស់បានប៉ុន្មានខែ?"},
    {"id": "00b_cold_shield", "voice": "captain", "visual": "yt_cold_open_warroom", "focus_slot": 1, "gap_before": 0.30,
     "tts_text": "មនុស្សដែលមានខែលប្រាំមួយខែ អាចសម្រេចចិត្តដោយចិត្តស្ងប់ មិនតក់ស្លុតឡើយ!",
     "subtitle": "ខែលប្រាំមួយខែ = សម្រេចចិត្តដោយស្ងប់!"},
    {"id": "00c_cold_mission", "voice": "doom", "visual": "yt_cold_open_warroom", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "កុំចាំព្យុះមកដល់ទើបរៀបចំ! នេះជាផែនការការពារខ្លួនពេញលេញរបស់អ្នក!",
     "subtitle": "កុំចាំព្យុះមកដល់ទើបរៀបចំ!"},

    # SCENE 2: TITLE COVER
    {"id": "01a_title", "voice": "architect", "visual": "yt_title_cover", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "ស្វាគមន៍មកកាន់ Season បួន ភាគទីសាមសិបមួយ៖ ផែនការ Doomsday Plan សម្រាប់ជីវិត និងលុយ!",
     "subtitle": "Season 4 • EP 31: Doomsday Plan"},
    {"id": "01b_tools", "voice": "heroine", "visual": "yt_title_cover", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "ថ្ងៃនេះ យើងបង្ហាញឧបករណ៍បីយ៉ាង៖ នាឡិការស់រាន ប្រព័ន្ធលុយបីកញ្ចប់ និងតារាងការពារខ្លួនបួនចំណុច!",
     "subtitle": "៣ ឧបករណ៍៖ នាឡិកា • ៣ កញ្ចប់ • Checklist"},

    # SCENE 3: SURVIVAL CLOCK
    {"id": "02a_t1", "voice": "architect", "visual": "yt_survival_clock", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "កម្រិតទីមួយ បើក្រោមមួយខែ អ្នកកំពុងស្ថិតក្នុងតំបន់គ្រោះថ្នាក់ បាត់ប្រាក់ខែមួយដង ក៏រង្គោះរង្គើអស់!",
     "subtitle": "ក្រោម ១ ខែ = តំបន់គ្រោះថ្នាក់"},
    {"id": "02b_t2", "voice": "heroine", "visual": "yt_survival_clock", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "កម្រិតទីពីរ បើមានបីខែ អ្នកមានពេលដកដង្ហើម ស្វែងរកឱកាសថ្មីដោយមិនបង្ខំ!",
     "subtitle": "៣ ខែ = មានពេលដកដង្ហើម"},
    {"id": "02c_t3", "voice": "captain", "visual": "yt_survival_clock", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "កម្រិតទីបី បើមានប្រាំមួយខែឡើងទៅ នោះជាខែលដែកពិតប្រាកដ!",
     "subtitle": "៦ ខែ+ = ខែលដែកពិតប្រាកដ!"},

    # SCENE 4: 3 MISTAKES
    {"id": "03a_m1", "voice": "heroine", "visual": "yt_three_mistakes", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "កំហុសទីមួយ៖ ចាយលុយតាមអារម្មណ៍ពេលតានតឹង ទិញរបស់មិនចាំបាច់លួងចិត្ត!",
     "subtitle": "១. ចាយលុយតាមអារម្មណ៍"},
    {"id": "03b_m2", "voice": "architect", "visual": "yt_three_mistakes", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "កំហុសទីពីរ៖ ទុកបំណុលការប្រាក់ខ្ពស់ចោល ឱ្យស៊ីលំហូរសាច់ប្រាក់រាល់ខែ!",
     "subtitle": "២. ទុកបំណុលការប្រាក់ខ្ពស់ចោល"},
    {"id": "03c_m3", "voice": "captain", "visual": "yt_three_mistakes", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "កំហុសទីបី៖ ពឹងផ្អែកតែប្រាក់ខែប្រភពមួយ ដោយគ្មានជំនាញបម្រុងឡើយ!",
     "subtitle": "៣. ពឹងតែប្រាក់ខែ ១ ប្រភព"},

    # SCENE 5: CASE FILE
    {"id": "04a_d1", "voice": "architect", "visual": "yt_debt_risk", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "បំណុលការប្រាក់ខ្ពស់ កាន់តែទុកយូរ កាន់តែធ្ងន់ និងកាត់បន្ថយសេរីភាពជ្រើសរើស!",
     "subtitle": "បញ្ឈប់ការខ្ចីថ្មីបិទចាស់!"},
    {"id": "04b_d2", "voice": "captain", "visual": "yt_debt_risk", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "ចំណែកការមានជំនាញបម្រុង អាចជួយបង្កើនតម្លៃខ្លួនអ្នកពីរទៅបីដង ពេលទីផ្សារផ្លាស់ប្តូរ!",
     "subtitle": "កសាងជំនាញទី ២ ថ្ងៃនេះ!"},
    {"id": "04c_d3", "voice": "doom", "visual": "yt_debt_risk", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "បិទរន្ធលេចធ្លាយមួយមុខ និងកសាងជំនាញបម្រុងមួយមុខ នោះជាសុវត្ថិភាពពិត!",
     "subtitle": "បិទរន្ធ + កសាងជំនាញបម្រុង!"},

    # SCENE 6: 3 BUCKETS
    {"id": "05a_b1", "voice": "captain", "visual": "yt_three_buckets", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "កញ្ចប់ទីមួយ គឺជម្រក និងអាហារ៖ ការពារផ្ទះ ទឹកភ្លើង និងអាហារមូលដ្ឋានមុនគេ!",
     "subtitle": "១. ជម្រក & អាហារមូលដ្ឋាន"},
    {"id": "05b_b2", "voice": "heroine", "visual": "yt_three_buckets", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "កញ្ចប់ទីពីរ គឺចំណាយស្នូល៖ ធ្វើដំណើរ និងបង់បំណុលអប្បបរមា រក្សាប្រវត្តិស្អាត!",
     "subtitle": "២. ចំណាយស្នូល"},
    {"id": "05c_b3", "voice": "architect", "visual": "yt_three_buckets", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "កញ្ចប់ទីបី គឺបង្កករបស់ហ៊ឺហា ឱ្យលុយមួយរយដុល្លារប្រើបានយូរជាងមុនពីរដង!",
     "subtitle": "៣. បង្កកហ៊ឺហា = អាយុលុយ ២×"},

    # SCENE 7: STRETCH CASH
    {"id": "06a_f1", "voice": "heroine", "visual": "yt_freeze_extras", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "ផ្អាកភ្លាមនូវសេវាប្រចាំខែដែលអត់ប្រើ ការទិញតាមអារម្មណ៍ និងការញ៉ាំក្រៅថ្លៃៗ!",
     "subtitle": "ផ្អាកចំណាយលើសភ្លាមៗ!"},
    {"id": "06b_f2", "voice": "captain", "visual": "yt_freeze_extras", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "តែត្រូវរក្សាទុកជាដាច់ខាត នូវសុខភាព អាហារល្អ និងផ្ទះស្នាក់នៅ!",
     "subtitle": "រក្សាសុខភាព & ជម្រក!"},
    {"id": "06c_f3", "voice": "doom", "visual": "yt_freeze_extras", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "លុយបម្រុងបីខែ អាចពន្យារបានដល់ប្រាំឬប្រាំមួយខែភ្លាមៗ!",
     "subtitle": "៣ ខែ → ៥–៦ ខែភ្លាមៗ!"},

    # SCENE 8: CHECKLIST
    {"id": "07a_c12", "voice": "architect", "visual": "yt_action_checklist", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "ជំហានទីមួយ ដឹងពីចំណាយអប្បបរមា។ ទីពីរ កាត់ចំណាយហ៊ឺហាចេញមួយមុខ!",
     "subtitle": "១. Burn Rate • ២. កាត់ ១ មុខ"},
    {"id": "07b_c3", "voice": "heroine", "visual": "yt_action_checklist", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "ទីបី សន្សំបម្រុងដោយស្វ័យប្រវត្តិ មុនពេលចាយរាល់ខែ!",
     "subtitle": "៣. សន្សំស្វ័យប្រវត្តិ"},
    {"id": "07c_c4", "voice": "captain", "visual": "yt_action_checklist", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "ទីបួន រៀបចំប្រវត្តិរូប និងស្នាដៃការងារឱ្យរួចរាល់គ្រប់ឱកាស!",
     "subtitle": "៤. CV & Portfolio រួចរាល់!"},

    # SCENE 9: OUTRO
    {"id": "08a_o1", "voice": "captain", "visual": "yt_outro_s4_ep31", "focus_slot": 0, "gap_before": 0.36,
     "tts_text": "មនុស្សដែលត្រៀមខ្លួនរួច មិនរស់ក្នុងការភ័យខ្លាចទេ គេដើរឆ្លងព្យុះដោយភាពស្ងប់ស្ងាត់!",
     "subtitle": "ត្រៀមខ្លួនរួច = ដើរឆ្លងព្យុះដោយស្ងប់!"},
    {"id": "08b_o2", "voice": "heroine", "visual": "yt_outro_s4_ep31", "focus_slot": 1, "gap_before": 0.28,
     "tts_text": "កុំភ្លេចទស្សនា Micro-Reels ទាំងបួនភាគ ដើម្បីចែករំលែកមេរៀនខ្លីៗឱ្យមិត្តភក្តិផង!",
     "subtitle": "ទស្សនា Micro-Reels Part A–D!"},
    {"id": "08c_o3", "voice": "doom", "visual": "yt_outro_s4_ep31", "focus_slot": 2, "gap_before": 0.28,
     "tts_text": "ខំមិនប្រាប់ថាលុយបម្រុងអ្នកបានប៉ុន្មានខែ! ជួបគ្នាថ្ងៃអាទិត្យក្រោយ ភាគទីសាមសិបពីរ៖ គ្មាននរណាមកជួយសង្គ្រោះអ្នកទេ ក្រៅពីខ្លួនអ្នកផ្ទាល់!",
     "subtitle": "ជួបគ្នា EP 32: គ្មាននរណាមកជួយអ្នកទេ!"},
]


def _resample(w: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr:
        return w.astype(np.float32)
    n = max(1, int(round(len(w) * float(dst_sr) / float(src_sr))))
    return np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, len(w), endpoint=False), w).astype(np.float32)


def _trim(w: np.ndarray, sr: int) -> np.ndarray:
    idx = np.where(np.abs(w) > 0.012)[0]
    if len(idx) == 0:
        return w
    p = int(sr * 0.065)
    return w[max(0, int(idx[0]) - p) : min(len(w), int(idx[-1]) + p)]


def _norm(w: np.ndarray) -> np.ndarray:
    rms = float(np.sqrt(np.mean(w ** 2) + 1e-12))
    if rms < 1e-6:
        return w
    out = w * (0.145 / rms)
    pk = float(np.max(np.abs(out)) + 1e-8)
    if pk > 0.90:
        out *= 0.90 / pk
    return out.astype(np.float32)


def _fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000.0))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _synth_bed(total_sec: float) -> np.ndarray:
    n = int(math.ceil(total_sec * SR))
    bgm = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / 94.0
    bar = beat * 4.0
    chords = [
        ([164.81, 196.00, 246.94], 82.41),
        ([130.81, 164.81, 196.00, 246.94], 65.41),
        ([110.00, 130.81, 164.81, 196.00], 55.00),
        ([123.47, 164.81, 185.00], 61.74),
    ]
    for bi in range(int(math.ceil(total_sec / bar))):
        cf, bf = chords[bi % len(chords)]
        b0, b1 = int(bi * bar * SR), min(n, int((bi + 1) * bar * SR))
        if b1 <= b0:
            break
        t = np.arange(b1 - b0, dtype=np.float32) / float(SR)
        env = np.minimum(1.0, t / 0.22) * np.minimum(1.0, (t[-1] - t + 1e-4) / 0.30)
        pl, pr = np.zeros_like(t), np.zeros_like(t)
        for ci, f in enumerate(cf):
            s = 0.042 * np.sin(2 * np.pi * f * t + ci * 0.3)
            pl += s * (1.0 if ci % 2 == 0 else 0.7)
            pr += s * (0.7 if ci % 2 == 0 else 1.0)
        bgm[b0:b1, 0] += pl * env
        bgm[b0:b1, 1] += pr * env
        for bh in (0.0, 2.0):
            s0 = b0 + int(bh * beat * SR)
            ln = min(n - s0, int(1.3 * beat * SR))
            if ln > 0:
                bt = np.arange(ln, dtype=np.float32) / float(SR)
                bs = 0.088 * np.sin(2 * np.pi * bf * bt) * np.exp(-bt * 2.6) * (1.0 - np.exp(-bt * 75.0))
                bgm[s0 : s0 + ln, 0] += bs
                bgm[s0 : s0 + ln, 1] += bs
    fi, fo = min(n, int(1.0 * SR)), min(n, int(2.6 * SR))
    bgm[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    bgm[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)[:, None]
    rms = float(np.sqrt(np.mean(bgm ** 2) + 1e-12))
    return np.clip(bgm * (0.14 / max(1e-6, rms)), -0.92, 0.92)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SEG_DIR.mkdir(parents=True, exist_ok=True)
    ref_dir = OUT_DIR / "refs"
    ref_dir.mkdir(parents=True, exist_ok=True)

    refs = {}
    for role, src in VOICE_SAMPLES.items():
        dst = ref_dir / f"ref_{role}_{src.stem}.wav"
        if not dst.exists():
            subprocess.check_call([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "24000", "-t", "14", str(dst)])
        refs[role] = str(dst)

    segs: Dict[str, np.ndarray] = {}
    missing = [c for c in CUES if not (SEG_DIR / f"{c['id']}.wav").exists()]
    for c in CUES:
        p = SEG_DIR / f"{c['id']}.wav"
        if p.exists():
            w, _ = sf.read(str(p), dtype="float32")
            segs[str(c["id"])] = w.mean(axis=1) if w.ndim > 1 else w

    if missing:
        print(f"[YT VO][MLX] Loading {HF_MLX_REPO_ID} for {len(missing)} cues...", flush=True)
        from mlx_audio.tts.utils import load_model
        model = load_model(HF_MLX_REPO_ID)
        for i, c in enumerate(missing, 1):
            cid = str(c["id"])
            role = str(c["voice"])
            print(f"  [{i:02d}/{len(missing)}] {cid} ({role}) -> {str(c['tts_text'])[:44]}...", flush=True)
            res = next(model.generate(text=str(c["tts_text"]), ref_audio=refs[role]))
            arr = _norm(_trim(_resample(np.asarray(res.audio, dtype=np.float32).squeeze(), int(res.sample_rate), SR), SR))
            sf.write(str(SEG_DIR / f"{cid}.wav"), arr, SR)
            segs[cid] = arr

    cursor = 0.0
    placed = []
    for c in CUES:
        w = segs[str(c["id"])]
        dur = len(w) / float(SR)
        cursor += float(c["gap_before"])
        placed.append({**c, "start": round(cursor, 3), "end": round(cursor + dur, 3), "duration": round(dur, 3)})
        cursor += dur

    total_sec = cursor + 2.8
    n_total = int(math.ceil(total_sec * SR))
    vo = np.zeros(n_total, dtype=np.float32)
    sfx = np.zeros((n_total, 2), dtype=np.float32)
    rng = np.random.default_rng(31)
    d = 0.22
    tw = np.linspace(0, d, int(SR * d), endpoint=False, dtype=np.float32)
    whoosh = uniform_filter1d(rng.normal(0, 1, len(tw)).astype(np.float32), size=24) * (np.sin(np.pi * tw / d) ** 1.4) * 0.22

    for it in placed:
        w = segs[str(it["id"])]
        s0 = int(round(it["start"] * SR))
        s1 = min(n_total, s0 + len(w))
        vo[s0:s1] += w[: s1 - s0]
        f0 = max(0, s0 - int(0.07 * SR))
        f1 = min(n_total, f0 + len(whoosh))
        sfx[f0:f1, 0] += whoosh[: f1 - f0] * 0.35
        sfx[f0:f1, 1] += whoosh[: f1 - f0] * 0.35

    bed = _synth_bed(total_sec)
    win = int(0.22 * SR)
    duck = np.clip(1.0 - 0.50 * np.clip(uniform_filter1d(maximum_filter1d(np.abs(vo), size=win), size=win) * 8.0, 0.0, 1.0), 0.50, 1.0).astype(np.float32)
    master = np.zeros((n_total, 2), dtype=np.float32)
    master[:, 0] = vo * 0.96 + bed[:n_total, 0] * 0.34 * duck + sfx[:, 0]
    master[:, 1] = vo * 0.96 + bed[:n_total, 1] * 0.34 * duck + sfx[:, 1]
    pk = float(np.max(np.abs(master)) + 1e-8)
    if pk > 0.94:
        master *= 0.94 / pk

    raw = OUT_DIR / "_yt_raw.wav"
    sf.write(str(raw), master, SR)
    subprocess.check_call([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", str(AUDIO_MASTER)])
    raw.unlink(missing_ok=True)

    scenes = []
    for it in placed:
        if not scenes or scenes[-1]["visual"] != it["visual"]:
            scenes.append({"visual": it["visual"], "scene_start": 0.0 if not scenes else round(max(0.0, it["start"] - 0.35), 3), "scene_end": it["end"], "cues": [it]})
        else:
            scenes[-1]["cues"].append(it)
            scenes[-1]["scene_end"] = it["end"]
    for i, sc in enumerate(scenes):
        sc["scene_end"] = scenes[i + 1]["scene_start"] if i + 1 < len(scenes) else round(total_sec, 3)
        s0 = float(sc["scene_start"])
        sc["focus_timeline"] = [{"local_start": 0.0 if idx == 0 else max(0.0, round(c["start"] - s0 - 0.04, 3)), "local_end": round(c["end"] - s0, 3), "focus_slot": c["focus_slot"]} for idx, c in enumerate(sc["cues"])]

    TIMINGS_PATH.write_text(json.dumps({"total_duration_sec": round(total_sec, 3), "scenes": scenes, "cues": placed}, ensure_ascii=False, indent=2), encoding="utf-8")
    srt = []
    for i, c in enumerate(placed, 1):
        srt += [str(i), f"{_fmt_srt(c['start'])} --> {_fmt_srt(c['end'])}", str(c["subtitle"]), ""]
    SRT_PATH.write_text("\n".join(srt), encoding="utf-8")
    print(f"[DONE] YT Master {AUDIO_MASTER} ({total_sec:.2f}s) | {len(scenes)} scenes | {len(placed)} cues")


if __name__ == "__main__":
    main()

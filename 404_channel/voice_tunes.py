"""
404 Channel Shared Human Voice Tunes Catalog
Location: 404_channel/voice_tunes.py

Reusable library of 37 real human voice tunes (vocal tones & prosodic expressions)
across 6 categories for all 404 Channel series (reaction, singer_history, top10, etc.).
Provides VoxCPM2 `instruct` / `cfg_value` guidance, subtle natural FFmpeg DSP parameters,
and suggested talk-bed `bgm_mood` defaults.
"""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

CATEGORY_ORDER: Tuple[str, ...] = (
    "social_hosting",
    "positive_high_energy",
    "comedy_playful",
    "surprise_curiosity",
    "calm_reflective",
    "intense_negative",
)

TUNE_PROFILES: Dict[str, Dict[str, Any]] = {
    # ------------------------------------------------------------------
    # 1. Social & Hosting Tunes (6)
    # ------------------------------------------------------------------
    "greeting": {
        "category": "social_hosting",
        "description": "Bright, rising, warm welcoming tone for channel intros and openings.",
        "semitones": 0.45,
        "rate": 1.04,
        "cfg_value": 2.35,
        "instruct": "cheerful, warm, upbeat greeting",
        "eq": "equalizer=f=3200:t=q:w=1.2:g=2.2,bass=g=1.0:f=180",
        "bgm_mood": "greeting",
    },
    "byebye": {
        "category": "social_hosting",
        "description": "Cheerful, lifted, gently trailing-off farewell tone for outros.",
        "semitones": 0.65,
        "rate": 1.03,
        "cfg_value": 2.40,
        "instruct": "friendly, cheerful, warm farewell",
        "eq": "equalizer=f=3400:t=q:w=1.2:g=2.2,treble=g=1.2:f=7000",
        "bgm_mood": "byebye",
    },
    "normal": {
        "category": "social_hosting",
        "description": "Relaxed, natural conversational/neutral everyday cadence.",
        "semitones": 0.0,
        "rate": 1.00,
        "cfg_value": 2.00,
        "instruct": None,
        "eq": "equalizer=f=3000:t=q:w=1.2:g=1.0",
        "bgm_mood": "chill",
    },
    "storytelling": {
        "category": "social_hosting",
        "description": "Rhythmic, engaging narrative flow for artist histories and song backstories.",
        "semitones": 0.10,
        "rate": 0.99,
        "cfg_value": 2.20,
        "instruct": "engaging, rhythmic, expressive storytelling",
        "eq": "equalizer=f=2600:t=q:w=1.3:g=1.6,bass=g=1.2:f=200",
        "bgm_mood": "chill",
    },
    "hype": {
        "category": "social_hosting",
        "description": "Loud, fast, punchy announcer energy for drops, rankings, and big reveals.",
        "semitones": 0.60,
        "rate": 1.05,
        "cfg_value": 2.45,
        "instruct": "energetic, hyped, enthusiastic",
        "eq": "equalizer=f=3000:t=q:w=1.1:g=2.6,bass=g=1.5:f=150",
        "bgm_mood": "byebye",
    },
    "persuasive": {
        "category": "social_hosting",
        "description": "Confident, direct, encouraging tone for Subscribe/Like/Comment CTAs.",
        "semitones": 0.25,
        "rate": 1.03,
        "cfg_value": 2.30,
        "instruct": "confident, warm, persuasive call to action",
        "eq": "equalizer=f=2900:t=q:w=1.2:g=2.0,bass=g=1.0:f=180",
        "bgm_mood": "greeting",
    },

    # ------------------------------------------------------------------
    # 2. Positive & High-Energy Tunes (6)
    # ------------------------------------------------------------------
    "happy": {
        "category": "positive_high_energy",
        "description": "Smiling resonance, brighter pitch, and bouncy cheerful phrasing.",
        "semitones": 0.50,
        "rate": 1.04,
        "cfg_value": 2.35,
        "instruct": "happy, smiling, bright and cheerful",
        "eq": "equalizer=f=3300:t=q:w=1.2:g=2.4,treble=g=1.0:f=7500",
        "bgm_mood": "greeting",
    },
    "excited": {
        "category": "positive_high_energy",
        "description": "Fast pace with wide pitch swings and high enthusiasm.",
        "semitones": 0.70,
        "rate": 1.07,
        "cfg_value": 2.50,
        "instruct": "very excited, fast-paced, enthusiastic",
        "eq": "equalizer=f=3400:t=q:w=1.1:g=2.7,treble=g=1.4:f=8000",
        "bgm_mood": "byebye",
    },
    "wow": {
        "category": "positive_high_energy",
        "description": "Breathy onset, dramatic pitch lift, and amazed/awed reaction.",
        "semitones": 0.75,
        "rate": 1.03,
        "cfg_value": 2.50,
        "instruct": "amazed, excited, surprised",
        "eq": "equalizer=f=3600:t=q:w=1.1:g=2.8,treble=g=1.5:f=7500",
        "bgm_mood": "wow",
    },
    "proud": {
        "category": "positive_high_energy",
        "description": "Strong, resonant, uplifting tone praising achievement or artistry.",
        "semitones": 0.20,
        "rate": 0.99,
        "cfg_value": 2.30,
        "instruct": "proud, confident, uplifting and resonant",
        "eq": "equalizer=f=2400:t=q:w=1.2:g=2.0,bass=g=1.8:f=170",
        "bgm_mood": "byebye",
    },
    "warm": {
        "category": "positive_high_energy",
        "description": "Soft, gentle, affectionate delivery slightly slower than conversational pace.",
        "semitones": -0.15,
        "rate": 0.96,
        "cfg_value": 2.15,
        "instruct": "soft, gentle, warm and affectionate",
        "eq": "bass=g=2.2:f=200,treble=g=-0.6:f=7200",
        "bgm_mood": "chill",
    },
    "grateful": {
        "category": "positive_high_energy",
        "description": "Sincere, steady, warm appreciation toward fans, viewers, or artists.",
        "semitones": 0.15,
        "rate": 0.98,
        "cfg_value": 2.20,
        "instruct": "sincere, grateful, warm appreciation",
        "eq": "equalizer=f=2500:t=q:w=1.3:g=1.5,bass=g=1.5:f=190",
        "bgm_mood": "chill",
    },

    # ------------------------------------------------------------------
    # 3. Comedy & Playful Tunes (6)
    # ------------------------------------------------------------------
    "comedy": {
        "category": "comedy_playful",
        "description": "Light, bouncy, teasing comedic banter timing.",
        "semitones": 0.55,
        "rate": 1.06,
        "cfg_value": 2.40,
        "instruct": "playful, amused, comedic banter",
        "eq": "equalizer=f=2400:t=q:w=1.3:g=2.2,equalizer=f=5000:t=q:w=1.5:g=1.2",
        "bgm_mood": "comedy",
    },
    "laughing": {
        "category": "comedy_playful",
        "description": "Breathy, smiling, chuckling amused delivery mid-joke.",
        "semitones": 0.65,
        "rate": 1.05,
        "cfg_value": 2.45,
        "instruct": "laughing, chuckling, delighted and amused",
        "eq": "equalizer=f=3100:t=q:w=1.2:g=2.3,treble=g=1.2:f=7000",
        "bgm_mood": "comedy",
    },
    "sarcastic": {
        "category": "comedy_playful",
        "description": "Dry, deadpan, slightly drawn-out ironic contrast.",
        "semitones": -0.35,
        "rate": 0.94,
        "cfg_value": 2.25,
        "instruct": "dry, deadpan, playfully sarcastic",
        "eq": "equalizer=f=1800:t=q:w=1.4:g=1.8,treble=g=-1.0:f=6800",
        "bgm_mood": "comedy",
    },
    "mocking": {
        "category": "comedy_playful",
        "description": "Exaggerated, over-the-top playful pitch mimics.",
        "semitones": 0.80,
        "rate": 1.04,
        "cfg_value": 2.50,
        "instruct": "exaggerated, dramatic, playfully mocking",
        "eq": "equalizer=f=2600:t=q:w=1.2:g=2.5,equalizer=f=5200:t=q:w=1.4:g=1.4",
        "bgm_mood": "comedy",
    },
    "mischievous": {
        "category": "comedy_playful",
        "description": "Sly, slightly hushed, cheeky tone with upward inflection.",
        "semitones": 0.30,
        "rate": 1.01,
        "cfg_value": 2.30,
        "instruct": "sly, cheeky, mischievous whisper-smile",
        "eq": "equalizer=f=2800:t=q:w=1.3:g=1.9,highpass=f=120",
        "bgm_mood": "comedy",
    },
    "shy": {
        "category": "comedy_playful",
        "description": "Soft, slightly hesitant, flustered higher-pitched cadence.",
        "semitones": 0.40,
        "rate": 0.96,
        "cfg_value": 2.25,
        "instruct": "shy, soft, slightly flustered and hesitant",
        "eq": "equalizer=f=3200:t=q:w=1.3:g=1.4,treble=g=-1.2:f=6500",
        "bgm_mood": "comedy",
    },

    # ------------------------------------------------------------------
    # 4. Surprise, Curiosity & Reaction Tunes (5)
    # ------------------------------------------------------------------
    "shocked": {
        "category": "surprise_curiosity",
        "description": "Sudden sharp onset and high-pitch burst on plot twists.",
        "semitones": 0.85,
        "rate": 1.08,
        "cfg_value": 2.55,
        "instruct": "shocked, startled, gasping surprise",
        "eq": "equalizer=f=3800:t=q:w=1.1:g=3.0,treble=g=1.6:f=8000",
        "bgm_mood": "wow",
    },
    "confused": {
        "category": "surprise_curiosity",
        "description": "Questioning, puzzled inflection rising toward phrase endings.",
        "semitones": 0.35,
        "rate": 0.95,
        "cfg_value": 2.25,
        "instruct": "confused, puzzled, questioning tone",
        "eq": "equalizer=f=2600:t=q:w=1.3:g=1.5",
        "bgm_mood": "wow",
    },
    "skeptical": {
        "category": "surprise_curiosity",
        "description": "Doubtful, drawn-out syllables with flat-to-rising skepticism.",
        "semitones": -0.30,
        "rate": 0.93,
        "cfg_value": 2.25,
        "instruct": "skeptical, doubtful, unconvinced",
        "eq": "equalizer=f=1900:t=q:w=1.3:g=1.6,bass=g=1.0:f=180",
        "bgm_mood": "chill",
    },
    "curious": {
        "category": "surprise_curiosity",
        "description": "Leaning-in, crisp, attentive intrigued tone.",
        "semitones": 0.30,
        "rate": 1.02,
        "cfg_value": 2.30,
        "instruct": "curious, intrigued, attentive and crisp",
        "eq": "equalizer=f=3200:t=q:w=1.2:g=2.0",
        "bgm_mood": "wow",
    },
    "aha": {
        "category": "surprise_curiosity",
        "description": "Sudden bright realization lift after catching a hidden detail.",
        "semitones": 0.60,
        "rate": 1.04,
        "cfg_value": 2.40,
        "instruct": "sudden realization, bright delighted insight",
        "eq": "equalizer=f=3500:t=q:w=1.1:g=2.5,treble=g=1.2:f=7500",
        "bgm_mood": "wow",
    },

    # ------------------------------------------------------------------
    # 5. Calm, Cool & Reflective Tunes (6)
    # ------------------------------------------------------------------
    "chill": {
        "category": "calm_reflective",
        "description": "Low-tension, smooth, relaxed laid-back reflection.",
        "semitones": -0.25,
        "rate": 0.97,
        "cfg_value": 2.05,
        "instruct": "warm, relaxed, appreciative",
        "eq": "bass=g=2.0:f=210,treble=g=-0.8:f=7000",
        "bgm_mood": "chill",
    },
    "cool": {
        "category": "calm_reflective",
        "description": "Lower-pitched, steady, confident hip-hop/R&B swag delivery.",
        "semitones": -0.45,
        "rate": 0.98,
        "cfg_value": 2.15,
        "instruct": "cool, confident, steady and laid-back",
        "eq": "bass=g=2.4:f=160,equalizer=f=2800:t=q:w=1.3:g=1.4",
        "bgm_mood": "chill",
    },
    "nostalgic": {
        "category": "calm_reflective",
        "description": "Warm, slower, slightly wistful throwbacks & golden-era reflection.",
        "semitones": -0.20,
        "rate": 0.94,
        "cfg_value": 2.15,
        "instruct": "nostalgic, wistful, warm sentimental reflection",
        "eq": "bass=g=2.2:f=220,treble=g=-1.2:f=6800",
        "bgm_mood": "chill",
    },
    "serious": {
        "category": "calm_reflective",
        "description": "Grounded, clear, measured analytical voice for facts & breakdowns.",
        "semitones": -0.35,
        "rate": 0.97,
        "cfg_value": 2.10,
        "instruct": "serious, grounded, clear analytical tone",
        "eq": "bass=g=1.8:f=170,equalizer=f=2400:t=q:w=1.2:g=1.8",
        "bgm_mood": "chill",
    },
    "whisper": {
        "category": "calm_reflective",
        "description": "Very soft, breathy, close-mic secretive/ASMR commentary.",
        "semitones": 0.15,
        "rate": 0.93,
        "cfg_value": 2.25,
        "instruct": "soft breathy whisper, secretive close mic",
        "eq": "highpass=f=180,treble=g=2.4:f=6500,equalizer=f=1000:t=q:w=1.2:g=-1.5",
        "bgm_mood": "chill",
    },
    "soothing": {
        "category": "calm_reflective",
        "description": "Gentle, slow, even-pitched comforting tone for emotional ballads.",
        "semitones": -0.20,
        "rate": 0.94,
        "cfg_value": 2.10,
        "instruct": "soothing, gentle, slow and comforting",
        "eq": "bass=g=2.0:f=200,treble=g=-1.4:f=6500",
        "bgm_mood": "chill",
    },

    # ------------------------------------------------------------------
    # 6. Intense & Negative Tunes (8)
    # ------------------------------------------------------------------
    "angry": {
        "category": "intense_negative",
        "description": "Tense, sharp consonants, punchy clipped pace for outrage/roasts.",
        "semitones": -0.40,
        "rate": 1.07,
        "cfg_value": 2.50,
        "instruct": "angry, intense, sharp and frustrated",
        "eq": "equalizer=f=2200:t=q:w=1.1:g=2.8,bass=g=2.2:f=150",
        "bgm_mood": "wow",
    },
    "annoyed": {
        "category": "intense_negative",
        "description": "Tight, clipped, mildly irritated or unamused reaction.",
        "semitones": -0.15,
        "rate": 1.02,
        "cfg_value": 2.30,
        "instruct": "annoyed, tight, mildly irritated",
        "eq": "equalizer=f=2000:t=q:w=1.2:g=2.2,highpass=f=130",
        "bgm_mood": "comedy",
    },
    "sad": {
        "category": "intense_negative",
        "description": "Low energy, falling pitch, slower pace for tragic artist stories.",
        "semitones": -0.55,
        "rate": 0.92,
        "cfg_value": 2.25,
        "instruct": "sad, melancholic, low energy and somber",
        "eq": "bass=g=1.6:f=220,treble=g=-2.0:f=6000",
        "bgm_mood": "chill",
    },
    "crying": {
        "category": "intense_negative",
        "description": "Trembling, breathy, emotionally strained heartbreaking delivery.",
        "semitones": 0.20,
        "rate": 0.91,
        "cfg_value": 2.40,
        "instruct": "emotional, trembling, tearful voice breaking",
        "eq": "equalizer=f=1600:t=q:w=1.2:g=1.8,treble=g=-1.5:f=6200",
        "bgm_mood": "chill",
    },
    "fearful": {
        "category": "intense_negative",
        "description": "Fast, unsteady, breathless high-tension scared delivery.",
        "semitones": 0.55,
        "rate": 1.09,
        "cfg_value": 2.45,
        "instruct": "fearful, tense, breathless and panicked",
        "eq": "highpass=f=160,equalizer=f=3400:t=q:w=1.2:g=2.2",
        "bgm_mood": "wow",
    },
    "dramatic": {
        "category": "intense_negative",
        "description": "Slow build, hushed tension, deliberate pauses for suspense & documentaries.",
        "semitones": -0.50,
        "rate": 0.93,
        "cfg_value": 2.35,
        "instruct": "dramatic, suspenseful, deep intense narration",
        "eq": "bass=g=2.8:f=145,equalizer=f=2800:t=q:w=1.2:g=1.8",
        "bgm_mood": "wow",
    },
    "disgusted": {
        "category": "intense_negative",
        "description": "Constricted, downward recoil reaction on cringey or bad moments.",
        "semitones": -0.25,
        "rate": 0.96,
        "cfg_value": 2.30,
        "instruct": "disgusted, cringing, recoiling tone",
        "eq": "equalizer=f=1500:t=q:w=1.3:g=2.0,treble=g=-1.2:f=6500",
        "bgm_mood": "comedy",
    },
    "bored": {
        "category": "intense_negative",
        "description": "Flat monotone, slow, unimpressed low-energy commentary.",
        "semitones": -0.60,
        "rate": 0.91,
        "cfg_value": 2.00,
        "instruct": "bored, tired, flat monotone and unimpressed",
        "eq": "treble=g=-2.5:f=5500,bass=g=1.0:f=180",
        "bgm_mood": "chill",
    },
}

TUNE_ALIASES: Dict[str, str] = {
    "conversational": "normal",
    "neutral": "normal",
    "welcoming": "greeting",
    "intro": "greeting",
    "farewell": "byebye",
    "outro": "byebye",
    "narrative": "storytelling",
    "announcer": "hype",
    "cta": "persuasive",
    "cheerful": "happy",
    "amazed": "wow",
    "awe": "wow",
    "celebratory": "proud",
    "affectionate": "warm",
    "appreciative": "grateful",
    "playful": "comedy",
    "teasing": "comedy",
    "chuckling": "laughing",
    "deadpan": "sarcastic",
    "dry": "sarcastic",
    "exaggerated": "mocking",
    "cheeky": "mischievous",
    "embarrassed": "shy",
    "flustered": "shy",
    "gasping": "shocked",
    "questioning": "confused",
    "doubtful": "skeptical",
    "intrigued": "curious",
    "realization": "aha",
    "relaxed": "chill",
    "laid_back": "chill",
    "confident": "cool",
    "swag": "cool",
    "sentimental": "nostalgic",
    "analytical": "serious",
    "breakdown": "serious",
    "secretive": "whisper",
    "asmr": "whisper",
    "comforting": "soothing",
    "mad": "angry",
    "frustrated": "angry",
    "irritated": "annoyed",
    "melancholic": "sad",
    "emotional": "crying",
    "breaking": "crying",
    "scared": "fearful",
    "panicked": "fearful",
    "suspenseful": "dramatic",
    "cringing": "disgusted",
    "tired": "bored",
    "unimpressed": "bored",
}


def resolve_tune_key(tune: str) -> str:
    """Resolve a tune name or alias to a canonical key in TUNE_PROFILES."""
    raw = str(tune or "normal").strip().lower().replace("-", "_").replace(" ", "_")
    if raw in TUNE_PROFILES:
        return raw
    if raw in TUNE_ALIASES:
        return TUNE_ALIASES[raw]
    return "normal"


def get_tune_profile(tune: str) -> Dict[str, Any]:
    """Return the tune profile dictionary (always returns a valid profile)."""
    return TUNE_PROFILES[resolve_tune_key(tune)]


def list_tunes_by_category() -> Dict[str, List[str]]:
    """Group canonical tune keys by category in display order."""
    grouped: Dict[str, List[str]] = {cat: [] for cat in CATEGORY_ORDER}
    for key, prof in TUNE_PROFILES.items():
        cat = str(prof.get("category", "social_hosting"))
        grouped.setdefault(cat, []).append(key)
    return grouped

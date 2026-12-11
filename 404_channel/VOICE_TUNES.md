# 404 Channel — Human Voice Tunes Library

Shared reference of all **37 human voice tunes** implemented in [`voice_tunes.py`](voice_tunes.py) for all **404 Channel** series (`reaction/`, `singer_history/`, `top10/`, etc.).

Each tune combines:
1. **VoxCPM2 style cues** (`instruct` + `cfg_value`)
2. **Subtle vocal pitch / pace / EQ shaping** (`semitones`, `rate`, `eq`) before `-14.2 dBFS` active-RMS leveling
3. **Matching studio talk-bed mood** (`bgm_mood`: `greeting`, `wow`, `comedy`, `chill`, or `byebye`)

---

## 1. Social & Hosting Tunes (`social_hosting`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `greeting` | Bright, rising, warm (+0.45 st, 1.04x) | Intro welcomes, opening hook | `greeting` |
| `byebye` | Cheerful, lifted, gently trailing off (+0.65 st, 1.03x) | Outro sign-off & unison wave-off | `byebye` |
| `normal` | Relaxed, neutral everyday cadence (0.0 st, 1.00x) | Casual bridging & everyday dialogue (aliases: `conversational`, `neutral`) | `chill` |
| `storytelling` | Rhythmic, engaging narrative flow (+0.10 st, 0.99x) | Singer biographies, era timelines, song origins | `chill` |
| `hype` | Punchy, fast, high-energy announcer (+0.60 st, 1.05x) | Score reveals, #1 countdowns, chorus drops | `byebye` |
| `persuasive` | Confident, direct, encouraging (+0.25 st, 1.03x) | Like / Share / Subscribe / Comment CTAs | `greeting` |

---

## 2. Positive & High-Energy Tunes (`positive_high_energy`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `happy` | Smiling resonance, brighter lift (+0.50 st, 1.04x) | Upbeat praise, joyful reactions | `greeting` |
| `excited` | Fast pace, wide pitch swings (+0.70 st, 1.07x) | Viral moments, concert highlights | `byebye` |
| `wow` | Breathy onset, amazed pitch lift (+0.75 st, 1.03x) | Easter eggs, surprise vocals, mind-blown moments | `wow` |
| `proud` | Strong, resonant, uplifting (+0.20 st, 0.99x) | Celebrating Khmer artists, milestones, legacy | `byebye` |
| `warm` | Soft, gentle, affectionate (-0.15 st, 0.96x) | Heartfelt ballads, wholesome love stories | `chill` |
| `grateful` | Sincere, steady, appreciative (+0.15 st, 0.98x) | Thanking viewers & supporters | `chill` |

---

## 3. Comedy & Playful Tunes (`comedy_playful`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `comedy` | Light, bouncy comedic timing (+0.55 st, 1.06x) | Jokes, funny lyrics, playful host banter | `comedy` |
| `laughing` | Breathy, chuckling, delighted (+0.65 st, 1.05x) | Bursting into laughter over memes | `comedy` |
| `sarcastic` | Dry, deadpan ironic contrast (-0.35 st, 0.94x) | Deadpan roast / ironic side comments | `comedy` |
| `mocking` | Over-the-top exaggerated mimicry (+0.80 st, 1.04x) | Dramatic spoof impressions | `comedy` |
| `mischievous` | Sly, cheeky upward inflection (+0.30 st, 1.01x) | Teasing spoilers or sneaky callbacks | `comedy` |
| `shy` | Soft, slightly hesitant, flustered (+0.40 st, 0.96x) | Embarrassed / blushing reactions | `comedy` |

---

## 4. Surprise, Curiosity & Reaction Tunes (`surprise_curiosity`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `shocked` | Sudden sharp onset, high burst (+0.85 st, 1.08x) | Unexpected plot twists, shock drops | `wow` |
| `confused` | Questioning, puzzled rising inflection (+0.35 st, 0.95x) | Cryptic lyrics or strange MV scenes | `wow` |
| `skeptical` | Drawn-out, doubtful, unconvinced (-0.30 st, 0.93x) | Questioning hype or bold claims | `chill` |
| `curious` | Crisp, leaning-in intrigued delivery (+0.30 st, 1.02x) | Investigating production details & clues | `wow` |
| `aha` | Sudden bright realization lift (+0.60 st, 1.04x) | Catching a reference, sample, or Easter egg | `wow` |

---

## 5. Calm, Cool & Reflective Tunes (`calm_reflective`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `chill` | Low-tension, smooth, relaxed (-0.25 st, 0.97x) | Lo-fi talks, laid-back visual praise | `chill` |
| `cool` | Lower pitch, steady swag (-0.45 st, 0.98x) | Hip-hop bars, flow appreciation, Top 10 swag | `chill` |
| `nostalgic` | Warm, wistful, unhurried (-0.20 st, 0.94x) | 1990s/2000s classics & throwback memories | `chill` |
| `serious` | Grounded, clear analytical tone (-0.35 st, 0.97x) | Industry history, charts, vocal/mix analysis | `chill` |
| `whisper` | Very soft, breathy close-mic (+0.15 st, 0.93x) | Secret facts, quiet MV breaks, ASMR asides | `chill` |
| `soothing` | Gentle, slow, even-pitched (-0.20 st, 0.94x) | Sad-sweet ballads, calm transitions | `chill` |

---

## 6. Intense & Negative Tunes (`intense_negative`)

| Tune Key | Vocal Characteristics | Best Used For | BGM Mood |
| :--- | :--- | :--- | :--- |
| `angry` | Tense, sharp, punchy clipped pace (-0.40 st, 1.07x) | Heated critiques, industry controversies | `wow` |
| `annoyed` | Tight, clipped, mildly irritated (-0.15 st, 1.02x) | Petty gripes, clichés, bad mixing nitpicks | `comedy` |
| `sad` | Low energy, slower, falling pitch (-0.55 st, 0.92x) | Tragic biographies, farewell tributes | `chill` |
| `crying` | Trembling, breathy, emotionally strained (+0.20 st, 0.91x) | Deeply moving songs & tributes | `chill` |
| `fearful` | Fast, breathless, high tension (+0.55 st, 1.09x) | Dark music videos, eerie visuals | `wow` |
| `dramatic` | Slow build, deep suspenseful weight (-0.50 st, 0.93x) | Documentary cliffhangers & #1 countdown reveals | `wow` |
| `disgusted` | Constricted recoil (-0.25 st, 0.96x) | Cringe moments | `comedy` |
| `bored` | Flat monotone, slow, unimpressed (-0.60 st, 0.91x) | Underwhelming sections / deadpan contrast | `chill` |

---

## Quick Usage in Other Topics (`singer_history/`, `top10/`, `reaction/`)

In any episode `episode.json`, set `"tune"` on any `dialogue` or `over_lines` turn:

```json
{
  "speaker": "reaksa",
  "tune": "dramatic",
  "emotion": "amazing",
  "text": "ប៉ុន្តែនៅឆ្នាំពីរពាន់ប្រាំ រឿងនឹកស្មានមិនដល់មួយបានផ្លាស់ប្តូរវិស័យហ៊ីបហបទាំងមូល..."
}
```

Or import directly in any `singer_history/` / `top10/` Python script:

```python
from voice_tunes import TUNE_PROFILES, get_tune_profile, list_tunes_by_category
```

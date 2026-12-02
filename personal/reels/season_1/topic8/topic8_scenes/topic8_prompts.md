# Topic 8: ឈ្លោះគ្នាបែបណា កុំឱ្យបែកបាក់ (Team vs. Problem — How Healthy Couples Argue) — Complete Master Prompt Pack (10 Scenes)

- **Category:** Couple Relationship Psychology (Khmer Living)
- **Format:** Facebook Reel (`9:16` vertical, `1080×1920`, `24fps`)
- **Total Duration:** `70.0s` (`1:10`)
- **Style:** DEMIC-inspired 2D flat vector cel-shaded animation (crisp dark-brown outlines, expressive eyes/eyebrows, visual metaphors, zero text baked into images)
- **Male Character Reference (v1):** `../../character_sheets/khmer_reel_character_sheet.jpg` *(young Cambodian man, neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers)*
- **Female Character Reference (v1):** `../../character_sheets/khmer_reel_female_character_sheet.jpg` *(young Cambodian woman, shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers)*
- **Dual Voice Cloning (VoxCPM2 MLX):** `assets/voices/stories/chavchet_male.wav` (Male) & `assets/voices/stories/khunneary_female.wav` (Female)
- **Hard Cut Transition:** `04_rewind_pause` *(clean snap cut from dark storm aftermath to calm white-mint pause frame)*
- **Warm Badge Theme Scenes:** `05_glass_of_water`, `06_switch_sides`, `07_listening_heals`, `08_stronger_bond`, `09_outro`

---

## Asset Status Checklist

| # | Scene ID | File | Timecode | Duration | Voice | Transition / Badge | Status |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 0 | `00_hook` | `scene_00_hook.jpg` | `0:00–0:04` | `4s` | Female | Default | Pending |
| 1 | `01_small_spark` | `scene_01_small_spark.jpg` | `0:04–0:10` | `6s` | Male | Default | Pending |
| 2 | `02_me_vs_you` | `scene_02_me_vs_you.jpg` | `0:10–0:17` | `7s` | Female | Default | Pending |
| 3 | `03_both_lose` | `scene_03_both_lose.jpg` | `0:17–0:24` | `7s` | Male | Default | Pending |
| 4 | `04_rewind_pause` | `scene_04_rewind_pause.jpg` | `0:24–0:31` | `7s` | Female | **Hard Cut** / Default | Pending |
| 5 | `05_glass_of_water` | `scene_05_glass_of_water.jpg` | `0:31–0:38` | `7s` | Male | Warm Badge | Pending |
| 6 | `06_switch_sides` | `scene_06_switch_sides.jpg` | `0:38–0:46` | `8s` | Female | Warm Badge | Pending |
| 7 | `07_listening_heals` | `scene_07_listening_heals.jpg` | `0:46–0:54` | `8s` | Male | Warm Badge | Pending |
| 8 | `08_stronger_bond` | `scene_08_stronger_bond.jpg` | `0:54–1:02` | `8s` | Female | Warm Badge | Pending |
| 9 | `09_outro` | `scene_09_outro.jpg` | `1:02–1:10` | `8s` | Male | Warm Badge | Pending |

---

## Character Outfit & Continuity Lock (Attach Both v1 Character Sheets)

Always attach `../../character_sheets/khmer_reel_character_sheet.jpg` and `../../character_sheets/khmer_reel_female_character_sheet.jpg` when generating all keyframes (except `04_rewind_pause`, which features Male v1 solo):
- **Male v1:** Young Cambodian man, neat short black hair, **pastel-blue short-sleeve button shirt**, **navy trousers**, **white sneakers**.
- **Female v1:** Young Cambodian woman, shoulder-length dark hair tucked behind one ear with a **minimalist gold hair clip**, **pastel-peach short-sleeve button shirt**, **high-waisted beige trousers**, **white sneakers**.
- **Recurring Visual Metaphors:**
  1. **Spiky Crimson-Red Cartoon Problem Ball:** Starts small/orange-red in `01_small_spark`, swells huge in `02_me_vs_you` and `03_both_lose`, sits isolated on the right in `06_switch_sides`, and untangles/pops into harmless golden sparkles in `07_listening_heals`.
  2. **Floor Crack:** Opens between them in `00_hook`, rips wider in `02_me_vs_you` and `03_both_lose`, and seals shut with luminous golden kintsugi seams in `08_stronger_bond`.
  3. **Zero Baked Text Rule:** `STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere` (all Khmer captions are composited cleanly at render time via `bin/khmer_text_render`).

---

## All 10 Scene Prompts (Image + Motion)

### Scene 0 — `scene_00_hook.jpg` (`0:00 – 0:04`, `4s`) — Split/Contrast Argument Hook
- **Khmer Text:** `គូស្នេហ៍ណាក៏ធ្លាប់ឈ្លោះគ្នាដែរ...` / `តែឈ្លោះបែបណា កុំឱ្យបែកបាក់? 💔` *(Positions: `[540, 230]`, `[540, 1680]`)*
- **VO Voice:** Female (`assets/voices/stories/khunneary_female.wav`)
- **SFX / BGM:** Sharp electric crackle zap, deep floor crack rumble; tense rhythmic pizzicato and moody lo-fi piano chord opens immediately.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair tucked behind one ear with a minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 high-impact visual hook scene against a dramatic split cool-slate and muted-crimson background. The couple stands face-to-face on opposite left and right sides with furrowed eyebrows and tense angry postures, shooting jagged bright-red cartoon lightning bolts directly at each other across a pulsing spiky crimson-red cartoon problem ball hovering in the center between them. Beneath their feet, a sharp dark jagged crack splits open across the floor right between them. Generous clean open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Dynamic 2D DEMIC motion-graphics hook animation. Jagged red cartoon lightning bolts crackle and arc rapidly back and forth between the tense couple across the pulsing spiky red problem ball in the center; the dark jagged floor crack creeps wider beneath them with tiny dust puffs as both characters bristle angrily. Snappy subtle push-in camera, no text.
```

---

### Scene 1 — `scene_01_small_spark.jpg` (`0:04 – 0:10`, `6s`) — A Tiny Misunderstanding Sparks
- **Khmer Text:** `រឿងតូចមួយ អាចក្លាយជាភ្លើងធំ ⚡`
- **VO Voice:** Male (`assets/voices/stories/chavchet_male.wav`)
- **SFX / BGM:** Small pop-sizzle spark, subtle tense wooden creak; light cozy living room acoustic pluck shifting into subtle tension.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 cozy modern Cambodian apartment living room scene with a small wooden coffee table, potted indoor plant, and warm cream walls beginning to dim slightly at the edges. Sitting across the coffee table from each other with two ceramic mugs untouched, a tiny misunderstanding has just sparked into a small glowing spiky orange-red cartoon problem ball floating right above the center of the table with tiny crackling embers. Both characters' eyebrows furrow quickly with annoyed, startled expressions as they lean forward slightly. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Smooth 2D storytelling animation. Right above the wooden living room table, the small spiky orange-red problem ball pops into existence, pulses, and begins swelling slightly larger while tiny hot orange sparks crackle off its spikes; both characters' brows furrow sharply and their shoulders tense up as the warm room lighting subtly shifts cooler and moodier, no text.
```

---

### Scene 2 — `scene_02_me_vs_you.jpg` (`0:10 – 0:17`, `7s`) — Escalation: Fighting to Win
- **Khmer Text:** `ពេលខឹង យើងច្រើនតែចង់ឈ្នះគ្នា 😤`
- **VO Voice:** Female (`assets/voices/stories/khunneary_female.wav`)
- **SFX / BGM:** Rapid electric speech zaps, sharp heart impact thuds, widening floor crack; driving tense low strings and rhythmic staccato percussion.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 dramatic escalated argument scene in moody dusky crimson-grey lighting. Both characters have risen up facing each other aggressively across the center, pointing accusing fingers directly at one another with flushed cheeks and angry shouting expressions. Jagged bright-red cartoon lightning speech-sparks fly back and forth between them, striking directly against the small glowing red cartoon hearts floating over each of their chests and leaving hairline cracks. Between their shoes, a dark jagged floor crack splits noticeably wider while the spiky red problem ball swells larger overhead. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
High-energy 2D DEMIC animation. Both characters gesture sharply with accusing fingers as jagged red lightning speech-sparks shoot back and forth; each bolt strikes the other's glowing chest heart with a quick recoil flash and growing hairline crack, while the dark floor crack rips wider down the middle and the spiky red ball pulses larger, no text.
```

---

### Scene 3 — `scene_03_both_lose.jpg` (`0:17 – 0:24`, `7s`) — Winning the Argument, Losing Each Other
- **Khmer Text:** `ឈ្នះសម្តី... តែចាញ់អារម្មណ៍ទាំងពីរនាក់ 🌧️`
- **VO Voice:** Male (`assets/voices/stories/chavchet_male.wav`)
- **SFX / BGM:** Distant muted thunder rumble, gentle lonely rain patter, heavy sigh; sparse melancholic piano chords with quiet ambient wind.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 heavy emotional aftermath scene in desaturated cold slate-blue and overcast grey tones. Separated by the wide dark floor crack, the couple stands turned completely back-to-back near opposite edges of the frame, both hugging their own arms tightly with downcast sad eyes and slumped shoulders beneath their own small dark cartoon storm clouds drizzling faint rain. Looming huge, heavy, and completely untouched right in the center between their backs is the oversized dark spiky red problem ball. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Quiet, poignant 2D animation. Soft grey rain drizzles steadily from the individual dark storm clouds hovering over the couple standing back-to-back hugging their arms; both exhale slowly with drooping shoulders while the huge untouched spiky red problem ball throbs heavily and ominously in the wide gap between them. Slow gentle zoom-out, no text.
```

---

### Scene 4 — `scene_04_rewind_pause.jpg` (`0:24 – 0:31`, `7s`) — Hard Cut Turning Point: Pause & Breathe
- **Khmer Text:** `ឈប់សិន! ដកដង្ហើមវែងៗពេលកំពុងក្តៅចិត្ត 🌬️`
- **VO Voice:** Female (`assets/voices/stories/khunneary_female.wav`)
- **Transition:** **Hard Cut** *(no crossfade from Scene 3)*
- **SFX / BGM:** Crisp tape rewind zip, clean pause click chime, slow deep calming exhale; sudden clean silence on pause, then airy serene synth pad and gentle piano note.

**Image Prompt:**
```text
Use the attached male character reference sheet to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 crisp minimalist turning-point scene on a clean, airy white-mint pastel background (#ECF9F5). Hovering neatly in the upper-center above him is a bold, clean geometric yellow circular Pause icon containing ONLY two simple rounded vertical pause bars (zero text). In the center-lower frame, the young Cambodian man stands calmly with his eyes peacefully closed and one hand resting gently over his chest, taking a slow deep calming breath; faint wispy red anger steam rising from his shoulders smoothly transforms mid-air into gentle swirling ribbons of cool sky-blue fresh air and calm soft mint sparkles. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Crisp 2D DEMIC turning-point animation. Starting with a snappy clean visual pause pulse from the bold yellow circular double-bar Pause icon overhead, the young Cambodian man closes his eyes peacefully, lifts his chest on a slow deep inhale, and lowers his shoulders on a long exhale as wispy red heat steam around his head dissolves cleanly into cool flowing pastel-blue air ribbons and gentle mint sparkles, no text.
```

---

### Scene 5 — `scene_05_glass_of_water.jpg` (`0:31 – 0:38`, `7s`) — Cool Down & Glass of Water Gesture
- **Khmer Text:** `ទុកពេលឱ្យចិត្តត្រជាក់សិន មុននិយាយគ្នា 💧` *(Warm Badge)*
- **VO Voice:** Male (`assets/voices/stories/chavchet_male.wav`)
- **SFX / BGM:** Soft footsteps, gentle clink of cool water glass set on wood, light refreshing water chime; warm hopeful acoustic guitar fingerpicking enters gently.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 warm softening Cambodian living room scene transitioning from cool tint back into gentle soft cream daylight. Seated quietly on the sofa by the wooden coffee table, the young Cambodian woman looks up with slightly surprised, softening eyes as the young Cambodian man walks softly over holding two clear glasses of cool refreshing water with tiny sparkling ice cubes and condensation droplets. He leans gently forward setting one cool glass of water in front of her on the table with soft apologetic caring eyes and a gentle reassuring half-smile. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Heartfelt 2D Cambodian storytelling animation. The young Cambodian man walks softly forward and gently sets a sparkling cool glass of water onto the wooden coffee table in front of her; subtle cool blue sparkle rings ripple off the water glass as he offers a soft apologetic gaze; the woman blinks in gentle surprise, her tense shoulders relax, and a faint warm glow softens the living room light, no text.
```

---

### Scene 6 — `scene_06_switch_sides.jpg` (`0:38 – 0:46`, `8s`) — Iconic Shift: Us vs. The Problem
- **Khmer Text:** `មិនមែន អូន vs បង ទេ... តែជា យើង vs បញ្ហា ❤️` *(Warm Badge)*
- **VO Voice:** Female (`assets/voices/stories/khunneary_female.wav`)
- **SFX / BGM:** Warm footstep arc, inspiring soft chime chord, united subtle glow hum; uplifting warm piano and hopeful strings lift smoothly.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 iconic DEMIC visual-metaphor scene on a clean warm pastel-cream and soft-peach backdrop. Instead of facing against each other, the young Cambodian man has walked around to stand closely shoulder-to-shoulder on the EXACT SAME SIDE right beside the young Cambodian woman on the left half of the composition, his hand gently reassuring on her shoulder while both share a calm, united determined expression with a warm soft golden aura encircling them together. Positioned separately across from BOTH of them on the right side is the spiky crimson-red cartoon problem ball, now isolated as their shared challenge in front of them—visually showing the couple united as one team facing the problem together. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Iconic 2D DEMIC visual-metaphor animation. The young Cambodian man completes his calm walk around to stand warmly shoulder-to-shoulder beside the woman on the left side; a gentle warm golden unity halo blooms softly around both of them as they turn together with calm steady resolve to face the isolated spiky red problem ball sitting alone on the right, which visibly stops growing and quivers slightly, no text.
```

---

### Scene 7 — `scene_07_listening_heals.jpg` (`0:46 – 0:54`, `8s`) — Calm Listening Shrinks the Problem
- **Khmer Text:** `ស្តាប់គ្នាដោយចិត្តស្ងប់ បញ្ហានឹងរួមតូច ✨` *(Warm Badge)*
- **VO Voice:** Male (`assets/voices/stories/chavchet_male.wav`)
- **SFX / BGM:** Soft warm bubble chimes, gentle magical unraveling rustle, bright tiny sparkle pop; warm melodic acoustic guitar, light glockenspiel, and tender strings.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 warm cozy sunlit living room scene. Sitting closely side-by-side on the sofa with their two glasses of water on the coffee table in front of them, the couple talks gently and listens attentively with soft empathetic smiles and open relaxed body language. Floating peacefully between their heads are smooth rounded pastel-mint and pastel-peach blank speech bubbles containing only tiny gentle heart icons (no lightning, zero text). Directly above the table in front of them, the spiky red problem ball is visibly shrinking down and untangling into soft glowing golden threads that pop into harmless shimmering warm sparkles. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Soothing 2D storytelling animation. Seated warmly side-by-side, the couple takes turns nodding empathetically as smooth pastel-mint and pastel-peach heart-bubbles drift gently between them; in front of them, the spiky red problem ball smoothly untangles, shrinks down smaller and smaller, and pops cleanly into a shower of harmless warm golden sparkles floating upward, no text.
```

---

### Scene 8 — `scene_08_stronger_bond.jpg` (`0:54 – 1:02`, `8s`) — Golden Healing & Clearer Skies
- **Khmer Text:** `ក្រោយភ្លៀង មេឃកាន់តែស្រឡះ 🌈` *(Warm Badge)*
- **VO Voice:** Female (`assets/voices/stories/khunneary_female.wav`)
- **SFX / BGM:** Golden crystalline healing chime, warm gentle laugh shimmer; radiant heartwarming strings and acoustic guitar swell.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 radiant golden-hour living room scene bathed in warm sunlit amber rays with a soft subtle pastel rainbow glint peeking through the window behind them. On the floor beneath their feet, the former dark jagged crack is sealing completely shut with glowing luminous golden kintsugi-style light seams radiating warm sparkles. Standing closely side-by-side, both characters laugh softly with rosy cheeks and lean their heads gently together in deep affection, while a brighter, larger, stronger glowing crimson-gold cartoon heart hovers radiantly above them. Generous open space at top and bottom for Khmer captions. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Radiant heartwarming 2D animation. Luminous golden kintsugi light flows along the floor crack, sealing it completely shut with shimmering golden motes rising upward; the couple laughs softly and leans their heads gently together with warm rosy smiles while the radiant glowing crimson-gold heart overhead pulses brightly with soft sunlit rays, no text.
```

---

### Scene 9 — `scene_09_outro.jpg` (`1:02 – 1:10`, `8s`) — Warm Outro & Tag-Your-Partner CTA
- **Khmer Text:** `កុំចង់ឈ្នះមនុស្សដែលអ្នកស្រឡាញ់ ❤️` / `Tag ដៃគូរបស់អ្នក ដើម្បីចាំទុកជាមួយគ្នា 👇` *(Warm Badge; Positions: `[540, 360]`, `[540, 540]`)*
- **VO Voice:** Male (`assets/voices/stories/chavchet_male.wav`)
- **SFX / BGM:** Soft double pop chime for caption reveal, warm gentle heartbeat pulse; warm acoustic guitar chord resolves peacefully and fades gently out.

**Image Prompt:**
```text
Use BOTH attached male and female character reference sheets to keep the EXACT same young Cambodian man (neat short black hair, pastel-blue short-sleeve button shirt, navy trousers, white sneakers) and young Cambodian woman (shoulder-length dark hair with minimalist gold hair clip, pastel-peach short-sleeve button shirt, high-waisted beige trousers, white sneakers), crisp dark-brown 2D flat vector outlines, and flat cel shading in modern DEMIC motion-graphics style. Vertical 9:16 clean minimal warm pastel-cream and soft-apricot background with a HUGE uncluttered open upper half reserved strictly for bold Khmer takeaway captions. Positioned neatly in the lower half of the frame, the young Cambodian couple stands happily shoulder-to-shoulder facing forward with gentle warm smiles and relaxed affectionate posture, beneath a bright glowing crimson-gold cartoon heart hovering just above their heads surrounded by delicate floating golden sparkles. Balanced, airy vertical Facebook Reels outro composition. STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LOGOS, NO WATERMARKS anywhere.
```
**Motion Prompt (I2V):**
```text
Gentle loopable 2D Reels outro animation. Against the clean open warm pastel-cream upper backdrop, the smiling couple in the lower half sways lightly shoulder-to-shoulder with soft natural blinks and affectionate warm smiles while the glowing crimson-gold heart above their heads pulses warmly surrounded by drifting golden sparkles. Steady calm camera hold for clean caption readability, no text.
```

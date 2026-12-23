"""
Personal YouTube Season 3 — Topic 26 (Bubu & Dudu Edition):
9 Scene Definitions — «ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់»
"""

from __future__ import annotations

from engine_twilight_lavender import (
    CALM_TEAL,
    LAVENDER_MAIN,
    MOON_GOLD,
    ROSE_SPIRAL,
    SAFE_X0,
    ControlFilterMatrixWidget,
    EditorialCard,
    MidnightNoiseCurveWidget,
    PolaroidPanel,
    ThoughtLoopBreakerWidget,
    TwilightScene,
)


def build_topic26_scene(key: str) -> TwilightScene:
    if key == "yt_cold_open_1am":
        return TwilightScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 26",
            headline_km="ម៉ោង ១ យប់ហើយ តែខួរក្បាលគិតមិនឈប់?",
            subtitle_km="រាងកាយហត់ណាស់ តែគំនិតនៅតែវិល — មករៀនក្បួន ២ ចំណុចឲ្យចិត្តស្ងប់!",
            accent_rgb=ROSE_SPIRAL,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=ROSE_SPIRAL, caption_km="ម៉ោង 1 AM គេងមិនលក់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=ROSE_SPIRAL,
                    tag="WHAT-IF LOOP • ឌូឌូ", metric="1 AM",
                    title_km="គិតសាច់រឿងអាក្រក់ៗ!",
                    body_km="បារម្ភរឿងកាលពីថ្ងៃ & រឿងស្អែក ទាំងមិនទាន់កើតឡើងផង!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=MOON_GOLD,
                    tag="REAL COST • ប៊ូប៊ូ", metric="DRAIN",
                    title_km="ស៊ីថាមពលខ្លាំងណាស់!",
                    body_km="គិតបារម្ភលើគ្រែ ស៊ីកម្លាំងខួរក្បាលជាងដើរធ្វើការពេញមួយថ្ងៃ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="2 RULES",
                    title_km="យកក្តីបារម្ភចេញពីក្បាល មកដាក់លើក្រដាស!",
                    body_km="ពេលរឿងអាថ៌កំបាំងក្លាយជាអក្សរ វាមិនគួរឲ្យខ្លាចដូចការគិតទេ — គេងលក់ស្រួលភ្លាម!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return TwilightScene(
            key=key,
            kicker="MINDSET & PEACE • EP 26",
            headline_km="ឈប់គិតច្រើនពេក៖ ក្បួន ២ ចំណុចឲ្យចិត្តស្ងប់!",
            subtitle_km="សរសេរចេញលើក្រដាស • រង្វង់គ្រប់គ្រង • សម្រាកចុះ ស្អែកចាំបន្ត",
            accent_rgb=LAVENDER_MAIN,
            polaroid=PolaroidPanel("scene_08_peaceful_sleep.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=LAVENDER_MAIN, caption_km="គេងលក់ស្កប់ស្កល់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=LAVENDER_MAIN,
                    tag="BUBU & DUDU • NIGHT RESET", metric="CALM",
                    title_km="ថ្ងៃនេះគ្រប់គ្រាន់ហើយ — ឲ្យខួរក្បាលបានសម្រាក!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីវិធីបិទសំឡេងរំខានក្នុងក្បាលមុនពេលគេង!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ក្បួនបញ្ឈប់ 2 ចំណុច  •  ២. ក្រាហ្វសំឡេងយប់ 10PM–6AM  •  ៣. តារាងប្តូរទម្លាប់",
                ),
            ],
        )

    if key == "yt_loop_breaker":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 01 • THE 2-RULE RESET",
            headline_km="ក្បួន ២ ចំណុច៖ Brain Dump & រង្វង់គ្រប់គ្រង!",
            subtitle_km="សាមញ្ញ ចំណាយពេលតែ ៥ នាទី តែជួយឲ្យគេងលក់ស្កប់ស្កល់ពេញមួយយប់",
            accent_rgb=LAVENDER_MAIN,
            breaker_widget=ThoughtLoopBreakerWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_brain_dump.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=LAVENDER_MAIN, caption_km="សរសេរចេញលើក្រដាស!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=LAVENDER_MAIN,
                    tag="RULE #1 • DUMP", metric="PAPER",
                    title_km="សរសេរចេញទាំងអស់",
                    body_km="កុំទុកឲ្យវិលក្នុងក្បាលទៀត!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=MOON_GOLD,
                    tag="RULE #2 • FILTER", metric="2 LISTS",
                    title_km="រង្វង់គ្រប់គ្រងបាន",
                    body_km="ទម្លាក់អ្វីដែលក្រៅសមត្ថភាព!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="RESULT • SLEEP", metric="PEACE",
                    title_km="សម្រាកចុះ ស្អែកបន្ត",
                    body_km="ព្រឹកស្អែកដំណោះស្រាយល្អជាង!",
                ),
            ],
        )

    if key == "yt_midnight_trap":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 02 • MIDNIGHT SPIRAL",
            headline_km="ហេតុអ្វីរឿងតូចមួយ ក្លាយជាភ្នំធំនៅម៉ោង ១ យប់?",
            subtitle_km="ពេលយប់ ខួរក្បាលហត់នឿយ ទើបងាយពង្រីកការភ័យខ្លាចលើសការពិត",
            accent_rgb=ROSE_SPIRAL,
            polaroid=PolaroidPanel("scene_01_what_if_loop.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=ROSE_SPIRAL, caption_km="វិលមិនឈប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=ROSE_SPIRAL,
                    tag="TRAP #1 • REPLAY", metric="PAST",
                    title_km="១. គិតពីពាក្យសម្តីកាលពីថ្ងៃ",
                    body_km="វិលមើលរឿងដែលកន្លងផុតហើយ ទាំងមិនអាចកែប្រែបាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=MOON_GOLD,
                    tag="TRAP #2 • WHAT IF", metric="FUTURE",
                    title_km="២. បង្កើតសាច់រឿងអាក្រក់សម្រាប់ស្អែក",
                    body_km="«ចុះបើខុស? ចុះបើគេមិនពេញចិត្ត?» — រឿងទាំងនោះភាគច្រើនមិនកើតឡើងទេ!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=LAVENDER_MAIN,
                    tag="TRAP #3 • DRAIN", metric="TIRED",
                    title_km="៣. គេងមិនលក់ → ស្អែកកាន់តែហត់!",
                    body_km="ខួរក្បាលមិនបានសម្រាក ព្រឹកឡើងកាន់តែងាយស្ត្រេស & គិតខុស!",
                    bar_ratio=0.80,
                ),
            ],
        )

    if key == "yt_noise_curve":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 03 • NOISE CURVE",
            headline_km="ក្រាហ្វសំឡេងក្នុងក្បាល៖ 10 PM → 6 AM!",
            subtitle_km="ប្រៀបធៀបយប់ដែលទុកគំនិតក្នុងក្បាល vs យប់ដែលប្រើ Brain Dump",
            accent_rgb=CALM_TEAL,
            curve_widget=MidnightNoiseCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_03_midnight_spiral.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=ROSE_SPIRAL, caption_km="ពង្រីករឿងតូចជាភ្នំ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSE_SPIRAL,
                    tag="SPIRAL", metric="LOUD",
                    title_km="កាន់តែគិត កាន់តែធំ",
                    body_km="ម៉ោង 3 AM នៅតែភ្ញាក់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="BRAIN DUMP", metric="QUIET",
                    title_km="ស្ងប់ចិត្តលឿន",
                    body_km="សរសេរចេញ → ធូរទ្រូងភ្លាម!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=MOON_GOLD,
                    tag="MORNING", metric="CLEAR",
                    title_km="ព្រឹកឡើងភ្លឺស្វាង",
                    body_km="រកដំណោះស្រាយល្អជាងយប់មិញ!",
                ),
            ],
        )

    if key == "yt_control_circle":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 04 • CIRCLE OF CONTROL",
            headline_km="គូសរង្វង់ពីរ៖ ទម្លាក់អ្វីដែលគ្រប់គ្រងមិនបាន!",
            subtitle_km="រក្សាថាមពលផ្លូវចិត្តរបស់អ្នក សម្រាប់តែអ្វីដែលអ្នកអាចធ្វើបានពិតប្រាកដ",
            accent_rgb=MOON_GOLD,
            polaroid=PolaroidPanel("scene_06_control_circle.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=MOON_GOLD, caption_km="ផ្តោតក្នុងរង្វង់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=ROSE_SPIRAL,
                    tag="OUTSIDE • ទម្លាក់ចោល", metric="LET GO",
                    title_km="គ្រប់គ្រងមិនបាន៖",
                    bullets_km=[
                        "• សម្តី & ការគិតរបស់អ្នកដទៃ",
                        "• រឿងដែលកន្លងផុតហើយ",
                        "• អនាគតដែលមិនទាន់មកដល់!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="INSIDE • ផ្តោតលើ", metric="ACTION",
                    title_km="គ្រប់គ្រងបាន៖",
                    bullets_km=[
                        "• ជំហានតូចមួយព្រឹកស្អែក",
                        "• ដង្ហើម & ការសម្រាកយប់នេះ",
                        "• របៀបឆ្លើយតបរបស់អ្នក!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=LAVENDER_MAIN,
                    tag="KEY REMINDER • ប៊ូប៊ូ & ឌូឌូ", metric="ENOUGH",
                    title_km="«ថ្ងៃនេះគ្រប់គ្រាន់ហើយ ស្អែកចាំបន្ត» — ប្រាប់ខ្លួនឯងបែបនេះ!",
                    body_km="អ្នកមិនចាំបាច់ដោះស្រាយបញ្ហាពេញមួយជីវិតនៅម៉ោង ១ យប់នោះទេ!",
                ),
            ],
        )

    if key == "yt_calm_matrix":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ ៣ ចំណុច ដើម្បីចិត្តស្ងប់!",
            subtitle_km="សាកល្បងអនុវត្តយប់នេះភ្លាម — ខួរក្បាលអ្នកនឹងអរគុណអ្នកនៅព្រឹកស្អែក",
            accent_rgb=CALM_TEAL,
            matrix_widget=ControlFilterMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_05_two_lists.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=CALM_TEAL, caption_km="បែងចែក 2 បញ្ជី!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSE_SPIRAL,
                    tag="SWAP #1 • DUMP", metric="PAPER",
                    title_km="សរសេរលើក្រដាស",
                    body_km="កុំទុកឲ្យវិលក្នុងក្បាល!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=MOON_GOLD,
                    tag="SWAP #2 • DROP", metric="FILTER",
                    title_km="ទម្លាក់រឿងក្រៅរង្វង់",
                    body_km="កុំខ្វល់សម្តីអ្នកដទៃ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="SWAP #3 • SLEEP", metric="1 STEP",
                    title_km="1 ជំហានព្រឹកស្អែក",
                    body_km="រួចហើយគេងសម្រាកចុះ!",
                ),
            ],
        )

    if key == "yt_one_step_sleep":
        return TwilightScene(
            key=key,
            kicker="CHAPTER 06 • TOMORROW'S CLARITY",
            headline_km="ខួរក្បាលសម្រាកពេញ = ដំណោះស្រាយល្អជាងឆ្ងាយ!",
            subtitle_km="កុំដោះស្រាយបញ្ហាធំពេលងងុយគេង — ទុកឲ្យព្រឹកស្អែកដែលស្រស់ស្រាយធ្វើជំនួស",
            accent_rgb=LAVENDER_MAIN,
            polaroid=PolaroidPanel("scene_07_one_step.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=LAVENDER_MAIN, caption_km="1 ជំហានតូច!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=MOON_GOLD,
                    tag="TONIGHT • យប់នេះ", metric="5 MIN",
                    title_km="មុនបិទភ្លើង៖",
                    bullets_km=[
                        "• សរសេរក្តីបារម្ភចេញលើក្រដាស",
                        "• ជ្រើសតែ 1 ជំហានសម្រាប់ស្អែក",
                        "• ដកដង្ហើមវែងៗ ៣ ដង!",
                    ],
                    bar_ratio=0.82,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="TOMORROW • ព្រឹកស្អែក", metric="FRESH",
                    title_km="ពេលភ្ញាក់ឡើង៖",
                    bullets_km=[
                        "• ខួរក្បាលភ្លឺស្វាង & ស្ងប់",
                        "• រឿងយប់មិញមើលទៅតូចវិញ",
                        "• ដោះស្រាយបានលឿន & ត្រឹមត្រូវ!",
                    ],
                    bar_ratio=0.94,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=LAVENDER_MAIN,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="PEACE",
                    title_km="យកក្តីបារម្ភចេញពីក្បាល មកដាក់លើក្រដាស → គេងលក់ស្រួល!",
                ),
            ],
        )

    return TwilightScene(
        key="yt_outro_s3_ep26",
        kicker="EPISODE 26 SUMMARY & OUTRO",
        headline_km="សង្ខេបក្បួន ២ ចំណុច — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 26",
        accent_rgb=LAVENDER_MAIN,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=LAVENDER_MAIN, caption_km="ជួបគ្នាភាគទី 27!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=LAVENDER_MAIN,
                tag="RULE 1 • DUMP", metric="PAPER",
                title_km="សរសេរចេញលើក្រដាស",
                bullets_km=[
                    "• យកគំនិតចេញពីក្បាល",
                    "• ឃើញច្បាស់ មិនគួរឲ្យខ្លាច",
                    "→ ធូរទ្រូងភ្លាមៗ!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=CALM_TEAL,
                tag="RULE 2 • CONTROL", metric="SLEEP",
                title_km="រង្វង់គ្រប់គ្រង",
                bullets_km=[
                    "• ទម្លាក់អ្វីដែលក្រៅសមត្ថភាព",
                    "• កំណត់ 1 ជំហានសម្រាប់ស្អែក",
                    "→ ប៊ូប៊ូ & ឌូឌូជូនពរគេងលក់!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=MOON_GOLD,
                tag="EPISODE 27 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៧៖ ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក!",
                body_km="Comment ប្រាប់៖ ពេលយប់អ្នកឧស្សាហ៍គិតច្រើនរឿងអ្វីជាងគេ? Like & Subscribe!",
            ),
        ],
    )

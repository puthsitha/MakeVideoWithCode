"""
Personal YouTube Season 3 — Topic 23 (Bubu & Dudu Edition):
All 9 Buttercream Sunrise & Sky-Mint Morning Studio Scenes (animated clouds, sun & sparkles!)
Topic: ៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ
"""

from __future__ import annotations

from engine_sunrise_morning import (
    CORAL_ALARM,
    MEADOW_GREEN,
    SKY_TEAL,
    SUNRISE_GOLD,
    EditorialCard,
    EnergyDayCurveWidget,
    Morning30MinTimelineWidget,
    MorningScene,
    MorningSwapMatrixWidget,
    PolaroidPanel,
)


def build_topic23_scene(key: str) -> MorningScene:
    if key == "yt_cold_open_morning":
        return MorningScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 23",
            headline_km="បើកភ្នែកភ្លាម ចាប់ទូរស័ព្ទមើល — ខូចមួយថ្ងៃ?",
            subtitle_km="៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ & ថាមពលពេញមួយថ្ងៃរបស់អ្នក!",
            accent_rgb=CORAL_ALARM,
            polaroid=PolaroidPanel(
                filename="scene_00_hook.jpg", x=160, y=300, w=470, h=620,
                border_rgb=CORAL_ALARM, caption_km="បើកភ្នែកចាប់ទូរស័ព្ទ!",
            ),
            cards=[
                EditorialCard(
                    x=666, y=300, w=530, h=298, focus_slot=0, accent_rgb=CORAL_ALARM,
                    tag="MORNING TRAP • ប៊ូប៊ូ", metric="SNOOZE",
                    title_km="ពន្យារម៉ោង & អូសអេក្រង់!",
                    body_km="មិនទាន់លាងមុខផង ដាក់ព័ត៌មានតានតឹង & រឿងគេជោគជ័យចូលខួរក្បាល!",
                ),
                EditorialCard(
                    x=1226, y=300, w=534, h=298, focus_slot=1, accent_rgb=SUNRISE_GOLD,
                    tag="BRAIN ALERT • ឌូឌូ", metric="9 AM",
                    title_km="មួម៉ៅតាំងពីម៉ោង 9 ព្រឹក!",
                    body_km="ងើបយឺត ភ្លេចបាយព្រឹក → អស់កម្លាំង & គ្មានការផ្តោតអារម្មណ៍!",
                ),
                EditorialCard(
                    x=666, y=634, w=1094, h=286, focus_slot=2, accent_rgb=MEADOW_GREEN,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="30 MIN",
                    title_km="របៀបអ្នកចាប់ផ្តើមពេលព្រឹក = របៀបអ្នករស់នៅពេញមួយថ្ងៃ!",
                    body_km="ទុកទូរស័ព្ទចោល 30 នាទីដំបូង ដើម្បីទទួលថាមពលស្រស់ស្រាយ & ស្នាមញញឹមពេញមួយថ្ងៃ!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return MorningScene(
            key=key,
            kicker="MINDSET & HABITS • EP 23",
            headline_km="៣០ នាទីដំបូងពេលព្រឹក៖ ក្បួន ៣ ជំហានឈ្នះពេញមួយថ្ងៃ!",
            subtitle_km="ទឹកមួយកែវ • ពន្លឺថ្ងៃព្រឹក • រឿងសំខាន់បំផុត ១ មុនបើកទូរស័ព្ទ",
            accent_rgb=SUNRISE_GOLD,
            polaroid=PolaroidPanel(
                filename="scene_08_win_the_day.jpg", x=1220, y=300, w=540, h=620,
                border_rgb=SUNRISE_GOLD, caption_km="ឈ្នះពេលព្រឹក ឈ្នះមួយថ្ងៃ!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1024, h=290, focus_slot=0, accent_rgb=SKY_TEAL,
                    tag="BUBU & DUDU • MORNING RESET", metric="NO SCROLL",
                    title_km="ឈប់ឲ្យទូរស័ព្ទកំណត់អារម្មណ៍ពេលព្រឹករបស់អ្នក!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីវិធីចាប់ផ្តើមព្រឹកដោយថាមពលខ្ពស់ & ស្ងប់ចិត្ត!",
                ),
                EditorialCard(
                    x=160, y=624, w=1024, h=296, focus_slot=1, accent_rgb=MEADOW_GREEN,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ខ្សែពេលវេលា 30 នាទី  •  ២. ក្រាហ្វថាមពល 7AM–5PM  •  ៣. តារាងប្តូរទម្លាប់",
                ),
            ],
        )

    if key == "yt_morning_timeline":
        return MorningScene(
            key=key,
            kicker="CHAPTER 01 • 30-MINUTE RESET",
            headline_km="ក្បួន ៣០ នាទីដំបូង៖ ទឹក • ពន្លឺថ្ងៃ • រឿងសំខាន់ ១!",
            subtitle_km="សាមញ្ញ អាចធ្វើបានភ្លាមស្អែកព្រឹក មិនចាំបាច់ចំណាយលុយឡើយ!",
            accent_rgb=SKY_TEAL,
            timeline_widget=Morning30MinTimelineWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_04_morning_reset.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=SKY_TEAL, caption_km="ក្បួន 3 ជំហាន!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=SKY_TEAL,
                    tag="MIN 0–10 • WATER", metric="1 GLASS",
                    title_km="ទឹកមួយកែវមុនគេ",
                    body_km="កុំទាន់ប៉ះទូរស័ព្ទភ្លាម!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=SUNRISE_GOLD,
                    tag="MIN 10–20 • SUN", metric="5 MIN",
                    title_km="ពន្លឺថ្ងៃ & ពត់ខ្លួន",
                    body_km="ដាស់ថាមពលរាងកាយ & ខួរ!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=MEADOW_GREEN,
                    tag="MIN 20–30 • FOCUS", metric="TOP 1",
                    title_km="សរសេររឿងសំខាន់ ១",
                    body_km="មុនបើកមើលសារការងារ!",
                ),
            ],
        )

    if key == "yt_why_scroll_hurts":
        return MorningScene(
            key=key,
            kicker="CHAPTER 02 • BRAIN HIJACKED",
            headline_km="ហេតុអ្វី ៣០ នាទីដំបូងងាយបំផ្លាញអារម្មណ៍បំផុត?",
            subtitle_km="ខួរក្បាលទើបភ្ញាក់ ងាយទទួលឥទ្ធិពលពីរឿងតានតឹង & ការប្រៀបធៀប",
            accent_rgb=CORAL_ALARM,
            polaroid=PolaroidPanel(
                filename="scene_02_brain_hijacked.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=CORAL_ALARM, caption_km="ខួរក្បាលតានតឹង!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1124, h=182, focus_slot=0, accent_rgb=CORAL_ALARM,
                    tag="PROBLEM #1 • SNOOZE", metric="+10 MIN",
                    title_km="១. ចុចពន្យារម៉ោងរោទ៍ម្តង ១០ នាទី",
                    body_km="ខួរក្បាលកាន់តែវិលមុខ ងងុយ & ងើបឡើងទាំងប្រញាប់ប្រញាល់!",
                ),
                EditorialCard(
                    x=160, y=514, w=1124, h=182, focus_slot=1, accent_rgb=SUNRISE_GOLD,
                    tag="PROBLEM #2 • COMPARE", metric="STRESS",
                    title_km="២. អូសឃើញព័ត៌មានអវិជ្ជមាន & រឿងគេជោគជ័យ",
                    body_km="មិនទាន់លាងមុខផង តែចិត្តចាប់ផ្តើមប្រៀបធៀប & ធ្លាក់ទឹកចិត្ត!",
                ),
                EditorialCard(
                    x=160, y=728, w=1124, h=192, focus_slot=2, accent_rgb=SKY_TEAL,
                    tag="PROBLEM #3 • REACTIVE", metric="LOST",
                    title_km="៣. ភ្លេចបាយព្រឹក & ដល់កន្លែងការងារទាំងមួម៉ៅ",
                    body_km="បើកថ្ងៃថ្មីដោយថាមពលទាប → ការងារយឺត & ឆាប់ខឹង!",
                    bar_ratio=0.88,
                ),
            ],
        )

    if key == "yt_energy_curve":
        return MorningScene(
            key=key,
            kicker="CHAPTER 03 • ENERGY CURVE",
            headline_km="ក្រាហ្វថាមពល 7 AM → 5 PM៖ អូសទូរស័ព្ទ vs ក្បួន 30 នាទី!",
            subtitle_km="អ្នកដែលគ្រប់គ្រងពេលព្រឹក តែងតែផ្តោតអារម្មណ៍ល្អ & ធ្វើការលឿនជាងមុន",
            accent_rgb=MEADOW_GREEN,
            curve_widget=EnergyDayCurveWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_03_late_panic.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=CORAL_ALARM, caption_km="ប្រញាប់ & ភ្លេចបាយ!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=CORAL_ALARM,
                    tag="DOOMSCROLL", metric="CRASH",
                    title_km="អស់កម្លាំងតាំងពី 9 AM",
                    body_km="មួម៉ៅ & គ្មានការផ្តោត!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=MEADOW_GREEN,
                    tag="30-MIN RESET", metric="STRONG",
                    title_km="ថាមពលខ្ពស់ពេញថ្ងៃ",
                    body_km="ដើរចេញពីផ្ទះទាំងញញឹម!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=SUNRISE_GOLD,
                    tag="RESULT", metric="2X FOCUS",
                    title_km="ការងារលឿន & ស្ងប់",
                    body_km="ឈ្នះពេញមួយថ្ងៃ!",
                ),
            ],
        )

    if key == "yt_sunlight_stretch":
        return MorningScene(
            key=key,
            kicker="CHAPTER 04 • BODY & MIND",
            headline_km="ទទួលពន្លឺថ្ងៃ ៥ នាទី & ញ៉ាំបាយព្រឹកស្ងប់ៗ!",
            subtitle_km="ដាស់ទាំងរាងកាយ ទាំងខួរក្បាល ឲ្យភ្ញាក់ឡើងយ៉ាងស្រស់ស្រាយ",
            accent_rgb=SUNRISE_GOLD,
            polaroid=PolaroidPanel(
                filename="scene_05_sunlight_stretch.jpg", x=160, y=300, w=440, h=620,
                border_rgb=SUNRISE_GOLD, caption_km="ពន្លឺថ្ងៃព្រឹក & ពត់ខ្លួន!",
            ),
            cards=[
                EditorialCard(
                    x=634, y=300, w=546, h=298, focus_slot=0, accent_rgb=SUNRISE_GOLD,
                    tag="STEP A • SUNLIGHT", metric="5 MIN",
                    title_km="ពន្លឺថ្ងៃ & ពត់ខ្លួនតិចៗ៖",
                    bullets_km=[
                        "• បើកបង្អួចទទួលពន្លឺព្រឹក",
                        "• ពត់ខ្លួន & ដកដង្ហើមវែងៗ",
                        "• រាងកាយភ្ញាក់ឡើងភ្លាម!",
                    ],
                ),
                EditorialCard(
                    x=1212, y=300, w=548, h=298, focus_slot=1, accent_rgb=SKY_TEAL,
                    tag="STEP B • BREAKFAST", metric="CALM",
                    title_km="បាយព្រឹក & រឿងសំខាន់ ១៖",
                    bullets_km=[
                        "• ញ៉ាំបាយព្រឹកដោយស្ងប់ចិត្ត",
                        "• សរសេរកិច្ចការសំខាន់ ១",
                        "• កុំទាន់បើកមើលសារការងារ!",
                    ],
                ),
                EditorialCard(
                    x=634, y=634, w=1126, h=286, focus_slot=2, accent_rgb=MEADOW_GREEN,
                    tag="RESULT • ថាមពលស្រស់ស្រាយ", metric="READY",
                    title_km="ដើរចេញពីផ្ទះដោយស្នាមញញឹម ផ្តោតល្អ & ធ្វើការលឿនជាងមុន!",
                    body_km="ពេលអ្នកចាប់ផ្តើមដោយសុខភាព & ភាពស្ងប់ ពេញមួយថ្ងៃរបស់អ្នកនឹងស្រាលស្រួលខុសប្លែក!",
                ),
            ],
        )

    if key == "yt_morning_matrix":
        return MorningScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ពេលព្រឹក ៣ ចំណុច ងាយអនុវត្ត!",
            subtitle_km="ចាប់ផ្តើមតែ ១ ចំណុចស្អែកព្រឹក — ជីវិតអ្នកនឹងផ្លាស់ប្តូរភ្លាម",
            accent_rgb=MEADOW_GREEN,
            matrix_widget=MorningSwapMatrixWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_06_one_priority.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=MEADOW_GREEN, caption_km="រឿងសំខាន់បំផុត ១!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=CORAL_ALARM,
                    tag="SWAP #1 • PHONE", metric="WAIT",
                    title_km="ទុកទូរស័ព្ទចោល 30m",
                    body_km="ទឹកមួយកែវ & ពន្លឺថ្ងៃ!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=SUNRISE_GOLD,
                    tag="SWAP #2 • CALM", metric="FUEL",
                    title_km="បាយព្រឹកស្ងប់ៗ",
                    body_km="កុំប្រញាប់ & មួម៉ៅ!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=MEADOW_GREEN,
                    tag="SWAP #3 • FOCUS", metric="TOP 1",
                    title_km="កិច្ចការសំខាន់ ១",
                    body_km="ធ្វើឲ្យចប់មុនគេ!",
                ),
            ],
        )

    if key == "yt_high_energy":
        return MorningScene(
            key=key,
            kicker="CHAPTER 06 • WIN THE DAY",
            headline_km="គ្រប់គ្រង ៣០ នាទីដំបូង → ថាមពលខ្ពស់ & ញញឹម!",
            subtitle_km="របៀបដែលអ្នកចាប់ផ្តើមពេលព្រឹក គឺជារបៀបដែលអ្នកនឹងរស់នៅពេញមួយថ្ងៃ",
            accent_rgb=SKY_TEAL,
            polaroid=PolaroidPanel(
                filename="scene_07_high_energy.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=MEADOW_GREEN, caption_km="ថាមពលខ្ពស់ពេញថ្ងៃ!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=546, h=380, focus_slot=0, accent_rgb=SKY_TEAL,
                    tag="FOCUS • ផ្តោតអារម្មណ៍", metric="SHARP",
                    title_km="ខួរក្បាលភ្លឺស្វាង៖",
                    bullets_km=[
                        "• មិនរវល់នឹងសារអ្នកដទៃ",
                        "• សម្រេចចិត្តបានច្បាស់ & លឿន",
                        "• បញ្ចប់កិច្ចការធំមុនថ្ងៃត្រង់!",
                    ],
                    bar_ratio=0.90,
                ),
                EditorialCard(
                    x=738, y=300, w=546, h=380, focus_slot=1, accent_rgb=SUNRISE_GOLD,
                    tag="MOOD • អារម្មណ៍ល្អ", metric="SMILE",
                    title_km="ក្តីសុខតាំងពីដើមថ្ងៃ៖",
                    bullets_km=[
                        "• ដើរចេញពីផ្ទះដោយស្នាមញញឹម",
                        "• ចិត្តស្ងប់ មិនឆាប់មួម៉ៅ",
                        "• ទំនាក់ទំនងល្អជាមួយគ្រប់គ្នា!",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    x=160, y=714, w=1124, h=206, focus_slot=2, accent_rgb=MEADOW_GREEN,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="OWN IT",
                    title_km="របៀបដែលអ្នកចាប់ផ្តើមពេលព្រឹក គឺជារបៀបដែលអ្នកនឹងរស់នៅពេញមួយថ្ងៃ!",
                ),
            ],
        )

    # yt_outro_s3_ep23
    return MorningScene(
        key=key,
        kicker="EPISODE 23 SUMMARY & OUTRO",
        headline_km="សង្ខេបក្បួន ៣០ នាទីពេលព្រឹក — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 23",
        accent_rgb=MEADOW_GREEN,
        polaroid=PolaroidPanel(
            filename="scene_09_outro.jpg", x=1320, y=300, w=440, h=620,
            border_rgb=MEADOW_GREEN, caption_km="ជួបគ្នាភាគទី 24!",
        ),
        cards=[
            EditorialCard(
                x=160, y=300, w=546, h=340, focus_slot=0, accent_rgb=SKY_TEAL,
                tag="STEPS 1 – 2 • WAKE", metric="1 • 2",
                title_km="២ ជំហានដាស់ថាមពល",
                bullets_km=[
                    "១. ទឹកមួយកែវ & កុំប៉ះទូរស័ព្ទ",
                    "២. ពន្លឺថ្ងៃព្រឹក 5 នាទី & ពត់ខ្លួន",
                    "→ ខួរក្បាលភ្លឺស្វាងភ្លាម!",
                ],
            ),
            EditorialCard(
                x=738, y=300, w=546, h=340, focus_slot=1, accent_rgb=MEADOW_GREEN,
                tag="STEP 3 • FOCUS", metric="3",
                title_km="១ ជំហានឈ្នះថ្ងៃថ្មី",
                bullets_km=[
                    "៣. សរសេររឿងសំខាន់បំផុត ១",
                    "→ ឈ្នះ 30m ដំបូង = ឈ្នះមួយថ្ងៃ!",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                x=160, y=674, w=1124, h=246, focus_slot=2, accent_rgb=SUNRISE_GOLD,
                tag="EPISODE 24 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៤៖ កុំខ្លាចសួរ កុំខ្លាចខុស — រៀនលឿន 2x នៅកន្លែងធ្វើការ!",
                body_km="Comment ប្រាប់៖ ស្អែកព្រឹកអ្នកចង់ចាប់ផ្តើមទម្លាប់អ្វីមុនគេ? Like & Subscribe!",
            ),
        ],
    )

"""
Personal YouTube Season 3 — Topic 21 (Bubu & Dudu Edition):
All 9 Warm Cream & Matcha Boba Ledger Studio Scenes
Topic: ប្រាក់ខែឡើង តែលុយសល់សូន្យ? អន្ទាក់ Lifestyle Inflation
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_matcha_boba import (
    BOBA_COCOA,
    BUTTER_GOLD,
    MATCHA_GREEN,
    PEACH_BLUSH,
    BubuScene,
    EditorialCard,
    InflationTrapBarWidget,
    MonthEndCurveWidget,
    PolaroidPanel,
    RaiseSplitMatrixWidget,
)


def build_topic21_scene(key: str) -> BubuScene:
    if key == "yt_cold_open_bubu":
        return BubuScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 21",
            headline_km="ប្រាក់ខែឡើងហើយ តែលុយចុងខែនៅតែសូន្យ?",
            subtitle_km="អន្ទាក់ដំឡើងកម្រិតជីវិត (Lifestyle Inflation) — ហត់ជាងមុន តែគ្មានលុយសល់!",
            accent_rgb=PEACH_BLUSH,
            polaroid=PolaroidPanel(
                filename="scene_00_hook.jpg", x=160, y=300, w=470, h=620,
                border_rgb=PEACH_BLUSH, caption_km="ប្រាក់ខែឡើង តែកាបូបនៅទទេ!",
            ),
            cards=[
                EditorialCard(
                    x=666, y=300, w=530, h=298, focus_slot=0, accent_rgb=BUTTER_GOLD,
                    tag="PAYDAY JOY • ឌូឌូ", metric="RAISE!",
                    title_km="ឡើងប្រាក់ខែ សប្បាយចិត្តភ្លាម!",
                    body_km="ដូរកាហ្វេថ្លៃ ដូរផ្ទះជួល & ដូរទូរស័ព្ទថ្មី ដើម្បីរង្វាន់ឲ្យខ្លួនឯង!",
                ),
                EditorialCard(
                    x=1226, y=300, w=534, h=298, focus_slot=1, accent_rgb=PEACH_BLUSH,
                    tag="HIDDEN TRAP • ប៊ូប៊ូ", metric="ZERO",
                    title_km="ចំណាយលួចឡើងតាមដែរ!",
                    body_km="ចុងខែមើលក្រឡប្រាក់ខែ — លុយសល់សូន្យដូចកាលប្រាក់ខែចាស់!",
                ),
                EditorialCard(
                    x=666, y=634, w=1094, h=286, focus_slot=2, accent_rgb=MATCHA_GREEN,
                    tag="SEASON 3 PREMIERE • មេរៀនស្នូល", metric="WAKE UP",
                    title_km="កុំប្រញាប់ដំឡើងចំណាយ មុនដំឡើងទ្រព្យសម្បត្តិ!",
                    body_km="ភាពមានបានពិត មិនមែនវាស់ដោយរបស់ថ្លៃដែលអ្នកទិញទេ — តែវាស់ដោយសេរីភាពដែលអ្នកសន្សំទុក!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return BubuScene(
            key=key,
            kicker="SEASON 3 PREMIERE • EPISODE 21",
            headline_km="អន្ទាក់ Lifestyle Inflation៖ ដំណោះស្រាយប៊ូប៊ូ & ឌូឌូ!",
            subtitle_km="ប្រាក់ខែឡើង vs ចំណាយ • ក្រាហ្វ 30 ថ្ងៃ • ក្បួន 50/50 ងាយអនុវត្ត",
            accent_rgb=MATCHA_GREEN,
            polaroid=PolaroidPanel(
                filename="scene_06_keep_old_level.jpg", x=1220, y=300, w=540, h=620,
                border_rgb=MATCHA_GREEN, caption_km="ប៊ូប៊ូ & ឌូឌូ • Season 3",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1024, h=290, focus_slot=0, accent_rgb=BUTTER_GOLD,
                    tag="PERSONAL FINANCE • លុយ & ទម្លាប់", metric="NO MORE $0",
                    title_km="ឈប់ចំណាយឡើងតាមប្រាក់ខែ រហូតដល់គ្មានលុយសល់!",
                    body_km="រៀនពីឌូឌូ និងប៊ូប៊ូ ពីរបៀបរក្សាប្រាក់ខែឡើងឲ្យក្លាយជាទ្រព្យពិត!",
                ),
                EditorialCard(
                    x=160, y=624, w=1024, h=296, focus_slot=1, accent_rgb=MATCHA_GREEN,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ក្រាហ្វ $500→$1,200  •  ២. ខ្សែកោង 30 ថ្ងៃ  •  ៣. ក្បួនបែងចែក 50/50",
                ),
            ],
        )

    if key == "yt_inflation_bars":
        return BubuScene(
            key=key,
            kicker="CHAPTER 01 • THE TRAP MATH",
            headline_km="លេខពិត៖ ប្រាក់ខែឡើង $500 → $1,200 តែសល់ដដែល?",
            subtitle_km="រាល់ពេលចំណូលឡើងមួយកាំ ចំណាយប្រចាំថ្ងៃក៏លួចឡើងតាមមួយកាំ!",
            accent_rgb=BUTTER_GOLD,
            bars_widget=InflationTrapBarWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_01_salary_raise.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=BUTTER_GOLD, caption_km="រង្វាន់ឲ្យខ្លួនឯង?",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=BOBA_COCOA,
                    tag="STAGE 1 • $500", metric="$10",
                    title_km="កាលប្រាក់ខែទាប",
                    body_km="ចំណាយ $490 → សល់ $10!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=PEACH_BLUSH,
                    tag="STAGE 2 • $800", metric="$10",
                    title_km="ដំឡើងចំណាយតាម!",
                    body_km="ចំណាយ $790 → នៅសល់ $10!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=MATCHA_GREEN,
                    tag="STAGE 3 • $1,200", metric="$650!",
                    title_km="រក្សាកម្រិតចាស់!",
                    body_km="សន្សំបាន $650 រាល់ខែ!",
                ),
            ],
        )

    if key == "yt_three_creep_habits":
        return BubuScene(
            key=key,
            kicker="CHAPTER 02 • SILENT CREEP",
            headline_km="ទម្លាប់ ៣ យ៉ាងដែលលួចស៊ីប្រាក់ឡើងរបស់អ្នក!",
            subtitle_km="មិនមែនចំណាយធំម្តងទេ — តែការដំឡើងតូចៗដែលក្លាយជាទម្លាប់ប្រចាំខែ",
            accent_rgb=PEACH_BLUSH,
            polaroid=PolaroidPanel(
                filename="scene_02_cost_creeps.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=PEACH_BLUSH, caption_km="ចំណាយលួចឡើងស្ងាត់ៗ!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1124, h=182, focus_slot=0, accent_rgb=BUTTER_GOLD,
                    tag="CREEP #1 • DAILY", metric="+$90/MO",
                    title_km="១. ដូរកាហ្វេ & ម្ហូបថ្លៃជាងមុនរាល់ថ្ងៃ",
                    body_km="កាហ្វេ $2 → $4.50 • កម្ម៉ង់អាហាររាល់ល្ងាច លួចអស់ជិត $100/ខែ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1124, h=182, focus_slot=1, accent_rgb=PEACH_BLUSH,
                    tag="CREEP #2 • FIXED", metric="+$200/MO",
                    title_km="២. ដូរផ្ទះជួល ឬឡានថ្លៃភ្លាមពេលឡើងប្រាក់ខែ",
                    body_km="ចំណាយថេរប្រចាំខែឡើងខ្ពស់ ពិបាកកាត់ចុះវិញពេលមានបញ្ហា!",
                ),
                EditorialCard(
                    x=160, y=728, w=1124, h=192, focus_slot=2, accent_rgb=BOBA_COCOA,
                    tag="CREEP #3 • UPGRADE", metric="TRAP",
                    title_km="៣. បង់រំលស់ទូរស័ព្ទ & របស់ប្រ៊េនមិនចាំបាច់",
                    body_km="ឡើងប្រាក់ខែភ្លាម បន្ថែមបន្ទុកថ្មីភ្លាម — ចុងខែនៅតែសល់សូន្យ!",
                    bar_ratio=0.88,
                ),
            ],
        )

    if key == "yt_month_end_curve":
        return BubuScene(
            key=key,
            kicker="CHAPTER 03 • 30-DAY CASHFLOW",
            headline_km="ក្រាហ្វ ៣០ ថ្ងៃ៖ អស់ថ្ងៃទី 20 vs ក្បួនប៊ូប៊ូ!",
            subtitle_km="ទោះប្រាក់ខែច្រើនប៉ុណ្ណា បើចំណាយរត់លឿនជាង អ្នកនៅតែអស់លុយថ្ងៃ 20!",
            accent_rgb=MATCHA_GREEN,
            curve_widget=MonthEndCurveWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_04_empty_jar_shock.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=PEACH_BLUSH, caption_km="កែវសន្សំទទេ!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=PEACH_BLUSH,
                    tag="NO CONTROL", metric="DAY 20",
                    title_km="អស់ត្រឹមថ្ងៃទី 20 ដដែល!",
                    body_km="ហត់ជាងមុន តែកែវសន្សំនៅទទេ!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=MATCHA_GREEN,
                    tag="BUBU RULE", metric="SURPLUS",
                    title_km="រក្សាកម្រិតចាស់ 6 ខែ",
                    body_km="លុយសល់ពេញកែវរាល់ខែ!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=BUTTER_GOLD,
                    tag="REAL WEALTH", metric="PEACE",
                    title_km="មានខែលការពារអនាគត",
                    body_km="ឈប់ភ័យចុងខែទៀតហើយ!",
                ),
            ],
        )

    if key == "yt_bubu_secret":
        return BubuScene(
            key=key,
            kicker="CHAPTER 04 • BUBU'S SECRET",
            headline_km="ក្បួនសម្ងាត់របស់ប៊ូប៊ូ៖ រក្សាជីវិតចាស់ ៦ ខែ & ចែក 50/50!",
            subtitle_km="មិនមែនអត់រង្វាន់ឲ្យខ្លួនឯងទេ — តែរង្វាន់ដោយឆ្លាតវៃ & មានព្រំដែន",
            accent_rgb=MATCHA_GREEN,
            polaroid=PolaroidPanel(
                filename="scene_05_bubu_secret.jpg", x=160, y=300, w=440, h=620,
                border_rgb=MATCHA_GREEN, caption_km="ក្បួនសម្ងាត់ប៊ូប៊ូ!",
            ),
            cards=[
                EditorialCard(
                    x=634, y=300, w=546, h=298, focus_slot=0, accent_rgb=BUTTER_GOLD,
                    tag="STEP #1 • FREEZE 6 MO", metric="6 MONTHS",
                    title_km="រក្សាកម្រិតរស់នៅចាស់សិន",
                    bullets_km=[
                        "• កុំទាន់ដូរផ្ទះ ឬទូរស័ព្ទភ្លាម",
                        "• សង្កេតមើលលុយសល់កើនឡើង",
                        "• បង្កើតទម្លាប់សន្សំរឹងមាំ!",
                    ],
                ),
                EditorialCard(
                    x=1212, y=300, w=548, h=298, focus_slot=1, accent_rgb=MATCHA_GREEN,
                    tag="STEP #2 • 50/50 SPLIT", metric="50 / 50",
                    title_km="ចែកប្រាក់ដែលឡើងជា ២ ចំណែក",
                    bullets_km=[
                        "• 50% ដកទុកសន្សំ & វិនិយោគភ្លាម",
                        "• 50% ទើបយកមករង្វាន់ខ្លួនឯង",
                        "• សប្បាយផង សល់លុយផង!",
                    ],
                ),
                EditorialCard(
                    x=634, y=634, w=1126, h=286, focus_slot=2, accent_rgb=BOBA_COCOA,
                    tag="GOLDEN FORMULA • រូបមន្តមាស", metric="GAP",
                    title_km="គម្លាតរវាង «លុយរកបាន» និង «លុយចាយ» = ទ្រព្យពិតរបស់អ្នក!",
                    body_km="អ្នកណាដែលរក្សាគម្លាតនេះឲ្យធំឡើងរាល់ឆ្នាំ អ្នកនោះនឹងឈានទៅរកសេរីភាពហិរញ្ញវត្ថុមុនគេ!",
                ),
            ],
        )

    if key == "yt_raise_matrix":
        return BubuScene(
            key=key,
            kicker="CHAPTER 05 • SWAP MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ ៣ ចំណុច ពេលឡើងប្រាក់ខែ!",
            subtitle_km="ប្តូរការគិតតូចៗទាំង ៣ នេះ ដើម្បីឲ្យលុយឡើងក្លាយជាទ្រព្យយូរអង្វែង",
            accent_rgb=MATCHA_GREEN,
            matrix_widget=RaiseSplitMatrixWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_07_pay_yourself.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=MATCHA_GREEN, caption_km="សន្សំឲ្យខ្លួនឯងមុន!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=BUTTER_GOLD,
                    tag="SWAP #1 • WAIT", metric="6 MO",
                    title_km="ផ្អាកដំឡើង 6 ខែ",
                    body_km="រក្សាទម្លាប់សាមញ្ញសិន!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=MATCHA_GREEN,
                    tag="SWAP #2 • AUTO", metric="50%",
                    title_km="ដក 50% វិនិយោគភ្លាម",
                    body_km="កាត់ស្វ័យប្រវត្តិថ្ងៃបើកប្រាក់!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=BOBA_COCOA,
                    tag="SWAP #3 • MIND", metric="FREE",
                    title_km="ទិញសេរីភាពជំនួសរបស់",
                    body_km="មានជម្រើសក្នុងជីវិត!",
                ),
            ],
        )

    if key == "yt_real_freedom":
        return BubuScene(
            key=key,
            kicker="CHAPTER 06 • REAL FREEDOM",
            headline_km="ភាពមានបានពិត មិនមែនជារបស់ថ្លៃ — តែជាសេរីភាព!",
            subtitle_km="ដឹងខ្លួនថាមានលុយបម្រុង & មិនភ័យចុងខែ គឺជាក្តីសុខពិតប្រាកដ",
            accent_rgb=BOBA_COCOA,
            polaroid=PolaroidPanel(
                filename="scene_08_real_freedom.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=BUTTER_GOLD, caption_km="សេរីភាពពិតប្រាកដ!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=546, h=380, focus_slot=0, accent_rgb=PEACH_BLUSH,
                    tag="FAKE RICH • សម្បកក្រៅ", metric="STRESS",
                    title_km="មើលទៅមាន តែតានតឹង៖",
                    bullets_km=[
                        "• របស់ប្រ៊េន & បង់រំលស់ពេញខ្លួន",
                        "• បាត់ការងារ 1 ខែ = ភ័យស្លន់",
                        "• ធ្វើការដើម្បីសងបំណុល!",
                    ],
                    bar_ratio=0.78,
                ),
                EditorialCard(
                    x=738, y=300, w=546, h=380, focus_slot=1, accent_rgb=MATCHA_GREEN,
                    tag="TRUE WEALTH • សេរីភាព", metric="PEACE",
                    title_km="សាមញ្ញ តែរឹងមាំពិត៖",
                    bullets_km=[
                        "• មានកែវសន្សំ & មូលនិធិបម្រុង",
                        "• គ្មានបំណុលសម្បកក្រៅ",
                        "• គេងលក់ស្រួលរាល់យប់!",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    x=160, y=714, w=1124, h=206, focus_slot=2, accent_rgb=BUTTER_GOLD,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="BALANCE",
                    title_km="ឡើងប្រាក់ខែ កុំប្រញាប់ឡើងចំណាយ — ទុកឲ្យអនាគតអ្នកញញឹម!",
                ),
            ],
        )

    # yt_outro_s3_ep21
    return BubuScene(
        key=key,
        kicker="EPISODE 21 SUMMARY & OUTRO",
        headline_km="សង្ខេបក្បួនឈ្នះ Lifestyle Inflation — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 21",
        accent_rgb=MATCHA_GREEN,
        polaroid=PolaroidPanel(
            filename="scene_09_outro.jpg", x=1320, y=300, w=440, h=620,
            border_rgb=MATCHA_GREEN, caption_km="ជួបគ្នាភាគទី 22!",
        ),
        cards=[
            EditorialCard(
                x=160, y=300, w=546, h=340, focus_slot=0, accent_rgb=BUTTER_GOLD,
                tag="RULES 1 – 2 • HABIT", metric="1 • 2",
                title_km="២ ជំហានដំបូង",
                bullets_km=[
                    "១. រក្សាកម្រិតរស់នៅចាស់ 6 ខែ",
                    "២. ដក 50% នៃប្រាក់ឡើងទុកភ្លាម",
                    "→ កុំឲ្យចំណាយលួចឡើងតាម!",
                ],
            ),
            EditorialCard(
                x=738, y=300, w=546, h=340, focus_slot=1, accent_rgb=MATCHA_GREEN,
                tag="RULE 3 • MINDSET", metric="3",
                title_km="១ ក្បួនមាសចុងក្រោយ",
                bullets_km=[
                    "៣. ទិញសេរីភាពជំនួសរបស់ថ្លៃ",
                    "→ គេងលក់ស្រួល & មានជម្រើស!",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                x=160, y=674, w=1124, h=246, focus_slot=2, accent_rgb=BOBA_COCOA,
                tag="EPISODE 22 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២២៖ កុំរំពឹងឲ្យដៃគូ «អានចិត្ត» អ្នក!",
                body_km="Comment ប្រាប់ថា៖ ពេលឡើងប្រាក់ខែ អ្នកសន្សំមុន ឬដំឡើងចំណាយមុន? Like & Subscribe!",
            ),
        ],
    )

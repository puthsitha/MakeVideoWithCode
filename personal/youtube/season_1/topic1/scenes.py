"""
Personal YouTube Season 1 — Topic 1: 9 Editorial Finance Scenes
Topic: ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់! រូបមន្តគ្រប់គ្រងលុយ ៥០/៣០/២០ សម្រាប់អ្នកធ្វើការនៅកម្ពុជា
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_finance import (
    FIN_BLUE,
    FIN_CRIMSON,
    FIN_EMERALD,
    FIN_GOLD,
    FIN_PLUM,
    FIN_TEAL,
    DrainGraphWidget,
    EditorialCard,
    FinanceScene,
    FinanceStickman,
    FlowArrow,
    JarWidget,
)


def build_topic1_scene(key: str) -> FinanceScene:
    # ───────── SCENE 1: COLD OPEN — PAYDAY KING VS DAY 12 NOODLES ─────────
    if key == "yt_cold_open_payday":
        return FinanceScene(
            key=key,
            kicker="PERSONAL FINANCE • EPISODE 01",
            headline_km="ដើមខែសេដ្ឋី ចុងខែមីកញ្ចប់ — តើលុយបាត់ទៅណា?",
            subtitle_km="បញ្ហាពិតរបស់អ្នកធ្វើការនៅកម្ពុជា & មូលហេតុដែលលុយអស់មុនពាក់កណ្តាលខែ",
            accent_rgb=FIN_GOLD,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=FIN_GOLD,
                    tag="DAY 01 • PAYDAY", metric="100%",
                    title_km="ថ្ងៃទី ១៖ អារម្មណ៍ដូចសេដ្ឋី!",
                    body_km="ប្រាក់ខែចូលគណនីភ្លាម៖ កាហ្វេប្រ៊េន សាច់អាំងប៉ាវមិត្តភក្តិ ឃើញអីស្កេន KHQR ភ្លាមមិនសួរតម្លៃ!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=FIN_CRIMSON,
                    tag="DAY 12 • DANGER", metric="2,500៛",
                    title_km="ថ្ងៃទី ១២៖ លុយសល់តែ ២,៥០០៛!",
                    body_km="មិនទាន់ពាក់កណ្តាលខែផង បើកមើលកុងធនាគារស្ទើរស្រក់ទឹកភ្នែក — ចុងក្រោយកាច់មីកញ្ចប់!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=FIN_EMERALD,
                    tag="CORE TRUTH • ការពិតសំខាន់", metric="SYSTEM > SALARY",
                    title_km="ដាច់លុយចុងខែ មិនមែនមកពីប្រាក់ខែតិចតែមួយមុខទេ",
                    body_km="តែមកពីយើងគ្មាន «ប្រព័ន្ធបែងចែកលុយ» ច្បាស់លាស់ តាំងពីនាទីដំបូងដែលប្រាក់ខែចូលគណនី!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=FIN_CRIMSON),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=290, foot_y=912, scale=1.05, role="sokha",
                    default_pose="flex",
                    poses_by_slot={0: "flex", 1: "sad_noodles", 2: "shocked"},
                    facing=1,
                ),
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1630, foot_y=912, scale=1.05, role="mentor",
                    default_pose="explain",
                    poses_by_slot={0: "explain", 1: "point_left", 2: "point_left"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return FinanceScene(
            key=key,
            kicker="SEASON 1 • EPISODE 1 • KHMER PERSONAL FINANCE",
            headline_km="រូបមន្តគ្រប់គ្រងលុយ ៥០ / ៣០ / ២០ សម្រាប់កម្ពុជា",
            subtitle_km="ពីដាច់លុយថ្ងៃទី ១២ ក្លាយជាមានមូលនិធិសុវត្ថិភាព និងរស់នៅស្ងប់ចិត្ត",
            accent_rgb=FIN_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=FIN_EMERALD,
                    tag="THE 50 / 30 / 20 FRAMEWORK", metric="50 • 30 • 20",
                    title_km="ក្បួនបែងចែកប្រាក់ខែសាមញ្ញបំផុត តែមានប្រសិទ្ធភាពខ្ពស់",
                    body_km="អាចយកទៅអនុវត្តបានគ្រប់កម្រិតប្រាក់ខែនៅកម្ពុជា ($300 – $1,500+) ដោយមិនបាច់រឹតត្បិតជីវិតហួសហេតុ។",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=FIN_GOLD,
                    tag="WHAT YOU WILL MASTER TODAY", metric="4 MODULES",
                    title_km="មេរៀនជាក់ស្តែងទាំង ៤ ដែលអ្នកនឹងទទួលបានក្នុងវីដេអូនេះ",
                    body_km="១. ឃាតករលុយទាំង ៤  •  ២. ក្បួនកែវ ៣  •  ៣. តារាងប្រាក់ខែ $500 នៅភ្នំពេញ  •  ៤. ច្បាប់មាស ៥ ចំណុច",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=1445, foot_y=912, scale=1.0, role="sokha",
                    default_pose="wave",
                    poses_by_slot={0: "wave", 1: "celebrate"},
                    facing=-1,
                ),
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1650, foot_y=912, scale=1.0, role="mentor",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE DAY 1 TO DAY 28 SALARY DRAIN CURVE ─────────
    if key == "yt_salary_drain_curve":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 01 • THE SALARY DRAIN CURVE",
            headline_km="ក្រាហ្វលំហូរប្រាក់ខែ៖ ហេតុអ្វីថ្ងៃទី ១២ អស់លុយ?",
            subtitle_km="ប្រៀបធៀបការចាយតាមអារម្មណ៍ (ក្រហម) និង ប្រព័ន្ធ ៥០/៣០/២០ (បៃតង)",
            accent_rgb=FIN_CRIMSON,
            graph=DrainGraphWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=FIN_GOLD,
                    tag="DAY 1 → DAY 5", metric="-50%",
                    title_km="៥ ថ្ងៃដំបូង បាត់លុយពាក់កណ្តាល",
                    body_km="ថ្លៃផ្ទះ ទឹកភ្លើង + អបអរថ្ងៃបើកប្រាក់ខែ",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=FIN_CRIMSON,
                    tag="DAY 12 • RED ZONE", metric="< 20%",
                    title_km="ថ្ងៃទី ១២៖ តំបន់គ្រោះថ្នាក់",
                    body_km="ចាប់ផ្តើមស្ត្រេស & គេចមិត្តភក្តិដល់ដាច់ខែ",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=FIN_EMERALD,
                    tag="THE INCOME TRAP", metric="$500 → $1K",
                    title_km="ចាយមុន សន្សំក្រោយ = សូន្យ",
                    body_km="ទោះឡើងប្រាក់ខែ ក៏ចុងខែនៅតែអស់ដដែល!",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1650, foot_y=912, scale=0.95, role="mentor",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "shocked", 2: "explain"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — THE 4 SILENT SALARY KILLERS IN CAMBODIA ─────────
    if key == "yt_four_silent_killers":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 02 • 4 SILENT SALARY KILLERS",
            headline_km="ឃាតករលាក់មុខទាំង ៤ ដែលលួចស៊ីប្រាក់ខែនៅកម្ពុជា",
            subtitle_km="ទម្លាប់តូចៗប្រចាំថ្ងៃ ដែលបូកចូលគ្នាបាត់ជាង $1,000 ក្នុងមួយឆ្នាំដោយមិនដឹងខ្លួន",
            accent_rgb=FIN_CRIMSON,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=296, focus_slot=0, accent_rgb=FIN_CRIMSON,
                    tag="KILLER #1 • PAINLESS PAY", metric="2 SEC",
                    title_km="១. ស្កេន KHQR ឥតឈឺចិត្ត",
                    body_km="ពេលកាន់ក្រដាសប្រាក់យើងចេះស្ដាយ តែស្កេនទូរស័ព្ទ ២ វិនាទី លុយហោះចេញស្ងាត់ៗ!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=296, focus_slot=1, accent_rgb=FIN_GOLD,
                    tag="KILLER #2 • DAILY DRIP", metric="$1,080/YR",
                    title_km="២. កាហ្វេប្រ៊េន & តែគុជរាល់ថ្ងៃ",
                    body_km="១ កែវ $3 × 30 ថ្ងៃ = $90/ខែ → មួយឆ្នាំបាត់លុយជាង ១ ពាន់ដុល្លារ!",
                ),
                EditorialCard(
                    x=160, y=624, w=630, h=296, focus_slot=2, accent_rgb=FIN_PLUM,
                    tag="KILLER #3 • IMPULSE BUY", metric="11 PM",
                    title_km="៣. ទិញអនឡាញ & Flash Sale",
                    body_km="ឃើញប្រូម៉ូសិនបញ្ចុះតម្លៃក៏ទិញរបស់មិនចាំបាច់ ដឹងខ្លួនឡើងប្រអប់ដឹកពេញបន្ទប់!",
                ),
                EditorialCard(
                    x=826, y=624, w=630, h=296, focus_slot=3, accent_rgb=FIN_BLUE,
                    tag="KILLER #4 • SOCIAL EGO", metric="ប៉ាវ 1 តុ",
                    title_km="៤. សម្ពាធសង្គម & ក្រែងចិត្តមិត្ត",
                    body_km="ខ្លាចគេថាអត់លុយ ក៏ប្រឹងប៉ាវដើមខែ តែអ្នកដាច់បាយចុងខែគឺខ្លួនឯងតែម្នាក់!",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=1625, foot_y=912, scale=0.98, role="sokha",
                    default_pose="shocked",
                    poses_by_slot={0: "shocked", 1: "point_left", 2: "shocked", 3: "sad_noodles"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE 50/30/20 THREE-JAR SYSTEM ─────────
    if key == "yt_three_jars_rule":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 03 • THE 50 / 30 / 20 SYSTEM",
            headline_km="ក្បួនកែវបី ៥០ / ៣០ / ២០ — ដំណោះស្រាយសាមញ្ញបំផុត",
            subtitle_km="បែងចែកប្រាក់ខែភ្លាមនៅថ្ងៃទី ១ ដើម្បីរស់ស្រួលផង សប្បាយផង និងមានអនាគតផង",
            accent_rgb=FIN_EMERALD,
            jars=[
                JarWidget(
                    x=160, y=300, w=410, h=458, focus_slot=0, percent=0.84, color_rgb=FIN_BLUE,
                    amount_str="50% ចាំបាច់",
                    label_km="ថ្លៃផ្ទះ • បាយទឹក\nសាំង • ជួយគ្រួសារ",
                    locked=False,
                ),
                JarWidget(
                    x=604, y=300, w=410, h=458, focus_slot=1, percent=0.58, color_rgb=FIN_GOLD,
                    amount_str="30% កម្សាន្ត",
                    label_km="កាហ្វេ • ជុំមិត្តភក្តិ\nមើលកុន • ទិញអីវ៉ាន់",
                    locked=False,
                ),
                JarWidget(
                    x=1048, y=300, w=410, h=458, focus_slot=2, percent=0.44, color_rgb=FIN_EMERALD,
                    amount_str="20% សន្សំ",
                    label_km="ដកទុកមុនគេថ្ងៃទី ១\nចាក់សោទុកដាច់ខាត!",
                    locked=True,
                ),
            ],
            cards=[
                EditorialCard(
                    x=160, y=786, w=1298, h=136, focus_slot=-1, accent_rgb=FIN_EMERALD,
                    tag="GOLDEN PRINCIPLE", metric="PAY YOURSELF FIRST",
                    title_km="ដកលុយសន្សំ ២០% ទុកមុនគេនៅថ្ងៃប្រាក់ខែចូល — កុំចាំសល់ទើបសន្សំ!",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1625, foot_y=912, scale=0.98, role="mentor",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — REAL $500 CAMBODIAN SALARY EXAMPLE ─────────
    if key == "yt_500_cambodia_budget":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 04 • REAL CAMBODIA EXAMPLE",
            headline_km="ឧទាហរណ៍ជាក់ស្តែង៖ ប្រាក់ខែ $500 នៅភ្នំពេញ",
            subtitle_km="តារាងបែងចែកលុយ ២,០០០,០០០៛ ឲ្យរស់ស្រួលប្រចាំខែ ហើយនៅសល់ $1,200 ក្នុង ១ ឆ្នាំ",
            accent_rgb=FIN_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1300, h=144, focus_slot=0, accent_rgb=FIN_GOLD,
                    tag="MONTHLY INCOME • ប្រាក់ខែគោល", metric="$500 (2,000,000៛)",
                    title_km="ប្រាក់ខែ $500 / ខែ → បែងចែកភ្លាមជា ៣ កញ្ចប់ច្បាស់លាស់",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=458, w=1300, h=144, focus_slot=1, accent_rgb=FIN_BLUE,
                    tag="50% NEEDS • ចំណាយចាំបាច់", metric="$250 / ខែ",
                    title_km="បន្ទប់+ទឹកភ្លើង $80  •  បាយទឹក $120  •  សាំង+កាត $20  •  គ្រួសារ $30",
                    bar_ratio=0.50,
                ),
                EditorialCard(
                    x=160, y=620, w=1300, h=144, focus_slot=2, accent_rgb=FIN_GOLD,
                    tag="30% WANTS • កម្សាន្ត & ផ្ទាល់ខ្លួន", metric="$150 / ខែ",
                    title_km="កាហ្វេ ជុំមិត្តភក្តិ ទិញអីវ៉ាន់ (≈ $5/ថ្ងៃ — រស់ស្រួល មិនបាច់ត្បិតពេក!)",
                    bar_ratio=0.30,
                ),
                EditorialCard(
                    x=160, y=782, w=1300, h=144, focus_slot=3, accent_rgb=FIN_EMERALD,
                    tag="20% SAVINGS • សន្សំ & វិនិយោគ", metric="$100/ខែ = $1,200/ឆ្នាំ",
                    title_km="សន្សំទុកមុនគេរាល់ខែ → ១ ឆ្នាំបាន $1,200 សម្រាប់មូលនិធិសុវត្ថិភាព!",
                    bar_ratio=0.20,
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=1625, foot_y=912, scale=0.98, role="sokha",
                    default_pose="explain",
                    poses_by_slot={0: "explain", 1: "point_left", 2: "wave", 3: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-ACCOUNT AUTO-SPLIT SYSTEM ─────────
    if key == "yt_auto_split_system":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 05 • 3-ACCOUNT AUTO-SPLIT",
            headline_km="ប្រព័ន្ធគណនី ៣ — ការពារខ្លួនកុំឲ្យស្កេនច្រឡំលុយសន្សំ",
            subtitle_km="កុំទុកលុយទាំងអស់ក្នុងកុងតែ ១ — ឲ្យប្រព័ន្ធធនាគារការពារលុយជំនួសកម្លាំងចិត្ត",
            accent_rgb=FIN_BLUE,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1298, h=162, focus_slot=0, accent_rgb=FIN_CRIMSON,
                    tag="WHY 1 ACCOUNT FAILS", metric="PAYDAY IN",
                    title_km="ទុកលុយក្នុងកុងតែ ១ → ពេលស្កេន KHQR ដឹងតែចាយច្រឡំប៉ះលុយសន្សំ!",
                    body_km="ដំណោះស្រាយ៖ ភ្លាមៗពេលប្រាក់ខែចូល សូមបំបែកលុយចេញជា ៣ គណនីដាច់ដោយឡែក៖",
                ),
                EditorialCard(
                    x=160, y=532, w=410, h=222, focus_slot=1, accent_rgb=FIN_BLUE,
                    tag="ACCOUNT #1 • 50%", metric="NEEDS",
                    title_km="កុងចំណាយចាំបាច់",
                    body_km="ទទួលប្រាក់ខែ • បង់ថ្លៃផ្ទះ • ទឹកភ្លើង • ផ្ញើជូនគ្រួសារ",
                ),
                EditorialCard(
                    x=604, y=532, w=410, h=222, focus_slot=1, accent_rgb=FIN_GOLD,
                    tag="ACCOUNT #2 • 30%", metric="KHQR",
                    title_km="កុងស្កេនប្រចាំថ្ងៃ",
                    body_km="ផ្ទេរលុយ 30% ចូលទុកស្កេនកាហ្វេ & ដើរលេង — អស់គឺឈប់!",
                ),
                EditorialCard(
                    x=1048, y=532, w=410, h=222, focus_slot=1, accent_rgb=FIN_EMERALD,
                    tag="ACCOUNT #3 • 20%", metric="LOCKED",
                    title_km="កុងសន្សំចាក់សោ",
                    body_km="បើកសន្សំមានកាលកំណត់ ឬ លាក់កាតកុំភ្ជាប់ស្កេន!",
                ),
                EditorialCard(
                    x=160, y=784, w=1298, h=140, focus_slot=2, accent_rgb=FIN_TEAL,
                    tag="AUTOMATIC DISCIPLINE", metric="SYSTEM > WILLPOWER",
                    title_km="មិនបាច់ប្រើកម្លាំងចិត្តទប់ខ្លួនឯងរាល់ថ្ងៃ — ប្រព័ន្ធ ៣ កុងការពារលុយជំនួសអ្នក!",
                ),
            ],
            arrows=[
                FlowArrow(x0=365, y0=464, x1=365, y1=526, focus_slot=1, color_rgb=FIN_BLUE),
                FlowArrow(x0=809, y0=464, x1=809, y1=526, focus_slot=1, color_rgb=FIN_GOLD),
                FlowArrow(x0=1253, y0=464, x1=1253, y1=526, focus_slot=1, color_rgb=FIN_EMERALD),
            ],
            stickmen=[
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1625, foot_y=912, scale=0.98, role="mentor",
                    default_pose="shocked",
                    poses_by_slot={0: "shocked", 1: "point_left", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — 3-MONTH EMERGENCY SHIELD ─────────
    if key == "yt_emergency_shield":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 06 • EMERGENCY FUND SHIELD",
            headline_km="គោលដៅសន្សំដំបូង៖ ខែលសុវត្ថិភាព ៣ – ៦ ខែ",
            subtitle_km="មុនពេលរកស៊ី ឬវិនិយោគ ត្រូវមានមូលនិធិការពារពេលឈឺថ្កាត់ ឬប្តូរការងារជាមុនសិន",
            accent_rgb=FIN_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=FIN_TEAL,
                    tag="STEP 1 • SAFETY SHIELD", metric="3–6 MONTHS",
                    title_km="សាងមូលនិធិបន្ទាន់ជាមុនសិន",
                    body_km="ឧទាហរណ៍៖ ចំណាយចាំបាច់ $250 / ខែ\n• គោលដៅ ៣ ខែ = $750\n• គោលដៅ ៦ ខែ = $1,500\nការពារពេលឈឺថ្កាត់ ឬ ប្តូរការងារថ្មី!",
                    bar_ratio=0.72,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=FIN_EMERALD,
                    tag="STEP 2 • PEACE OF MIND", metric="ZERO DEBT",
                    title_km="គេងលក់ស្រួល លែងខ្ចីការប្រាក់ខ្ពស់",
                    body_km="• លែងភ័យពេលមានហេតុការណ៍បន្ទាន់\n• លែងត្រូវបង្ខំចិត្តខ្ចីការប្រាក់ខ្ពស់\n• ដល់ថ្ងៃទី ២៥ នៃខែ នៅតែញញឹមស្ងប់ចិត្ត!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=-1, accent_rgb=FIN_GOLD,
                    tag="NEXT MILESTONE", metric="SHIELD → INVEST",
                    title_km="ពេលមានខែលបន្ទាន់ពេញលេញហើយ ទើបចាប់ផ្តើមវិនិយោគបង្កើនទ្រព្យដោយទំនុកចិត្ត!",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=1625, foot_y=912, scale=0.98, role="sokha",
                    default_pose="explain",
                    poses_by_slot={0: "explain", 1: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN PAYDAY RULES & OUTRO ─────────
    if key == "yt_five_golden_rules":
        return FinanceScene(
            key=key,
            kicker="CHAPTER 07 • ACTION CHECKLIST & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុច — Pause & Screenshot ទុកប្រើ!",
            subtitle_km="អនុវត្តចាប់ពីថ្ងៃបើកប្រាក់ខែក្រោយ ដើម្បីផ្លាស់ប្តូរជីវិតហិរញ្ញវត្ថុរបស់អ្នក",
            accent_rgb=FIN_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=FIN_EMERALD,
                    tag="RULES 1 – 3 • PAYDAY HABITS", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ការពារប្រាក់ខែដំបូង",
                    body_km="១. ផ្ទេរលុយសន្សំ ២០% ភ្លាមនៅថ្ងៃទី ១\n២. បំបែកកុងស្កេនដាច់ពីកុងសន្សំ\n៣. គិត ២៤ ម៉ោងមុនទិញរបស់អនឡាញ",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=FIN_GOLD,
                    tag="RULES 4 – 5 • LONG-TERM WEALTH", metric="4 • 5",
                    title_km="២ ច្បាប់បង្កើតស្ថិរភាពយូរអង្វែង",
                    body_km="៤. កំណត់កញ្ចប់កាហ្វេ & ជុំមិត្តភក្តិឲ្យច្បាស់\n៥. សាងមូលនិធិបន្ទាន់ ៣ ខែ មុនវិនិយោគ\n→ ធ្វើរាល់ខែ = សេរីភាពហិរញ្ញវត្ថុ!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=FIN_PLUM,
                    tag="COMMUNITY QUESTION • EPISODE 2 NEXT", metric="LIKE & SUB",
                    title_km="ចុះអ្នកវិញ រាល់ខែដាច់លុយតាំងពីថ្ងៃទីប៉ុន្មាន? Comment ខាងក្រោម!",
                    body_km="កុំភ្លេចចុច Like & Subscribe ដើម្បីតាមដានភាគទី ២ អំពីទំនាក់ទំនងគូស្នេហ៍ផងណា!",
                ),
            ],
            stickmen=[
                FinanceStickman(
                    name="សុខា", x=1532, foot_y=912, scale=0.88, role="sokha",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "wave", 2: "celebrate"},
                    facing=-1,
                ),
                FinanceStickman(
                    name="គ្រូហិរញ្ញវត្ថុ", x=1684, foot_y=912, scale=0.88, role="mentor",
                    default_pose="explain",
                    poses_by_slot={0: "explain", 1: "point_left", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 1 scene key: {key}")

"""
Personal YouTube Season 1 — Topic 10 (FINALE): 9 Golden-Dusk Amber & Deep Indigo Home-Light Scenes
Topic: ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ (Season 1 Finale)
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_home import (
    CITY_SLATE,
    DUSK_ROSE,
    HOME_EMERALD,
    LANTERN_GOLD,
    EditorialCard,
    FiveCallsMatrixWidget,
    FlowArrow,
    HomeScene,
    HomeStickman,
    PaycheckSplitHeartWidget,
    PhoneMaskVsTruthWidget,
)


def build_topic10_scene(key: str) -> HomeScene:
    # ───────── SCENE 1: COLD OPEN — "I'M FINE, MOM" ─────────
    if key == "yt_cold_open_call":
        return HomeScene(
            key=key,
            kicker="SEASON 1 FINALE • EPISODE 10",
            headline_km="«កូនសុខសប្បាយទេម៉ែ!»... តែដាក់ទូរស័ព្ទចុះ សម្លឹងចានមីកញ្ចប់ស្ងាត់ៗ?",
            subtitle_km="រឿងក្នុងចិត្តរបស់កូនអ្នកធ្វើការឆ្ងាយផ្ទះ ដែលតែងលាក់ទុក្ខលំបាកកុំឲ្យអ្នកផ្ទះបារម្ភ",
            accent_rgb=LANTERN_GOLD,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="MOM'S CALL", metric="WARM VOICE",
                    title_km="«ហូបបាយហើយឬនៅកូន?»",
                    body_km="«នៅទីក្រុងធ្វើការហត់ទេ? បើអត់ស្រួលខ្លួន កុំភ្លេចលេបថ្នាំណាកូន...»",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=DUSK_ROSE,
                    tag="SILENT MASK", metric="HIDDEN PAIN",
                    title_km="ដាក់ទូរស័ព្ទចុះ = ស្ងាត់តែម្នាក់ឯង",
                    body_km="ឆ្លើយថា «សុខសប្បាយទេម៉ែ» តែក្រោយអេក្រង់កំពុងហត់ ហូបមីកញ្ចប់ត្រជាក់ក្នុងបន្ទប់ជួល!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="CORE TRUTH • ទម្ងន់ស្ងាត់ៗ", metric="LOVE & DUTY",
                    title_km="កូនៗលាក់ទុក្ខលំបាកទាំងអស់ — មិនមែនចង់កុហកទេ តែកុំឲ្យអ្នកផ្ទះបារម្ភ!",
                    body_km="គ្រប់ពាក្យថា «កូនមិនអីទេ» សុទ្ធតែបង្កប់ក្តីស្រឡាញ់ និងទំនួលខុសត្រូវដ៏ធំធេងចំពោះគ្រួសារ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=DUSK_ROSE),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=290, foot_y=912, scale=1.04, role="mom",
                    default_pose="phone_call",
                    poses_by_slot={0: "phone_call", 1: "hold_heart", 2: "warm_wave"},
                    facing=1,
                ),
                HomeStickman(
                    name="កូនប្រុស", x=1630, foot_y=912, scale=1.04, role="son",
                    default_pose="phone_call",
                    poses_by_slot={0: "phone_call", 1: "silent_weight", 2: "hold_heart"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: SEASON 1 FINALE TITLE COVER ─────────
    if key == "yt_title_cover":
        return HomeScene(
            key=key,
            kicker="PERSONAL CHANNEL • SEASON 1 FINALE • EPISODE 10",
            headline_km="ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ! រឿងក្នុងចិត្តកូនអ្នកធ្វើការឆ្ងាយផ្ទះ",
            subtitle_km="ផ្ញើជូនកូនៗគ្រប់រូបដែលតស៊ូឆ្ងាយផ្ទះ & ឪពុកម្ដាយគ្រប់រូបដែលតែងរង់ចាំនៅស្រុកកំណើត",
            accent_rgb=LANTERN_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="SEASON 1 FINALE • DEDICATION", metric="EP 10 / 10",
                    title_km="ភាគបញ្ចប់ដ៏កក់ក្តៅនៃរដូវកាលទី ១ — ថ្លែងអំណរគុណដល់អ្នកទាំងអស់គ្នា",
                    body_km="ពីការគ្រប់គ្រងលុយ ទំនាក់ទំនង ទម្លាប់ល្អ រហូតដល់ការយល់ចិត្តគ្នា និងគ្រួសារជាទីស្រឡាញ់!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=HOME_EMERALD,
                    tag="WHAT WE SHARE TODAY", metric="3 TRUTHS",
                    title_km="រឿងរ៉ាវសំខាន់ៗទាំង ៣ ដែលអ្នកនឹងយល់កាន់តែជ្រៅក្នុងភាគទី ១០ នេះ",
                    body_km="១. ពាក្យលើទូរស័ព្ទ vs ការពិត  •  ២. ប្រាក់ខែបែងចែកដោយក្តីស្រឡាញ់  •  ៣. ៥ ពាក្យសន្យាជូនផ្ទះ",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=1445, foot_y=912, scale=0.98, role="mom",
                    default_pose="hold_heart",
                    poses_by_slot={0: "warm_wave", 1: "hold_heart"},
                    facing=-1,
                ),
                HomeStickman(
                    name="កូនប្រុស", x=1650, foot_y=912, scale=0.98, role="son",
                    default_pose="hold_heart",
                    poses_by_slot={0: "point_left", 1: "hold_heart"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — ON THE PHONE VS REAL LIFE ─────────
    if key == "yt_phone_vs_truth":
        return HomeScene(
            key=key,
            kicker="CHAPTER 01 • PHONE VS REALITY",
            headline_km="ពាក្យលើទូរស័ព្ទ ≠ ការពិតក្រោយអេក្រង់",
            subtitle_km="ម៉ែ៖ «គ្រាន់តែស្ដាប់សំឡេងកូន ក៏ម៉ែអាចដឹងដែរ ថាកូនកំពុងហត់!»",
            accent_rgb=DUSK_ROSE,
            mask_widget=PhoneMaskVsTruthWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="ON PHONE", metric="I'M FINE",
                    title_km="ប្រយោគខ្លីៗកុំឲ្យម៉ែបារម្ភ",
                    body_km="«កូនមិនអីទេ មានលុយចាយគ្រប់ ការងារស្រួលទេម៉ែ!»",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=DUSK_ROSE,
                    tag="REALITY", metric="SILENT NIGHT",
                    title_km="ការពិតក្រោយទូរស័ព្ទ",
                    body_km="ថែមម៉ោងយប់ជ្រៅ ឈឺតែម្នាក់ឯង & សន្សំគ្រប់រៀលផ្ញើផ្ទះ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="MOM KNOWS", metric="HEART LINK",
                    title_km="បេះដូងម៉ែតែងដឹងមុនគេ",
                    body_km="ទោះកូនខំលាក់យ៉ាងណា សំឡេងកូនមិនអាចកុហកម៉ែបានទេ!",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=1650, foot_y=912, scale=0.95, role="mom",
                    default_pose="hold_heart",
                    poses_by_slot={0: "phone_call", 1: "explain_calm", 2: "hold_heart"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 SILENT WEIGHTS FAR FROM HOME ─────────
    if key == "yt_three_silent_weights":
        return HomeScene(
            key=key,
            kicker="CHAPTER 02 • 3 SILENT WEIGHTS",
            headline_km="ទម្ងន់ស្ងាត់ ៣ យ៉ាង ដែលកូនអ្នកធ្វើការឆ្ងាយផ្ទះស្ពាយលើស្មា",
            subtitle_km="មិនមែនជាការត្អូញត្អែរទេ — តែជាការយល់ចិត្តគ្នាទៅវិញទៅមករវាងកូន និងគ្រួសារ",
            accent_rgb=CITY_SLATE,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=CITY_SLATE,
                    tag="WEIGHT #1 • SICK ALONE", metric="LONELY",
                    title_km="១. ភាពឯកាពេលឈឺ៖ គ្រុនក្តៅម្នាក់ឯងក្នុងបន្ទប់ជួល",
                    body_km="គ្មានអ្នកចម្អិនបបរក្តៅៗ គ្មានដៃម៉ែដាក់កន្សែងលើថ្ងាស — ត្រូវក្រោកលេបថ្នាំតែម្នាក់ឯង!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=LANTERN_GOLD,
                    tag="WEIGHT #2 • FAMILY DUTY", metric="FIRST PAY",
                    title_km="២. សម្ពាធរ៉ាប់រងគ្រួសារ៖ ប្រាក់ខែចេញភ្លាម បែងចែកផ្ញើផ្ទះមុន",
                    body_km="ថ្លៃរៀនប្អូន ថ្លៃថ្នាំម៉ែប៉ា តែងនៅលើបញ្ជីមុនគេ មុននឹងហ៊ានទិញអ្វីឲ្យខ្លួនឯង!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=DUSK_ROSE,
                    tag="WEIGHT #3 • LOST TIME", metric="MISS HOME",
                    title_km="៣. អារម្មណ៍ស្តាយក្រោយដែលខកខានពេលវេលានៅក្បែរម៉ែប៉ា",
                    body_km="រវល់រកប្រាក់ដើម្បីឲ្យផ្ទះបានស្រួល — ភ្លេចមើលថាសក់ម៉ែប៉ាចាប់ផ្តើមស្កូវកាន់តែច្រើន!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="កូនប្រុស", x=1625, foot_y=912, scale=0.98, role="son",
                    default_pose="silent_weight",
                    poses_by_slot={0: "silent_weight", 1: "explain_calm", 2: "hold_heart"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — WHERE THE PAYCHECK ACTUALLY GOES ─────────
    if key == "yt_paycheck_split":
        return HomeScene(
            key=key,
            kicker="CHAPTER 03 • HEARTFELT BUDGET",
            headline_km="ប្រាក់ខែកូនអ្នកធ្វើការឆ្ងាយផ្ទះ — បែងចែកដោយក្តីស្រឡាញ់!",
            subtitle_km="ម៉ែ៖ «កូនហូបឲ្យឆ្អែត គេងឲ្យលក់ និងមើលថែសុខភាពផង ទើបម៉ែសប្បាយចិត្ត!»",
            accent_rgb=LANTERN_GOLD,
            split_widget=PaycheckSplitHeartWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="SENT HOME", metric="40%",
                    title_km="វេរផ្ញើទៅផ្ទះមុនគេ",
                    body_km="ស្នាមញញឹមអ្នកផ្ទះ គឺជាកម្លាំងចិត្តធំបំផុតក្នុងការតស៊ូ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=CITY_SLATE,
                    tag="SURVIVAL", metric="45%",
                    title_km="បន្ទប់ជួល & រស់នៅសាមញ្ញ",
                    body_km="ទឹកភ្លើង អាហារ ធ្វើដំណើរ — សន្សំសំចៃគ្រប់រៀលប្រចាំខែ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="FOR YOURSELF", metric="15%",
                    title_km="ទុកមើលថែខ្លួនឯងផង",
                    body_km="កូនមានសុខភាពល្អ ទើបអាចមើលថែគ្រួសារបានយូរអង្វែង!",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="កូនប្រុស", x=1650, foot_y=912, scale=0.95, role="son",
                    default_pose="hold_heart",
                    poses_by_slot={0: "point_left", 1: "silent_weight", 2: "hold_heart"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — WHAT MOM REALLY WAITS FOR ─────────
    if key == "yt_mothers_waiting":
        return HomeScene(
            key=key,
            kicker="CHAPTER 04 • WHAT HOME WANTS",
            headline_km="អ្វីដែលអ្នកផ្ទះរង់ចាំបំផុត មិនមែនលុយធំទេ — តែជាសំឡេងកូន!",
            subtitle_km="ផ្ទះនេះតែងតែបើកទ្វារចាំកូនត្រឡប់មកសម្រាក ទោះថ្ងៃណាកូនហត់ ឬ បរាជ័យក៏ដោយ",
            accent_rgb=HOME_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="5-MIN CALL", metric="LOVE > $$$",
                    title_km="១. សំឡេងកូនតេមក ៥ នាទី",
                    body_km="• ម៉ែមិនដែលទាមទារទ្រព្យធំដុំពីកូនទេ\n• គ្រាន់តែឮសំឡេងកូន ក៏ម៉ែគេងលក់ស្រួល!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=DUSK_ROSE,
                    tag="SAFE HARBOR", metric="OPEN DOOR",
                    title_km="២. ផ្ទះជាកន្លែងសម្រាកជានិច្ច",
                    body_km="• ពេលតានតឹង ឬ បរាជ័យ កុំលាក់តែម្នាក់ឯង\n• ទ្វារផ្ទះតែងបើកចាំកូនត្រឡប់មកជានិច្ច!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="GREATEST GIFT • កាដូដ៏មានតម្លៃ", metric="CALL HOME",
                    title_km="ការតេទៅផ្ទះដោយក្តីនឹក មិនចាំបាច់មានលុយច្រើន គឺជាកាដូធំបំផុត!",
                    body_km="អ្នកផ្ទះមិនបានចាំវាស់តម្លៃកូនដោយចំនួនលុយក្នុងកុងទេ — តែវាស់ដោយសុខភាព និងស្នាមញញឹមរបស់កូន!",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=1625, foot_y=912, scale=0.98, role="mom",
                    default_pose="warm_wave",
                    poses_by_slot={0: "phone_call", 1: "hold_heart", 2: "warm_wave"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-STEP BALANCE MATRIX ─────────
    if key == "yt_care_matrix":
        return HomeScene(
            key=key,
            kicker="CHAPTER 05 • 3 BALANCE HABITS",
            headline_km="វិធី ៣ យ៉ាងឲ្យទម្ងន់ស្រាលជាងមុន៖ ស្រឡាញ់ផ្ទះ + មើលថែខ្លួនឯង",
            subtitle_km="ទាល់តែកូនរឹងមាំ មានសុខភាពល្អ និងមានប្រាក់បម្រុង ទើបអាចមើលថែគ្រួសារបានយូរអង្វែង",
            accent_rgb=HOME_EMERALD,
            care_widget=FiveCallsMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="HABIT #1 • VOICE", metric="5 MIN/WK",
                    title_km="តេនិយាយលេងរាល់សប្តាហ៍",
                    body_km="កុំផ្ញើតែលុយស្ងាត់ៗ — សំឡេងកូនគឺជាថ្នាំបំប៉នចិត្តម៉ែ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=DUSK_ROSE,
                    tag="HABIT #2 • HONESTY", metric="OPEN UP",
                    title_km="ចែករំលែកដោយបើកចិត្ត",
                    body_km="ប្រាប់ម៉ែតាមសម្រួលពេលហត់ ដើម្បីឲ្យបេះដូងជិតគ្នា!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="HABIT #3 • HEALTH", metric="CARE YOU",
                    title_km="មើលថែសុខភាពខ្លួនឯង",
                    body_km="ហូបឆ្អែត គេងលក់ សន្សំបម្រុង = ការពារគ្រួសាររយៈពេលវែង!",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="កូនប្រុស", x=1650, foot_y=912, scale=0.95, role="son",
                    default_pose="hold_heart",
                    poses_by_slot={0: "phone_call", 1: "explain_calm", 2: "celebrate_home"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — PROUD OF YOUR JOURNEY ─────────
    if key == "yt_seasons_of_gratitude":
        return HomeScene(
            key=key,
            kicker="CHAPTER 06 • YOU ARE STRONG",
            headline_km="អ្នកកំពុងធ្វើបានល្អណាស់ហើយ — ក្តីក្លាហានអ្នកមិនអត់ប្រយោជន៍ទេ!",
            subtitle_km="ម៉ែ៖ «មិនយូរទេ ញើសឈាមកូននឹងប្រែជាផ្លែផ្កា... ម៉ែមានមោទនភាពចំពោះកូនគ្រប់ដង្ហើម!»",
            accent_rgb=LANTERN_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=CITY_SLATE,
                    tag="TO EVERY WORKER • ផ្ញើជូនអ្នកតស៊ូ", metric="BRAVE",
                    title_km="ទោះកំពុងមើលពីបន្ទប់ជួលតូចមួយ",
                    body_km="• គ្រប់ជំហានដែលអ្នកដើរដោយកម្លាំងខ្លួនឯង\n• គ្រប់យប់ដែលអ្នកជូតទឹកភ្នែកហើយក្រោកតស៊ូ\n• សុទ្ធតែជាភស្តុតាងថាអ្នករឹងមាំអស្ចារ្យ!",
                    bar_ratio=0.82,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=LANTERN_GOLD,
                    tag="MOM'S PRIDE • មោទនភាពរបស់ម៉ែ", metric="PROUD",
                    title_km="ញើសឈាមកូននឹងប្រែជាផ្លែផ្កា",
                    body_km="• កុំបាក់ទឹកចិត្តបើថ្ងៃនេះនៅមិនទាន់ដល់គោលដៅ\n• ម៉ែប៉ាតែងអធិស្ឋានឲ្យកូនសុខសប្បាយជានិច្ច\n• មានមោទនភាពចំពោះកូនគ្រប់ដង្ហើម!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=HOME_EMERALD,
                    tag="TONIGHT'S MESSAGE • សារយប់នេះ", metric="CALL NOW",
                    title_km="យប់នេះ កុំភ្លេចផ្ញើសារ ឬ តេប្រាប់ម៉ែប៉ាថា «កូនស្រឡាញ់ម៉ែប៉ា & នឹកអ្នកផ្ទះណាស់!»",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=1625, foot_y=912, scale=0.98, role="mom",
                    default_pose="warm_wave",
                    poses_by_slot={0: "hold_heart", 1: "warm_wave", 2: "celebrate_home"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: SEASON 1 FINALE — 5 PROMISES & SEASON 2 TEASER ─────────
    if key == "yt_five_promises_finale":
        return HomeScene(
            key=key,
            kicker="SEASON 1 FINALE • 5 PROMISES & THANK YOU",
            headline_km="ពាក្យសន្យាទាំង ៥ ជូនផ្ទះ & អរគុណសម្រាប់ Season 1 ទាំង ១០ ភាគ!",
            subtitle_km="Pause & Screenshot រក្សាទុក • ចុច Subscribe រង់ចាំជួបគ្នាក្នុង Season 2!",
            accent_rgb=LANTERN_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=LANTERN_GOLD,
                    tag="PROMISES 1 – 3 • STAY STRONG", metric="1 • 2 • 3",
                    title_km="៣ ពាក្យសន្យាដើម្បីម៉ែប៉ា & ខ្លួនឯង",
                    body_km="១. តេទៅផ្ទះលេងរាល់សប្តាហ៍ (5 នាទី)\n២. មើលថែសុខភាព ហូបឆ្អែត គេងលក់\n៣. សន្សំប្រាក់បម្រុងការពារអនាគត",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=HOME_EMERALD,
                    tag="PROMISES 4 – 5 • STAY CLOSE", metric="4 • 5",
                    title_km="២ ពាក្យសន្យារក្សាក្តីកក់ក្តៅ",
                    body_km="៤. កុំខ្លាចប្រាប់អ្នកផ្ទះពេលកូនហត់នឿយ\n៥. ត្រឡប់មកឱបម៉ែប៉ាពេលមានឱកាស\n→ ផ្ទះតែងចាំកូនដោយក្តីស្រឡាញ់!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=DUSK_ROSE,
                    tag="THANK YOU FOR SEASON 1 • SEASON 2 NEXT", metric="SEE YOU S2",
                    title_km="អរគុណដែលរួមដំណើរជាមួយគ្នាពេញ Season 1 ទាំង ១០ ភាគ!",
                    body_km="Comment ផ្ញើសារ ១ ឃ្លាជូនអ្នកផ្ទះខាងក្រោម & Subscribe រង់ចាំជួបគ្នាក្នុង Season 2!",
                ),
            ],
            stickmen=[
                HomeStickman(
                    name="អ្នកម៉ែ", x=1532, foot_y=912, scale=0.88, role="mom",
                    default_pose="celebrate_home",
                    poses_by_slot={0: "point_left", 1: "hold_heart", 2: "celebrate_home"},
                    facing=-1,
                ),
                HomeStickman(
                    name="កូនប្រុស", x=1684, foot_y=912, scale=0.88, role="son",
                    default_pose="celebrate_home",
                    poses_by_slot={0: "phone_call", 1: "hold_heart", 2: "celebrate_home"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 10 scene key: {key}")

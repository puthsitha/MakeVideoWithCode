"""
Personal YouTube Season 2 — Topic 20 (FINALE): All 9 Golden-Hour Editorial Documentary Studio Scenes
Topic: អាយុ ២០–៣០ ឆ្នាំ៖ រឿង ៥ យ៉ាងដែលមនុស្សស្ដាយក្រោយបំផុត!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_golden_hour import (
    CYPRESS_EMERALD,
    DOC_BURGUNDY,
    MIDNIGHT_NAVY,
    SUNSET_GOLD,
    DecadeCompoundTimelineWidget,
    DocStickman,
    EditorialCard,
    FiveDecisionsMatrixWidget,
    FlowArrow,
    GoldenScene,
    RegretVsPrideCurveWidget,
)


def build_topic20_scene(key: str) -> GoldenScene:
    if key == "yt_cold_open_20s":
        return GoldenScene(
            key=key,
            kicker="SEASON 2 FINALE • EPISODE 20",
            headline_km="អាយុ 20 គិតថាពេលវែង — ដឹងខ្លួនអាយុ 30 ស្តាយ?",
            subtitle_km="ជីវិតនៅអាយុ 30 ឆ្នាំ គឺជាផលបូកនៃការសម្រេចចិត្តតូចៗក្នុងវ័យ 20!",
            accent_rgb=SUNSET_GOLD,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=DOC_BURGUNDY,
                    tag="AGE 20 ILLUSION", metric="10 YRS",
                    title_km="ពេលវេលាកន្លងលឿនណាស់!",
                    body_km="អាយុ 20 គិតថាពេលនៅសល់ច្រើន — ដឹងខ្លួនអាយុ 30 សួរថា 10 ឆ្នាំមុនខ្ញុំធ្វើអ្វី?",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=MIDNIGHT_NAVY,
                    tag="COMPOUND TRUTH", metric="DAILY",
                    title_km="ផលបូកនៃទម្លាប់រាល់ថ្ងៃ",
                    body_km="អាយុ 30 មិនមែនកើតឡើងដោយចៃដន្យទេ — វាជាលទ្ធផលនៃជម្រើសក្នុងវ័យ 20!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=CYPRESS_EMERALD,
                    tag="HOPE • មិនទាន់យឺតពេល", metric="START NOW",
                    title_km="មិនថាថ្ងៃនេះអ្នកអាយុ 20 ឬ 28 — វាមិនទាន់យឺតពេលកែប្រែឡើយ!",
                    body_km="រាល់ការសម្រេចចិត្តឆ្លាតវៃថ្ងៃនេះ នឹងផ្តល់សេរីភាពជូនអ្នកក្នុង 5 ទៅ 10 ឆ្នាំខាងមុខ!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=SUNSET_GOLD)],
            stickmen=[
                DocStickman(
                    name="វិសាល", x=290, foot_y=912, scale=1.08, role="visal",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_right"},
                ),
                DocStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return GoldenScene(
            key=key,
            kicker="SEASON 2 FINALE • EPISODE 20 • LEGACY",
            headline_km="អាយុ ២០–៣០ ឆ្នាំ៖ រឿង ៥ យ៉ាងដែលមនុស្សស្ដាយក្រោយបំផុត!",
            subtitle_km="ខ្សែពេលវេលា 10 ឆ្នាំ • ក្រាហ្វការរីកចម្រើន • ៥ ជម្រើសប្តូរអនាគត",
            accent_rgb=SUNSET_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=SUNSET_GOLD,
                    tag="DECISIONS THAT SHAPE YOUR 30s", metric="5 LESSONS",
                    title_km="ការសម្រេចចិត្ត ៥ យ៉ាងដែលកំណត់អនាគត ១០ ឆ្នាំ!",
                    body_km="ស្ដាប់មេរៀនទាំង ៥ នេះ ដើម្បីកុំឲ្យអាយុ 30 ត្រូវស្តាយក្រោយរឿងដែលអាចកែប្រែបានថ្ងៃនេះ!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=CYPRESS_EMERALD,
                    tag="SEASON 2 FINALE • ROADMAP", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគបញ្ចប់នេះ៖",
                    body_km="១. ខ្សែពេលវេលា 10 ឆ្នាំ  •  ២. ក្រាហ្វ 1%/ថ្ងៃ  •  ៣. តារាងប្តូរទម្លាប់ 3 ចំណុច",
                ),
            ],
            stickmen=[
                DocStickman(name="វិសាល", x=1450, foot_y=912, scale=1.08, role="visal", default_pose="confident_up", facing=-1),
                DocStickman(name="នារី", x=1670, foot_y=912, scale=1.08, role="neary", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_decade_timeline":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 01 • 10-YEAR TIMELINE",
            headline_km="ខ្សែពេលវេលា ១០ ឆ្នាំ៖ ដាំគ្រាប់ពូជ → កសាង → ប្រមូលផល!",
            subtitle_km="រាល់ដំណាក់កាលមានអាទិភាពផ្សេងគ្នា — ដើរត្រូវជំហាន អនាគតនឹងភ្លឺស្វាង",
            accent_rgb=SUNSET_GOLD,
            timeline_widget=DecadeCompoundTimelineWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=SUNSET_GOLD,
                    tag="AGE 22–25 • SEED", metric="LEARN",
                    title_km="ដាំគ្រាប់ពូជជំនាញ",
                    body_km="រៀនជំនាញស្នូល & កុំខ្លាចខុស!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=MIDNIGHT_NAVY,
                    tag="AGE 25–30 • BUILD", metric="SAVE",
                    title_km="កសាងគ្រឹះលុយ & មិត្ត",
                    body_km="មូលនិធិបម្រុង & មនុស្សល្អៗ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=CYPRESS_EMERALD,
                    tag="AGE 30–35 • HARVEST", metric="FREE",
                    title_km="ប្រមូលផល & សេរីភាព",
                    body_km="ជម្រើស & ភាពស្ងប់ចិត្តពិត!",
                ),
            ],
            stickmen=[
                DocStickman(
                    name="វិសាល", x=1650, foot_y=912, scale=1.06, role="visal",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_regrets_one_three":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 02 • REGRETS 1 TO 3",
            headline_km="ការស្ដាយក្រោយ ៣ យ៉ាងដំបូង ដែលមនុស្សវ័យ 30+ តែងរំលឹក!",
            subtitle_km="ស្ដាប់មេរៀនទាំង ៣ នេះ ដើម្បីចៀសវាងកំហុសថ្លៃបំផុតក្នុងវ័យ 20",
            accent_rgb=DOC_BURGUNDY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=DOC_BURGUNDY,
                    tag="REGRET #1 • SKILLS", metric="INVEST",
                    title_km="១. មិនបានវិនិយោគលើជំនាញខ្លួនឯង",
                    body_km="ទិញទូរស័ព្ទថ្មីគ្រប់ឆ្នាំ តែមិនហ៊ានចំណាយរៀនជំនាញដែលបង្កើនប្រាក់ខែ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=MIDNIGHT_NAVY,
                    tag="REGRET #2 • SAVINGS", metric="BUFFER",
                    title_km="២. មិនបានសន្សំលុយឲ្យបានឆាប់",
                    body_km="បើកប្រាក់ខែចាយអស់ ដល់ពេលមានឱកាសធំ ឬបញ្ហាបន្ទាន់ គ្មានលុយទប់ទល់!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="REGRET #3 • HEALTH", metric="PRICELESS",
                    title_km="៣. បំផ្លាញសុខភាពដើម្បីលុយ!",
                    body_km="គេងយប់ជ្រៅ មិនហាត់ប្រាណ — អាយុ 35 យកលុយទាំងអស់ទៅជួសជុលសុខភាព!",
                    bar_ratio=0.92,
                ),
            ],
            stickmen=[
                DocStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_compound_curve":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 03 • 10-YEAR CURVE",
            headline_km="ក្រាហ្វ ១០ ឆ្នាំ៖ រស់តាមយថាកម្ម vs ទម្លាប់ល្អ 1% រាល់ថ្ងៃ!",
            subtitle_km="គម្លាតជីវិតរវាងមនុស្ស ២ នាក់ មិនមែនកើតក្នុងមួយយប់ទេ — តែកើតពី 10 ឆ្នាំ!",
            accent_rgb=CYPRESS_EMERALD,
            curve_widget=RegretVsPrideCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=DOC_BURGUNDY,
                    tag="AUTOPILOT", metric="STUCK",
                    title_km="អាយុ 30 ជីវិតនៅដដែល",
                    body_km="មិនរៀន មិនសន្សំ → គ្មានជម្រើស!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=CYPRESS_EMERALD,
                    tag="1% DAILY", metric="COMPOUND",
                    title_km="ក្រោយ 5 ឆ្នាំកោងឡើងខ្ពស់",
                    body_km="លទ្ធផលកើនគុណនឹងដប់!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="REAL GAP", metric="10 YEARS",
                    title_km="គម្លាតកើតពីជម្រើសតូចៗ",
                    body_km="រាល់ថ្ងៃរយៈពេល 10 ឆ្នាំ!",
                ),
            ],
            stickmen=[
                DocStickman(
                    name="វិសាល", x=1650, foot_y=912, scale=1.06, role="visal",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_regrets_four_five":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 04 • REGRETS 4 & 5",
            headline_km="ការស្ដាយក្រោយទី ៤ & ទី ៥៖ មនុស្សខុស & ភាពភ័យខ្លាច!",
            subtitle_km="មនុស្សតែងស្ដាយរឿងមិនហ៊ានធ្វើ ច្រើនជាងរឿងសាកល្បងហើយបរាជ័យ",
            accent_rgb=MIDNIGHT_NAVY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=DOC_BURGUNDY,
                    tag="REGRET #4 • WRONG CIRCLE", metric="ENERGY",
                    title_km="៤. ចំណាយពេលជាមួយមនុស្សខុស",
                    bullets_km=[
                        "• មនុស្សនាំដើរចាយលុយឥតប្រយោជន៍",
                        "• និយាយដើមគេ & បំបាក់ទឹកចិត្ត",
                        "• ទាញអនាគតអ្នកឲ្យថយក្រោយ!",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=MIDNIGHT_NAVY,
                    tag="REGRET #5 • FEAR", metric="GO BOLD",
                    title_km="៥. ខ្លាចគេនិយាយដើម មិនហ៊ានធ្វើ",
                    bullets_km=[
                        "• គ្មានអ្នកណាចាំកំហុសអ្នកយូរទេ",
                        "• មនុស្សគ្រប់គ្នារវល់តែរឿងខ្លួនឯង",
                        "• កុំបណ្តោយឲ្យការភ័យឈ្នះក្តីសុបិន!",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="GOLDEN TRUTH • សាកល្បង & រៀន", metric="COURAGE",
                    title_km="មនុស្សតែងស្ដាយរឿងមិនហ៊ានធ្វើ ច្រើនជាងរឿងសាកហើយខុស!",
                    body_km="បរាជ័យនៅអាយុ 25 គឺជាមេរៀនដ៏មានតម្លៃ — មិនមែនជាទីបញ្ចប់នៃជីវិតអ្នកឡើយ!",
                ),
            ],
            stickmen=[
                DocStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_decisions_matrix":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 05 • 3 KEY SHIFTS",
            headline_km="តារាងប្តូរទម្លាប់ ៣ ចំណុច ដើម្បីអនាគតភ្លឺស្វាង!",
            subtitle_km="ផ្លាស់ប្តូរទិសដៅតូចៗចាប់ពីថ្ងៃនេះ ដើម្បីកសាងជីវិតដែលអ្នកចង់បាន",
            accent_rgb=CYPRESS_EMERALD,
            matrix_widget=FiveDecisionsMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=SUNSET_GOLD,
                    tag="SHIFT #1 • SKILL", metric="ROI",
                    title_km="វិនិយោគលើជំនាញ",
                    body_km="ជំនាញរកលុយជូនអ្នកពេញមួយជីវិត!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=MIDNIGHT_NAVY,
                    tag="SHIFT #2 • HEALTH", metric="30 MIN",
                    title_km="ហាត់ប្រាណ 30 នាទី/ថ្ងៃ",
                    body_km="ខួរក្បាលភ្លឺ & កម្លាំងរឹងមាំយូរ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=CYPRESS_EMERALD,
                    tag="SHIFT #3 • CIRCLE", metric="5 FRIENDS",
                    title_km="ជ្រើសមិត្តនាំរីកចម្រើន",
                    body_km="មិត្តល្អជួយលើកអនាគតអ្នក!",
                ),
            ],
            stickmen=[
                DocStickman(
                    name="វិសាល", x=1650, foot_y=912, scale=1.06, role="visal",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_letter_to_30s":
        return GoldenScene(
            key=key,
            kicker="CHAPTER 06 • NOTE TO FUTURE SELF",
            headline_km="សំបុត្រទៅកាន់ខ្លួនឯងនៅអាយុ ៣០ ឆ្នាំ!",
            subtitle_km="ពេលវេលាល្អបំផុតដើម្បីចាប់ផ្តើមគឺ 5 ឆ្នាំមុន — ទី 2 គឺថ្ងៃនេះភ្លាម",
            accent_rgb=SUNSET_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=SUNSET_GOLD,
                    tag="5 YEARS FROM NOW • THANK YOU", metric="FUTURE ME",
                    title_km="ខ្លួនអ្នកនឹងអរគុណអ្នកថ្ងៃនេះ៖",
                    bullets_km=[
                        "• អរគុណដែលហ៊ានចាប់ផ្តើមសន្សំ",
                        "• អរគុណដែលខំរៀនជំនាញថ្មីៗ",
                        "• អរគុណដែលមិនបោះបង់ក្តីសុបិន!",
                    ],
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=CYPRESS_EMERALD,
                    tag="PRIDE OF FAMILY • គ្រួសារ", metric="PROUD",
                    title_km="ក្តីមោទនភាពរបស់ម៉ែប៉ា៖",
                    bullets_km=[
                        "• ឃើញអ្នកឈររឹងមាំលើជើងខ្លួនឯង",
                        "• មានសុខភាពល្អ & ក្តីស្ងប់ចិត្ត",
                        "• ជួយគ្រួសារបានដោយគ្មានបំណុល!",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=MIDNIGHT_NAVY,
                    tag="FINAL QUOTE • ចាប់ផ្តើម", metric="TODAY",
                    title_km="ពេលវេលាល្អបំផុតដើម្បីចាប់ផ្តើមគឺ ៥ ឆ្នាំមុន — ពេលល្អទី ២ គឺថ្ងៃនេះភ្លាម!",
                ),
            ],
            stickmen=[
                DocStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "think_chin", 2: "confident_up"},
                ),
            ],
        )

    # yt_season2_finale_outro
    return GoldenScene(
        key=key,
        kicker="SEASON 2 FINALE • THANK YOU",
        headline_km="សង្ខេបរឿង ៥ យ៉ាងវ័យ ២០–៣០ — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានរួមដំណើរជាមួយ Season 2 ទាំង 10 ភាគពេញ!",
        accent_rgb=SUNSET_GOLD,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=MIDNIGHT_NAVY,
                tag="DECISIONS 1 – 3 • CORE", metric="1 • 2 • 3",
                title_km="៣ គ្រឹះធំនៃជីវិត",
                bullets_km=[
                    "១. វិនិយោគលើជំនាញខ្លួនឯង",
                    "២. សន្សំ & កសាងមូលនិធិបម្រុង",
                    "៣. ថែសុខភាពឲ្យល្អរាល់ថ្ងៃ",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=CYPRESS_EMERALD,
                tag="DECISIONS 4 – 5 • BOLD", metric="4 • 5",
                title_km="២ កម្លាំងរុញអនាគត",
                bullets_km=[
                    "៤. ជ្រើសរើសមិត្តពិតជុំវិញខ្លួន",
                    "៥. ហ៊ានចាប់ផ្តើម កុំខ្លាចគេនិយាយ",
                    "→ 10 ឆ្នាំខាងមុខ នឹងភ្លឺស្វាង!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=SUNSET_GOLD,
                tag="SEASON 2 COMPLETE • #11–#20", metric="THANK YOU",
                title_km="អរគុណដែលបានតាមដាន Season 2 ទាំង ១០ ភាគ! ជួបគ្នារដូវកាលក្រោយ!",
                body_km="Comment ប្រាប់ថាចំណុចណាអ្នកចង់ចាប់ផ្តើមមុនគេ? Like & Subscribe សម្រាប់រដូវកាលថ្មី!",
            ),
        ],
        stickmen=[
            DocStickman(name="វិសាល", x=1555, foot_y=912, scale=1.02, role="visal", default_pose="confident_up", facing=-1),
            DocStickman(name="នារី", x=1705, foot_y=912, scale=1.02, role="neary", default_pose="confident_up", facing=-1),
        ],
    )

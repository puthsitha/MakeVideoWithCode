"""
Personal YouTube Season 2 — Topic 16: All 9 Warm Apricot-Ivory & Burgundy Editorial Scenes
Topic: ជ្រើសរើសដៃគូជីវិត៖ សញ្ញា ៥ យ៉ាងដែលត្រូវមើលមុនរៀបការ!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_apricot_studio import (
    APRICOT_GOLD,
    BURGUNDY,
    DUSTY_PLUM,
    SAGE_OLIVE,
    ApricotScene,
    CompatibilityRadarWidget,
    CoupleStickman,
    EditorialCard,
    FlowArrow,
    GreenFlagMatrixWidget,
    MarriageTrustCurveWidget,
)


def build_topic16_scene(key: str) -> ApricotScene:
    if key == "yt_cold_open_marriage":
        return ApricotScene(
            key=key,
            kicker="RELATIONSHIP STUDIO • EPISODE 16",
            headline_km="មុនរៀបការ មើលតែភាពផ្អែមល្ហែម... តែក្រោយរៀបការ?",
            subtitle_km="អាពាហ៍ពិពាហ៍ដែលរឹងមាំ មិនមែនគ្មានជម្លោះទេ — តែកើតពី «សញ្ញាបៃតង 5 យ៉ាង»!",
            accent_rgb=BURGUNDY,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=APRICOT_GOLD,
                    tag="BEFORE WEDDING", metric="ROMANCE",
                    title_km="ភាពផ្អែមល្ហែម & ដើរលេង",
                    body_km="មុនរៀបការ មនុស្សជាច្រើនមើលតែរូបភាពស្អាតៗ & ភាពរ៉ូមែនទិក!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=BURGUNDY,
                    tag="REAL MARRIAGE", metric="DAILY LIFE",
                    title_km="លុយ • ជម្លោះ • គ្រួសារ",
                    body_km="ក្រោយរៀបការ ជីវិតពិតគឺការដោះស្រាយបញ្ហា & សម្ពាធរាល់ថ្ងៃ!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="CORE TRUTH • គ្រឹះអាពាហ៍ពិពាហ៍", metric="5 FLAGS",
                    title_km="ស្នេហារឹងមាំ កើតពី «សញ្ញាបៃតង ៥ យ៉ាង» មុនរៀបការ!",
                    body_km="មើលចរិតពិតពេលជួបសម្ពាធ មិនមែនមើលតែពេលគាត់សប្បាយចិត្តទេ!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=BURGUNDY)],
            stickmen=[
                CoupleStickman(
                    name="ពិសិដ្ឋ", x=290, foot_y=912, scale=1.08, role="piseth",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "explain_calm", 1: "think_chin", 2: "point_right"},
                ),
                CoupleStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "celebrate_love"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return ApricotScene(
            key=key,
            kicker="SEASON 2 • EPISODE 16 • RELATIONSHIPS",
            headline_km="ជ្រើសរើសដៃគូជីវិត៖ សញ្ញា ៥ យ៉ាងដែលត្រូវមើលមុនរៀបការ!",
            subtitle_km="រ៉ាដា 5 សសរ • ក្រាហ្វស្នេហា 10 ឆ្នាំ • សំណួរ 3 មុននិយាយពាក្យ «យល់ព្រម»",
            accent_rgb=SAGE_OLIVE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=BURGUNDY,
                    tag="5 GREEN FLAGS", metric="FOR LIFE",
                    title_km="រៀបការយឺតបន្តិចមិនអីទេ — តែកុំរៀបការខុសមនុស្ស!",
                    body_km="ដៃគូជីវិតល្អ នាំមកនូវក្តីស្ងប់ចិត្ត & ភាពរីកចម្រើនជាមួយគ្នាឆ្លងកាត់គ្រប់ព្យុះ!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=SAGE_OLIVE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ មុនសម្រេចចិត្តភ្ជាប់ពាក្យ៖",
                    body_km="១. រ៉ាដាភាពស៊ីសង្វាក់ 5 សសរ  •  ២. ក្រាហ្វ 10 ឆ្នាំ  •  ៣. សំណួរ 3 មុនរៀបការ",
                ),
            ],
            stickmen=[
                CoupleStickman(name="នារី", x=1450, foot_y=912, scale=1.08, role="neary", default_pose="celebrate_love", facing=-1),
                CoupleStickman(name="ពិសិដ្ឋ", x=1670, foot_y=912, scale=1.08, role="piseth", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_compat_radar":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 01 • 5-PILLAR RADAR",
            headline_km="រ៉ាដាភាពស៊ីសង្វាក់ ៥ សសរមុនរៀបការ!",
            subtitle_km="សសរទាំង ៥ នេះជាគ្រឹះពិតប្រាកដដែលរក្សាអាពាហ៍ពិពាហ៍ឲ្យនៅយូរអង្វែង",
            accent_rgb=SAGE_OLIVE,
            radar_widget=CompatibilityRadarWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=APRICOT_GOLD,
                    tag="PILLARS #1 – #2", metric="HONESTY",
                    title_km="ស្មោះត្រង់លុយ & គោរពពេលឈ្លោះ",
                    body_km="អត់លាក់បំណុល & មិនជេរប្រមាថ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=DUSTY_PLUM,
                    tag="PILLARS #3 – #4", metric="RESPECT",
                    title_km="ទទួលខុស & ព្រំដែនគ្រួសារ",
                    body_km="ហ៊ានសុំទោស & ការពារដៃគូ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="PILLAR #5 • FUTURE", metric="ALIGNED",
                    title_km="គោលដៅជីវិតស្របគ្នា",
                    body_km="ដើរទៅទិសដៅតែមួយ ឆ្លងគ្រប់ព្យុះ!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_love"},
                ),
            ],
        )

    if key == "yt_three_stress_tests":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 02 • 3 STRESS TESTS",
            headline_km="កុំមើលគាត់ពេលសប្បាយ — មើលពេលជួបសម្ពាធ ៣ យ៉ាងនេះ!",
            subtitle_km="ធម្មជាតិពិតរបស់មនុស្ស លេចចេញច្បាស់បំផុតពេលខឹង ពេលអស់លុយ & ពេលតានតឹង",
            accent_rgb=BURGUNDY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=BURGUNDY,
                    tag="TEST #1 • ANGER", metric="SELF-CONTROL",
                    title_km="១. មើលរបៀបគាត់ប្រតិកម្ម «ពេលខឹងខ្លាំង»",
                    body_km="តើគាត់បោករបស់ ស្ងាត់ឈឹង ឬអង្គុយនិយាយរកដំណោះស្រាយដោយសុភាព?",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=APRICOT_GOLD,
                    tag="TEST #2 • MONEY CRISIS", metric="PARTNER",
                    title_km="២. មើលពេលគាត់ជួប «វិបត្តិលុយកាក់»",
                    body_km="តើគាត់សហការទទួលខុសត្រូវរួមគ្នា ឬរកលេសបន្ទោសអ្នក?",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="TEST #3 • KINDNESS", metric="CHARACTER",
                    title_km="៣. មើលរបៀបគាត់គោរព «អ្នករត់តុ & មាតាបិតា»",
                    body_km="នោះជាកញ្ចក់ឆ្លុះបញ្ចាំងរបៀបគាត់ប្រព្រឹត្តចំពោះអ្នកក្រោយរៀបការ!",
                    bar_ratio=0.90,
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ពិសិដ្ឋ", x=1635, foot_y=912, scale=1.08, role="piseth",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_marriage_curve":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 03 • 10-YEAR CURVE",
            headline_km="ស្នេហា ១០ ឆ្នាំ៖ ផ្អែមល្ហែមតែម្យ៉ាង vs សញ្ញាបៃតង ៥!",
            subtitle_km="ស្នេហាពិតនាំមកនូវ «ក្តីស្ងប់ចិត្ត» — មិនមែននាំមកនូវភាពភ័យខ្លាចទេ!",
            accent_rgb=SAGE_OLIVE,
            curve_widget=MarriageTrustCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=BURGUNDY,
                    tag="CHEMISTRY ONLY", metric="FADES",
                    title_km="ឆ្នាំទី 1 ខ្ពស់ → ឆ្នាំទី 3+ ធ្លាក់",
                    body_km="ពេលជួបសម្ពាធ ក្តីស្រឡាញ់ចុះថយលឿន!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=SAGE_OLIVE,
                    tag="5 GREEN FLAGS", metric="GROWS",
                    title_km="កាន់តែនៅយូរ កាន់តែរឹងមាំ!",
                    body_km="ទំនុកចិត្ត & ក្តីសុខកើនឡើងរាល់ឆ្នាំ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=APRICOT_GOLD,
                    tag="TRUE LOVE", metric="PEACE",
                    title_km="ក្តីស្ងប់ចិត្ត គឺជាស្នេហាពិត",
                    body_km="មិនភ័យខ្លាច • អាចទុកចិត្តបាន 100%!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_love"},
                ),
            ],
        )

    if key == "yt_green_vs_red":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 04 • GREEN VS RED FLAGS",
            headline_km="សញ្ញាបៃតង vs សញ្ញាក្រហម ដែលហាមព្រងើយកន្តើយ!",
            subtitle_km="រៀបការយឺតបន្តិចមិនអីទេ — តែកុំរៀបការខុសមនុស្ស!",
            accent_rgb=DUSTY_PLUM,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=SAGE_OLIVE,
                    tag="GREEN FLAGS • សញ្ញាបៃតង", metric="SAFE",
                    title_km="សញ្ញាថាគាត់ជាដៃគូល្អ៖",
                    bullets_km=[
                        "• អាចធ្វើជាខ្លួនឯងបានពេញលេញ",
                        "• ហ៊ាននិយាយរឿងលុយត្រង់ៗ",
                        "• ស្តាប់អ្នកដោយគ្មានការវាយតម្លៃ",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=BURGUNDY,
                    tag="RED FLAGS • សញ្ញាក្រហម", metric="STOP!",
                    title_km="សញ្ញាដែលត្រូវប្រុងប្រយ័ត្ន៖",
                    bullets_km=[
                        "• លាក់បំណុល & មិនស្មោះត្រង់",
                        "• គ្រប់គ្រងមិត្តភក្តិ & ជីវិតអ្នក",
                        "• គំរាមបែកគ្នារាល់ពេលឈ្លោះ",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=APRICOT_GOLD,
                    tag="WISDOM • មេរៀនជីវិត", metric="NO RUSH",
                    title_km="រៀបការយឺតបន្តិចមិនអីទេ — តែកុំរៀបការខុសមនុស្ស!",
                    body_km="ព្រោះការរស់នៅជាមួយមនុស្សខុស ឯកា និងឈឺចាប់ជាងការនៅម្នាក់ឯងទៅទៀត!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "think_chin", 2: "celebrate_love"},
                ),
            ],
        )

    if key == "yt_green_flag_matrix":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 05 • ACTION MATRIX",
            headline_km="តារាងត្រៀមខ្លួន ៣ យ៉ាង មុនភ្ជាប់ពាក្យ & រៀបការ!",
            subtitle_km="ប្តូរពី «ទ្រាំមើល» មកជា «និយាយត្រង់ & កសាងក្រុមតែមួយ»",
            accent_rgb=SAGE_OLIVE,
            matrix_widget=GreenFlagMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=APRICOT_GOLD,
                    tag="ACTION #1 • MONEY", metric="OPEN BOOK",
                    title_km="បើកបង្ហាញរឿងលុយច្បាស់",
                    body_km="បំណុល • ជួយគ្រួសារ • សន្សំរួម!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=DUSTY_PLUM,
                    tag="ACTION #2 • REPAIR", metric="NO EGO",
                    title_km="ជួសជុលក្រោយឈ្លោះគ្នា",
                    body_km="ស្តាប់ & សុំទោសដោយស្មោះ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="ACTION #3 • TEAM", metric="TOGETHER",
                    title_km="ដោះស្រាយបញ្ហាជាក្រុម",
                    body_km="កុំទុកដៃគូប្រយុទ្ធតែម្នាក់ឯង!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_love"},
                ),
            ],
        )

    if key == "yt_three_questions":
        return ApricotScene(
            key=key,
            kicker="CHAPTER 06 • 3 FINAL QUESTIONS",
            headline_km="សំណួរ ៣ ដែលត្រូវសួរខ្លួនឯង មុននិយាយពាក្យ «យល់ព្រម»!",
            subtitle_km="ឆ្លើយដោយស្មោះត្រង់បំផុត ដើម្បីអនាគតខ្លួនឯង & កូនៗ",
            accent_rgb=APRICOT_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=SAGE_OLIVE,
                    tag="QUESTION #1 • SAFETY", metric="SAFE?",
                    title_km="តើខ្ញុំមានអារម្មណ៍សុវត្ថិភាព?",
                    bullets_km=[
                        "• ហ៊ានបង្ហាញទុក្ខលំបាកនៅមុខគាត់?",
                        "• មិនខ្លាចត្រូវស្តីបន្ទោសពេលយំ?",
                        "• ផ្ទះ = ទីជម្រកកក់ក្តៅ!",
                    ],
                    bar_ratio=0.80,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=DUSTY_PLUM,
                    tag="QUESTION #2 • GROWTH", metric="BETTER?",
                    title_km="តើខ្ញុំរីកចម្រើនជាងមុន?",
                    bullets_km=[
                        "• គាត់លើកទឹកចិត្តក្តីសុបិនអ្នក?",
                        "• អ្នកក្លាយជាមនុស្សល្អជាងមុន?",
                        "• រីកចម្រើនទាំង ២ នាក់!",
                    ],
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=BURGUNDY,
                    tag="QUESTION #3 • FUTURE KIDS", metric="PROUD?",
                    title_km="ប្រសិនបើកូនខ្ញុំថ្ងៃអនាគត មានចរិតដូចគាត់បេះបិទ — តើខ្ញុំមានមោទនភាពអត់?",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_love"},
                ),
            ],
        )

    # yt_five_marriage_rules_outro
    return ApricotScene(
        key=key,
        kicker="CHAPTER 07 • 5 GREEN FLAGS & OUTRO",
        headline_km="សញ្ញាបៃតង ៥ យ៉ាងមុនរៀបការ — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្ត និងចែករំលែកទៅកាន់មិត្តភក្តិដែលកំពុងមានស្នេហា",
        accent_rgb=SAGE_OLIVE,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=BURGUNDY,
                tag="FLAGS 1 – 3 • CORE", metric="1 • 2 • 3",
                title_km="៣ សញ្ញាបៃតងគ្រឹះ",
                bullets_km=[
                    "១. ស្មោះត្រង់រឿងលុយកាក់ & បំណុល",
                    "២. ឈ្លោះគ្នាដោយគោរព & ស្តាប់",
                    "៣. ហ៊ានទទួលខុស & សុំទោសស្មោះ",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=SAGE_OLIVE,
                tag="FLAGS 4 – 5 • FUTURE", metric="4 • 5",
                title_km="២ សញ្ញាបៃតងអនាគត",
                bullets_km=[
                    "៤. ព្រំដែនល្អជាមួយគ្រួសារទាំងសងខាង",
                    "៥. គោលដៅជីវិតស្របគ្នាជាក្រុម",
                    "→ ក្តីស្ងប់ចិត្ត & សុភមង្គលពិត!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=APRICOT_GOLD,
                tag="EPISODE 17 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៧៖ មូលនិធិបម្រុង ៦ ខែ — ហេតុអ្វីប្រាក់ខែ $1,000 ក៏នៅខ្លាចឈឺ?",
                body_km="Comment ប្រាប់ថាសញ្ញាបៃតងមួយណាសំខាន់ជាងគេសម្រាប់អ្នក? Subscribe តាមដានភាគបន្ទាប់!",
            ),
        ],
        stickmen=[
            CoupleStickman(name="នារី", x=1555, foot_y=912, scale=1.02, role="neary", default_pose="celebrate_love", facing=-1),
            CoupleStickman(name="ពិសិដ្ឋ", x=1705, foot_y=912, scale=1.02, role="piseth", default_pose="celebrate_love", facing=-1),
        ],
    )

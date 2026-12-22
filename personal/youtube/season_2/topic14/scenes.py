"""
Personal YouTube Season 2 — Topic 14: All 9 Architectural Cream & Forest-Green Blueprint Scenes
Topic: ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិត ១០ ឆ្នាំនៅកម្ពុជា!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_arch_blueprint import (
    BLUEPRINT_TEAL,
    BRASS_GOLD,
    BURNT_SIENNA,
    FOREST_GREEN,
    ArchScene,
    ArchStickman,
    EditorialCard,
    FlowArrow,
    ReadinessMatrixWidget,
    RentVsBuyMathWidget,
    TenYearEquityCurveWidget,
)


def build_topic14_scene(key: str) -> ArchScene:
    if key == "yt_cold_open_house":
        return ArchScene(
            key=key,
            kicker="BLUEPRINT AUDIT • EPISODE 14",
            headline_km="«ជួលផ្ទះគឺបោះលុយចោល»? ឬការពិតមិនមែនអញ្ចឹងទេ?",
            subtitle_km="គណនាលេខពិត ១០ ឆ្នាំនៅកម្ពុជា៖ ទិញបុរី $100K vs ជួលផ្ទះ $350/ខែ!",
            accent_rgb=BURNT_SIENNA,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=BURNT_SIENNA,
                    tag="COMMON MYTH", metric="RENT = WASTE?",
                    title_km="«ជួលផ្ទះបោះលុយចោល!»",
                    body_km="មនុស្សជាច្រើនគិតថា បង់រំលស់បុរី $740+/ខែ តែងតែចំណេញជាងជួលផ្ទះ!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=BRASS_GOLD,
                    tag="REALITY CHECK", metric="8% INTEREST",
                    title_km="ការប្រាក់ដំបូងស្មើថ្លៃជួល!",
                    body_km="ទិញ $100K ការប្រាក់ 8% — 10 ឆ្នាំដំបូង អ្នកបង់ការប្រាក់ស្ទើរស្មើថ្លៃជួល!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=FOREST_GREEN,
                    tag="CORE TRUTH • ការពិតដប់ឆ្នាំ", metric="FLEXIBILITY",
                    title_km="ជួលមិនមែនបោះលុយចោលទេ — តែជាការ «ទិញភាពបត់បែន»!",
                    body_km="បូកលេខពិតទាំងការប្រាក់ ជួសជុល សេវាបុរី & លុយវិនិយោគ ទើបដឹងចម្លើយពិត!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=BRASS_GOLD)],
            stickmen=[
                ArchStickman(
                    name="រ៉ាវី", x=290, foot_y=912, scale=1.08, role="ravy",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_right"},
                ),
                ArchStickman(
                    name="សេដ្ឋ", x=1635, foot_y=912, scale=1.08, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "celebrate_keys"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return ArchScene(
            key=key,
            kicker="SEASON 2 • EPISODE 14 • BIG DECISIONS",
            headline_km="ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន? គណនាលេខពិត ១០ ឆ្នាំ",
            subtitle_km="តារាងលេខ $100K • ក្រាហ្វទ្រព្យសកម្ម 10 ឆ្នាំ • ច្បាប់ 20 / 30 / 5 មុនចុះកុងត្រា",
            accent_rgb=FOREST_GREEN,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=BLUEPRINT_TEAL,
                    tag="RENT VS BUY MATH", metric="10 YEARS",
                    title_km="ការសម្រេចចិត្តហិរញ្ញវត្ថុធំបំផុតក្នុងវ័យ ២០–៣០ ឆ្នាំ",
                    body_km="កុំសម្រេចចិត្តព្រោះសម្ពាធសង្គម — ប្រើលេខពិត និងសុវត្ថិភាពគ្រួសារជាគោល!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=FOREST_GREEN,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 BLUEPRINTS",
                    title_km="ប្លង់មេទាំង ៣ ក្នុងវីដេអូនេះ៖",
                    body_km="១. តារាងលេខ $100K vs $350/ខែ  •  ២. ក្រាហ្វ 10 ឆ្នាំ  •  ៣. ច្បាប់ 20 / 30 / 5",
                ),
            ],
            stickmen=[
                ArchStickman(name="រ៉ាវី", x=1450, foot_y=912, scale=1.08, role="ravy", default_pose="explain_calm", facing=-1),
                ArchStickman(name="សេដ្ឋ", x=1670, foot_y=912, scale=1.08, role="seth", default_pose="celebrate_keys", facing=-1),
            ],
        )

    if key == "yt_rent_vs_buy_math":
        return ArchScene(
            key=key,
            kicker="CHAPTER 01 • 10-YEAR REAL MATH",
            headline_km="គណនាលេខពិត ១០ ឆ្នាំ៖ បុរី $100K vs ជួល $350/ខែ!",
            subtitle_km="ប្រៀបធៀបចំណាយជាក់ស្តែង ១០ ឆ្នាំ — កុំមើលតែតម្លៃដាក់លក់នៅលើផ្ទាំងប៉ាណូ!",
            accent_rgb=BRASS_GOLD,
            math_widget=RentVsBuyMathWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=FOREST_GREEN,
                    tag="BUY $100K • 20 YRS", metric="~$740/MO",
                    title_km="កក់ $20K + បង់ធនាគារ",
                    body_km="ខ្ចី $80K ការប្រាក់ ~8% រយៈពេល 20 ឆ្នាំ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=BURNT_SIENNA,
                    tag="HIDDEN TOTAL", metric="~$120K",
                    title_km="បូកចំណាយលាក់ខ្លួន",
                    body_km="ជួសជុល + សេវាបុរី + ការប្រាក់ 10 ឆ្នាំ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=BLUEPRINT_TEAL,
                    tag="RENT + INVEST", metric="$42K + CASH",
                    title_km="ជួល $350 + វិនិយោគ $400",
                    body_km="រក្សា $20K ដើម + លុយសល់រាល់ខែ!",
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_keys"},
                ),
            ],
        )

    if key == "yt_three_hidden_costs":
        return ArchScene(
            key=key,
            kicker="CHAPTER 02 • 3 HIDDEN COSTS",
            headline_km="ចំណាយលាក់ខ្លួន ៣ យ៉ាងពេលទិញផ្ទះលឿនពេក!",
            subtitle_km="បើអ្នកមិនទាន់ត្រៀមលុយបម្រុង ទាំង ៣ ចំណុចនេះអាចធ្វើឲ្យអ្នកតឹងណែនខ្លាំង",
            accent_rgb=BURNT_SIENNA,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=BURNT_SIENNA,
                    tag="COST #1 • INTEREST", metric="~70% EARLY",
                    title_km="១. ៥ ឆ្នាំដំបូង លុយបង់ភាគច្រើនកាត់តែ «ការប្រាក់»",
                    body_km="ដើមធនាគារកាត់តិចណាស់នៅឆ្នាំដំបូង — ទិញឆាប់លក់ឆាប់ងាយខាត!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=BRASS_GOLD,
                    tag="COST #2 • UPKEEP", metric="EXTRA 10–15%",
                    title_km="២. ដេគ័រ + ជួសជុល + សេវាបុរី + ពន្ធផ្ទេរ",
                    body_km="ចំណាយថែមម៉ាស៊ីនត្រជាក់ គ្រឿងសង្ហារឹម និងពន្ធផ្ទេរកម្មសិទ្ធិ!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=BLUEPRINT_TEAL,
                    tag="COST #3 • ILLIQUID", metric="LOCKED",
                    title_km="៣. លុយកប់ក្នុងផ្ទះ — ត្រូវការលុយបន្ទាន់លក់ពិបាក!",
                    body_km="បើត្រូវផ្លាស់ការងារ ឬមានរឿងបន្ទាន់ លក់ផ្ទះបន្ទាន់តែងតែខាតថ្លៃ!",
                    bar_ratio=0.88,
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="រ៉ាវី", x=1635, foot_y=912, scale=1.08, role="ravy",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_ten_year_curve":
        return ArchScene(
            key=key,
            kicker="CHAPTER 03 • 10-YEAR NET WORTH",
            headline_km="ទ្រព្យសកម្ម ១០ ឆ្នាំ៖ ទិញផ្ទះ vs ជួល + វិនិយោគ!",
            subtitle_km="អ្នកជួលផ្ទះឈ្នះលុះត្រាតែ «វិនិយោគលុយសល់» — បើចាយអស់ អ្នកទិញផ្ទះនៅតែឈ្នះ!",
            accent_rgb=FOREST_GREEN,
            curve_widget=TenYearEquityCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=FOREST_GREEN,
                    tag="BUYING EQUITY", metric="YEAR 5+",
                    title_km="3 ឆ្នាំដំបូងយឺត → ឆ្នាំទី 5 ឡើង",
                    body_km="ដើមធនាគារកាត់កាន់តែលឿន + តម្លៃផ្ទះកើន!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=BLUEPRINT_TEAL,
                    tag="RENT + INVEST", metric="~$95K+",
                    title_km="10 ឆ្នាំសល់សាច់ប្រាក់ខ្ពស់!",
                    body_km="បើវិនិយោគ $20K + $400/ខែ ជាប់លាប់!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=BRASS_GOLD,
                    tag="DECIDER", metric="DISCIPLINE",
                    title_km="វិន័យគឺជាអ្នកឈ្នះពិតប្រាកដ",
                    body_km="ជួលហើយចាយអស់ = ចាញ់ទាំង ២ ផ្លូវ!",
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_keys"},
                ),
            ],
        )

    if key == "yt_when_rent_vs_buy":
        return ArchScene(
            key=key,
            kicker="CHAPTER 04 • WHICH FITS YOU?",
            headline_km="តើអ្នកគួរ «ជួលសិន» ឬ «ទិញផ្ទះ» នៅឆ្នាំនេះ?",
            subtitle_km="ផ្ទះគឺជាកន្លែងរស់នៅមានសុភមង្គល — មិនមែនជាគុកបំណុលទេ!",
            accent_rgb=BLUEPRINT_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=BLUEPRINT_TEAL,
                    tag="RENT FIRST • ជួលសិន", metric="FLEXIBLE",
                    title_km="ជួលសិន ប្រសិនបើអ្នក៖",
                    bullets_km=[
                        "• មិនប្រាកដថានៅលើស 5 ឆ្នាំ",
                        "• លុយកក់មិនទាន់គ្រប់ 20%",
                        "• ចំណូលមិនទាន់នឹងនរ 100%",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=FOREST_GREEN,
                    tag="BUY READY • ទិញបាន", metric="STABLE",
                    title_km="ទិញបាន ប្រសិនបើអ្នក៖",
                    bullets_km=[
                        "• គ្រោងរស់នៅ 7+ ឆ្នាំឡើងទៅ",
                        "• មានកក់ 20% + បម្រុង 6 ខែ",
                        "• បង់ <= 30% នៃចំណូលគ្រួសារ",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=BRASS_GOLD,
                    tag="PEACE OF MIND • សុភមង្គល", metric="SLEEP WELL",
                    title_km="ផ្ទះល្អបំផុត គឺផ្ទះដែលមិនធ្វើឲ្យអ្នកដេកមិនលក់រាល់យប់!",
                    body_km="កុំប្រញាប់ទិញតាមគេ — ទិញពេលលុយ & ជីវិតអ្នករួចរាល់ពិតប្រាកដ!",
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="រ៉ាវី", x=1645, foot_y=912, scale=1.06, role="ravy",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_keys"},
                ),
            ],
        )

    if key == "yt_readiness_matrix":
        return ArchScene(
            key=key,
            kicker="CHAPTER 05 • 3 READINESS CHECKS",
            headline_km="តារាងត្រៀមខ្លួន ៣ ចំណុច មុនចុះហត្ថលេខាទិញផ្ទះ!",
            subtitle_km="ឆ្លងកាត់ទាំង ៣ ចំណុចនេះសិន ដើម្បីទិញផ្ទះដោយសុវត្ថិភាពហិរញ្ញវត្ថុ",
            accent_rgb=FOREST_GREEN,
            matrix_widget=ReadinessMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=BRASS_GOLD,
                    tag="CHECK #1 • BUFFER", metric="20% + 6M",
                    title_km="កក់ 20% + បម្រុង 6 ខែ",
                    body_km="កុំចាក់លុយទាំងអស់ចូលផ្ទះតែមួយ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=BLUEPRINT_TEAL,
                    tag="CHECK #2 • LOCATION", metric="5–7+ YRS",
                    title_km="ជិតការងារ & សាលាកូន",
                    body_km="ប្រាកដថានឹងរស់នៅយូរអង្វែង!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=FOREST_GREEN,
                    tag="CHECK #3 • RATIO", metric="<= 30%",
                    title_km="បង់កុំលើស 30% ចំណូល",
                    body_km="រក្សាសល់លុយសន្សំ & ជីវភាពស្រួល!",
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_keys"},
                ),
            ],
        )

    if key == "yt_smart_formula":
        return ArchScene(
            key=key,
            kicker="CHAPTER 06 • 20 / 30 / 5 RULE",
            headline_km="ឧទាហរណ៍ជាក់ស្តែង៖ ចំណូល $2,000/ខែ គួរបង់ផ្ទះប៉ុន្មាន?",
            subtitle_km="ប្រៀបធៀបយ៉ាងតិច ៣ ធនាគារ មុនចុះកុងត្រាខ្ចីលុយ!",
            accent_rgb=BRASS_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=FOREST_GREEN,
                    tag="SAFE CEILING • ចំណូល $2,000", metric="$600 / MO",
                    title_km="ឧទាហរណ៍ច្បាប់ 30%៖",
                    bullets_km=[
                        "• ចំណូលគ្រួសារសរុប៖ $2,000/ខែ",
                        "• បង់ផ្ទះអតិបរមា៖ $600/ខែ (30%)",
                        "• នៅសល់ $1,400 សម្រាប់រស់ & សន្សំ!",
                    ],
                    bar_ratio=0.30,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=BLUEPRINT_TEAL,
                    tag="BANK CHECK • សួរ 3 ធនាគារ", metric="3 QUOTES",
                    title_km="សំណួរ ៣ មុនចុះកុងត្រា៖",
                    bullets_km=[
                        "• អត្រាការប្រាក់ថេរប៉ុន្មានឆ្នាំ?",
                        "• ពិន័យបង់ផ្តាច់មុនកំណត់ប៉ុន្មាន%?",
                        "• ប្រៀបធៀបយ៉ាងតិច 3 ធនាគារ!",
                    ],
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=BRASS_GOLD,
                    tag="FINAL TAKEAWAY • ជម្រើសល្អបំផុត", metric="WIN-WIN",
                    title_km="មិនថាទិញ ឬ ជួល — ជម្រើសល្អបំផុតគឺ «សល់លុយសន្សំ + រស់នៅមានក្តីសុខ!»",
                ),
            ],
            stickmen=[
                ArchStickman(
                    name="រ៉ាវី", x=1645, foot_y=912, scale=1.06, role="ravy",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_keys"},
                ),
            ],
        )

    # yt_five_home_rules_outro
    return ArchScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច ទិញ vs ជួលផ្ទះ — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តមុនសម្រេចចិត្តទិញផ្ទះ ឬ បុរីដំបូងរបស់អ្នក",
        accent_rgb=FOREST_GREEN,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=BLUEPRINT_TEAL,
                tag="RULES 1 – 3 • MATH", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់ហិរញ្ញវត្ថុ",
                bullets_km=[
                    "១. ជួល = ទិញភាពបត់បែន (មិនមែនបោះចោល)",
                    "២. កក់ 20% + លុយបម្រុង 6 ខែដាច់ដោយឡែក",
                    "៣. បង់រំលស់ <= 30% នៃចំណូលគ្រួសារ",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=FOREST_GREEN,
                tag="RULES 4 – 5 • ACTION", metric="4 • 5",
                title_km="២ ច្បាប់សម្រេចចិត្ត",
                bullets_km=[
                    "៤. ទិញផ្ទះពេលច្បាស់ថានៅ 5–7+ ឆ្នាំ",
                    "៥. បើជួលសិន ត្រូវវិនិយោគលុយដែលសល់!",
                    "→ មានផ្ទះ + មានសេរីភាពលុយ!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=BRASS_GOLD,
                tag="EPISODE 15 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៥៖ អស់កម្លាំងផ្លូវចិត្ត (Burnout) — មិនមែនខ្ជិលទេ!",
                body_km="Comment ប្រាប់ថាអ្នកគាំទ្រ «ជួលសិន» ឬ «ទិញផ្ទះ»? Subscribe តាមដានភាគបន្ទាប់!",
            ),
        ],
        stickmen=[
            ArchStickman(name="រ៉ាវី", x=1555, foot_y=912, scale=1.02, role="ravy", default_pose="celebrate_keys", facing=-1),
            ArchStickman(name="សេដ្ឋ", x=1705, foot_y=912, scale=1.02, role="seth", default_pose="celebrate_keys", facing=-1),
        ],
    )

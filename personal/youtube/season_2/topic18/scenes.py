"""
Personal YouTube Season 2 — Topic 18: All 9 Clean Sand-Paper & Deep Indigo Studio Scenes
Topic: ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_sand_indigo import (
    DEEP_INDIGO,
    FOREST_SAGE,
    OCHRE_AMBER,
    TERRA_ROSE,
    BoundaryStickman,
    EditorialCard,
    EnergyBoundaryCurveWidget,
    FlowArrow,
    PoliteNoMatrixWidget,
    SandScene,
    YesCostBalanceWidget,
)


def build_topic18_scene(key: str) -> SandScene:
    if key == "yt_cold_open_say_no":
        return SandScene(
            key=key,
            kicker="BOUNDARIES STUDIO • EPISODE 18",
            headline_km="មិត្តបបួល «បាន!» • មេថែមការងារ «បាន!» — ហត់ស្ទើរដួល?",
            subtitle_km="ពាក្យ «ទេ» ដោយសុភាព មិនមែនជាការអាត្មានិយមទេ — តែជាការគោរពពេលវេលា & ខ្លួនឯង!",
            accent_rgb=TERRA_ROSE,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=TERRA_ROSE,
                    tag="SAYING YES TO ALL", metric="EXHAUSTED",
                    title_km="«បាន!» គ្រប់រឿងទាំងហត់",
                    body_km="មិត្តបបួល «បាន!» មេថែមការងារ 6 PM «បាន!» — រហូតដល់អស់កម្លាំង!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=OCHRE_AMBER,
                    tag="HIDDEN COST", metric="NO TO SELF",
                    title_km="«បាទ/ចាស» = «ទេ» ដល់ខ្លួន!",
                    body_km="រាល់ពេលអ្នកផ្គាប់ចិត្តគេគ្រប់រឿង អ្នកកំពុងបំផ្លាញពេលគេង & ក្តីសុបិន!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=DEEP_INDIGO,
                    tag="CORE TRUTH • ការគោរពខ្លួនឯង", metric="RESPECT",
                    title_km="ពាក្យ «ទេ» ដោយសុភាព = គោរពពេលវេលា & កម្លាំងចិត្តអ្នក!",
                    body_km="អ្នកដែលចេះដាក់ព្រំដែនច្បាស់ តែងតែទទួលបានការគោរពពិតពីមនុស្សជុំវិញខ្លួន!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=OCHRE_AMBER)],
            stickmen=[
                BoundaryStickman(
                    name="រ៉ាវី", x=290, foot_y=912, scale=1.08, role="ravy",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_right"},
                ),
                BoundaryStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return SandScene(
            key=key,
            kicker="SEASON 2 • EPISODE 18 • BOUNDARIES",
            headline_km="ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!",
            subtitle_km="ជញ្ជីងថ្លៃដើមពាក្យ «បាទ/ចាស» • ក្រាហ្វ 30 ថ្ងៃ • ប្រយោគបដិសេធ 3 បែប",
            accent_rgb=DEEP_INDIGO,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=OCHRE_AMBER,
                    tag="ESCAPING PEOPLE-PLEASING", metric="NO GUILT",
                    title_km="ឈប់ផ្គាប់ចិត្តគ្រប់គ្នា រហូតដល់បាត់បង់ខ្លួនឯង!",
                    body_km="ភាពច្បាស់លាស់ គឺជាក្តីមេត្តា — ប្រាប់ «ទេ» ដោយសុភាព ល្អជាងសន្យាខ្យល់!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=FOREST_SAGE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងវីដេអូនេះ៖",
                    body_km="១. ជញ្ជីងថ្លៃដើម  •  ២. ក្រាហ្វថាមពល 30 ថ្ងៃ  •  ៣. ប្រយោគបដិសេធ 3 បែប",
                ),
            ],
            stickmen=[
                BoundaryStickman(name="នារី", x=1450, foot_y=912, scale=1.08, role="neary", default_pose="confident_up", facing=-1),
                BoundaryStickman(name="រ៉ាវី", x=1670, foot_y=912, scale=1.08, role="ravy", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_yes_cost_balance":
        return SandScene(
            key=key,
            kicker="CHAPTER 01 • COST BALANCE",
            headline_km="ជញ្ជីងថ្លៃដើម៖ ឆ្លើយ «បាន» គ្រប់រឿង vs និយាយ «ទេ»!",
            subtitle_km="រាល់ពេលទទួលរឿងថ្មីមួយ អ្នកត្រូវបង់ថ្លៃដោយពេលវេលា & ថាមពលខ្លួនឯង",
            accent_rgb=OCHRE_AMBER,
            balance_widget=YesCostBalanceWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TERRA_ROSE,
                    tag="COST #1 • TIME", metric="-3 HRS",
                    title_km="បង់ថ្លៃដោយពេលគេង",
                    body_km="ពេលគ្រួសារ & ភាពស្ងប់ចិត្តបាត់បង់!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=OCHRE_AMBER,
                    tag="COST #2 • MOOD", metric="RESENT",
                    title_km="កើតអាក់អន់ចិត្តស្ងាត់ៗ",
                    body_km="ឆ្លើយ «បាន» ទាំងបង្ខំ → ឈឺចិត្ត!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=FOREST_SAGE,
                    tag="BENEFIT • FOCUS", metric="+PEACE",
                    title_km="ទុកកម្លាំងឲ្យរឿងសំខាន់",
                    body_km="«ទេ» រឿងតូច → «បាន» រឿងធំ!",
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="រ៉ាវី", x=1650, foot_y=912, scale=1.06, role="ravy",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_three_pleaser_traps":
        return SandScene(
            key=key,
            kicker="CHAPTER 02 • WHY IT'S HARD",
            headline_km="មូលហេតុ ៣ យ៉ាងដែលធ្វើឲ្យអ្នកពិបាកនិយាយពាក្យ «ទេ»!",
            subtitle_km="ស្គាល់មូលហេតុពិត ទើបអ្នកអាចដោះលែងអារម្មណ៍ខុសបាន",
            accent_rgb=TERRA_ROSE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=TERRA_ROSE,
                    tag="REASON #1 • FEAR", metric="BE LIKED",
                    title_km="១. ខ្លាចគេលែងស្រឡាញ់ ឬគិតថាយើងអាក្រក់",
                    body_km="តែមិត្តពិត មិនដែលវាស់ក្តីស្រឡាញ់ដោយការបង្ខំឲ្យអ្នកលំបាកទេ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=DEEP_INDIGO,
                    tag="REASON #2 • MYTH", metric="POLITE?",
                    title_km="២. យល់ច្រឡំថាពាក្យ «ទេ» ស្មើនឹង «អត់សុជីវធម៌»",
                    body_km="ការពិត បដិសេធដោយញញឹម & ត្រង់ៗ គឺជាសុជីវធម៌ខ្ពស់បំផុត!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=FOREST_SAGE,
                    tag="REASON #3 • HABIT", metric="3 SECONDS",
                    title_km="៣. ទម្លាប់ឆ្លើយ «បាន» ភ្លាមៗដោយមិនទាន់គិត!",
                    body_km="សាកឈប់ ៣ វិនាទីមុនឆ្លើយតប — ជីវិតអ្នកនឹងផ្លាស់ប្តូរភ្លាម!",
                    bar_ratio=0.88,
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_boundary_curve":
        return SandScene(
            key=key,
            kicker="CHAPTER 03 • 30-DAY CURVE",
            headline_km="ថាមពល ៣០ ថ្ងៃ៖ យល់ព្រមគ្រប់រឿង vs មានព្រំដែន!",
            subtitle_km="មនុស្សដែលចេះនិយាយ «ទេ» ដោយសុភាព គឺជាមនុស្សដែលគេគោរពជាងគេ!",
            accent_rgb=FOREST_SAGE,
            curve_widget=EnergyBoundaryCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TERRA_ROSE,
                    tag="NO BOUNDARY", metric="DRAINED",
                    title_km="ថាមពលធ្លាក់ចុះជាប់ 30 ថ្ងៃ",
                    body_km="ទទួលគ្រប់រឿង → អស់ថ្មផ្លូវចិត្ត!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=FOREST_SAGE,
                    tag="CLEAR NO", metric="RESPECTED",
                    title_km="ពិបាក 1 អាទិត្យ → រឹងមាំ!",
                    body_km="ថាមពល & ការគោរពឡើងខ្ពស់!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=DEEP_INDIGO,
                    tag="AT WORK", metric="TRUST",
                    title_km="កាន់តែច្បាស់ គេកាន់តែគោរព",
                    body_km="ពេលវេលាអ្នកមានតម្លៃពិត!",
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="រ៉ាវី", x=1650, foot_y=912, scale=1.06, role="ravy",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_kind_vs_nice":
        return SandScene(
            key=key,
            kicker="CHAPTER 04 • KIND VS NICE",
            headline_km="ខុសគ្នារវាង «ផ្គាប់ចិត្ត» និង «មានទឹកចិត្តពិត»!",
            subtitle_km="ភាពច្បាស់លាស់ គឺជាក្តីមេត្តា — ប្រាប់ «ទេ» ថ្ងៃនេះ ល្អជាងសន្យាខ្យល់!",
            accent_rgb=DEEP_INDIGO,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=TERRA_ROSE,
                    tag="PEOPLE-PLEASER • ផ្គាប់ចិត្ត", metric="FAKE YES",
                    title_km="ឆ្លើយ «បាន» ដើម្បីកុំឲ្យគេខឹង៖",
                    bullets_km=[
                        "• ក្នុងចិត្តមិនពេញចិត្ត តែបង្ខំទទួល",
                        "• ធ្វើឲ្យខ្លួនឯងហត់ & ឈឺចាប់",
                        "• សន្យាមិនច្បាស់ → ខកចិត្តទាំង ២!",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=FOREST_SAGE,
                    tag="TRULY KIND • ទឹកចិត្តពិត", metric="CLEAR",
                    title_km="និយាយត្រង់ដោយសុភាព៖",
                    bullets_km=[
                        "• ធ្វើមិនកើត ប្រាប់ភ្លាមដោយគោរព",
                        "• មិនឲ្យគេរង់ចាំអត់ប្រយោជន៍",
                        "• រក្សាទំនុកចិត្តបានយូរអង្វែង!",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=DEEP_INDIGO,
                    tag="GOLDEN TRUTH • មេរៀនស្នូល", metric="HONEST",
                    title_km="ភាពច្បាស់លាស់ គឺជាក្តីមេត្តាពិតប្រាកដ!",
                    body_km="ប្រាប់ «ទេ» ថ្ងៃនេះ ល្អជាងសន្យាខ្យល់ហើយធ្វើឲ្យមិត្តខកចិត្តនៅថ្ងៃស្អែក!",
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_polite_no_matrix":
        return SandScene(
            key=key,
            kicker="CHAPTER 05 • 3 POLITE SCRIPTS",
            headline_km="តារាងប្រយោគបដិសេធ ៣ បែប — ទន់ភ្លន់ តែរឹងមាំ!",
            subtitle_km="រក្សាទុកប្រយោគទាំង ៣ នេះ ដើម្បីប្រើបានភ្លាមនៅកន្លែងធ្វើការ & ជីវិត",
            accent_rgb=FOREST_SAGE,
            matrix_widget=PoliteNoMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=OCHRE_AMBER,
                    tag="SCRIPT #1 • PAUSE", metric="BUY TIME",
                    title_km="ផ្អាកសិន មុនឆ្លើយ",
                    body_km="«សុំមើលកាលវិភាគសិន ចាំប្រាប់!»",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=DEEP_INDIGO,
                    tag="SCRIPT #2 • SHORT", metric="NO EXCUSE",
                    title_km="បដិសេធខ្លី & សុភាព",
                    body_km="«អរគុណ តែល្ងាចនេះអត់ទំនេរ!»",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=FOREST_SAGE,
                    tag="SCRIPT #3 • WORK", metric="OPTION",
                    title_km="ឲ្យជម្រើសជំនួស",
                    body_km="«ទុកសប្តាហ៍ក្រោយបានអត់?»",
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="រ៉ាវី", x=1650, foot_y=912, scale=1.06, role="ravy",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_keep_it_short":
        return SandScene(
            key=key,
            kicker="CHAPTER 06 • KEEP IT SHORT",
            headline_km="កុំរៀបរាប់លេសវែង — ខ្លី ទន់ភ្លន់ តែច្បាស់លាស់!",
            subtitle_km="ពេលអ្នកគោរពព្រំដែនខ្លួនឯង មនុស្សជុំវិញខ្លួនក៏នឹងគោរពអ្នកដូចគ្នា",
            accent_rgb=OCHRE_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=DEEP_INDIGO,
                    tag="RULE #1 • SHORT & FIRM", metric="NO EXCUSES",
                    title_km="លេសវែង = អាចបញ្ចុះបញ្ចូលបាន៖",
                    bullets_km=[
                        "• កុំកុហករៀបរាប់មូលហេតុវែងៗ",
                        "• និយាយខ្លី ញញឹម & គោរព",
                        "• «អរគុណ! តែខ្ញុំមិនអាចទៅបានទេ»",
                    ],
                    bar_ratio=0.80,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=TERRA_ROSE,
                    tag="RULE #2 • WHO GETS MAD?", metric="FILTER",
                    title_km="អ្នកណាដែលខឹងពេលអ្នកថា «ទេ»?",
                    bullets_km=[
                        "• មិត្តពិត → យល់ & គោរពអ្នក",
                        "• អ្នកកេងចំណេញ → ខឹង & ដាក់សម្ពាធ",
                        "• ព្រំដែនជួយស្គាល់មិត្តពិត!",
                    ],
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=FOREST_SAGE,
                    tag="TAKEAWAY • ការគោរពខ្លួនឯង", metric="SELF-RESPECT",
                    title_km="ពេលអ្នកចាប់ផ្តើមគោរពព្រំដែនខ្លួនឯង មនុស្សជុំវិញខ្លួនក៏គោរពអ្នកដែរ!",
                ),
            ],
            stickmen=[
                BoundaryStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "think_chin", 2: "confident_up"},
                ),
            ],
        )

    # yt_five_no_rules_outro
    return SandScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច និយាយពាក្យ «ទេ» — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តចាប់ពីថ្ងៃនេះ ដើម្បីការពារពេលវេលា & ថាមពលរបស់អ្នក",
        accent_rgb=DEEP_INDIGO,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=TERRA_ROSE,
                tag="RULES 1 – 3 • HABIT", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់បដិសេធឆ្លាត",
                bullets_km=[
                    "១. ផ្អាក 3 វិនាទីមុនឆ្លើយ «បាន»",
                    "២. និយាយខ្លី ទន់ភ្លន់ កុំដោះសារវែង",
                    "៣. ភាពច្បាស់លាស់ គឺជាក្តីមេត្តា",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=FOREST_SAGE,
                tag="RULES 4 – 5 • POWER", metric="4 • 5",
                title_km="២ ច្បាប់រក្សាទំនាក់ទំនង",
                bullets_km=[
                    "៤. ឲ្យជម្រើសជំនួសនៅកន្លែងធ្វើការ",
                    "៥. «ទេ» រឿងតូច → «បាន» រឿងសំខាន់",
                    "→ មានក្តីស្ងប់ & គេកាន់តែគោរព!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=OCHRE_AMBER,
                tag="EPISODE 19 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៩៖ ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?",
                body_km="Comment ប្រាប់ថារឿងណាដែលអ្នកពិបាកនិយាយ «ទេ» បំផុត? Subscribe តាមដានភាគបន្ទាប់!",
            ),
        ],
        stickmen=[
            BoundaryStickman(name="នារី", x=1555, foot_y=912, scale=1.02, role="neary", default_pose="confident_up", facing=-1),
            BoundaryStickman(name="រ៉ាវី", x=1705, foot_y=912, scale=1.02, role="ravy", default_pose="confident_up", facing=-1),
        ],
    )

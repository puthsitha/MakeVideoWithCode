"""
Personal YouTube Season 2 — Topic 15: All 9 Soft Dusk Lavender-Mist & Warm Tea Sanctuary Scenes
Topic: អស់កម្លាំងផ្លូវចិត្ត (Burnout)៖ មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_tea_sanctuary import (
    DUSTY_ROSE,
    SAGE_MINT,
    TEA_AMBER,
    TWILIGHT_IND,
    EditorialCard,
    FlowArrow,
    MentalBatteryGaugeWidget,
    RecoveryEnergyCurveWidget,
    TeaScene,
    TeaStickman,
    WeekendResetMatrixWidget,
)


def build_topic15_scene(key: str) -> TeaScene:
    if key == "yt_cold_open_burnout":
        return TeaScene(
            key=key,
            kicker="TEA SANCTUARY • EPISODE 15",
            headline_km="គេង ៨ ម៉ោងហើយ តែភ្ញាក់ឡើងនៅតែហត់ — ខ្ជិល ឬ Burnout?",
            subtitle_km="អង្គុយមុខកុំព្យូទ័ររាប់ម៉ោង តែខួរក្បាលទទេស្អាត មិនចង់ធ្វើអ្វីសោះ!",
            accent_rgb=DUSTY_ROSE,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="SILENT EXHAUSTION", metric="8 HRS SLEEP",
                    title_km="គេងគ្រប់ តែនៅតែហត់!",
                    body_km="ភ្ញាក់ឡើងគ្មានកម្លាំង — មើលអេក្រង់យូរតែខួរក្បាលមិនដំណើរការ!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=TEA_AMBER,
                    tag="SELF-BLAME", metric="10% BATTERY",
                    title_km="«ខ្ញុំខ្ជិលណាស់មែនទេ?»",
                    body_km="ការពិត អ្នកមិនមែនខ្ជិលទេ — តែថ្មខួរក្បាលធ្លាក់ដល់ 10% ហើយ!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="CORE TRUTH • ការពិតនៃ Burnout", metric="NEED REST",
                    title_km="Burnout = សញ្ញាថាខួរក្បាល & រាងកាយកំពុងសុំជំនួយ!",
                    body_km="ឈប់បន្ទោសខ្លួនឯង — ដល់ពេលដោតសាកថ្មប្រព័ន្ធប្រសាទដោយក្តីមេត្តា!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=TEA_AMBER)],
            stickmen=[
                TeaStickman(
                    name="ពិសិដ្ឋ", x=290, foot_y=912, scale=1.08, role="piseth",
                    default_pose="tired_slump", facing=1,
                    pose_by_slot={0: "tired_slump", 1: "explain_calm", 2: "point_right"},
                ),
                TeaStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "calm_breathe"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return TeaScene(
            key=key,
            kicker="SEASON 2 • EPISODE 15 • MENTAL HEALTH",
            headline_km="អស់កម្លាំងផ្លូវចិត្ត (Burnout)៖ មិនមែនខ្ជិលទេ តែខួរក្បាលសុំជំនួយ!",
            subtitle_km="ថ្មថាមពលផ្លូវចិត្ត • សញ្ញាស្ងាត់ៗទាំង 5 • វិធីសាកថ្ម 48 ម៉ោងចុងសប្តាហ៍",
            accent_rgb=SAGE_MINT,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=TWILIGHT_IND,
                    tag="BURNOUT VS LAZINESS", metric="HEAL FIRST",
                    title_km="អ្នកជាមនុស្សមានបេះដូង មិនមែនម៉ាស៊ីនធ្វើការទេ",
                    body_km="ការសម្រាកឲ្យទាន់ពេល ជួយការពារទាំងសុខភាពផ្លូវចិត្ត & អាជីពយូរអង្វែង!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=SAGE_MINT,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍សង្គ្រោះផ្លូវចិត្តទាំង ៣ ក្នុងវីដេអូនេះ៖",
                    body_km="១. ថ្មថាមពលផ្លូវចិត្ត  •  ២. សញ្ញាស្ងាត់ៗទាំង 5  •  ៣. វិធីសាកថ្ម 48h",
                ),
            ],
            stickmen=[
                TeaStickman(name="នារី", x=1450, foot_y=912, scale=1.08, role="neary", default_pose="calm_breathe", facing=-1),
                TeaStickman(name="ពិសិដ្ឋ", x=1670, foot_y=912, scale=1.08, role="piseth", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_mental_battery":
        return TeaScene(
            key=key,
            kicker="CHAPTER 01 • MENTAL BATTERY",
            headline_km="ថ្មថាមពលផ្លូវចិត្ត៖ តើអ្នកកំពុងស្ថិតនៅកម្រិតណា?",
            subtitle_km="ខួរក្បាលដូចថ្មទូរស័ព្ទ — បើប្រើដល់ក្រហម ត្រូវដោតសាកថ្មសិន!",
            accent_rgb=TEA_AMBER,
            battery_widget=MentalBatteryGaugeWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TEA_AMBER,
                    tag="STAGE #1 • STRESS", metric="45%",
                    title_km="ធ្វើការជាប់គ្នាគ្មានឈប់",
                    body_km="ចាប់ផ្តើមតានតឹង តែនៅទ្រាំបាន!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=DUSTY_ROSE,
                    tag="STAGE #2 • BURNOUT", metric="12%",
                    title_km="បង្ខំប្រើដល់ក្រហម",
                    body_km="ឆេវឆាវ ស្ពឹកស្រពន់ & បន្ទោសខ្លួន!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="STAGE #3 • RESET", metric="90%",
                    title_km="ដោតសាកថ្ម 48 ម៉ោង",
                    body_km="សម្រាកពិតប្រាកដ គ្មានអារម្មណ៍ខុស!",
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "calm_breathe"},
                ),
            ],
        )

    if key == "yt_five_silent_signs":
        return TeaScene(
            key=key,
            kicker="CHAPTER 02 • 5 SILENT SIGNS",
            headline_km="សញ្ញាស្ងាត់ៗទាំង ៥ ដែលប្រាប់ថាអ្នកកំពុង Burnout!",
            subtitle_km="សង្កេតខ្លួនឯងឲ្យទាន់ពេល មុនសុខភាពផ្លូវចិត្តធ្លាក់ដល់បាត",
            accent_rgb=DUSTY_ROSE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="SIGNS #1 – #2 • BODY", metric="PHYSICAL",
                    title_km="១–២. ហត់រ៉ាំរ៉ៃទោះគេងគ្រប់ & តឹងស្មា ឈឺក្បាល",
                    body_km="រាងកាយបញ្ចេញសញ្ញាព្រមានមុនពេលខួរក្បាលដួលរលំ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=TEA_AMBER,
                    tag="SIGNS #3 – #4 • MOOD", metric="EMOTIONAL",
                    title_km="៣–៤. ឆាប់ខឹងរឿងតូចតាច & លែងសប្បាយនឹងអ្វី",
                    body_km="អារម្មណ៍ស្ពឹកស្រពន់ — សូម្បីរឿងដែលធ្លាប់ស្រឡាញ់ក៏លែងរំភើប!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=TWILIGHT_IND,
                    tag="SIGN #5 • BRAIN FOG", metric="FOGGY",
                    title_km="៥. ខួរក្បាលអ័ព្ទ៖ អាន 3 ដងមិនយល់ & ភ្លេចភ្លាំង",
                    body_km="ការផ្តោតអារម្មណ៍ធ្លាក់ចុះខ្លាំង ហើយចង់ពន្យារពេលគ្រប់រឿង!",
                    bar_ratio=0.86,
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="ពិសិដ្ឋ", x=1635, foot_y=912, scale=1.08, role="piseth",
                    default_pose="tired_slump", facing=-1,
                    pose_by_slot={0: "tired_slump", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_recovery_curve":
        return TeaScene(
            key=key,
            kicker="CHAPTER 03 • 14-DAY ENERGY CURVE",
            headline_km="ថាមពល ១៤ ថ្ងៃ៖ បង្ខំធ្វើការ vs សម្រាក 48h ពិតប្រាកដ!",
            subtitle_km="ការសម្រាកមិនមែនជាការខាតពេលទេ — តែជាការវិនិយោគលើអនាគត",
            accent_rgb=SAGE_MINT,
            curve_widget=RecoveryEnergyCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="PUSH THROUGH", metric="CRASH",
                    title_km="ខំទាំងហត់ + អូសទូរស័ព្ទ",
                    body_km="ថាមពលធ្លាក់ចុះជាបន្តបន្ទាប់ 14 ថ្ងៃ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=SAGE_MINT,
                    tag="48H RESET", metric="RECOVER",
                    title_km="ឈប់សម្រាក 2 ថ្ងៃពិតប្រាកដ",
                    body_km="គេងគ្រប់ → ការផ្តោតងើបឡើងវិញលឿន!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=TEA_AMBER,
                    tag="REAL TRUTH", metric="LONG GAME",
                    title_km="សម្រាក = ដើម្បីទៅបានឆ្ងាយ",
                    body_km="ធ្វើការលឿនតែឈឺ ≠ ដើរយូរ & រឹងមាំ!",
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "calm_breathe"},
                ),
            ],
        )

    if key == "yt_lazy_vs_burnout":
        return TeaScene(
            key=key,
            kicker="CHAPTER 04 • LAZINESS VS BURNOUT",
            headline_km="ខុសគ្នារវាង «ខ្ជិល» និង «Burnout» — កុំច្រឡំខ្លួនឯង!",
            subtitle_km="បើអ្នកសម្រាកហើយនៅតែមានអារម្មណ៍ខុស អ្នកមិនមែនខ្ជិលទេ — អ្នកហត់ពេកហើយ!",
            accent_rgb=TWILIGHT_IND,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=TEA_AMBER,
                    tag="LAZINESS • ខ្ជិល", metric="NO GUILT",
                    title_km="លក្ខណៈនៃភាពខ្ជិល៖",
                    bullets_km=[
                        "• មិនចង់ធ្វើអ្វីសោះតាំងពីដើម",
                        "• សម្រាកអូសទូរស័ព្ទដោយសប្បាយ",
                        "• គ្មានអារម្មណ៍ខុស ឬ តានតឹង",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=DUSTY_ROSE,
                    tag="BURNOUT • អស់កម្លាំងចិត្ត", metric="EXHAUSTED",
                    title_km="លក្ខណៈនៃ Burnout៖",
                    bullets_km=[
                        "• ចង់ធ្វើការ តែរាងកាយធ្វើមិនរួច",
                        "• គេងសម្រាកក៏នៅតែមានអារម្មណ៍ខុស",
                        "• បន្ទោសខ្លួនឯងរាល់ថ្ងៃ",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="COMPASSION • ក្តីមេត្តាចំពោះខ្លួនឯង", metric="YOU MATTER",
                    title_km="អ្នកមិនមែនខ្ជិលទេ — អ្នកគ្រាន់តែប្រឹងខ្លាំងពេកយូរហើយ!",
                    body_km="ផ្តល់សិទ្ធិឲ្យខ្លួនឯងដកដង្ហើមធំ សម្រាកដោយស្ងប់ចិត្ត និងចាប់ផ្តើមឡើងវិញ!",
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "tired_slump", 2: "calm_breathe"},
                ),
            ],
        )

    if key == "yt_reset_matrix":
        return TeaScene(
            key=key,
            kicker="CHAPTER 05 • 48-HOUR RESET",
            headline_km="តារាងសាកថ្ម ៤៨ ម៉ោងចុងសប្តាហ៍ — ធ្វើ ៣ យ៉ាងនេះ!",
            subtitle_km="ប្តូរទម្លាប់សម្រាកក្លែងក្លាយ មកជាការសម្រាកពិតប្រាកដសម្រាប់ខួរក្បាល",
            accent_rgb=SAGE_MINT,
            matrix_widget=WeekendResetMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TWILIGHT_IND,
                    tag="RESET #1 • SLEEP", metric="NO ALARM",
                    title_km="គេងគ្រប់ដោយធម្មជាតិ",
                    body_km="ឲ្យប្រព័ន្ធប្រសាទជួសជុលខ្លួនឯង!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=TEA_AMBER,
                    tag="RESET #2 • OFFLINE", metric="SILENCE",
                    title_km="បិទសារ & កាត់អេក្រង់",
                    body_km="អូសទូរស័ព្ទ ≠ ការសម្រាកខួរក្បាល!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="RESET #3 • NATURE", metric="WARM TEA",
                    title_km="ដើរថ្ងៃ & ផឹកតែក្តៅ",
                    body_km="ជួបមនុស្សដែលធ្វើឲ្យអ្នកញញឹម!",
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "calm_breathe"},
                ),
            ],
        )

    if key == "yt_daily_shield":
        return TeaScene(
            key=key,
            kicker="CHAPTER 06 • DAILY SHIELD",
            headline_km="ខែលការពារប្រចាំថ្ងៃ កុំឲ្យ Burnout ត្រឡប់មកវិញ!",
            subtitle_km="អ្នកជាមនុស្ស មិនមែនម៉ាស៊ីនទេ — អ្នកស័ក្តិសមនឹងក្តីស្ងប់សុខរាល់ថ្ងៃ",
            accent_rgb=TWILIGHT_IND,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=TWILIGHT_IND,
                    tag="RULE #1 • HARD STOP", metric="6:00 PM",
                    title_km="កំណត់ម៉ោងបិទការងារច្បាស់៖",
                    bullets_km=[
                        "• ដល់ម៉ោង 6:00 PM បិទ Notification",
                        "• ការងារមិនបន្ទាន់ = «ចាំស្អែក»",
                        "• រក្សាពេលល្ងាចឲ្យខ្លួន & គ្រួសារ",
                    ],
                    bar_ratio=0.76,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=TEA_AMBER,
                    tag="RULE #2 • BOUNDARY", metric="TOMORROW",
                    title_km="ហ៊ាននិយាយ «ចាំស្អែក»៖",
                    bullets_km=[
                        "• ពិភពលោកមិនរលំទេ បើអ្នកសម្រាក",
                        "• ការសម្រាកល្ងាចនេះ = ខ្លាំងស្អែក",
                        "• គោរពដែនកំណត់កម្លាំងខ្លួនឯង",
                    ],
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="REMINDER • តម្លៃពិតរបស់អ្នក", metric="PEACE",
                    title_km="តម្លៃរបស់អ្នក មិនមែនវាស់ដោយចំនួនការងារដែលអ្នកទ្រាំបានទេ!",
                ),
            ],
            stickmen=[
                TeaStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "calm_breathe"},
                ),
            ],
        )

    # yt_five_reset_rules_outro
    return TeaScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច សង្គ្រោះខ្លួនពី Burnout — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តពេលអ្នកមានអារម្មណ៍ហត់នឿយ ឬបន្ទោសខ្លួនឯង",
        accent_rgb=SAGE_MINT,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=DUSTY_ROSE,
                tag="RULES 1 – 3 • NOTICE", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់ស្គាល់ខ្លួន",
                bullets_km=[
                    "១. ឈប់បន្ទោសខ្លួនឯងថា «ខ្ជិល»",
                    "២. សង្កេតសញ្ញាស្ងាត់ៗទាំង 5 ឲ្យទាន់",
                    "៣. ផ្តល់ពេលសាកថ្ម 48h ចុងសប្តាហ៍",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=SAGE_MINT,
                tag="RULES 4 – 5 • PROTECT", metric="4 • 5",
                title_km="២ ច្បាប់ការពារប្រចាំថ្ងៃ",
                bullets_km=[
                    "៤. បិទសារការងារក្រោយ 6:00 PM",
                    "៥. គេងគ្រប់ & ដើរក្រោមពន្លឺថ្ងៃរាល់ថ្ងៃ",
                    "→ ចិត្តស្ងប់ & ថាមពលពេញ!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=TEA_AMBER,
                tag="EPISODE 16 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៦៖ ជ្រើសរើសដៃគូជីវិត — សញ្ញា ៥ យ៉ាងមុនរៀបការ!",
                body_km="Comment ប្រាប់ថាថ្មផ្លូវចិត្តអ្នកសល់ប៉ុន្មាន% ថ្ងៃនេះ? Subscribe តាមដានភាគបន្ទាប់!",
            ),
        ],
        stickmen=[
            TeaStickman(name="នារី", x=1555, foot_y=912, scale=1.02, role="neary", default_pose="calm_breathe", facing=-1),
            TeaStickman(name="ពិសិដ្ឋ", x=1705, foot_y=912, scale=1.02, role="piseth", default_pose="calm_breathe", facing=-1),
        ],
    )

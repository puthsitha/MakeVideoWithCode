"""
Personal YouTube Season 2 — Topic 11 (SEASON 2 PREMIERE): 9 Midnight-Cobalt & Coral Receipt Audit Lab Scenes
Topic: បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបកុំឲ្យបាត់បង់លុយចុងខែ
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_audit_lab import (
    AMBER_FEE,
    CORAL_TRAP,
    MINT_SAFE,
    SKY_INFO,
    AuditScene,
    AuditStickman,
    CashflowBleedStackWidget,
    CashVsBnplCurveWidget,
    EditorialCard,
    FlowArrow,
    ZeroTrapSwapMatrixWidget,
)


def build_topic11_scene(key: str) -> AuditScene:
    # ───────── SCENE 1: COLD OPEN — "ONLY $30/MO AT 0%!" ─────────
    if key == "yt_cold_open_bnpl":
        return AuditScene(
            key=key,
            kicker="SEASON 2 PREMIERE • EPISODE 11",
            headline_km="«បង់រំលស់ 0% មួយខែតែ $30–$90!»... តែចុងខែបាត់អស់ $450 មុនទិញបាយ?",
            subtitle_km="ការពិតក្រោយវិក្កយបត្រ «ការប្រាក់ 0%» ដែលកំពុងស៊ីប្រាក់ខែអ្នកធ្វើការស្ងាត់ៗរាល់ខែ",
            accent_rgb=CORAL_TRAP,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=AMBER_FEE,
                    tag="0% ILLUSION", metric="SO EASY",
                    title_km="ទូរស័ព្ទ $90 • នាឡិកា $30/ខែ",
                    body_km="មើលដាច់ដោយឡែកមានអារម្មណ៍ដូចទិញ Free — ចុចប៉ុន្មានវិនាទីបានរបស់ប្រើភ្លាម!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=CORAL_TRAP,
                    tag="PAYDAY SHOCK", metric="-$450/MO",
                    title_km="បូក 5 មុខចូលគ្នា = បាត់ 45%!",
                    body_km="ដល់ថ្ងៃបើកប្រាក់ខែ កាត់វិក្កយបត្រអស់ $450 មុននឹងបានទិញបាយហូប ឬ សន្សំផង!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=MINT_SAFE,
                    tag="AUDIT TRUTH • ការពិតនៃបង់រំលស់ 0%", metric="FUTURE PAY",
                    title_km="0% មិនមែនគ្មានតម្លៃទេ — វាខ្ចីប្រាក់ខែអនាគតមកចាយថ្ងៃនេះ!",
                    body_km="ពេលអ្នកចុះកិច្ចសន្យា ១២–២៤ ខែ អ្នកកំពុងចាក់សោសេរីភាពហិរញ្ញវត្ថុខ្លួនឯងរាល់ខែ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=CORAL_TRAP),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=290, foot_y=912, scale=1.04, role="rith",
                    default_pose="swipe_card",
                    poses_by_slot={0: "swipe_card", 1: "shocked_bill", 2: "point_right"},
                    facing=1,
                ),
                AuditStickman(
                    name="នីតា", x=1630, foot_y=912, scale=1.04, role="nita",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_cash"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: SEASON 2 PREMIERE TITLE COVER ─────────
    if key == "yt_title_cover":
        return AuditScene(
            key=key,
            kicker="SEASON 2 • EPISODE 11 • THE 0% INSTALLMENT TRAP",
            headline_km="បង់រំលស់ 0% ពិតជាចំណេញមែនឬ?! អន្ទាក់លាក់ខ្លួន & របៀបការពារលុយ",
            subtitle_km="បើកមើលវិក្កយបត្រ 45% • ថ្លៃសេវាលាក់ 3 យ៉ាង • ក្បួន 72 ម៉ោង & កម្រិត 10%",
            accent_rgb=SKY_INFO,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=SKY_INFO,
                    tag="SEASON 2 LEVEL-UP", metric="AUDIT LAB",
                    title_km="រដូវកាលទី ២៖ ការសម្រេចចិត្តលុយកាក់ & ជីវិតឆ្លាតវៃក្នុងវ័យ ២០–៣០ ឆ្នាំ",
                    body_km="ឈប់ចាញ់អន្ទាក់ទីផ្សារ «បង់តិចៗមិនដឹងខ្លួន» — គ្រប់គ្រងលំហូរសាច់ប្រាក់ឲ្យរឹងមាំ ១០០%!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=MINT_SAFE,
                    tag="WHAT YOU WILL AUDIT TODAY", metric="3 FRAMEWORKS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកនឹងទទួលបានក្នុងភាគទី ១១ នេះ",
                    body_km="១. វិក្កយបត្រ 5 មុខ (45% ប្រាក់ខែ)  •  ២. ថ្លៃលាក់ខ្លួន 3 យ៉ាង  •  ៣. ច្បាប់សុវត្ថិភាព ≤ 10%",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=1445, foot_y=912, scale=0.98, role="rith",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "shield_cash"},
                    facing=-1,
                ),
                AuditStickman(
                    name="នីតា", x=1650, foot_y=912, scale=0.98, role="nita",
                    default_pose="celebrate_free",
                    poses_by_slot={0: "shield_cash", 1: "celebrate_free"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — 5 "SMALL" 0% PLANS = 45% OF SALARY ─────────
    if key == "yt_cashflow_bleed":
        return AuditScene(
            key=key,
            kicker="CHAPTER 01 • CASHFLOW BLEED",
            headline_km="វិក្កយបត្រ 0% តូចៗ ៥ មុខ... បូកចូលគ្នាស៊ីអស់ 45% នៃប្រាក់ខែ!",
            subtitle_km="មើលដាច់ដោយឡែកដូចតិចតួច តែពេលជាន់គ្នារៀងរាល់ខែ វាចាក់សោជីវិតអ្នកទាំងស្រុង",
            accent_rgb=CORAL_TRAP,
            bleed_widget=CashflowBleedStackWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=SKY_INFO,
                    tag="FIRST 3 ITEMS", metric="-$310/MO",
                    title_km="ម៉ូតូ + ទូរស័ព្ទ + ម៉ាស៊ីនត្រជាក់",
                    body_km="មើលមួយៗតិចតួច តែបូក ៣ មុខដំបូងកាត់អស់ $310 បាត់ទៅហើយ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=AMBER_FEE,
                    tag="2 MORE ITEMS", metric="-$140/MO",
                    title_km="Laptop + នាឡិកា/BNPL",
                    body_km="ថែម ២ មុខទៀត សរុបឡើងដល់ $450 រៀងរាល់ខែ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=CORAL_TRAP,
                    tag="DANGER ZONE", metric="45% GONE",
                    title_km="ជាប់គាំងស្ទើរពាក់កណ្តាលប្រាក់ខែ",
                    body_km="ពេលមានវិបត្តិ ឬ ឈឺថ្កាត់ គ្មានសល់លុយការពារខ្លួនឯងឡើយ!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="នីតា", x=1650, foot_y=912, scale=0.95, role="nita",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "shocked_bill"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 HIDDEN COSTS BEHIND "0%" ─────────
    if key == "yt_three_hidden_costs":
        return AuditScene(
            key=key,
            kicker="CHAPTER 02 • 3 HIDDEN COSTS",
            headline_km="ថ្លៃសេវាលាក់ខ្លួន ៣ យ៉ាង ក្រោយពាក្យ «ការប្រាក់ 0%»!",
            subtitle_km="ក្រុមហ៊ុនមិនមែនឲ្យអ្នកខ្ចីលុយ Free ទេ — នេះជារបៀបដែលគេរកចំណេញពីវិក្កយបត្រអ្នក",
            accent_rgb=AMBER_FEE,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=AMBER_FEE,
                    tag="HIDDEN COST #1 • ADMIN FEE", metric="2% – 3%",
                    title_km="១. ថ្លៃសេវារដ្ឋបាល / បើកឯកសារ ២–៣% កាត់តាំងពីថ្ងៃដំបូង",
                    body_km="ការប្រាក់ 0% មែន តែថ្លៃសេវាលើតម្លៃដើម $1,000 = $20–$30 បាត់ភ្លាមៗ!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=SKY_INFO,
                    tag="HIDDEN COST #2 • NO CASH DISCOUNT", metric="+$50–$100",
                    title_km="២. បាត់ការបញ្ចុះតម្លៃលុយសុទ្ធ — ទិញបង់រំលស់ត្រូវបង់ពេញថ្លៃ!",
                    body_km="ហាងខ្លះលក់លុយសុទ្ធថោកជាង $50–$100 តែបើបង់រំលស់ 0% គឺដាក់តម្លៃខ្ពស់បំផុត!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=CORAL_TRAP,
                    tag="HIDDEN COST #3 • LATE PENALTY", metric="BIG FINE",
                    title_km="៣. ពិន័យយឺតយ៉ាវ៖ ភ្លេចបង់តែ ១–២ ថ្ងៃ គឺបង់ការពិន័យខ្ពស់!",
                    body_km="ប្រសិនបើមានបញ្ហាយឺតប្រាក់ខែម្ដង អាចត្រូវពិន័យ និងខូចប្រវត្តិឥណទានទៀត!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=1625, foot_y=912, scale=0.98, role="rith",
                    default_pose="shocked_bill",
                    poses_by_slot={0: "swipe_card", 1: "explain_calm", 2: "shocked_bill"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — 12-MONTH CASHFLOW CURVE ─────────
    if key == "yt_12mo_curve":
        return AuditScene(
            key=key,
            kicker="CHAPTER 03 • 12-MONTH CASHFLOW",
            headline_km="លុយសល់ប្រចាំខែ (12 ខែ)៖ បង់រំលស់តគ្នា vs ទិញលុយសុទ្ធ!",
            subtitle_km="សេរីភាពពិត គឺពេលប្រាក់ខែចូលកុង ហើយលុយនោះជារបស់អ្នកពិតប្រាកដ — មិនមែនម្ចាស់បំណុល!",
            accent_rgb=MINT_SAFE,
            curve_widget=CashVsBnplCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_TRAP,
                    tag="STACKED BNPL", metric="DRAINING",
                    title_km="បង់រំលស់តគ្នា → ធ្លាក់ដល់បាត",
                    body_km="រាល់ ២–៣ ខែចុចបន្ថែម ១ មុខ រហូតលុយសល់ស្ទើរស្មើសូន្យ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=MINT_SAFE,
                    tag="CASH ONCE", metric="FULL PAY",
                    title_km="ទិញលុយសុទ្ធ → ឈឺតែ ១ ដង",
                    body_km="ខែបន្ទាប់ ប្រាក់ខែអ្នកនៅពេញ ១០០% អាចសន្សំ & វិនិយោគ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=SKY_INFO,
                    tag="PEACE OF MIND", metric="OWN IT",
                    title_km="ប្រាក់ខែជារបស់អ្នក 100%",
                    body_km="គេងលក់ស្រួលរាល់យប់ គ្មានសារទារបំណុលចុងខែ!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="នីតា", x=1650, foot_y=912, scale=0.95, role="nita",
                    default_pose="shield_cash",
                    poses_by_slot={0: "point_left", 1: "shield_cash", 2: "celebrate_free"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — DOPAMINE TODAY, PAIN LATER ─────────
    if key == "yt_dopamine_split":
        return AuditScene(
            key=key,
            kicker="CHAPTER 04 • BRAIN ILLUSION",
            headline_km="ហេតុអ្វី 0% ធ្វើឲ្យអ្នកហ៊ានទិញថ្លៃជាងសមត្ថភាពពិតដល់ 30–50%?",
            subtitle_km="ព្រោះវាផ្ដល់ក្តីសប្បាយថ្ងៃនេះ — តែលាក់ការឈឺចាប់នៃការចំណាយទុកខែក្រោយ",
            accent_rgb=SKY_INFO,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=AMBER_FEE,
                    tag="DOPAMINE TRICK", metric="GET NOW",
                    title_km="១. សប្បាយថ្ងៃនេះ • ឈឺខែក្រោយ",
                    body_km="• ខួរក្បាលមិនមានអារម្មណ៍បាត់លុយភ្លាមទេ\n• ដូច្នេះទ្វារនៃការចាយវាយបើកកាន់តែធំ!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=CORAL_TRAP,
                    tag="OVERSPENDING", metric="+30–50%",
                    title_km="២. ទិញថ្លៃជាងសមត្ថភាពពិត",
                    body_km="• គិតតែថា «មួយខែតែ $50 ទេ»\n• ភ្លេចមើលថាតម្លៃសរុប $1,200 លើសប្រាក់ខែ!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=MINT_SAFE,
                    tag="WAKE-UP QUESTION • សំណួរដាស់សតិ", metric="ASK FIRST",
                    title_km="«បើត្រូវបង់លុយសុទ្ធទាំងដុំថ្ងៃនេះ តើខ្ញុំនៅតែព្រមទិញវាឬទេ?»",
                    body_km="បើចម្លើយគឺ «ទេ!» មានន័យថាអ្នកកំពុងទិញវាព្រោះល្បិចទីផ្សារ — មិនមែនព្រោះភាពចាំបាច់ទេ!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=1625, foot_y=912, scale=0.98, role="rith",
                    default_pose="explain_calm",
                    poses_by_slot={0: "swipe_card", 1: "shocked_bill", 2: "explain_calm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-RULE SAFETY MATRIX ─────────
    if key == "yt_safe_bnpl_matrix":
        return AuditScene(
            key=key,
            kicker="CHAPTER 05 • 3 SAFETY RULES",
            headline_km="តារាងច្បាប់សុវត្ថិភាព ៣ ជំហាន មុនចុចបង់រំលស់ 0%!",
            subtitle_km="បង្រៀនខ្លួនឯងឲ្យជាចៅហ្វាយលើវិក្កយបត្រ — កុំឲ្យវិក្កយបត្រក្លាយជាចៅហ្វាយលើអ្នក",
            accent_rgb=MINT_SAFE,
            swap_widget=ZeroTrapSwapMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_TRAP,
                    tag="RULE #1 • LIMIT", metric="≤ 10%",
                    title_km="កម្រិតបង់រំលស់ ≤ 10% ប្រាក់ខែ",
                    body_km="ប្រាក់ខែ $1,000 → បង់រំលស់សរុបកុំឲ្យលើស $100/ខែ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=AMBER_FEE,
                    tag="RULE #2 • PAUSE", metric="72 HOURS",
                    title_km="រង់ចាំ 72 ម៉ោង (3 ថ្ងៃ)",
                    body_km="ទុកចោល ៣ ថ្ងៃសិន បើចំណង់រលាយ = សន្សំបានលុយ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=MINT_SAFE,
                    tag="RULE #3 • AUDIT", metric="TOTAL COST",
                    title_km="បូកថ្លៃសរុប + ថ្លៃសេវារដ្ឋបាល",
                    body_km="ប្រៀបធៀបជាមួយតម្លៃលុយសុទ្ធ មុនចុះហត្ថលេខា!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="នីតា", x=1650, foot_y=912, scale=0.95, role="nita",
                    default_pose="shield_cash",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_cash"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — SMART 0% VS TOXIC 0% ─────────
    if key == "yt_good_vs_bad_0pct":
        return AuditScene(
            key=key,
            kicker="CHAPTER 06 • SMART VS TOXIC 0%",
            headline_km="ពេលណាបង់រំលស់ 0% ឆ្លាត vs ពេលណាជាអន្ទាក់ពុល?",
            subtitle_km="បើគ្មានលុយសុទ្ធទិញវាទេ អ្នកក៏មិនទាន់មានសមត្ថភាពទិញវាបង់រំលស់ដែរ!",
            accent_rgb=MINT_SAFE,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=MINT_SAFE,
                    tag="SMART 0% • ប្រើដោយឆ្លាតវៃ", metric="GOOD USE",
                    title_km="ឧបករណ៍បង្កើតចំណូល + លុយសុទ្ធ",
                    body_km="• ទិញ Laptop / កាមេរ៉ា ដើម្បីបង្កើតចំណូល\n• មានលុយសុទ្ធគ្រប់ក្នុងកុងរួចហើយ\n• គ្មានថ្លៃសេវាលាក់ & បង់ទៀងទាត់!",
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=CORAL_TRAP,
                    tag="TOXIC 0% • អន្ទាក់ពុល", metric="AVOID",
                    title_km="របស់ហ៊ឺហា + គ្មានប្រាក់បម្រុង",
                    body_km="• ទិញសម្ភារៈអួតគេ ដែលធ្លាក់តម្លៃរាល់ថ្ងៃ\n• មិនទាន់មានមូលនិធិបម្រុងបន្ទាន់ ៦ ខែ\n• បង់លើស 10% នៃប្រាក់ខែប្រចាំខែ!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=SKY_INFO,
                    tag="GOLDEN RULE • ច្បាប់មាស", metric="CASH TEST",
                    title_km="បើគ្មានលុយសុទ្ធទិញវាថ្ងៃនេះទេ — អ្នកក៏មិនទាន់អាចទិញវាបង់រំលស់ដែរ!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=1625, foot_y=912, scale=0.98, role="rith",
                    default_pose="shield_cash",
                    poses_by_slot={0: "shield_cash", 1: "shocked_bill", 2: "celebrate_free"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_bnpl_rules_outro":
        return AuditScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចការពារខ្លួនពីអន្ទាក់ 0% — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអានមុនចុចបង់រំលស់លើកក្រោយ ដើម្បីរក្សាសេរីភាពប្រាក់ខែអ្នក 100%",
            accent_rgb=MINT_SAFE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=AMBER_FEE,
                    tag="RULES 1 – 3 • CHECK FIRST", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ពិនិត្យមុនចុចទិញ",
                    body_km="១. មើលថ្លៃសរុប + ថ្លៃសេវា មិនមែនលេខប្រចាំខែ\n២. កំណត់បង់រំលស់សរុប ≤ 10% ប្រាក់ខែ\n៣. រង់ចាំ 72 ម៉ោង (3 ថ្ងៃ) មុនសម្រេចចិត្ត",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=MINT_SAFE,
                    tag="RULES 4 – 5 • STAY FREE", metric="4 • 5",
                    title_km="២ ច្បាប់រក្សាសេរីភាពហិរញ្ញវត្ថុ",
                    body_km="៤. កុំបង់រំលស់របស់ហ៊ឺហាធ្លាក់តម្លៃ\n៥. មានលុយសុទ្ធរួចក្នុងកុង ទើបប្រើ 0%\n→ ប្រាក់ខែចូលកុង ជារបស់អ្នក 100%!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=SKY_INFO,
                    tag="COMMUNITY QUESTION • EPISODE 12 NEXT", metric="LIKE & SUB",
                    title_km="តើអ្នកធ្លាប់បង់រំលស់របស់អ្វីដែលក្រោយមកស្តាយក្រោយទេ?",
                    body_km="Comment ខាងក្រោម & Subscribe តាមដានភាគទី ១២៖ ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ!",
                ),
            ],
            stickmen=[
                AuditStickman(
                    name="រិទ្ធ", x=1532, foot_y=912, scale=0.88, role="rith",
                    default_pose="celebrate_free",
                    poses_by_slot={0: "point_left", 1: "shield_cash", 2: "celebrate_free"},
                    facing=-1,
                ),
                AuditStickman(
                    name="នីតា", x=1684, foot_y=912, scale=0.88, role="nita",
                    default_pose="celebrate_free",
                    poses_by_slot={0: "explain_calm", 1: "shield_cash", 2: "celebrate_free"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Season 2 Topic 11 scene key: {key}")

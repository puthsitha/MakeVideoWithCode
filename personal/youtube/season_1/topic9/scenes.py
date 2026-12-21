"""
Personal YouTube Season 1 — Topic 9: 9 Crisp Nordic-Mint & Warm Ochre Habit-Lab Studio Scenes
Topic: ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ហេតុអ្វីទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ?
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_habits import (
    EMERALD_GROW,
    OCHRE_GOLD,
    RUST_FAIL,
    SLATE_BLUE,
    Compound1PercentChartWidget,
    DailyVsCrashWidget,
    EditorialCard,
    FlowArrow,
    HabitScene,
    HabitStickman,
    TwoMinuteRuleMatrixWidget,
)


def build_topic9_scene(key: str) -> HabitScene:
    # ───────── SCENE 1: COLD OPEN — DAY 1 HYPED, DAY 7 QUIT ─────────
    if key == "yt_cold_open_motivation":
        return HabitScene(
            key=key,
            kicker="ATOMIC HABITS • EPISODE 09",
            headline_km="ថ្ងៃទី ១ ភ្លើងពេញខ្លួន... តែដល់ថ្ងៃទី ៧ ត្រឡប់ទៅទម្លាប់ចាស់វិញ?",
            subtitle_km="ហេតុអ្វីការប្តេជ្ញាចិត្តធំៗភាគច្រើនបរាជ័យ តែទម្លាប់តូច ១% រាល់ថ្ងៃផ្លាស់ប្តូរជីវិត?",
            accent_rgb=RUST_FAIL,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=OCHRE_GOLD,
                    tag="DAY 1 HYPE", metric="100% FIRE",
                    title_km="ក្រោកម៉ោង ៥ • រត់ 5km • អាន 1 ម៉ោង",
                    body_km="ថ្ងៃដំបូងស្បថថានឹងផ្លាស់ប្តូរជីវិតទាំងស្រុងភ្លាមៗ — ភ្លើងឡើងពេញខ្លួន!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=RUST_FAIL,
                    tag="DAY 7 CRASH", metric="0% LEFT",
                    title_km="ហត់ អស់កម្លាំង → បោះបង់ទាំងអស់!",
                    body_km="មិនដល់ ១ សប្តាហ៍ផង រាងកាយហត់ អារម្មណ៍ធ្លាក់ ត្រឡប់ទៅដូចដើមវិញ!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=EMERALD_GROW,
                    tag="CORE TRUTH • ការពិតនៃទម្លាប់តូច", metric="1% DAILY",
                    title_km="អ្នកមិនមែនខ្ជិលទេ — អ្នកគ្រាន់តែចាប់ផ្តើមធំពេក!",
                    body_km="ខួរក្បាលភ័យនឹងការផ្លាស់ប្តូរធំៗភ្លាមៗ — ទម្លាប់តូច ១% រាល់ថ្ងៃ ទើបឈ្នះយូរអង្វែង!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=RUST_FAIL),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=290, foot_y=912, scale=1.04, role="dara",
                    default_pose="burnout_tired",
                    poses_by_slot={0: "trophy_win", 1: "burnout_tired", 2: "point_right"},
                    facing=1,
                ),
                HabitStickman(
                    name="វិជ្ជា", x=1630, foot_y=912, scale=1.04, role="vichea",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "check_notebook"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return HabitScene(
            key=key,
            kicker="SEASON 1 • EPISODE 9 • 1% BETTER EVERY DAY",
            headline_km="ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ! ទម្លាប់តូចៗឈ្នះការប្តេជ្ញាចិត្តធំ",
            subtitle_km="គណិតវិទ្យា 1.01^365 = 37.8× • អត្តសញ្ញាណថ្មី • ក្បួន 2 នាទី & រៀបចំបរិយាកាស",
            accent_rgb=EMERALD_GROW,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=EMERALD_GROW,
                    tag="SYSTEMS OVER MOTIVATION", metric="37.8×/YR",
                    title_km="ផែនការធំផ្អែកលើអារម្មណ៍ • ប្រព័ន្ធ ១% ផ្អែកលើភាពទៀងទាត់",
                    body_km="ឈប់ពឹងតែលើភ្លើងមួយភ្លែត — បង្កើតទម្លាប់តូចដែលអ្នកអាចធ្វើបាន សូម្បីតែថ្ងៃហត់បំផុត!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=SLATE_BLUE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកអាចចាប់ផ្តើមអនុវត្តថ្ងៃនេះ",
                    body_km="១. គណិតវិទ្យា 1.01^365 = 37.8×  •  ២. បង្កើតអត្តសញ្ញាណថ្មី  •  ៣. ក្បួន ២ នាទី & Never Miss Twice",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=1445, foot_y=912, scale=0.98, role="dara",
                    default_pose="timer_start",
                    poses_by_slot={0: "point_left", 1: "timer_start"},
                    facing=-1,
                ),
                HabitStickman(
                    name="វិជ្ជា", x=1650, foot_y=912, scale=0.98, role="vichea",
                    default_pose="trophy_win",
                    poses_by_slot={0: "check_notebook", 1: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — BIG GOAL CRASH VS 1% SYSTEM ─────────
    if key == "yt_daily_vs_crash":
        return HabitScene(
            key=key,
            kicker="CHAPTER 01 • SYSTEM VS MOTIVATION",
            headline_km="ភាពទៀងទាត់ (System) ឈ្នះភាពខ្លាំងក្លាមួយឆាវ (Motivation)!",
            subtitle_km="ធ្វើតិចតែរាល់ថ្ងៃ នឹងនាំអ្នកទៅឆ្ងាយជាង ធ្វើច្រើនតែមួយសប្តាហ៍",
            accent_rgb=EMERALD_GROW,
            crash_widget=DailyVsCrashWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=RUST_FAIL,
                    tag="MOTIVATION", metric="SHORT BURST",
                    title_km="ពឹងលើអារម្មណ៍រំភើបមួយភ្លែត",
                    body_km="ថ្ងៃណារវល់ ឬ ហត់ភ្លាម ប្រព័ន្ធធំដួលរលំភ្លាម!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=EMERALD_GROW,
                    tag="1% SYSTEM", metric="EASY DAILY",
                    title_km="តូច ងាយធ្វើ សូម្បីថ្ងៃហត់",
                    body_km="ផ្តោតលើសកម្មភាពងាយៗ ដែលអ្នកមិនអាចរកលេសគេចបាន!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=SLATE_BLUE,
                    tag="CONSISTENCY", metric="LONG WIN",
                    title_km="ភាពទៀងទាត់ឈ្នះរយៈពេលវែង",
                    body_km="១% តូចៗរាល់ថ្ងៃ ក្លាយជាអំណាចផ្លាស់ប្តូរជីវិតធំ!",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="វិជ្ជា", x=1650, foot_y=912, scale=0.95, role="vichea",
                    default_pose="check_notebook",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 TRAPS THAT KILL NEW HABITS ─────────
    if key == "yt_three_habit_traps":
        return HabitScene(
            key=key,
            kicker="CHAPTER 02 • 3 HABIT TRAPS",
            headline_km="អន្ទាក់ ៣ យ៉ាងដែលសម្លាប់ទម្លាប់ល្អរបស់អ្នក មុនដល់សប្តាហ៍ទី ២!",
            subtitle_km="បើអ្នកធ្លាប់ប្តេជ្ញាហើយបោះបង់ញឹកញាប់ ប្រហែលជាកំពុងជាប់អន្ទាក់មួយក្នុងចំណោម ៣ នេះ",
            accent_rgb=RUST_FAIL,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=RUST_FAIL,
                    tag="TRAP #1 • TOO MUCH AT ONCE", metric="OVERLOAD",
                    title_km="១. ចង់ផ្លាស់ប្តូរអ្វីៗទាំងអស់ក្នុងពេលតែមួយ",
                    body_km="ខួរក្បាលប្រឆាំងនឹងការប្រើថាមពលច្រើនពេក → ចាប់ផ្តើម ៥ រឿង ចប់សូន្យ!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="TRAP #2 • ALL OR NOTHING", metric="0 OR 100%",
                    title_km="២. ផ្នត់គំនិត «សូន្យ ឬ មួយរយ»៖ ខកតែ ១ ថ្ងៃ ក៏បោះបង់ទាំងអស់",
                    body_km="ខក ១ ថ្ងៃមិនមែនបរាជ័យទេ — ការគិតថាចាញ់ហើយឈប់ធ្វើ ទើបជាបរាជ័យពិត!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=SLATE_BLUE,
                    tag="TRAP #3 • IMPATIENCE", metric="TOO SOON",
                    title_km="៣. រំពឹងឃើញលទ្ធផលធំក្នុង ១ សប្តាហ៍ ហើយអស់កម្លាំងចិត្ត",
                    body_km="គ្រាប់ពូជត្រូវការពេលចាក់ឫសក្រោមដីមុន — ផ្លែផ្កាតែងមកក្រោយការអត់ធ្មត់!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=1625, foot_y=912, scale=0.98, role="dara",
                    default_pose="burnout_tired",
                    poses_by_slot={0: "burnout_tired", 1: "explain_calm", 2: "timer_start"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE 1.01^365 COMPOUND CURVE ─────────
    if key == "yt_compound_chart":
        return HabitScene(
            key=key,
            kicker="CHAPTER 03 • 1% COMPOUND MATH",
            headline_km="គណិតវិទ្យា ៣៦៥ ថ្ងៃ៖ 1.01^365 = 37.8× vs 0.99^365 = 0.03!",
            subtitle_km="ភាពខុសគ្នាតូច ១% រៀងរាល់ថ្ងៃ បង្កើតគម្លាតដ៏ធំមហាសាលក្នុងរយៈពេលតែ ១ ឆ្នាំ",
            accent_rgb=EMERALD_GROW,
            compound_widget=Compound1PercentChartWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=RUST_FAIL,
                    tag="DOWN 1% DAILY", metric="0.03×",
                    title_km="អន់ជាង ១% រាល់ថ្ងៃ → ធ្លាក់ដល់ 0.03",
                    body_km="ខ្ជិលបន្តិចម្ដងៗមើលមិនឃើញភ្លាម តែ ១ ឆ្នាំក្រោយធ្លាក់ស្ទើរសូន្យ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=EMERALD_GROW,
                    tag="UP 1% DAILY", metric="37.8×",
                    title_km="ល្អជាង ១% រាល់ថ្ងៃ → កើន 37.8 ដង!",
                    body_km="ការប្រាក់សមាសនៃទម្លាប់ល្អ ធ្វើឲ្យអ្នកផ្លាស់ប្តូរទាំងស្រុង!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=OCHRE_GOLD,
                    tag="BREAKTHROUGH", metric="DON'T QUIT",
                    title_km="កុំឈប់មុនថ្ងៃផ្ទុះលទ្ធផល",
                    body_km="ដំបូងស្ងាត់បន្តិច តែទ្រាំឆ្លងកាត់ ខ្សែកោងនឹងឡើងខ្ពស់ត្រដែត!",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="វិជ្ជា", x=1650, foot_y=912, scale=0.95, role="vichea",
                    default_pose="trophy_win",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — BUILD IDENTITY, NOT JUST GOALS ─────────
    if key == "yt_identity_shift":
        return HabitScene(
            key=key,
            kicker="CHAPTER 04 • IDENTITY SHIFT",
            headline_km="កុំផ្តោតតែលើគោលដៅ — ចូរកសាង «អត្តសញ្ញាណថ្មី» របស់អ្នក!",
            subtitle_km="រាល់សកម្មភាពតូចៗប្រចាំថ្ងៃ គឺជាសន្លឹកឆ្នោតបោះឲ្យមនុស្សថ្មីដែលអ្នកចង់ក្លាយជា",
            accent_rgb=SLATE_BLUE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=OCHRE_GOLD,
                    tag="OUTCOME VS IDENTITY", metric="WHO AM I?",
                    title_km="១. ប្តូរគោលដៅ → អត្តសញ្ញាណ",
                    body_km="• មិនមែន៖ «ខ្ញុំចង់អានសៀវភៅ ១០ ក្បាល»\n• តែគឺ៖ «ខ្ញុំជាមនុស្សចូលចិត្តអានរៀងរាល់ថ្ងៃ!»",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=SLATE_BLUE,
                    tag="DAILY VOTES", metric="+1 VOTE",
                    title_km="២. រាល់ទម្លាប់តូច = ១ សន្លឹកឆ្នោត",
                    body_km="• អាន ២ ទំព័រ = បោះឆ្នោតឲ្យអ្នកអាន\n• សន្សំ ៥,០០០៛ = បោះឆ្នោតឲ្យអ្នកគ្រប់គ្រងលុយ!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=EMERALD_GROW,
                    tag="NATURAL HABIT • ធ្វើដោយធម្មជាតិ", metric="AUTO-PILOT",
                    title_km="ពេលទម្លាប់ក្លាយជាអត្តសញ្ញាណ អ្នកលែងត្រូវការបង្ខំខ្លួនឯងទៀតហើយ!",
                    body_km="ភស្តុតាងតូចៗរាល់ថ្ងៃ កសាងទំនុកចិត្តពិតប្រាកដថា «ខ្ញុំពិតជាអាចផ្លាស់ប្តូរខ្លួនឯងបាន!»",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=1625, foot_y=912, scale=0.98, role="dara",
                    default_pose="check_notebook",
                    poses_by_slot={0: "explain_calm", 1: "check_notebook", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — THE 2-MINUTE RULE MATRIX ─────────
    if key == "yt_two_minute_matrix":
        return HabitScene(
            key=key,
            kicker="CHAPTER 05 • 2-MINUTE RULE",
            headline_km="ក្បួន ២ នាទី & «កុំខក ២ ដងជាប់គ្នា»៖ អាថ៌កំបាំងចាប់ផ្តើមភ្លាម!",
            subtitle_km="បង្រួមទម្លាប់ធំឲ្យតូចបំផុត រហូតដល់ការចាប់ផ្តើមចំណាយពេលមិនដល់ ២ នាទី",
            accent_rgb=SLATE_BLUE,
            rule2m_widget=TwoMinuteRuleMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=SLATE_BLUE,
                    tag="RULE #1 • SHRINK", metric="2 PAGES",
                    title_km="អាន ១ ក្បាល → អាន ២ ទំព័រ",
                    body_km="អ្វីដែលលំបាកបំផុត គឺការបើកសៀវភៅចាប់ផ្តើម!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="RULE #2 • CUE", metric="5 MIN WALK",
                    title_km="រត់ 5km → ពាក់ស្បែកជើង & ដើរ",
                    body_km="បង្កើតទម្លាប់ «បង្ហាញខ្លួន» មុននឹងបង្កើនល្បឿន!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=EMERALD_GROW,
                    tag="RULE #3 • STREAK", metric="NO 2X MISS",
                    title_km="កុំខកខាន ២ ដងជាប់គ្នា",
                    body_km="ខក ១ ថ្ងៃជាធម្មតា — ស្អែកត្រូវតែធ្វើវិញភ្លាម!",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="វិជ្ជា", x=1650, foot_y=912, scale=0.95, role="vichea",
                    default_pose="timer_start",
                    poses_by_slot={0: "point_left", 1: "timer_start", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — DESIGN YOUR ENVIRONMENT ─────────
    if key == "yt_environment_design":
        return HabitScene(
            key=key,
            kicker="CHAPTER 06 • ENVIRONMENT DESIGN",
            headline_km="បរិយាកាសល្អ ឈ្នះកម្លាំងចិត្ត! រៀបចំម្ដង រីកចម្រើនរាល់ថ្ងៃ",
            subtitle_km="មនុស្សជោគជ័យមិនមែនមានវិន័យខ្ពស់ជាងអ្នកទេ — តែគេរៀបចំកន្លែងរស់នៅឲ្យងាយធ្វើទម្លាប់ល្អ",
            accent_rgb=OCHRE_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=EMERALD_GROW,
                    tag="GOOD HABITS • ធ្វើឲ្យងាយធ្វើ", metric="LOW FRICTION",
                    title_km="ដាក់ទម្លាប់ល្អនៅនឹងមុខភ្នែក",
                    body_km="• ដាក់សៀវភៅលើខ្នើយមុនចូលគេង\n• ដាក់ដបទឹកធំនៅលើតុធ្វើការ\n• ត្រៀមស្បែកជើងកីឡានៅមាត់ទ្វារ!",
                    bar_ratio=0.82,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=RUST_FAIL,
                    tag="BAD HABITS • ធ្វើឲ្យពិបាកធ្វើ", metric="HIGH FRICTION",
                    title_km="បន្ថែមឧបសគ្គឲ្យទម្លាប់អាក្រក់",
                    body_km="• ដាក់ទូរស័ព្ទសាកថ្មនៅឆ្ងាយពីគ្រែ\n• លុប ឬ លាក់ App ដែលលួចពេលវេលា\n• កុំទុកនំផ្អែមនៅលើតុធ្វើការ!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=SLATE_BLUE,
                    tag="AUTO-PILOT • ស្វ័យប្រវត្តិ", metric="DESIGN IT",
                    title_km="រៀបចំបន្ទប់ & តុធ្វើការឲ្យឆ្លាត — ទម្លាប់ល្អនឹងកើតឡើងដោយស្វ័យប្រវត្តិ!",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=1625, foot_y=912, scale=0.98, role="dara",
                    default_pose="check_notebook",
                    poses_by_slot={0: "explain_calm", 1: "check_notebook", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_habit_rules_outro":
        return HabitScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចនៃទម្លាប់ ១% — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអនុវត្តចាប់ពីថ្ងៃនេះ ដើម្បីឃើញការផ្លាស់ប្តូរ 37.8× នៅឆ្នាំក្រោយ",
            accent_rgb=EMERALD_GROW,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=SLATE_BLUE,
                    tag="RULES 1 – 3 • START SMALL", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ចាប់ផ្តើមទម្លាប់ថ្មី",
                    body_km="១. ចាប់ផ្តើមតូច ១% ជារៀងរាល់ថ្ងៃ\n២. បង្កើតប្រព័ន្ធ (System) មិនពឹងតែអារម្មណ៍\n៣. ប្រើក្បួន ២ នាទី (អាន ២ ទំព័រ)",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=EMERALD_GROW,
                    tag="RULES 4 – 5 • KEEP IT GOING", metric="4 • 5",
                    title_km="២ ច្បាប់រក្សាទម្លាប់ឲ្យជាប់",
                    body_km="៤. កុំខកខាន ២ ដងជាប់គ្នា (Never Miss Twice)\n៥. រៀបចំបរិយាកាសឲ្យទម្លាប់ល្អងាយធ្វើ\n→ ១ ឆ្នាំក្រោយ កើន 37.8×!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=OCHRE_GOLD,
                    tag="SEASON 1 FINALE NEXT • EPISODE 10", metric="LIKE & SUB",
                    title_km="តើទម្លាប់តូច ១% ណាដែលអ្នកនឹងចាប់ផ្តើមថ្ងៃនេះ?",
                    body_km="Comment ចែករំលែកខាងក្រោម & Subscribe តាមដានភាគបញ្ចប់ ភាគទី ១០៖ ទម្ងន់ដែលអ្នកផ្ទះមិនបានឃើញ!",
                ),
            ],
            stickmen=[
                HabitStickman(
                    name="តារា", x=1532, foot_y=912, scale=0.88, role="dara",
                    default_pose="trophy_win",
                    poses_by_slot={0: "point_left", 1: "check_notebook", 2: "trophy_win"},
                    facing=-1,
                ),
                HabitStickman(
                    name="វិជ្ជា", x=1684, foot_y=912, scale=0.88, role="vichea",
                    default_pose="trophy_win",
                    poses_by_slot={0: "timer_start", 1: "check_notebook", 2: "trophy_win"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 9 scene key: {key}")

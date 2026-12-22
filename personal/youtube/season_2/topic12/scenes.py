"""
Personal YouTube Season 2 — Topic 12: 9 Warm Walnut & Amber Career Blueprint Scenes
Topic: ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ? ក្បួនបង្កើនតម្លៃខ្លួន & ប្រាក់ខែ ២–៣ ដង
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_career_blueprint import (
    AMBER_LEVER,
    CORAL_BUSY,
    EMERALD_VAL,
    SKY_BLUE,
    CareerScene,
    CareerStickman,
    EditorialCard,
    FlowArrow,
    HoursVsImpactCurveWidget,
    LeverageLadderWidget,
    RaisePrepMatrixWidget,
)


def build_topic12_scene(key: str) -> CareerScene:
    # ───────── SCENE 1: COLD OPEN — BUSY EVERY DAY, $0 RAISE ─────────
    if key == "yt_cold_open_busy":
        return CareerScene(
            key=key,
            kicker="CAREER BLUEPRINT • EPISODE 12",
            headline_km="មកមុនគេ ចេញក្រោយគេ ថែមម៉ោងរាល់ថ្ងៃ... តែចុងឆ្នាំប្រាក់ខែនៅដដែល?",
            subtitle_km="ហេតុអ្វីក្រុមហ៊ុនមិនបង់ប្រាក់ខែតាមចំនួនម៉ោងដែលអ្នកហត់ តែបង់តាមតម្លៃ & លទ្ធផល?",
            accent_rgb=CORAL_BUSY,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=CORAL_BUSY,
                    tag="HARD WORK ONLY", metric="OT DAILY",
                    title_km="មកមុនគេ • ចេញក្រោយគេ",
                    body_km="ធ្វើការថែមម៉ោងស្ទើររាល់ថ្ងៃ មិនដែលរអ៊ូ — គិតថាខំប៉ុណ្ណឹងមេនឹងឡើងប្រាក់ខែឲ្យ!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=AMBER_LEVER,
                    tag="YEAR-END SHOCK", metric="$0 RAISE",
                    title_km="ឯអ្នកថ្មីឡើងតំណែងមុនយើង!",
                    body_km="ដល់ចុងឆ្នាំប្រាក់ខែនៅដដែល តែអ្នកធ្វើការបាន ១ ឆ្នាំបែរជាឡើងប្រាក់ខែខ្ពស់ជាង!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=EMERALD_VAL,
                    tag="CORE TRUTH • ការពិតនៃប្រាក់ខែ", metric="VALUE > HRS",
                    title_km="ក្រុមហ៊ុនបង់ប្រាក់ខែតាម «តម្លៃ & លទ្ធផល» — មិនមែនតាមម៉ោងហត់ទេ!",
                    body_km="អ្នកដែលដោះស្រាយបញ្ហាធំ និងបង្កើតចំណូលឲ្យក្រុមហ៊ុន តែងតែទទួលបានប្រាក់ខែខ្ពស់ជាង!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=AMBER_LEVER),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=290, foot_y=912, scale=1.04, role="piseth",
                    default_pose="tired_laptop",
                    poses_by_slot={0: "tired_laptop", 1: "explain_calm", 2: "point_right"},
                    facing=1,
                ),
                CareerStickman(
                    name="សេដ្ឋ", x=1630, foot_y=912, scale=1.04, role="seth",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: TITLE COVER ─────────
    if key == "yt_title_cover":
        return CareerScene(
            key=key,
            kicker="SEASON 2 • EPISODE 12 • WORKING HARD VS IMPACT",
            headline_km="ខំធ្វើការចង់ស្លាប់ តែហេតុអ្វីមិនឡើងប្រាក់ខែ? ក្បួនបង្កើនតម្លៃ ២–៣ ដង",
            subtitle_km="ជណ្តើរតម្លៃ 4 កាំ • អន្ទាក់ប្រាក់ខែ 3 យ៉ាង • វិធីស្នើសុំឡើងប្រាក់ខែដោយទិន្នន័យ ROI",
            accent_rgb=AMBER_LEVER,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=AMBER_LEVER,
                    tag="HIGH-VALUE IMPACT", metric="2× – 3× PAY",
                    title_km="លក់ម៉ោង = ជាប់គាំង $400–$600 • បង្កើតតម្លៃ = ឡើងដល់ $2,000+",
                    body_km="ឈប់ចំណាយកម្លាំងញើសឈាមទៅលើការងារងាយជំនួស — ផ្តោតលើជំនាញកម្រ & លទ្ធផលច្បាស់!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=EMERALD_VAL,
                    tag="WHAT YOU WILL MASTER TODAY", metric="3 FRAMEWORKS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកអាចយកទៅអនុវត្តចាប់ពីសប្តាហ៍នេះ",
                    body_km="១. ជណ្តើរតម្លៃ 4 កាំ  •  ២. ក្រាហ្វប្រាក់ខែ 5 ឆ្នាំ  •  ៣. ប្រយោគស្នើឡើងប្រាក់ខែដ៏ឆ្លាត",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=1445, foot_y=912, scale=0.98, role="piseth",
                    default_pose="chart_up",
                    poses_by_slot={0: "point_left", 1: "chart_up"},
                    facing=-1,
                ),
                CareerStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=0.98, role="seth",
                    default_pose="celebrate_raise",
                    poses_by_slot={0: "chart_up", 1: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — 4-RUNG LEVERAGE LADDER ─────────
    if key == "yt_leverage_ladder":
        return CareerScene(
            key=key,
            kicker="CHAPTER 01 • LEVERAGE LADDER",
            headline_km="ជណ្តើរតម្លៃ ៤ កាំ៖ អ្នកកំពុងឈរនៅកាំណា? ($400 → $2,000+)",
            subtitle_km="កាន់តែពិបាករកអ្នកជំនួស និងកាន់តែប៉ះពាល់ចំណូលក្រុមហ៊ុន ប្រាក់ខែអ្នកកាន់តែឡើងខ្ពស់!",
            accent_rgb=AMBER_LEVER,
            ladder_widget=LeverageLadderWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_BUSY,
                    tag="RUNG #1 • HOURS", metric="$400/MO",
                    title_km="លក់តែម៉ោង & ធ្វើតាមបញ្ជា",
                    body_km="ងាយរកអ្នកផ្សេងមកធ្វើជំនួស ដូច្នេះប្រាក់ខែពិបាកឡើង!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=SKY_BLUE,
                    tag="RUNGS #2–3 • RARE", metric="$800–$1.2K",
                    title_km="ជំនាញកម្រ + បង្ហាញលទ្ធផល",
                    body_km="មានជំនាញពិសេស & កត់ភស្តុតាងស្នាដៃច្បាស់លាស់!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=EMERALD_VAL,
                    tag="RUNG #4 • IMPACT", metric="$2,000+",
                    title_km="បង្កើតចំណូល & សន្សំចំណាយ",
                    body_km="ក្រុមហ៊ុនមិនអាចខ្វះអ្នកបាន → ឡើងតំណែង & ប្រាក់ខែធំ!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=0.95, role="seth",
                    default_pose="chart_up",
                    poses_by_slot={0: "point_left", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 SALARY TRAPS ─────────
    if key == "yt_three_salary_traps":
        return CareerScene(
            key=key,
            kicker="CHAPTER 02 • 3 SALARY TRAPS",
            headline_km="អន្ទាក់ ៣ យ៉ាងដែលរាំងខ្ទប់អ្នកខំធ្វើការ មិនឲ្យឡើងប្រាក់ខែ!",
            subtitle_km="ប្រសិនបើអ្នកកំពុងធ្វើរឿងទាំង ៣ នេះ ទោះថែមម៉ោងច្រើនប៉ុណ្ណាក៏ប្រាក់ខែឡើងយឺតដែរ",
            accent_rgb=CORAL_BUSY,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=SKY_BLUE,
                    tag="TRAP #1 • SILENT WORKER", metric="INVISIBLE",
                    title_km="១. ធ្វើការល្អតែស្ងាត់ៗ — គិតថាមេនឹងមើលឃើញដោយខ្លួនឯង",
                    body_km="មេរវល់ដោះស្រាយបញ្ហាធំៗជានិច្ច បើអ្នកមិនរាយការណ៍លទ្ធផល គាត់មិនដឹងពីតម្លៃអ្នកទេ!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=CORAL_BUSY,
                    tag="TRAP #2 • BUSY VS VALUABLE", metric="LOW ROI",
                    title_km="២. ច្រឡំភាព «រវល់» ថាជាភាព «មានតម្លៃ»",
                    body_km="ធ្វើកិច្ចការតូចតាចរាប់សិបមុខ តែគ្មានមួយណាជួយក្រុមហ៊ុនរកចំណូលបន្ថែម ឬ កាត់បន្ថយចំណាយ!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=AMBER_LEVER,
                    tag="TRAP #3 • ZERO UPSKILL", metric="1 YR × 3",
                    title_km="៣. មិនរៀនជំនាញថ្មី ៣ ឆ្នាំជាប់គ្នា (បទពិសោធន៍ ១ ឆ្នាំ × ៣)",
                    body_km="ទីផ្សារផ្លាស់ប្តូរលឿនណាស់ — ធ្វើកិច្ចការដដែលៗ ៣ ឆ្នាំ មិនមែនជាបទពិសោធន៍ ៣ ឆ្នាំទេ!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=1625, foot_y=912, scale=0.98, role="piseth",
                    default_pose="tired_laptop",
                    poses_by_slot={0: "tired_laptop", 1: "explain_calm", 2: "chart_up"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — 5-YEAR SALARY CURVE ─────────
    if key == "yt_salary_curve":
        return CareerScene(
            key=key,
            kicker="CHAPTER 03 • 5-YEAR CURVE",
            headline_km="ប្រាក់ខែ ៥ ឆ្នាំ៖ ខំថែមម៉ោង (~$600) vs បង្កើនតម្លៃ ($2,000+)!",
            subtitle_km="គម្លាតរវាងមនុស្ស ២ នាក់ មិនមែននៅលើភាពឧស្សាហ៍ទេ — តែនៅលើយុទ្ធសាស្ត្របង្កើតតម្លៃ",
            accent_rgb=EMERALD_VAL,
            curve_widget=HoursVsImpactCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_BUSY,
                    tag="HOURS ONLY", metric="~$600",
                    title_km="ខំថែមម៉ោងតែមិនរៀនថ្មី",
                    body_km="៥ ឆ្នាំក្រោយ ប្រាក់ខែឡើងយឺត និងជាប់គាំង!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=EMERALD_VAL,
                    tag="HIGH LEVERAGE", metric="$2,000+",
                    title_km="ជំនាញកម្រ + បង្ហាញ Impact",
                    body_km="ប្រាក់ខែអាចឡើង ២–៣ ដង ក្នុងរយៈពេលតែ ៥ ឆ្នាំ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=AMBER_LEVER,
                    tag="STRATEGY", metric="WORK SMART",
                    title_km="យុទ្ធសាស្ត្រឈ្នះកម្លាំងបាយ",
                    body_km="ធ្វើការឆ្លាត + កន្លែងត្រូវ = អនាគតខុសគ្នាដាច់!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=0.95, role="seth",
                    default_pose="celebrate_raise",
                    poses_by_slot={0: "point_left", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — VISIBILITY & PROOF ─────────
    if key == "yt_visibility_rule":
        return CareerScene(
            key=key,
            kicker="CHAPTER 04 • VISIBILITY RULE",
            headline_km="ធ្វើការល្អ ≠ មេដឹង! បង្កើត «បញ្ជីភស្តុតាងស្នាដៃ» រៀងរាល់ខែ",
            subtitle_km="ការបង្ហាញលទ្ធផលមិនមែនជាការអួតទេ — តែជាភាពវិជ្ជាជីវៈដែលធ្វើឲ្យមេងាយស្រួលអនុម័ត!",
            accent_rgb=SKY_BLUE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=SKY_BLUE,
                    tag="MONTHLY LOG", metric="NUMBERS",
                    title_km="១. កត់សមិទ្ធផលជាតួលេខរាល់ខែ",
                    body_km="• ជួយសន្សំពេលក្រុមបានប៉ុន្មានម៉ោង?\n• ជួយបង្កើនការលក់ ឬ កាត់បញ្ហាបានប៉ុន្មាន%?",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=AMBER_LEVER,
                    tag="SHORT UPDATE", metric="PROFESSIONAL",
                    title_km="២. ផ្ញើរបាយការណ៍ខ្លីៗជូនមេ",
                    body_km="• មិនមែនអួតទេ តែជាតម្លាភាពវិជ្ជាជីវៈ\n• ធ្វើឲ្យថ្នាក់ដឹកនាំមើលឃើញស្នាដៃអ្នកច្បាស់!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=EMERALD_VAL,
                    tag="REVIEW SEASON • ពេលពិនិត្យប្រាក់ខែ", metric="APPROVED",
                    title_km="ពេលដល់រដូវពិនិត្យប្រាក់ខែ អ្នកមានភស្តុតាងច្បាស់លាស់នៅក្នុងដៃ!",
                    body_km="មេមិនចាំបាច់ទាយទេ — គាត់មានទិន្នន័យពិតដើម្បីការពារការដំឡើងប្រាក់ខែជូនអ្នកទៅ HR!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=1625, foot_y=912, scale=0.98, role="piseth",
                    default_pose="chart_up",
                    poses_by_slot={0: "explain_calm", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-STEP RAISE PREP MATRIX ─────────
    if key == "yt_raise_matrix":
        return CareerScene(
            key=key,
            kicker="CHAPTER 05 • 3 RAISE STEPS",
            headline_km="តារាងផ្លាស់ប្តូរ ៣ ជំហាន៖ ពី «រង់ចាំ» មកជា «អ្នកទទួលប្រាក់ខែខ្ពស់»",
            subtitle_km="រៀបចំខ្លួនឲ្យដូចជាអ្នកជំនាញអាជីព មុននឹងឈានជើងចូលបន្ទប់ចរចាប្រាក់ខែ",
            accent_rgb=EMERALD_VAL,
            matrix_widget=RaisePrepMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=SKY_BLUE,
                    tag="STEP #1 • TRACK", metric="PROOF LOG",
                    title_km="កត់ & បង្ហាញលទ្ធផលប្រចាំខែ",
                    body_km="បង្កើតទិន្នន័យពិតជំនួសការអង្គុយចាំដោយស្ងាត់ៗ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=AMBER_LEVER,
                    tag="STEP #2 • GROW", metric="RARE SKILL",
                    title_km="រៀនជំនាញកម្រដែលទីផ្សារត្រូវការ",
                    body_km="AI • Automation • Data • Sales — បង្កើនតម្លៃខ្លួនទ្វេដង!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=EMERALD_VAL,
                    tag="STEP #3 • NEGOTIATE", metric="SHOW ROI",
                    title_km="សុំឡើងប្រាក់ខែដោយបង្ហាញ ROI",
                    body_km="ផ្តោតលើអ្វីដែលអ្នកជួយក្រុមហ៊ុន មិនមែនរឿងចំណាយផ្ទាល់ខ្លួន!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=0.95, role="seth",
                    default_pose="chart_up",
                    poses_by_slot={0: "point_left", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — EXACT SCRIPT TO ASK OR MOVE ─────────
    if key == "yt_how_to_ask_raise":
        return CareerScene(
            key=key,
            kicker="CHAPTER 06 • ASK SMARTLY",
            headline_km="ប្រយោគស្នើឡើងប្រាក់ខែដ៏ឆ្លាត — & ពេលណាគួរផ្លាស់ទៅឱកាសថ្មី!",
            subtitle_km="ដបទឹកសុទ្ធ ១ ដប នៅផ្សារ ៥០០៛ តែនៅអាកាសយានដ្ឋាន $2 — កន្លែងដែលអ្នកឈរកំណត់តម្លៃអ្នក!",
            accent_rgb=AMBER_LEVER,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=EMERALD_VAL,
                    tag="SMART SCRIPT • ប្រយោគស្នើសុំ", metric="ASK RIGHT",
                    title_km="របៀបស្នើឡើងប្រាក់ខែវិជ្ជាជីវៈ",
                    body_km="• «៦ ខែមុន ខ្ញុំបានជួយដោះស្រាយបញ្ហា X & Y»\n• «ខ្ញុំចង់រីកចម្រើនយូរអង្វែងជាមួយក្រុមហ៊ុន»\n• «តើត្រូវធ្វើអ្វីបន្ថែម ដើម្បីឈានដល់ប្រាក់ខែថ្មី?»",
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=AMBER_LEVER,
                    tag="NEW ARENA • ផ្លាស់កន្លែងឈរ", metric="MOVE UP",
                    title_km="ពេលណាគួរស្វែងរកឱកាសថ្មី?",
                    body_km="• បង្កើនជំនាញ & បង្ហាញលទ្ធផលអស់ពីសមត្ថភាព\n• តែក្រុមហ៊ុននៅតែគ្មានផែនការឡើងតំណែង/ប្រាក់ខែ\n• កុំខ្លាចដើរចេញទៅកន្លែងដែលឲ្យតម្លៃអ្នក!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=SKY_BLUE,
                    tag="WATER BOTTLE LAW • ច្បាប់ដបទឹកសុទ្ធ", metric="YOUR ARENA",
                    title_km="ដបទឹកដូចគ្នា តែនៅកន្លែងផ្សេងគ្នា តម្លៃខុសគ្នាដល់ ១០ ដង — រើសកន្លែងឈរឲ្យត្រូវ!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=1625, foot_y=912, scale=0.98, role="piseth",
                    default_pose="celebrate_raise",
                    poses_by_slot={0: "explain_calm", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_career_rules_outro":
        return CareerScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចបង្កើនប្រាក់ខែ ២–៣ ដង — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអនុវត្តចាប់ពីសប្តាហ៍នេះ ដើម្បីផ្លាស់ប្តូរអនាគតអាជីព & ចំណូលរបស់អ្នក",
            accent_rgb=AMBER_LEVER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=SKY_BLUE,
                    tag="RULES 1 – 3 • BUILD VALUE", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់បង្កើនតម្លៃខ្លួន",
                    body_km="១. បង្កើតតម្លៃ & Impact មិនមែនលក់តែម៉ោង\n២. រៀនជំនាញកម្រថ្មីរៀងរាល់ឆ្នាំ\n៣. កត់ត្រាសមិទ្ធផលជាតួលេខរាល់ខែ",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=EMERALD_VAL,
                    tag="RULES 4 – 5 • GET PAID", metric="4 • 5",
                    title_km="២ ច្បាប់ទទួលប្រាក់ខែស័ក្តិសម",
                    body_km="៤. ស្នើឡើងប្រាក់ខែដោយភស្តុតាង ROI\n៥. ហ៊ានផ្លាស់ទៅកន្លែងដែលឲ្យតម្លៃអ្នក\n→ បង្កើនប្រាក់ខែ ២–៣ ដង!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=AMBER_LEVER,
                    tag="COMMUNITY QUESTION • EPISODE 13 NEXT", metric="LIKE & SUB",
                    title_km="តើជំនាញអ្វីដែលអ្នកកំពុងរៀនដើម្បីឡើងប្រាក់ខែឆ្នាំនេះ?",
                    body_km="Comment ខាងក្រោម & Subscribe តាមដានភាគទី ១៣៖ មិត្តភក្តិខ្ចីលុយ — ឲ្យក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!",
                ),
            ],
            stickmen=[
                CareerStickman(
                    name="ពិសិដ្ឋ", x=1532, foot_y=912, scale=0.88, role="piseth",
                    default_pose="celebrate_raise",
                    poses_by_slot={0: "point_left", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
                CareerStickman(
                    name="សេដ្ឋ", x=1684, foot_y=912, scale=0.88, role="seth",
                    default_pose="celebrate_raise",
                    poses_by_slot={0: "explain_calm", 1: "chart_up", 2: "celebrate_raise"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Season 2 Topic 12 scene key: {key}")

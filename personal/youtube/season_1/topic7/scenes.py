"""
Personal YouTube Season 1 — Topic 7: 9 Soft Twilight-Lavender & Warm Ivory Mind-Studio Scenes
Topic: កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_comparison import (
    CALM_TEAL,
    IRIS_PLUM,
    ROSE_ENVY,
    SOFT_BLUE,
    SUNSET_AMBER,
    ComparisonDetoxMatrixWidget,
    EditorialCard,
    FlowArrow,
    HighlightVsBehindWidget,
    MindScene,
    MindStickman,
    TimelineBloomWidget,
)


def build_topic7_scene(key: str) -> MindScene:
    # ───────── SCENE 1: COLD OPEN — THE 2-MINUTE MOOD KILLER ─────────
    if key == "yt_cold_open_compare":
        return MindScene(
            key=key,
            kicker="MINDSET & PEACE • EPISODE 07",
            headline_km="ព្រឹកឡើងអារម្មណ៍ល្អសោះ តែអូសមើល Feed ២ នាទី... ស្រាប់តែធ្លាក់ទឹកចិត្ត?",
            subtitle_km="ហេតុអ្វីយើងចូលចិត្តប្រៀបធៀបជីវិតពិតរបស់ខ្លួនឯង ជាមួយឈុតឆាកល្អបំផុតរបស់អ្នកដទៃ?",
            accent_rgb=ROSE_ENVY,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=SOFT_BLUE,
                    tag="2-MIN SCROLL", metric="HIGHLIGHT",
                    title_km="ឃើញគេរៀបការ ទិញផ្ទះ ឡើងតំណែង",
                    body_km="គ្រាន់តែបើកទូរស័ព្ទពេលព្រឹក ឃើញតែស្នាមញញឹម និងជោគជ័យរបស់មិត្តភក្តិជុំវិញខ្លួន!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=ROSE_ENVY,
                    tag="MOOD DROP", metric="SELF-DOUBT",
                    title_km="«ហេតុអ្វីអាយុប៉ុនគ្នា តែគេទៅលឿនម្ល៉េះ?»",
                    body_km="អារម្មណ៍ស្ងប់ចិត្តរលាយបាត់ភ្លាម — ចាប់ផ្តើមសង្ស័យលើសមត្ថភាព និងតម្លៃខ្លួនឯង!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="CORE TRUTH • ការពិតនៃការប្រៀបធៀប", metric="1% vs 99%",
                    title_km="អ្នកមិនបានយឺតទេ — ការប្រៀបធៀបនេះអយុត្តិធម៌តាំងពីដំបូង!",
                    body_km="ព្រោះអ្នកកំពុងយកជីវិតពិត ៩៩% ក្រោយឆាករបស់អ្នក មកប្រៀបនឹងឈុតកាត់ត ១% ល្អបំផុតរបស់គេ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=ROSE_ENVY),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=290, foot_y=912, scale=1.04, role="lina",
                    default_pose="phone_down",
                    poses_by_slot={0: "phone_down", 1: "sad_compare", 2: "point_right"},
                    facing=1,
                ),
                MindStickman(
                    name="ពិសិដ្ឋ", x=1630, foot_y=912, scale=1.04, role="piseth",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "water_garden"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return MindScene(
            key=key,
            kicker="SEASON 1 • EPISODE 7 • STOP COMPARING YOUR LIFE",
            headline_km="កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ! ស្តារសន្តិភាពផ្លូវចិត្តឡើងវិញ",
            subtitle_km="ឈប់យកក្រោយឆាកយើង មកប្រៀបនឹងរូបភាពល្អបំផុតរបស់គេ — ផ្តោតលើរដូវកាលរីកផ្កាខ្លួនឯង",
            accent_rgb=IRIS_PLUM,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=IRIS_PLUM,
                    tag="PEACE OVER ENVY", metric="SELF-WORTH",
                    title_km="ល្បិច ១% លើអ៊ីនធឺណិត ≠ ជីវិតពិតពេញលេញរបស់មនុស្សម្នាក់",
                    body_km="ឈ្នះអារម្មណ៍ច្រណែន ដោយយល់ពីភាពពិតក្រោយឆាក និងឈប់រត់ដេញតាមនាឡិកាជីវិតអ្នកដទៃ!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 FRAMEWORKS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកនឹងទទួលបានក្នុងភាគទី ៧ នេះ",
                    body_km="១. Highlight 1% vs 99% ពិត  •  ២. នាឡិកាជីវិត & ដើមឫស្សី  •  ៣. វិធី Detox ៣ ជំហាន",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=1445, foot_y=912, scale=0.98, role="lina",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "mirror_check"},
                    facing=-1,
                ),
                MindStickman(
                    name="ពិសិដ្ឋ", x=1650, foot_y=912, scale=0.98, role="piseth",
                    default_pose="water_garden",
                    poses_by_slot={0: "water_garden", 1: "celebrate_peace"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — HIGHLIGHT REEL 1% VS BEHIND-THE-SCENES 99% ─────────
    if key == "yt_highlight_vs_bts":
        return MindScene(
            key=key,
            kicker="CHAPTER 01 • HIGHLIGHT VS REALITY",
            headline_km="រូបភាពពិត៖ ១% លើឆាក (Highlight) vs ៩៩% ក្រោយឆាក (Reality)",
            subtitle_km="គ្មាននរណាបង្ហោះយប់ដែលគេយំ បំណុលដែលគេសង ឬ កំហុសដែលគេធ្លាប់ដួលនោះទេ",
            accent_rgb=IRIS_PLUM,
            stage_widget=HighlightVsBehindWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=ROSE_ENVY,
                    tag="ON STAGE", metric="1% REEL",
                    title_km="ឈុតកាត់តល្អបំផុតលើអនឡាញ",
                    body_km="ស្នាមញញឹម ផ្ទះស្អាត ឡានថ្មី និងដំណើរកម្សាន្តដែលជ្រើសរើសរួច!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="REAL LIFE", metric="99% BTS",
                    title_km="ការពិតដែលលាក់នៅក្រោយឆាក",
                    body_km="យប់ហត់នឿយ សម្ពាធបំណុល ការបរាជ័យ និងការខិតខំស្ងាត់ៗ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=IRIS_PLUM,
                    tag="UNFAIR MATCH", metric="STOP IT",
                    title_km="កុំប្រៀប ៩៩% យើង នឹង ១% គេ",
                    body_km="ការប្រៀបធៀបនេះអយុត្តិធម៌តាំងពីដំបូង — ឈប់ធ្វើបាបចិត្តខ្លួនឯង!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="ពិសិដ្ឋ", x=1650, foot_y=912, scale=0.95, role="piseth",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "water_garden"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 HIDDEN COSTS OF CONSTANT COMPARISON ─────────
    if key == "yt_comparison_costs":
        return MindScene(
            key=key,
            kicker="CHAPTER 02 • 3 HIDDEN COSTS",
            headline_km="តម្លៃបង់សម្ងាត់ ៣ យ៉ាង ពេលអ្នកចូលចិត្តប្រៀបធៀបខ្លួនឯងរាល់ថ្ងៃ",
            subtitle_km="រាល់នាទីដែលអ្នកផ្តោតលើជោគជ័យអ្នកដទៃ គឺជានាទីដែលអ្នកដកថាមពលពីអនាគតខ្លួនឯង",
            accent_rgb=ROSE_ENVY,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=ROSE_ENVY,
                    tag="COST #1 • STOLEN JOY", metric="NO PEACE",
                    title_km="១. វាលួចសម្លាប់ក្តីរីករាយលើអ្វីដែលអ្នកខំរកបានដោយញើសឈាម",
                    body_km="ទោះថ្ងៃនេះជីវិតអ្នកល្អជាងឆ្នាំមុនច្រើនប៉ុណ្ណា ក៏អ្នកនៅតែមានអារម្មណ៍ថា «មិនទាន់គ្រប់គ្រាន់»!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=SUNSET_AMBER,
                    tag="COST #2 • STATUS DEBT", metric="LOST $$$",
                    title_km="២. ជំរុញឲ្យចាយលុយលើរបស់មិនចាំបាច់ ដើម្បីរត់ដេញតាមល្បឿនគេ",
                    body_km="ទិញរបស់ថ្លៃៗហួសសមត្ថភាពដើម្បីកុំឲ្យចាញ់គេ → ចុងក្រោយអ្នកជាអ្នកបង់បំណុលតែម្នាក់ឯង!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=IRIS_PLUM,
                    tag="COST #3 • BROKEN FOCUS", metric="DRAINED",
                    title_km="៣. ខាតពេលវេលា និងបាត់បង់ការផ្តោតអារម្មណ៍លើគោលដៅខ្លួនឯង",
                    body_km="ថាមពលដែលគួរយកទៅរៀនជំនាញថ្មី និងកសាងទ្រព្យ ត្រូវចំណាយអស់ទៅលើការច្រណែន!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=1625, foot_y=912, scale=0.98, role="lina",
                    default_pose="sad_compare",
                    poses_by_slot={0: "sad_compare", 1: "phone_down", 2: "explain_calm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — DIFFERENT TIMELINES, SAME WORTH ─────────
    if key == "yt_timeline_bloom":
        return MindScene(
            key=key,
            kicker="CHAPTER 03 • YOUR OWN TIMELINE",
            headline_km="ជីវិតមិនមែនការប្រណាំងផ្លូវតែមួយទេ — ម្នាក់ៗមានរដូវកាលរីកផ្កាផ្សេងគ្នា!",
            subtitle_km="អ្នកខ្លះរីកនៅអាយុ ២២ • អ្នកខ្លះចាក់ឫសជ្រៅ ហើយរីករឹងមាំនៅអាយុ ៣០ ឬ ៣៥",
            accent_rgb=CALM_TEAL,
            bloom_widget=TimelineBloomWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=SUNSET_AMBER,
                    tag="EARLY BLOOM", metric="AGE 22",
                    title_km="អ្នកខ្លះរីកផ្កាលឿនតាំងពីក្មេង",
                    body_km="ចំណុចចាប់ផ្តើម & ឱកាសម្នាក់ៗខុសគ្នា កុំប្រើនាឡិកាគេមកវាស់ខ្លួនឯង!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="LATE BLOOM", metric="AGE 30–35",
                    title_km="រីកនៅអាយុ ៣០+ មិនមែនចាញ់ទេ",
                    body_km="បទពិសោធន៍ ភាពចាស់ទុំ និងជំនាញជ្រៅ ធ្វើឲ្យជោគជ័យកាន់តែរឹងមាំ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=IRIS_PLUM,
                    tag="BAMBOO LAW", metric="DEEP ROOTS",
                    title_km="ដើមឫស្សី៖ ចាក់ឫសជ្រៅមុនលូត",
                    body_km="ឆ្នាំដែលអ្នកស្ងាត់ៗរៀន និងតស៊ូ គឺជាឆ្នាំកំពុងចាក់ឫសការពារអនាគត!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="ពិសិដ្ឋ", x=1650, foot_y=912, scale=0.95, role="piseth",
                    default_pose="water_garden",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "water_garden"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — THE ONLY FAIR COMPARISON (YESTERDAY'S YOU) ─────────
    if key == "yt_yesterday_you":
        return MindScene(
            key=key,
            kicker="CHAPTER 04 • COMPARE WITH YOURSELF",
            headline_km="ការប្រៀបធៀបតែមួយដែលយុត្តិធម៌៖ អ្នកថ្ងៃនេះ vs ខ្លួនអ្នក ១ ឆ្នាំមុន!",
            subtitle_km="ប្រសិនបើអ្នកពិតជាចង់ប្រៀបធៀប សូមដាក់កញ្ចក់មើលដំណើររីកចម្រើនផ្ទាល់ខ្លួន",
            accent_rgb=IRIS_PLUM,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=IRIS_PLUM,
                    tag="THE FAIR MIRROR", metric="1 YR AGO",
                    title_km="១. ប្រៀបអ្នកថ្ងៃនេះ នឹងឆ្នាំមុន",
                    body_km="• មានតែអ្នកម្នាក់គត់ដែលដឹងពីឧបសគ្គពិតរបស់ខ្លួន\n• ដូច្នេះគូប្រជែងពិតប្រាកដ គឺខ្លួនអ្នកកាលពីម្សិលមិញ!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=SOFT_BLUE,
                    tag="3 CHECK-INS", metric="CHECKLIST",
                    title_km="២. សំណួរឆ្លុះបញ្ចាំង ៣ យ៉ាង",
                    body_km="• ចិត្តស្ងប់ និងគ្រប់គ្រងអារម្មណ៍ល្អជាងមុនទេ?\n• ចេះសន្សំលុយ & រៀនជំនាញថ្មីល្អជាងមុនទេ?",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="SMALL DAILY WIN • ជ័យជម្នះពិតប្រាកដ", metric="+1 STEP",
                    title_km="រីកចម្រើនជាងម្សិលមិញតែ ១ ជំហានតូច = ជ័យជម្នះគ្មាននរណាដណ្តើមបាន!",
                    body_km="កុំមើលស្រាលការផ្លាស់ប្តូរតូចៗ — ៣៦៥ ជំហានតូចក្នុងមួយឆ្នាំ នឹងនាំអ្នកទៅដល់កន្លែងថ្មីដ៏អស្ចារ្យ!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=1625, foot_y=912, scale=0.98, role="lina",
                    default_pose="mirror_check",
                    poses_by_slot={0: "mirror_check", 1: "explain_calm", 2: "celebrate_peace"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-STEP COMPARISON DETOX MATRIX ─────────
    if key == "yt_detox_matrix":
        return MindScene(
            key=key,
            kicker="CHAPTER 05 • 3-STEP DETOX",
            headline_km="វិធីបន្សាបការប្រៀបធៀប ៣ ជំហាន៖ ប្តូរពីច្រណែន → មកជាចិត្តស្ងប់",
            subtitle_km="ចាប់ផ្តើមអនុវត្តចាប់ពីយប់នេះ ដើម្បីការពារថាមពលផ្លូវចិត្ត និងក្តីសុខប្រចាំថ្ងៃរបស់អ្នក",
            accent_rgb=CALM_TEAL,
            detox_widget=ComparisonDetoxMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=ROSE_ENVY,
                    tag="STEP #1 • CURATE", metric="MUTE NOW",
                    title_km="Mute គណនីបង្កឲ្យចិត្តមិនស្ងប់",
                    body_km="មិនមែនស្អប់គេទេ — តែការពារសុខភាពផ្លូវចិត្តខ្លួនឯងជាមុន!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=IRIS_PLUM,
                    tag="STEP #2 • REFRAME", metric="LEARN IT",
                    title_km="ប្តូរច្រណែន → ជាការរៀនសូត្រ",
                    body_km="សួរខ្លួនឯង៖ «តើទម្លាប់ល្អអ្វីខ្លះដែលខ្ញុំអាចរៀនពីគាត់បាន?»",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=CALM_TEAL,
                    tag="STEP #3 • JOURNAL", metric="3 WINS/DAY",
                    title_km="កត់រឿងល្អ ៣ យ៉ាងរាល់យប់",
                    body_km="បង្វឹកខួរក្បាលឲ្យមើលឃើញអ្វីដែលយើងមាន ជាជាងអ្វីដែលខ្វះ!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="ពិសិដ្ឋ", x=1650, foot_y=912, scale=0.95, role="piseth",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "water_garden"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — PROTECTING YOUR GRATITUDE & PEACE ─────────
    if key == "yt_gratitude_shield":
        return MindScene(
            key=key,
            kicker="CHAPTER 06 • DAILY PEACE & GRATITUDE",
            headline_km="ឈប់ឈរមើលសួនផ្កាអ្នកដទៃ — យកទឹកនោះមកស្រោចសួនផ្កាខ្លួនឯង!",
            subtitle_km="សុភមង្គលពិតប្រាកដ កើតឡើងនៅពេលអ្នកចេះអរគុណដំណើរខ្លួនឯង និងដឹងពាក្យថា «គ្រប់គ្រាន់»",
            accent_rgb=SUNSET_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=CALM_TEAL,
                    tag="INNER CALM • ចិត្តស្ងប់ & ដឹងគុណ", metric="GRATITUDE",
                    title_km="ផលប្រយោជន៍ពេលចិត្តចេះដឹងគុណ",
                    body_km="• អារម្មណ៍ធូរស្រាល គេងលក់ស្រួលរាល់យប់\n• មានថាមពលវិជ្ជមានផ្ដោតលើការងារ & គ្រួសារ\n• ទំនាក់ទំនងកាន់តែកក់ក្តៅ គ្មានការច្រណែន!",
                    bar_ratio=0.78,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=SUNSET_AMBER,
                    tag="ENOUGH • ពាក្យថា «គ្រប់គ្រាន់»", metric="TRUE JOY",
                    title_km="តែងតែមានអ្នកមានជាងយើងជានិច្ច",
                    body_km="• រត់ដេញតាមមិនចេះឈប់ = ហត់ពេញមួយជីវិត\n• សុភមង្គលពិត = ដឹងថាពេលណាគ្រប់គ្រាន់\n• អបអរសាទរសមិទ្ធផលតូចៗដែលអ្នកមានថ្ងៃនេះ!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=IRIS_PLUM,
                    tag="GARDEN METAPHOR • ទស្សនវិជ្ជាសួនផ្កា", metric="BLOOM",
                    title_km="ស្រោចទឹកសួនផ្កាខ្លួនឯងឲ្យទៀងទាត់ — មិនយូរទេ វានឹងរីកស្គុះស្គាយយ៉ាងស្រស់ស្អាត!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=1625, foot_y=912, scale=0.98, role="lina",
                    default_pose="water_garden",
                    poses_by_slot={0: "explain_calm", 1: "water_garden", 2: "celebrate_peace"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_peace_rules_outro":
        return MindScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចឈប់ប្រៀបធៀបជីវិត — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអានរាល់ពេលមានអារម្មណ៍ថាខ្លួនឯងយឺតជាងគេ ដើម្បីរក្សាសន្តិភាពផ្លូវចិត្ត",
            accent_rgb=IRIS_PLUM,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=ROSE_ENVY,
                    tag="RULES 1 – 3 • PROTECT MIND", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ការពារចិត្តពីអនឡាញ",
                    body_km="១. អនឡាញ = ១% លើឆាក មិនមែនជីវិតពេញទេ\n២. គោរពរដូវកាល & នាឡិកាជីវិតផ្ទាល់ខ្លួន\n៣. ហ៊ាន Mute គណនីដែលបំបាក់ទឹកចិត្តអ្នក",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=CALM_TEAL,
                    tag="RULES 4 – 5 • GROW IN PEACE", metric="4 • 5",
                    title_km="២ ច្បាប់លូតលាស់ដោយស្ងប់ចិត្ត",
                    body_km="៤. ប្រៀបធៀបតែជាមួយខ្លួនអ្នកកាលពីម្សិលមិញ\n៥. កត់រឿងល្អ ៣ យ៉ាងរៀងរាល់យប់មុនគេង\n→ សួនផ្កាអ្នកនឹងរីកស្អាតតាមពេលវេលា!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=IRIS_PLUM,
                    tag="COMMUNITY QUESTION • EPISODE 8 NEXT", metric="LIKE & SUB",
                    title_km="តើរឿងល្អមួយណាដែលអ្នកចង់អរគុណខ្លួនឯងនៅថ្ងៃនេះ?",
                    body_km="Comment ចែករំលែកខាងក្រោម & Subscribe តាមដានភាគទី ៨៖ ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់!",
                ),
            ],
            stickmen=[
                MindStickman(
                    name="លីណា", x=1532, foot_y=912, scale=0.88, role="lina",
                    default_pose="celebrate_peace",
                    poses_by_slot={0: "point_left", 1: "mirror_check", 2: "celebrate_peace"},
                    facing=-1,
                ),
                MindStickman(
                    name="ពិសិដ្ឋ", x=1684, foot_y=912, scale=0.88, role="piseth",
                    default_pose="water_garden",
                    poses_by_slot={0: "explain_calm", 1: "water_garden", 2: "celebrate_peace"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 7 scene key: {key}")

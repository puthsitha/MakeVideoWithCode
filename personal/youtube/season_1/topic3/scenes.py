"""
Personal YouTube Season 1 — Topic 3: 9 Cool Twilight-Mint Focus Lab Scenes
Topic: លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់! របៀបឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_focus import (
    FOC_AMBER,
    FOC_BLUE,
    FOC_EMERALD,
    FOC_RED,
    FOC_TEAL,
    FOC_VIOLET,
    ClockDriftWidget,
    DopamineCurveWidget,
    EditorialCard,
    FlowArrow,
    FocusScene,
    FocusStickman,
    FrictionLadderWidget,
)


def build_topic3_scene(key: str) -> FocusScene:
    # ───────── SCENE 1: COLD OPEN — 5 MINUTES TO 2:00 AM ─────────
    if key == "yt_cold_open_2am":
        return FocusScene(
            key=key,
            kicker="FOCUS & SLEEP • EPISODE 03",
            headline_km="លេងទូរស័ព្ទ ៥ នាទីសោះ... ដឹងខ្លួនឡើងម៉ោង ២ យប់!",
            subtitle_km="អន្ទាក់ពេលយប់របស់មនុស្សសម័យថ្មី៖ ប្រាប់ខ្លួនឯងថា ៥ នាទី តែបាត់ដំណេកដល់ភ្លឺ",
            accent_rgb=FOC_VIOLET,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=FOC_BLUE,
                    tag="10:30 PM • THE LIE", metric="5 MIN?",
                    title_km="«សុំឆែកតែ ៥ នាទីទេ ចាំគេង!»",
                    body_km="ឡើងគ្រែបិទភ្លើងអស់ហើយ គ្រាន់តែកាន់ទូរស័ព្ទឡើងថាសុំមើលព័ត៌មានតែ ១ ភ្លែត...",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=FOC_RED,
                    tag="02:15 AM • EXHAUSTED", metric="2:15 AM!",
                    title_km="ភ្ញាក់ផ្អើល៖ ម៉ោង ២ យប់បាត់!",
                    body_km="អូសពី ១ វីដេអូទៅ ១ វីដេអូមិនឈប់ — ស្អែកឡើងឈឺក្បាល អស់កម្លាំង & ខឹងខ្លួនឯង!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=FOC_TEAL,
                    tag="REAL TRUTH • ការពិតសំខាន់", metric="DESIGN > WILL",
                    title_km="អ្នកមិនមែនជាមនុស្សខ្ជិលទេ — តែ Algorithm ចាប់យកដំណេកអ្នក!",
                    body_km="App ត្រូវបានរចនាដោយវិស្វកររាប់ពាន់នាក់ ដើម្បីឲ្យខួរក្បាលអ្នកអូសមិនចេះឆ្អែត!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=FOC_RED),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=290, foot_y=912, scale=1.04, role="vichea",
                    default_pose="bed_scroll",
                    poses_by_slot={0: "bed_scroll", 1: "zombie_tired", 2: "phone_away"},
                    facing=1,
                ),
                FocusStickman(
                    name="គ្រូណែនាំ", x=1630, foot_y=912, scale=1.04, role="coach",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "point_left", 2: "focus_desk"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return FocusScene(
            key=key,
            kicker="SEASON 1 • EPISODE 3 • FOCUS & DIGITAL DETOX",
            headline_km="របៀបឈ្នះទម្លាប់អូសអេក្រង់ & ស្តារការផ្តោតអារម្មណ៍",
            subtitle_km="ផ្លាស់ប្តូរពីយប់ដាច់ដំណេក ក្លាយជាមនុស្សមានការផ្តោតជ្រៅ និងថាមពលពេញថ្ងៃ",
            accent_rgb=FOC_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=FOC_TEAL,
                    tag="RECLAIM YOUR BRAIN", metric="FOCUS SYSTEM",
                    title_km="ឈ្នះអាល់ហ្គោរីដឹមដោយប្រើប្រព័ន្ធ មិនមែនកម្លាំងចិត្ត",
                    body_km="ដំណោះស្រាយជាក់ស្តែងសម្រាប់អ្នកសិក្សា និងអ្នកធ្វើការនៅកម្ពុជាដែលតែងដាច់យប់ដោយសារអេក្រង់។",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=FOC_AMBER,
                    tag="WHAT YOU WILL LEARN TODAY", metric="4 MODULES",
                    title_km="មេរៀនសំខាន់ៗទាំង ៤ ដែលអ្នកនឹងទទួលបានក្នុងវីដេអូនេះ",
                    body_km="១. អន្ទាក់ Dopamine ថោក  •  ២. ចោរផ្តោតទាំង ៤  •  ៣. របាំងឧបសគ្គ ៣ ជំហាន  •  ៤. ផែនការ Detox ៧ ថ្ងៃ",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1445, foot_y=912, scale=0.98, role="vichea",
                    default_pose="focus_desk",
                    poses_by_slot={0: "focus_desk", 1: "celebrate_morning"},
                    facing=-1,
                ),
                FocusStickman(
                    name="គ្រូណែនាំ", x=1650, foot_y=912, scale=0.98, role="coach",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "celebrate_morning"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE 5-MINUTE TIME WARP CLOCK ─────────
    if key == "yt_time_warp_clock":
        return FocusScene(
            key=key,
            kicker="CHAPTER 01 • THE 5-MIN TIME WARP",
            headline_km="នាឡិកាលួចពេលវេលា៖ ពី ៥ នាទី ក្លាយជា ១,០៩៥ ម៉ោង/ឆ្នាំ",
            subtitle_km="ហេតុអ្វីខួរក្បាលលែងមានអារម្មណ៍ងងុយគេង ទោះដល់ម៉ោង ២ អធ្រាត្រ?",
            accent_rgb=FOC_RED,
            clock_widget=ClockDriftWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=FOC_BLUE,
                    tag="10:30 PM • TIME WARP", metric="FLOW TRAP",
                    title_km="ចូលស្ថានភាពភ្លេចពេលវេលា",
                    body_km="វីដេអូខ្លី 15s–30s ធ្វើឲ្យខួរក្បាលភ្លេចនាឡិកា!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=FOC_RED,
                    tag="MELATONIN BLOCKED", metric="2:15 AM",
                    title_km="ពន្លឺពណ៌ខៀវកាត់អ័រម៉ូនគេង",
                    body_km="Blue Light បង្ហាញថាថ្ងៃនៅភ្លឺ → ភ្នែកមិនងងុយ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=FOC_EMERALD,
                    tag="ANNUAL TIME COST", metric="1,095 HRS",
                    title_km="៣ ម៉ោង/ថ្ងៃ = ១ ជំនាញថ្មី!",
                    body_km="១ ឆ្នាំបាត់ជាង ១ ពាន់ម៉ោងដោយអូសអេក្រង់!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1650, foot_y=912, scale=0.95, role="vichea",
                    default_pose="bed_scroll",
                    poses_by_slot={0: "bed_scroll", 1: "zombie_tired", 2: "phone_away"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — THE CHEAP DOPAMINE TRAP ─────────
    if key == "yt_dopamine_trap":
        return FocusScene(
            key=key,
            kicker="CHAPTER 02 • THE DOPAMINE CRASH",
            headline_km="អន្ទាក់ «ដូប៉ាមីនថោក»៖ ហេតុអ្វីអានសៀវភៅ ១០ នាទីធុញ?",
            subtitle_km="ប្រៀបធៀប Cheap Dopamine Spike & Crash (ស្វាយ/ក្រហម) និង Deep Focus (បៃតង)",
            accent_rgb=FOC_VIOLET,
            dopamine_widget=DopamineCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=FOC_VIOLET,
                    tag="CHEAP DOPAMINE", metric="20 SEC",
                    title_km="រង្វាន់រហ័សរាល់ ២០ វិនាទី",
                    body_km="អូសម្តង សើចម្តង → ដូប៉ាមីនឡើងខ្ពស់ខុសធម្មតា!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=FOC_RED,
                    tag="AFTER THE SCROLL", metric="CRASH!",
                    title_km="ធ្លាក់ក្រោមបន្ទាត់ធម្មតា",
                    body_km="ធ្វើឲ្យសៀវភៅ ការងារ និងការសិក្សាមើលទៅធុញ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=FOC_EMERALD,
                    tag="DEEP FOCUS REWARD", metric="STEADY UP",
                    title_km="ដូប៉ាមីនស្ថិរភាពពេញថ្ងៃ",
                    body_km="ឡើងយឺតៗ តែរក្សាថាមពល និងមោទនភាពបានយូរ!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="គ្រូណែនាំ", x=1650, foot_y=912, scale=0.95, role="coach",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "point_left", 2: "focus_desk"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE 4 HIDDEN FOCUS THIEVES ─────────
    if key == "yt_four_focus_thieves":
        return FocusScene(
            key=key,
            kicker="CHAPTER 03 • 4 FOCUS THIEVES",
            headline_km="ចោរលាក់មុខទាំង ៤ ដែលលួចការផ្តោតអារម្មណ៍ប្រចាំថ្ងៃ",
            subtitle_km="ទម្លាប់តូចៗដែលកាត់បំបែកខួរក្បាលជារៀងរាល់ថ្ងៃ រហូតលែងអាចផ្តោតការងារធំបាន",
            accent_rgb=FOC_RED,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=296, focus_slot=0, accent_rgb=FOC_RED,
                    tag="THIEF #1 • 2-SEC BUZZ", metric="-23 MIN",
                    title_km="១. Notification រំខានជាប់",
                    body_km="ញ័រតែ ២ វិនាទី → ខួរក្បាលត្រូវការរហូតដល់ 23 នាទីដើម្បីត្រឡប់មកផ្តោតវិញ!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=296, focus_slot=1, accent_rgb=FOC_AMBER,
                    tag="THIEF #2 • PILLOW TRAP", metric="BY BED",
                    title_km="២. សាកទូរស័ព្ទជាប់ខ្នើយគេង",
                    body_km="ព្រឹកភ្ញាក់មិនទាន់លុបមុខផង យកបញ្ហាអ្នកដទៃមកដាក់ក្នុងខួរក្បាលមុនគេ!",
                ),
                EditorialCard(
                    x=160, y=624, w=630, h=296, focus_slot=2, accent_rgb=FOC_VIOLET,
                    tag="THIEF #3 • ZERO BOREDOM", metric="10 SEC",
                    title_km="៣. អូសភ្លាមរាល់ពេលអផ្សុក",
                    body_km="រង់ចាំ ១០ វិនាទីក៏បើកអេក្រង់ → ខួរក្បាលលែងចេះនៅស្ងៀម និងច្នៃប្រឌិត!",
                ),
                EditorialCard(
                    x=826, y=624, w=630, h=296, focus_slot=3, accent_rgb=FOC_BLUE,
                    tag="THIEF #4 • NO STOP SIGN", metric="INFINITE",
                    title_km="៤. ទំព័រអូសគ្មានទីបញ្ចប់",
                    body_km="សៀវភៅមានទំព័រចុងក្រោយ តែវីដេអូខ្លីគ្មានសញ្ញាឲ្យខួរក្បាលដឹងថាត្រូវឈប់ទេ!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1625, foot_y=912, scale=0.98, role="vichea",
                    default_pose="zombie_tired",
                    poses_by_slot={0: "bed_scroll", 1: "zombie_tired", 2: "bed_scroll", 3: "zombie_tired"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — THE 3-STEP FRICTION SYSTEM ─────────
    if key == "yt_friction_system":
        return FocusScene(
            key=key,
            kicker="CHAPTER 04 • ENVIRONMENT > WILLPOWER",
            headline_km="ប្រព័ន្ធបង្កើតឧបសគ្គ ៣ ជំហាន — ឈ្នះដោយមិនបាច់ប្រឹង",
            subtitle_km="បង្កើតភាពលំបាកបន្តិចឲ្យការចាប់ទូរស័ព្ទ នោះទម្លាប់អូសយប់ជ្រៅនឹងរលាយដោយឯកឯង",
            accent_rgb=FOC_TEAL,
            friction_widget=FrictionLadderWidget(x=160, y=300, w=720, h=620),
            cards=[
                EditorialCard(
                    x=912, y=300, w=608, h=192, focus_slot=0, accent_rgb=FOC_BLUE,
                    tag="STEP 1 • SILENCE THE BAIT", metric="NO BADGE",
                    title_km="១. បិទសាររំខាន & លាក់អែប",
                    body_km="ដក App កម្សាន្តចេញពីអេក្រង់មុខ & បិទ Notification",
                ),
                EditorialCard(
                    x=912, y=514, w=608, h=192, focus_slot=1, accent_rgb=FOC_VIOLET,
                    tag="STEP 2 • GRAYSCALE AT NIGHT", metric="9:30 PM",
                    title_km="២. បើកអេក្រង់ពណ៌សខ្មៅ",
                    body_km="គ្មានពណ៌ភ្លឺចែងចាំង → ខួរក្បាលធុញនឹងអេក្រង់ភ្លាម!",
                ),
                EditorialCard(
                    x=912, y=728, w=608, h=192, focus_slot=2, accent_rgb=FOC_EMERALD,
                    tag="STEP 3 • BEDROOM BAN", metric="3 METERS",
                    title_km="៣. សាកទូរស័ព្ទក្រៅគ្រែ ៣ ម៉ែត្រ",
                    body_km="ប្រើនាឡិការោទ៍ធម្មតា ហើយទុកទូរស័ព្ទឆ្ងាយដៃ!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="គ្រូណែនាំ", x=1650, foot_y=912, scale=0.95, role="coach",
                    default_pose="phone_away",
                    poses_by_slot={0: "point_left", 1: "phone_away", 2: "celebrate_morning"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — THE 25-MIN DEEP FOCUS PROTOCOL ─────────
    if key == "yt_25min_focus_reset":
        return FocusScene(
            key=key,
            kicker="CHAPTER 05 • DEEP FOCUS SPRINT",
            headline_km="រូបមន្តផ្តោតអារម្មណ៍ ២៥ នាទី (Deep Focus Protocol)",
            subtitle_km="វិធីបង្វឹកខួរក្បាលពេលព្រឹកឲ្យចូល Flow ធ្វើការ & រៀនបានលទ្ធផលខ្ពស់ 2x",
            accent_rgb=FOC_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1298, h=164, focus_slot=0, accent_rgb=FOC_BLUE,
                    tag="PHASE 1 • MINUTE 0–2", metric="1 TARGET",
                    title_km="ទុកទូរស័ព្ទក្នុងកាបូប ហើយសរសេរគោលដៅតែ ១ លើក្រដាស",
                    body_km="ដកទូរស័ព្ទចេញពីភ្នែក 100% ដើម្បីកុំឲ្យខួរក្បាលចំណាយថាមពលទប់ចិត្ត!",
                ),
                EditorialCard(
                    x=160, y=492, w=1298, h=204, focus_slot=1, accent_rgb=FOC_EMERALD,
                    tag="PHASE 2 • MINUTE 2–25", metric="25 MIN FLOW",
                    title_km="ចុចនាឡិកា ២៥ នាទីផ្តោតឥតបើកទូរស័ព្ទ",
                    body_km="• ៣ នាទីដំបូងអាចរសាប់រសល់បន្តិច — សូមអត់ធ្មត់កុំបើកអេក្រង់!\n• ឈានដល់នាទីទី ៥ ខួរក្បាលនឹងហូរចូលការផ្តោតជ្រៅយ៉ាងរលូន!",
                ),
                EditorialCard(
                    x=160, y=728, w=1298, h=192, focus_slot=2, accent_rgb=FOC_AMBER,
                    tag="PHASE 3 • MINUTE 25–30 BREAK", metric="NO SCROLL",
                    title_km="សម្រាក ៥ នាទីដោយផឹកទឹក ក្រោកដើរ ឬមើលមេឃឆ្ងាយ",
                    body_km="❌ ហាមសម្រាកដោយការអូសទូរស័ព្ទ — ព្រោះវាធ្វើឲ្យខួរក្បាលហត់លើសដើម!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1625, foot_y=912, scale=0.98, role="vichea",
                    default_pose="focus_desk",
                    poses_by_slot={0: "phone_away", 1: "focus_desk", 2: "celebrate_morning"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — THE 7-DAY RESET & REPLACEMENT ─────────
    if key == "yt_7day_detox_plan":
        return FocusScene(
            key=key,
            kicker="CHAPTER 06 • 7-DAY RESET PLAN",
            headline_km="ផែនការ ៧ ថ្ងៃកែប្រែទម្លាប់ & ស្តារដំណេកស្កប់ស្កល់",
            subtitle_km="ចាប់ផ្តើមពីយប់នេះ — ១ សប្តាហ៍ក្រោយអ្នកនឹងភ្ញាក់ឡើងដោយខួរក្បាលភ្លឺថ្លា",
            accent_rgb=FOC_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=FOC_TEAL,
                    tag="WEEK 1 • STEP-BY-STEP", metric="DAYS 1 – 7",
                    title_km="ជំហានអនុវត្ត ៧ ថ្ងៃជាក់ស្តែង",
                    body_km="• ថ្ងៃទី ១–៣៖ បិទសាររំខាន & សាកទូរស័ព្ទឆ្ងាយគ្រែ\n\n• ថ្ងៃទី ៤–៧៖ គ្មាន Social Media 30 នាទីដំបូងពេលព្រឹក!",
                    bar_ratio=0.70,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=FOC_AMBER,
                    tag="NIGHT REPLACEMENT • ជំនួសទម្លាប់", metric="10 PAGES",
                    title_km="ជំនួសអេក្រង់យប់ដោយសៀវភៅ",
                    body_km="• អានសៀវភៅក្រដាស ១០ ទំព័រ ឬស្តាប់ភ្លេងស្ងប់ចិត្ត\n• អ័រម៉ូនងងុយគេង Melatonin ត្រឡប់មកធម្មតា\n• ភ្ញាក់ពីព្រលឹមស្រស់ស្រាយ គ្មានអារម្មណ៍ហត់!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=-1, accent_rgb=FOC_EMERALD,
                    tag="SLEEP RECOVERY GUARANTEE", metric="WIN MORNING",
                    title_km="ឈ្នះម៉ោងយប់ ២០ នាទីមុនគេង = ឈ្នះថាមពលពេញមួយថ្ងៃស្អែក!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1625, foot_y=912, scale=0.98, role="vichea",
                    default_pose="focus_desk",
                    poses_by_slot={0: "focus_desk", 1: "celebrate_morning"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN FOCUS RULES & OUTRO ─────────
    if key == "yt_five_focus_rules":
        return FocusScene(
            key=key,
            kicker="CHAPTER 07 • ACTION CHECKLIST & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុច — Pause & Screenshot ទុកប្រើ!",
            subtitle_km="អនុវត្តចាប់ពីយប់នេះ ដើម្បីយកពេលវេលា ដំណេក និងអនាគតរបស់អ្នកមកវិញ",
            accent_rgb=FOC_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=FOC_TEAL,
                    tag="RULES 1 – 3 • NIGHT SHIELD", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ការពារដំណេកពេលយប់",
                    body_km="១. សាកទូរស័ព្ទឆ្ងាយពីគ្រែពេលយប់\n២. បិទសំឡេងរំខានគ្រប់អែបកម្សាន្ត\n៣. បើកអេក្រង់ពណ៌សខ្មៅម៉ោង 9:30 PM",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=FOC_EMERALD,
                    tag="RULES 4 – 5 • DAYTIME FOCUS", metric="4 • 5",
                    title_km="២ ច្បាប់បង្កើនការផ្តោតពេលថ្ងៃ",
                    body_km="៤. គ្មានទូរស័ព្ទ 30 នាទីដំបូងពេលព្រឹក\n៥. ប្រើរូបមន្ត 25 នាទីផ្តោត / 5 នាទីសម្រាក\n→ ផឹកទឹក ឬដើរលេង ជំនួសការអូសអេក្រង់!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=FOC_VIOLET,
                    tag="COMMUNITY CHECK-IN • EPISODE 4 NEXT", metric="LIKE & SUB",
                    title_km="យប់មិញអ្នកចូលគេងម៉ោងប៉ុន្មានដោយសារទូរស័ព្ទ? Comment ខាងក្រោម!",
                    body_km="កុំភ្លេចចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៤៖ លុយតូចៗដែលស៊ីលុយធំ!",
                ),
            ],
            stickmen=[
                FocusStickman(
                    name="វិជ្ជា", x=1532, foot_y=912, scale=0.88, role="vichea",
                    default_pose="phone_away",
                    poses_by_slot={0: "phone_away", 1: "focus_desk", 2: "celebrate_morning"},
                    facing=-1,
                ),
                FocusStickman(
                    name="គ្រូណែនាំ", x=1684, foot_y=912, scale=0.88, role="coach",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "focus_desk", 2: "celebrate_morning"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 3 scene key: {key}")

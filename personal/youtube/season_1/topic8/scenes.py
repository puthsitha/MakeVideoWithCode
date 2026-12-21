"""
Personal YouTube Season 1 — Topic 8: 9 Warm Linen-Coral & Ocean-Teal Harmony Studio Scenes
Topic: ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» ដើម្បីរក្សាស្នេហាឲ្យរឹងមាំ
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_conflict import (
    AMBER_PAUSE,
    CORAL_FIRE,
    HARMONY_TEAL,
    OCEAN_BLUE,
    WARM_PLUM,
    AngerCooldownCurveWidget,
    CoupleStickman,
    EditorialCard,
    FightRepairMatrixWidget,
    FlowArrow,
    HarmonyScene,
    YouVsTeamWidget,
)


def build_topic8_scene(key: str) -> HarmonyScene:
    # ───────── SCENE 1: COLD OPEN — SMALL FIGHT, BIG HURT ─────────
    if key == "yt_cold_open_fight":
        return HarmonyScene(
            key=key,
            kicker="HEALTHY LOVE • EPISODE 08",
            headline_km="រឿងតូចតាច ៥ នាទីសោះ... តែឈ្លោះគ្នារហូតនិយាយពាក្យឈឺចាប់?",
            subtitle_km="គូស្នេហ៍រឹងមាំមិនមែនមិនដែលឈ្លោះគ្នាទេ — តែចេះឈ្លោះគ្នាដោយមិនបំផ្លាញបេះដូងគ្នា",
            accent_rgb=CORAL_FIRE,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="SMALL SPARK", metric="5 MIN",
                    title_km="រឿងតូចៗក្លាយជាអណ្តាតភ្លើង",
                    body_km="តបសារយឺត ៥ នាទី ឬ ភ្លេចចាក់សោផ្ទះ — តែកំហឹងឆាបឆេះរហូតនិយាយពាក្យដាក់គ្នា!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=AMBER_PAUSE,
                    tag="EGO TRAP", metric="WHO WINS?",
                    title_km="ឈ្នះសម្ដី តែចាញ់បេះដូងដៃគូ",
                    body_km="ពេលខឹង ម្នាក់ៗចង់តែបង្ហាញថាខ្លួនឯងត្រូវ — ភ្លេចគិតថាបើបែកបាក់ តើអ្នកណាឈ្នះ?",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=HARMONY_TEAL,
                    tag="CORE TRUTH • ការពិតនៃស្នេហារឹងមាំ", metric="TEAMWORK",
                    title_km="គូស្នេហ៍យូរអង្វែង ចេះឈ្លោះគ្នាដោយការគោរព!",
                    body_km="បញ្ហាមិនមែនជាសត្រូវធំបំផុតទេ — របៀបដែលយើងនិយាយដាក់គ្នាពេលខឹង ទើបជាអ្នកកំណត់អនាគតស្នេហា!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=AMBER_PAUSE),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=290, foot_y=912, scale=1.04, role="srey",
                    default_pose="angry_point",
                    poses_by_slot={0: "angry_point", 1: "crossed_arms", 2: "point_right"},
                    facing=1,
                ),
                CoupleStickman(
                    name="រតនា", x=1630, foot_y=912, scale=1.04, role="ratana",
                    default_pose="crossed_arms",
                    poses_by_slot={0: "crossed_arms", 1: "explain_calm", 2: "listen_open"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return HarmonyScene(
            key=key,
            kicker="SEASON 1 • EPISODE 8 • TEAM VS. PROBLEM",
            headline_km="ឈ្លោះគ្នាបែបណា កុំឲ្យបែកបាក់! រក្សាស្នេហាឲ្យរឹងមាំជាងមុន",
            subtitle_km="គោលការណ៍ «យើង ២ នាក់ vs បញ្ហា» • ក្បួនសម្រាក ២០ នាទី • I-Statement & Repair",
            accent_rgb=HARMONY_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=HARMONY_TEAL,
                    tag="TEAM OVER EGO", metric="US vs ISSUE",
                    title_km="ដាក់បញ្ហានៅម្ខាង • ហើយយើង ២ នាក់កាន់ដៃគ្នាឈរនៅម្ខាង",
                    body_km="ឈប់ចោទប្រកាន់គ្នាដើម្បីរកអ្នកខុស — បង្វែរថាមពលមករកដំណោះស្រាយដែលការពារស្នេហាទាំងពីរ!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=OCEAN_BLUE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍ស្នេហាសំខាន់ៗទាំង ៣ ដែលអ្នកអាចអនុវត្តភ្លាម",
                    body_km="១. អន្ទាក់ពុល ៣ យ៉ាងពេលឈ្លោះ  •  ២. ក្បួនសម្រាក ២០ នាទី  •  ៣. ប្រយោគ «ខ្ញុំមានអារម្មណ៍...»",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=1445, foot_y=912, scale=0.98, role="srey",
                    default_pose="listen_open",
                    poses_by_slot={0: "point_left", 1: "celebrate_love"},
                    facing=-1,
                ),
                CoupleStickman(
                    name="រតនា", x=1650, foot_y=912, scale=0.98, role="ratana",
                    default_pose="explain_calm",
                    poses_by_slot={0: "listen_open", 1: "celebrate_love"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — YOU VS ME ≠ US VS PROBLEM ─────────
    if key == "yt_you_vs_team":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 01 • TEAM VS PROBLEM",
            headline_km="គោលការណ៍ស្នេហា៖ កុំយកដៃគូជាសត្រូវ — យកបញ្ហាជាសត្រូវរួម!",
            subtitle_km="បើបញ្ហាត្រូវដោះស្រាយបាន យើងទាំង ២ នាក់ឈ្នះ • បើឈ្នះដៃគូ ស្នេហាយើងទាំង ២ នាក់ចាញ់",
            accent_rgb=HARMONY_TEAL,
            team_widget=YouVsTeamWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="EGO WAR", metric="ME vs YOU",
                    title_km="ដាក់ដៃគូជាសត្រូវនៅម្ខាងទៀត",
                    body_km="ម្នាក់ៗព្យាយាមការពារអត្តា ហើយចោទប្រកាន់គ្នាឥតឈប់ឈរ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=HARMONY_TEAL,
                    tag="TEAM SHIELD", metric="US vs IT",
                    title_km="ឈរម្ខាងជាមួយគ្នាដោះស្រាយបញ្ហា",
                    body_km="ទាញបញ្ហាចេញមកកណ្តាលតុ ហើយរួមគ្នាគិតវិធីកែលម្អ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=OCEAN_BLUE,
                    tag="WIN-WIN RULE", metric="BOTH WIN",
                    title_km="ដោះស្រាយបញ្ហា = ឈ្នះទាំង ២",
                    body_km="ចងចាំថាគោលដៅគឺ «យល់ចិត្តគ្នា» មិនមែន «ផ្ចាញ់គ្នា»!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="រតនា", x=1650, foot_y=912, scale=0.95, role="ratana",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "listen_open", 2: "celebrate_love"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 TOXIC FIGHT TRAPS ─────────
    if key == "yt_three_fight_traps":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 02 • 3 TOXIC TRAPS",
            headline_km="អន្ទាក់ពុល ៣ យ៉ាងពេលឈ្លោះគ្នា ដែលបំផ្លាញទំនុកចិត្តស្ងាត់ៗ",
            subtitle_km="ទោះស្រឡាញ់គ្នាខ្លាំងប៉ុណ្ណា ក៏អន្ទាក់ទាំង ៣ នេះអាចសាងជញ្ជាំងទឹកកករវាងអ្នកទាំង ២ បាន",
            accent_rgb=CORAL_FIRE,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="TRAP #1 • DIGGING THE PAST", metric="OLD SCARS",
                    title_km="១. គាស់កកាយរឿងចាស់៖ ឈ្លោះរឿងថ្ងៃនេះ តែយកកំហុស ៦ ខែមុនមកវាយគ្នា",
                    body_km="ធ្វើឲ្យដៃគូមានអារម្មណ៍ថា ទោះខំកែប្រែកែខ្លួនប៉ុណ្ណា ក៏គ្មានថ្ងៃលុបកំហុសចាស់ជ្រះដែរ!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=OCEAN_BLUE,
                    tag="TRAP #2 • SILENT TREATMENT", metric="ICE WALL",
                    title_km="២. ដាក់ទោសដោយភាពស្ងាត់ស្ងៀម៖ មិននិយាយរកគ្នាច្រើនថ្ងៃ",
                    body_km="បញ្ហាមិនបានរលាយដោយស្វ័យប្រវត្តិទេ — វាគ្រាន់តែសន្សំក្លាយជាជញ្ជាំងទឹកកកកាន់តែក្រាស់!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=WARM_PLUM,
                    tag="TRAP #3 • HURTFUL WORDS", metric="DEEP HURT",
                    title_km="៣. និយាយពាក្យប៉ះពាល់តម្លៃគ្នា ឬ ហ៊ានពាក្យថា «បែកគ្នា» ពេលកំពុងខឹង",
                    body_km="កំហឹងរលាយក្នុង ១ ម៉ោង តែស្នាមរបួសពីពាក្យសម្ដីឈឺចាប់ អាចចាំក្នុងចិត្តពេញ ១ ឆ្នាំ!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=1625, foot_y=912, scale=0.98, role="srey",
                    default_pose="crossed_arms",
                    poses_by_slot={0: "angry_point", 1: "crossed_arms", 2: "explain_calm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE 20-MINUTE COOL-DOWN RULE ─────────
    if key == "yt_cooldown_curve":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 03 • 20-MIN PAUSE RULE",
            headline_km="ក្បួនសម្រាក ២០ នាទី៖ កាត់បន្ថយកំហឹង មុននិយាយពាក្យស្តាយក្រោយ!",
            subtitle_km="ពេលកំហឹងឡើងកំពូល ខួរក្បាលផ្នែកហេតុផលស្ទើរតែបិទ — សម្រាក ២០ នាទីដើម្បីការពារស្នេហា",
            accent_rgb=AMBER_PAUSE,
            cooldown_widget=AngerCooldownCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="RED ZONE", metric="HOT BRAIN",
                    title_km="កំហឹងកំពូល = ខួរក្បាលហេតុផលបិទ",
                    body_km="បើបន្តឈ្លោះពេលនេះ មានតែសម្ដីឈឺចាប់ប៉ុណ្ណោះដែលចេញមក!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=AMBER_PAUSE,
                    tag="20-MIN PAUSE", metric="SAY CLEAR",
                    title_km="ប្រាប់ដៃគូច្បាស់ៗ មុនដើរចេញ",
                    body_km="«សុំសម្រាក ២០ នាទីឲ្យចិត្តត្រជាក់សិន រួចមកនិយាយគ្នាបន្ត!»",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=HARMONY_TEAL,
                    tag="NOT ESCAPE", metric="PROTECT",
                    title_km="សម្រាក ≠ រត់គេចពីបញ្ហា",
                    body_km="គឺការពារកុំឲ្យយើងនិយាយពាក្យដែលស្តាយក្រោយពេញមួយជីវិត!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="រតនា", x=1650, foot_y=912, scale=0.95, role="ratana",
                    default_pose="pause_breath",
                    poses_by_slot={0: "point_left", 1: "pause_breath", 2: "listen_open"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — "YOU ALWAYS..." VS "I FEEL..." ─────────
    if key == "yt_i_statements":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 04 • I-STATEMENTS",
            headline_km="ពាក្យចាប់ផ្ដើម ១ ម៉ាត់ អាចប្តូរទិសដៅការឈ្លោះគ្នាទាំងមូល!",
            subtitle_km="ប្តូរពីការចោទប្រកាន់ «អ្នកតែងតែ...» មកជាការបង្ហាញអារម្មណ៍ «ខ្ញុំមានអារម្មណ៍...»",
            accent_rgb=OCEAN_BLUE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="AVOID • BLAME START", metric="DEFENSIVE",
                    title_km="១. កុំផ្ដើមដោយ «អ្នកឯងតែងតែ...»",
                    body_km="• ស្ដាប់ទៅដូចជាកំពុងចោទប្រកាន់ដៃគូ\n• ធ្វើឲ្យដៃគូបិទចិត្ត និងចាប់ផ្តើមការពារខ្លួនភ្លាម!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=OCEAN_BLUE,
                    tag="USE • I-STATEMENT", metric="OPEN HEART",
                    title_km="២. ផ្ដើមដោយ «ខ្ញុំមានអារម្មណ៍...»",
                    body_km="• «បងមានអារម្មណ៍តូចចិត្ត ពេលអូនមិនប្រាប់មុន»\n• បង្ហាញពីអារម្មណ៍ពិត មិនមែនវាយប្រហារតម្លៃគ្នា!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=HARMONY_TEAL,
                    tag="DEEP LISTENING • ស្ដាប់ដោយបេះដូង", metric="EMPATHY",
                    title_km="ស្ដាប់ដើម្បីយល់ពីរបួសក្នុងចិត្តដៃគូ — មិនមែនស្ដាប់ដើម្បីរកពាក្យតបតវិញទេ!",
                    body_km="ពេលដៃគូមានអារម្មណ៍ថា «អ្នកពិតជាយល់ពីអារម្មណ៍គាត់» កំហឹង ៨០% នឹងរលាយចុះដោយស្វ័យប្រវត្តិ!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=1625, foot_y=912, scale=0.98, role="srey",
                    default_pose="listen_open",
                    poses_by_slot={0: "angry_point", 1: "explain_calm", 2: "listen_open"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3-STEP HEALTHY REPAIR MATRIX ─────────
    if key == "yt_repair_matrix":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 05 • 3-STEP REPAIR",
            headline_km="តារាងផ្លាស់ប្តូរ ៣ ជំហាន៖ ពី «ឈ្លោះបំបាក់» មកជា «ដោះស្រាយរឹងមាំ»",
            subtitle_km="អនុវត្តចាប់ពីលើកក្រោយពេលមានរឿងមិនយល់ចិត្តគ្នា ដើម្បីការពារទំនាក់ទំនងឲ្យកាន់តែកក់ក្តៅ",
            accent_rgb=HARMONY_TEAL,
            repair_widget=FightRepairMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="SWAP #1 • WORDS", metric="I FEEL",
                    title_km="ប្តូរពាក្យចោទ → អារម្មណ៍ពិត",
                    body_km="និយាយពីអ្វីដែលអ្នកត្រូវការ ដោយសំឡេងទន់ភ្លន់!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=AMBER_PAUSE,
                    tag="SWAP #2 • COOL DOWN", metric="20 MIN",
                    title_km="ប្តូរស្ងាត់ → សម្រាក ២០ នាទី",
                    body_km="ត្រឡប់មកនិយាយគ្នាវិញ ពេលចិត្តទាំង ២ ត្រជាក់!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=HARMONY_TEAL,
                    tag="SWAP #3 • GOAL", metric="LOVE FIRST",
                    title_km="ប្តូរចង់ឈ្នះ → ការពារស្នេហា",
                    body_km="ក្តីស្រឡាញ់មានតម្លៃធំជាងអត្តា ឬ ពាក្យឈ្នះចាញ់!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="រតនា", x=1650, foot_y=912, scale=0.95, role="ratana",
                    default_pose="explain_calm",
                    poses_by_slot={0: "point_left", 1: "pause_breath", 2: "celebrate_love"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — REBUILDING TRUST AFTER A FIGHT ─────────
    if key == "yt_after_fight_trust":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 06 • REBUILD TRUST",
            headline_km="ក្រោយឈ្លោះគ្នារួច៖ អ្នកសុំទោសមុន ≠ ចាញ់ — គឺអ្នកឲ្យតម្លៃស្នេហាជាងអត្តា!",
            subtitle_km="បញ្ហាមួយដែលដោះស្រាយបានដោយការយល់ចិត្ត នឹងក្លាយជាស្ពានធ្វើឲ្យស្នេហាកាន់តែជ្រៅជ្រះ",
            accent_rgb=WARM_PLUM,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=WARM_PLUM,
                    tag="FIRST APOLOGY • ហ៊ានសុំទោសមុន", metric="STRENGTH",
                    title_km="ភាពក្លាហាននៃអ្នកសុំទោសមុន",
                    body_km="• មិនមែនមានន័យថាអ្នកជាអ្នកខុសទាំងអស់ទេ\n• តែមានន័យថា «ទំនាក់ទំនងយើងសំខាន់ជាងអត្តា»\n• បើកផ្លូវឲ្យបេះដូងទាំង ២ ត្រឡប់មកជិតគ្នា!",
                    bar_ratio=0.80,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=HARMONY_TEAL,
                    tag="WARM HUG • អោបគ្នារំលាយកំហឹង", metric="HEALING",
                    title_km="អោបគ្នាមួយភ្លែត + ពាក្យអរគុណ",
                    body_km="• «អរគុណដែលនៅស្ដាប់គ្នា និងមិនដើរចោលគ្នា»\n• ការអោបរំលាយកំហឹងលឿនជាងពន្យល់ ១០០ ពាក្យ\n• ផ្ដល់សុវត្ថិភាពផ្លូវចិត្តឲ្យគូស្នេហ៍!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=OCEAN_BLUE,
                    tag="STRONGER BRIDGE • ស្ពានទំនុកចិត្ត", metric="CLOSER",
                    title_km="គ្រប់ព្យុះដែលឆ្លងកាត់ជាមួយគ្នា ធ្វើឲ្យស្នេហាអ្នកទាំង ២ កាន់តែរឹងមាំជាងមុន!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=1625, foot_y=912, scale=0.98, role="srey",
                    default_pose="celebrate_love",
                    poses_by_slot={0: "explain_calm", 1: "listen_open", 2: "celebrate_love"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_love_rules_outro":
        return HarmonyScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចឈ្លោះគ្នាកុំឲ្យបែកបាក់ — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអានជាមួយដៃគូ ដើម្បីឲ្យគ្រប់ការមិនចុះសម្រុង ក្លាយជាឱកាសយល់ចិត្តគ្នាកាន់តែខ្លាំង",
            accent_rgb=HARMONY_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=CORAL_FIRE,
                    tag="RULES 1 – 3 • FIGHT FAIR", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ការពារស្នេហាពេលខឹង",
                    body_km="១. យើង ២ នាក់ (Team) ទល់នឹងបញ្ហារួម\n២. កុំគាស់កកាយរឿងចាស់មកវាយប្រហារគ្នា\n៣. សម្រាក ២០ នាទី ពេលកំហឹងឡើងកំពូល",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=HARMONY_TEAL,
                    tag="RULES 4 – 5 • REPAIR FAST", metric="4 • 5",
                    title_km="២ ច្បាប់ស្ដារទំនុកចិត្តឲ្យលឿន",
                    body_km="៤. ប្រើ «ខ្ញុំមានអារម្មណ៍...» ជំនួសការចោទ\n៥. ហ៊ានសុំទោសមុន & អោបគ្នាឲ្យលឿន\n→ ឆ្លងព្យុះជាមួយគ្នា កាន់តែរឹងមាំ!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=OCEAN_BLUE,
                    tag="COMMUNITY QUESTION • EPISODE 9 NEXT", metric="LIKE & SUB",
                    title_km="តើចំណុចមួយណាដែលគូស្នេហ៍អ្នកគួរសាកអនុវត្តមុនគេ?",
                    body_km="Comment ចែករំលែកខាងក្រោម & Subscribe តាមដានភាគទី ៩៖ ការផ្លាស់ប្តូរ ១% ជារៀងរាល់ថ្ងៃ!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ស្រីនាថ", x=1532, foot_y=912, scale=0.88, role="srey",
                    default_pose="celebrate_love",
                    poses_by_slot={0: "point_left", 1: "listen_open", 2: "celebrate_love"},
                    facing=-1,
                ),
                CoupleStickman(
                    name="រតនា", x=1684, foot_y=912, scale=0.88, role="ratana",
                    default_pose="celebrate_love",
                    poses_by_slot={0: "pause_breath", 1: "listen_open", 2: "celebrate_love"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 8 scene key: {key}")

"""
Personal YouTube Season 1 — Topic 2: 9 Warm Dusk Cafe Relationship Scenes
Topic: អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ! របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_relationship import (
    REL_AMBER,
    REL_CORAL,
    REL_PLUM,
    REL_ROSE,
    REL_SCREEN,
    REL_TEAL,
    CoupleStickman,
    DistanceMeterWidget,
    EditorialCard,
    FlowArrow,
    PresencePyramidWidget,
    RelationshipScene,
)


def build_topic2_scene(key: str) -> RelationshipScene:
    # ───────── SCENE 1: COLD OPEN — SITTING CLOSE, HEARTS FAR APART ─────────
    if key == "yt_cold_open_dinner":
        return RelationshipScene(
            key=key,
            kicker="RELATIONSHIPS & PRESENCE • EPISODE 02",
            headline_km="អង្គុយជិតគ្នា តែចិត្តនៅឆ្ងាយ — តើក្តីស្រឡាញ់កំពុងសាបទៅណា?",
            subtitle_km="រូបភាពពិតរបស់គូស្នេហ៍សម័យថ្មី៖ ចម្ងាយគ្នាត្រឹម 0.5 ម៉ែត្រ តែម្នាក់ៗនៅក្នុងអេក្រង់រៀងខ្លួន",
            accent_rgb=REL_ROSE,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=REL_SCREEN,
                    tag="0.5 METERS APART", metric="SILENT TABLE",
                    title_km="តុបាយតែមួយ តែពិភពលោកពីរ!",
                    body_km="អង្គុយជាប់គ្នាត្រឹមតែកន្លះម៉ែត្រសោះ តែម្នាក់ៗឱនមុខមើលទូរស័ព្ទរៀងខ្លួន ស្ងាត់ដូចអ្នកដទៃ!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=REL_ROSE,
                    tag="HIDDEN LONELINESS", metric="ឯកាក្នុងស្នេហ៍",
                    title_km="អារម្មណ៍ឯកាបំផុតក្នុងជីវិត",
                    body_km="មិនមែនជាការរស់នៅតែម្នាក់ឯងទេ — តែគឺអង្គុយក្បែរដៃគូ ហើយមានអារម្មណ៍ថាគេគ្មានចិត្តនៅទីនេះ!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=REL_AMBER,
                    tag="CORE TRUTH • ការពិតសំខាន់", metric="PRESENCE > GIFTS",
                    title_km="ក្តីស្រឡាញ់កម្របែកបាក់ដោយសារជម្លោះធំតែ ១ លើកណាស់",
                    body_km="តែវាសាបរលាបទៅបន្តិចម្តងៗ ដោយសារភាពព្រងើយកន្តើយតូចៗ និងការមិនយកចិត្តទុកដាក់រាល់ថ្ងៃ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=REL_ROSE),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=290, foot_y=912, scale=1.04, role="dara",
                    default_pose="phone_scroll",
                    poses_by_slot={0: "phone_scroll", 1: "lonely_sigh", 2: "put_phone_away"},
                    facing=1,
                ),
                CoupleStickman(
                    name="បុប្ផា", x=1630, foot_y=912, scale=1.04, role="bopha",
                    default_pose="lonely_sigh",
                    poses_by_slot={0: "phone_scroll", 1: "lonely_sigh", 2: "explain_warm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return RelationshipScene(
            key=key,
            kicker="SEASON 1 • EPISODE 2 • RELATIONSHIPS & LOVE",
            headline_km="របៀបស្តារក្តីស្រឡាញ់ឡើងវិញក្នុងសម័យទូរស័ព្ទ",
            subtitle_km="ពីការអូសអេក្រង់ស្ងាត់ៗ ក្លាយជាគូស្នេហ៍ដែលយល់ចិត្ត និងកក់ក្តៅដូចថ្ងៃដំបូង",
            accent_rgb=REL_ROSE,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=REL_ROSE,
                    tag="MODERN COUPLE GUIDE", metric="HEART FIRST",
                    title_km="ការពារក្តីស្រឡាញ់កុំឲ្យអេក្រង់ទូរស័ព្ទលួចបំផ្លាញ",
                    body_km="មេរៀនចិត្តវិទ្យាគូស្នេហ៍ជាក់ស្តែង សម្រាប់អ្នកមានគូស្នេហ៍ និងគ្រួសារសម័យថ្មីនៅកម្ពុជា។",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=REL_AMBER,
                    tag="WHAT YOU WILL LEARN TODAY", metric="4 CHAPTERS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៤ ដែលអ្នកនឹងទទួលបានក្នុងវីដេអូនេះ",
                    body_km="១. អាការៈ Phubbing  •  ២. សញ្ញាប្រេះឆាទាំង ៤  •  ៣. ចិត្តវិទ្យា Small Bids  •  ៤. ពិធី 20 នាទីរាល់ល្ងាច",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=1445, foot_y=912, scale=0.98, role="dara",
                    default_pose="explain_warm",
                    poses_by_slot={0: "explain_warm", 1: "heart_together"},
                    facing=-1,
                ),
                CoupleStickman(
                    name="បុប្ផា", x=1650, foot_y=912, scale=0.98, role="bopha",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE PHUBBING DISTANCE GAP ─────────
    if key == "yt_phubbing_distance":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 01 • THE PHUBBING EFFECT",
            headline_km="អាការៈ «Phubbing»៖ អេក្រង់តូច តែសាងជញ្ជាំងធំ",
            subtitle_km="Phone + Snubbing = ការមើលទូរស័ព្ទហើយព្រងើយកន្តើយនឹងមនុស្សនៅចំពោះមុខ",
            accent_rgb=REL_SCREEN,
            distance_widget=DistanceMeterWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=REL_SCREEN,
                    tag="PHYSICAL VS EMOTIONAL", metric="0.5m → 1,000km",
                    title_km="រាងកាយជិត តែចិត្តនៅឆ្ងាយ",
                    body_km="ភ្នែកជាប់អេក្រង់ = ចិត្តដើរចេញពីតុបាយបាត់ហើយ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=REL_ROSE,
                    tag="SILENT MESSAGE", metric="HURTS DEEP",
                    title_km="សារស្ងាត់ដែលធ្វើឲ្យឈឺចិត្ត",
                    body_km="«វីដេអូក្នុងទូរស័ព្ទ សំខាន់ជាងរឿងរបស់អ្នក!»",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=REL_TEAL,
                    tag="INSTANT REPAIR", metric="FACE DOWN",
                    title_km="ដាក់ទូរស័ព្ទផ្កាប់មុខភ្លាម",
                    body_km="ងាកមកសម្លឹងភ្នែកគ្នា = ស្ពានបេះដូងតភ្ជាប់វិញ!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=1650, foot_y=912, scale=0.95, role="dara",
                    default_pose="phone_scroll",
                    poses_by_slot={0: "phone_scroll", 1: "lonely_sigh", 2: "put_phone_away"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 4 SILENT CRACKS IN MODERN RELATIONSHIPS ─────────
    if key == "yt_four_silent_cracks":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 02 • 4 SILENT CRACKS",
            headline_km="ទម្លាប់ស្ងាត់ទាំង ៤ ដែលកំពុងបង្កកក្តីស្រឡាញ់",
            subtitle_km="រឿងតូចៗដែលគូស្នេហ៍តែងធ្វើដោយមិនដឹងខ្លួន តែបំផ្លាញភាពកក់ក្តៅជារៀងរាល់ថ្ងៃ",
            accent_rgb=REL_ROSE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=296, focus_slot=0, accent_rgb=REL_SCREEN,
                    tag="CRACK #1 • DINNER TABLE", metric="ម៉ោងមាសបាត់",
                    title_km="១. ញ៉ាំបាយបណ្តើរ អូសទូរស័ព្ទបណ្តើរ",
                    body_km="ពេលបាយល្ងាចជាម៉ោងមាសតែ ១ គត់របស់គ្រួសារ តែបែរជាប្រគល់វាឲ្យទៅអេក្រង់!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=296, focus_slot=1, accent_rgb=REL_CORAL,
                    tag="CRACK #2 • COLD REPLIES", metric="«អឹម / អូខេ»",
                    title_km="២. ឆ្លើយខ្លីៗទាំងភ្នែកជាប់អេក្រង់",
                    body_km="ឆ្លើយ «បាទ/ចាស» ដោយមិនបានស្តាប់ → យូរៗទៅដៃគូលែងចង់ចែករំលែករឿងក្នុងចិត្ត!",
                ),
                EditorialCard(
                    x=160, y=624, w=630, h=296, focus_slot=2, accent_rgb=REL_PLUM,
                    tag="CRACK #3 • SOCIAL MIRAGE", metric="30 SEC CLIP",
                    title_km="៣. ប្រៀបធៀបនឹងគូស្នេហ៍លើបណ្តាញ",
                    body_km="ឃើញតែឈុតផ្អែមល្ហែម ៣០ វិនាទីរបស់គេ ហើយភ្លេចមើលការលះបង់ពិតរបស់មនុស្សក្បែរខ្លួន!",
                ),
                EditorialCard(
                    x=826, y=624, w=630, h=296, focus_slot=3, accent_rgb=REL_ROSE,
                    tag="CRACK #4 • BEDTIME WALL", metric="11:30 PM",
                    title_km="៤. បែរខ្នងដាក់គ្នាមើលទូរស័ព្ទមុនគេង",
                    body_km="១០ នាទីមុនគេងគួរជាពេលលួងលោមចិត្តគ្នា មិនមែនជាពេលស្តាប់រឿងអ្នកដទៃទេ!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="បុប្ផា", x=1625, foot_y=912, scale=0.98, role="bopha",
                    default_pose="lonely_sigh",
                    poses_by_slot={0: "point_left", 1: "lonely_sigh", 2: "explain_warm", 3: "lonely_sigh"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — SMALL BIDS FOR CONNECTION (GOTTMAN) ─────────
    if key == "yt_bids_for_connection":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 03 • GOTTMAN PSYCHOLOGY",
            headline_km="ចិត្តវិទ្យានៃ «សំណើតូចៗដើម្បីតភ្ជាប់ចិត្ត» (Small Bids)",
            subtitle_km="ភាពខុសគ្នារវាងគូស្នេហ៍ដែលរស់នៅកក់ក្តៅយូរអង្វែង និងគូស្នេហ៍ដែលសាបស្នេហ៍",
            accent_rgb=REL_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1298, h=162, focus_slot=0, accent_rgb=REL_AMBER,
                    tag="EVERYDAY BIDS • សំណើតូចៗរាល់ថ្ងៃ", metric="MOMENT OF TRUTH",
                    title_km="«ថ្ងៃនេះធ្វើការហត់ណាស់»  •  បង្ហាញរូបកំប្លែង  •  «បង/អូនហូបបាយនៅ?»",
                    body_km="រាល់សំណួរ ឬរឿងតូចៗទាំងនេះ គឺជាការគោះទ្វារបេះដូងថា «តើអ្នកនៅទីនេះជាមួយខ្ញុំទេ?»",
                ),
                EditorialCard(
                    x=160, y=532, w=630, h=388, focus_slot=1, accent_rgb=REL_ROSE,
                    tag="TURNING AWAY • បែរមុខចេញ", metric="-1 HEART",
                    title_km="មើលរំលង ឬអូសទូរស័ព្ទបន្ត",
                    body_km="• ដៃគូមានអារម្មណ៍ត្រូវបានបដិសេធ\n• ឈប់ចង់ចែករំលែករឿងប្រចាំថ្ងៃ\n• គណនីបេះដូងដកពិន្ទុបន្តិចម្តងៗ!",
                    bar_ratio=0.22,
                ),
                EditorialCard(
                    x=828, y=532, w=630, h=388, focus_slot=2, accent_rgb=REL_TEAL,
                    tag="TURNING TOWARD • បែរមករកគ្នា", metric="86% HAPPY",
                    title_km="ឈប់ ៥ វិនាទី ញញឹម ហើយស្តាប់!",
                    body_km="• សួរដោយកក់ក្តៅ៖ «មានរឿងអីប្រាប់មក?»\n• គូស្នេហ៍សុភមង្គលឆ្លើយតបវិជ្ជមាន 86%\n• បូកពិន្ទុស្នេហា និងទំនុកចិត្តភ្លាមៗ!",
                    bar_ratio=0.86,
                ),
            ],
            arrows=[
                FlowArrow(x0=475, y0=464, x1=475, y1=526, focus_slot=1, color_rgb=REL_ROSE),
                FlowArrow(x0=1143, y0=464, x1=1143, y1=526, focus_slot=2, color_rgb=REL_TEAL),
            ],
            stickmen=[
                CoupleStickman(
                    name="បុប្ផា", x=1625, foot_y=912, scale=0.98, role="bopha",
                    default_pose="explain_warm",
                    poses_by_slot={0: "explain_warm", 1: "lonely_sigh", 2: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — THE 3 LEVELS OF EMOTIONAL PRESENCE ─────────
    if key == "yt_three_presence_levels":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 04 • 3 LEVELS OF PRESENCE",
            headline_km="កម្រិតវត្តមានទាំង ៣ — ពីអង្គុយជិត ដល់កក់ក្តៅដល់បេះដូង",
            subtitle_km="កាដូថ្លៃបំផុតដែលលុយទិញមិនបាន គឺការផ្តល់ពេលវេលា និងបេះដូងពេញលេញឲ្យគ្នា",
            accent_rgb=REL_TEAL,
            pyramid_widget=PresencePyramidWidget(x=160, y=300, w=720, h=620),
            cards=[
                EditorialCard(
                    x=912, y=300, w=608, h=192, focus_slot=0, accent_rgb=REL_SCREEN,
                    tag="LEVEL 1 • CLEAN SPACE", metric="NO PHONE",
                    title_km="១. វត្តមានរាងកាយស្អាតស្អំ",
                    body_km="ដាក់ទូរស័ព្ទឆ្ងាយពីដៃ ឬផ្កាប់មុខ បិទសំឡេងរំខាន",
                ),
                EditorialCard(
                    x=912, y=514, w=608, h=192, focus_slot=1, accent_rgb=REL_AMBER,
                    tag="LEVEL 2 • EMPATHY", metric="LISTEN FIRST",
                    title_km="២. ស្តាប់ដើម្បីយល់ចិត្ត",
                    body_km="កុំប្រញាប់កាត់សេចក្តី ឬបង្រៀន — ស្តាប់ឲ្យចប់សិន!",
                ),
                EditorialCard(
                    x=912, y=728, w=608, h=192, focus_slot=2, accent_rgb=REL_ROSE,
                    tag="LEVEL 3 • DEEP SAFETY", metric="I AM HERE",
                    title_km="៣. សុវត្ថិភាពផ្លូវចិត្ត",
                    body_km="សម្លឹងភ្នែក កាន់ដៃគ្នា ប្រាប់ថា «បង/អូននៅទីនេះ!»",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=1650, foot_y=912, scale=0.95, role="dara",
                    default_pose="put_phone_away",
                    poses_by_slot={0: "put_phone_away", 1: "point_left", 2: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — THE 20-MINUTE PHONE-FREE EVENING RITUAL ─────────
    if key == "yt_twenty_min_ritual":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 05 • DAILY 20-MIN RITUAL",
            headline_km="ពិធី «២០ នាទី គ្មានទូរស័ព្ទ» រៀងរាល់ល្ងាច",
            subtitle_km="ទម្លាប់តូចមួយដែលចំណាយពេលតិច តែបង្កើតភាពកក់ក្តៅជាង 120 ម៉ោងក្នុង ១ ឆ្នាំ",
            accent_rgb=REL_CORAL,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1298, h=164, focus_slot=0, accent_rgb=REL_SCREEN,
                    tag="STEP 1 • PHONE PARKING", metric="20 MIN / DAY",
                    title_km="យកទូរស័ព្ទទាំង ២ ទៅសាកនៅជ្រុងម្ខាងនៃបន្ទប់",
                    body_km="ពេលញ៉ាំបាយល្ងាច ឬមុនចូលគេង៖ គ្មានការអូស គ្មានសំឡេង Notification — មានតែយើងទាំង ២!",
                ),
                EditorialCard(
                    x=160, y=492, w=1298, h=224, focus_slot=1, accent_rgb=REL_AMBER,
                    tag="STEP 2 • 3 WARM QUESTIONS", metric="ASK DEEPER",
                    title_km="ជំនួសសំណួរ «ថ្ងៃនេះធម្មតាទេ?» ដោយសំណួរកក់ក្តៅទាំង ៣៖",
                    body_km="១. ថ្ងៃនេះមានរឿងអីសប្បាយបំផុត?\n២. មានរឿងអីធ្វើឲ្យហត់ចិត្តអត់?\n៣. ចុងសប្តាហ៍នេះយើងចង់ទៅណាជាមួយគ្នា?",
                ),
                EditorialCard(
                    x=160, y=748, w=1298, h=172, focus_slot=2, accent_rgb=REL_ROSE,
                    tag="COMPOUND LOVE EFFECT", metric="120+ HRS / YR",
                    title_km="២០ នាទី/ថ្ងៃ = ជាង ១២០ ម៉ោងនៃការយល់ចិត្តគ្នាក្នុង ១ ឆ្នាំ!",
                    body_km="សាកធ្វើជាប់តែ ៧ ថ្ងៃប៉ុណ្ណោះ អ្នកនឹងមានអារម្មណ៍ថាផ្ទះកក់ក្តៅជាងមុនឆ្ងាយណាស់!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="បុប្ផា", x=1625, foot_y=912, scale=0.98, role="bopha",
                    default_pose="put_phone_away",
                    poses_by_slot={0: "put_phone_away", 1: "explain_warm", 2: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — HOW TO BRING IT UP WITHOUT BLAMING ─────────
    if key == "yt_healing_weekend_reset":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 06 • GENTLE COMMUNICATION",
            headline_km="របៀបនិយាយប្រាប់ដៃគូដោយក្តីស្រឡាញ់ មិនឲ្យឈ្លោះគ្នា",
            subtitle_km="ផ្លាស់ប្តូរពាក្យស្តីបន្ទោស ទៅជាការបង្ហាញក្តីនឹករឭក & ណាត់កាហ្វេគ្មានអេក្រង់",
            accent_rgb=REL_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=REL_ROSE,
                    tag="GENTLE INVITATION • កុំបន្ទោស", metric="LOVE > BLAME",
                    title_km="ផ្លាស់ប្តូររបៀបនិយាយភ្លាម!",
                    body_km="❌ កុំថា៖ «អ្នកឯងស្រឡាញ់ទូរស័ព្ទជាងខ្ញុំ!»\n\n✅ សូមថា៖ «ខ្ញុំនឹកពេលយើងជជែកគ្នា តោះដាក់ទូរស័ព្ទចុះ ២០ នាទីបានអត់?»",
                    bar_ratio=0.85,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=REL_TEAL,
                    tag="WEEKEND RESET • ណាត់ចុងសប្តាហ៍", metric="1 HR OFFLINE",
                    title_km="ណាត់កាហ្វេ ឬដើរមាត់ទន្លេ ១ ម៉ោង",
                    body_km="• ដាក់ទូរស័ព្ទក្នុងកាបូប ១ ម៉ោងពេញ\n• មិនបាច់ប្រញាប់ថតផុសភ្លាមៗទេ\n• ទុកអនុស្សាវរីយ៍ក្នុងបេះដូង មុនលើ Facebook!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=-1, accent_rgb=REL_AMBER,
                    tag="REMEMBER THIS", metric="TEAM VS HABIT",
                    title_km="សត្រូវពិតមិនមែនដៃគូរបស់អ្នកទេ — តែគឺទម្លាប់អូសទូរស័ព្ទដែលយើងត្រូវឈ្នះរួមគ្នា!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=1625, foot_y=912, scale=0.98, role="dara",
                    default_pose="explain_warm",
                    poses_by_slot={0: "explain_warm", 1: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN LOVE HABITS & OUTRO ─────────
    if key == "yt_five_love_rules":
        return RelationshipScene(
            key=key,
            kicker="CHAPTER 07 • ACTION CHECKLIST & OUTRO",
            headline_km="ទម្លាប់មាសទាំង ៥ — Pause & Screenshot ផ្ញើឲ្យដៃគូ!",
            subtitle_km="ចាប់ផ្តើមពីល្ងាចនេះ ដើម្បីឲ្យបេះដូងទាំងពីរនៅជិតគ្នាជារៀងរាល់ថ្ងៃ",
            accent_rgb=REL_ROSE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=REL_ROSE,
                    tag="HABITS 1 – 3 • DAILY PRESENCE", metric="1 • 2 • 3",
                    title_km="៣ ទម្លាប់សាងភាពកក់ក្តៅប្រចាំថ្ងៃ",
                    body_km="១. តុបាយជាតំបន់គ្មានទូរស័ព្ទ\n២. ឆ្លើយតបសំណើតូចៗ (Bids) ដោយញញឹម\n៣. ស្តាប់ដោយភ្នែក និងបេះដូង មិនកាត់សេចក្តី",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=REL_AMBER,
                    tag="HABITS 4 – 5 • LASTING LOVE", metric="4 • 5",
                    title_km="២ ទម្លាប់ថែរក្សាក្តីស្រឡាញ់យូរអង្វែង",
                    body_km="៤. ពិធី ២០ នាទីជជែកគ្នារាល់ល្ងាចមុនគេង\n៥. និយាយ «នឹកអ្នក» ជំនួសការស្តីបន្ទោស\n→ ណាត់ជួបគ្នាគ្មានអេក្រង់រៀងរាល់ចុងសប្តាហ៍!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=REL_PLUM,
                    tag="SHARE WITH YOUR PARTNER • EPISODE 3 NEXT", metric="LIKE & SUB",
                    title_km="ល្ងាចនេះអ្នកហ៊ានដាក់ទូរស័ព្ទចុះ ២០ នាទីអត់? Comment ខាងក្រោម!",
                    body_km="ផ្ញើវីដេអូនេះឲ្យមនុស្សជាទីស្រឡាញ់ & Subscribe តាមដានភាគទី ៣៖ លេងទូរស័ព្ទ ៥ នាទីសោះ...!",
                ),
            ],
            stickmen=[
                CoupleStickman(
                    name="ដារ៉ា", x=1532, foot_y=912, scale=0.88, role="dara",
                    default_pose="put_phone_away",
                    poses_by_slot={0: "put_phone_away", 1: "explain_warm", 2: "heart_together"},
                    facing=-1,
                ),
                CoupleStickman(
                    name="បុប្ផា", x=1684, foot_y=912, scale=0.88, role="bopha",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_warm", 2: "heart_together"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 2 scene key: {key}")

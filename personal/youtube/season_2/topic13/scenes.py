"""
Personal YouTube Season 2 — Topic 13: All 9 Soft Olive-Parchment & Terracotta Dialogue Table Scenes
Topic: មិត្តភក្តិខ្ចីលុយ៖ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_dialogue_table import (
    OCHRE_GOLD,
    SAGE_OLIVE,
    SLATE_BLUE,
    TERRACOTTA,
    BoundaryDecisionTreeWidget,
    DialogueScene,
    EditorialCard,
    FlowArrow,
    FriendshipRiskCurveWidget,
    GracefulScriptMatrixWidget,
    TableStickman,
)


def build_topic13_scene(key: str) -> DialogueScene:
    if key == "yt_cold_open_borrow":
        return DialogueScene(
            key=key,
            kicker="DIALOGUE TABLE • EPISODE 13",
            headline_km="ម៉ោង ១១ យប់៖ «ឲ្យខ្ចី $300 សិនបានអត់ ខែក្រោយសងវិញ!»",
            subtitle_km="ឲ្យខ្ចីក៏ពិបាកចិត្ត មិនឲ្យខ្ចីក៏ខ្លាចបាត់មិត្តភាពច្រើនឆ្នាំ — តើគួរឆ្លើយយ៉ាងម៉េច?",
            accent_rgb=TERRACOTTA,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=TERRACOTTA,
                    tag="11:00 PM TEXT", metric="$300 LOAN",
                    title_km="សារខ្ចីលុយភ្លាមៗ",
                    body_km="មិត្តជិតស្និទ្ធសុំខ្ចី $300 — សន្យាថាខែក្រោយសងវិញភ្លាម តែចិត្តអ្នកស្ទាក់ស្ទើរ!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="THE DILEMMA", metric="RISK TRUST",
                    title_km="ឲ្យក៏ពិបាក មិនឲ្យក៏ខ្លាច!",
                    body_km="ខ្លាចមិត្តអន់ចិត្តបើបដិសេធ — តែក៏ខ្លាចទារលុយមិនបានបើឲ្យខ្ចី!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="CORE TRUTH • ព្រំដែនលុយ & មិត្ត", metric="BOTH SAFE",
                    title_km="មិនបាច់បាត់លុយ ហើយក៏មិនបាច់បាត់មិត្តដែរ!",
                    body_km="ប្រសិនបើអ្នកចេះ «ក្បួនព្រំដែន ៣ ជំហាន» មុនឆ្លើយតប — មិត្តភាព & ហិរញ្ញវត្ថុនៅតែរឹងមាំ!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=OCHRE_GOLD)],
            stickmen=[
                TableStickman(
                    name="ពិសិដ្ឋ", x=290, foot_y=912, scale=1.08, role="piseth",
                    default_pose="phone_worry", facing=1,
                    pose_by_slot={0: "phone_worry", 1: "explain_calm", 2: "point_right"},
                ),
                TableStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "celebrate_peace"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return DialogueScene(
            key=key,
            kicker="SEASON 2 • EPISODE 13 • SOCIAL & MONEY",
            headline_km="មិត្តភក្តិខ្ចីលុយ៖ ឲ្យខ្ចីក៏ពិបាក មិនឲ្យក៏ខ្លាចបាត់មិត្ត!",
            subtitle_km="ដើមឈើសម្រេចចិត្ត 3 ជំហាន • ក្រាហ្វទំនុកចិត្ត 12 ខែ • ប្រយោគបដិសេធដោយទន់ភ្លន់",
            accent_rgb=SAGE_OLIVE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=OCHRE_GOLD,
                    tag="MONEY & FRIENDSHIP", metric="BOUNDARIES",
                    title_km="ការពារលុយខ្លួនឯង ដោយមិនបំផ្លាញមិត្តភាពពិត",
                    body_km="លុយមិនមែនជាសត្រូវមិត្តភាពទេ — ការ «អត់ច្បាស់លាស់» ទើបជាមូលហេតុធ្វើឲ្យមិត្តបែកបាក់!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=SAGE_OLIVE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ដែលអ្នកអាចយកទៅប្រើបានភ្លាម៖",
                    body_km="១. ដើមឈើសម្រេចចិត្ត 3 ជំហាន  •  ២. ក្រាហ្វទំនុកចិត្ត 12 ខែ  •  ៣. ប្រយោគឆ្លើយតប 3 បែប",
                ),
            ],
            stickmen=[
                TableStickman(name="ពិសិដ្ឋ", x=1450, foot_y=912, scale=1.08, role="piseth", default_pose="explain_calm", facing=-1),
                TableStickman(name="នារី", x=1670, foot_y=912, scale=1.08, role="neary", default_pose="celebrate_peace", facing=-1),
            ],
        )

    if key == "yt_decision_tree":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 01 • DECISION TREE",
            headline_km="ដើមឈើសម្រេចចិត្ត ៣ ជំហាន មុនឆ្លើយ «ឲ្យខ្ចី» ឬ «ទេ»",
            subtitle_km="ប្រើតម្រងទាំង ៣ នេះរាល់ពេលមានមិត្តភក្តិ ឬ សាច់ញាតិសុំខ្ចីលុយ!",
            accent_rgb=OCHRE_GOLD,
            tree_widget=BoundaryDecisionTreeWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=OCHRE_GOLD,
                    tag="STEP #1 • GIFT CHECK", metric="0 STRESS",
                    title_km="បើគេមិនសង ទទួលបានអត់?",
                    body_km="បើមិនអាចឲ្យដាច់បាន កុំឲ្យខ្ចីចំនួនធំ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=SLATE_BLUE,
                    tag="STEP #2 • TERMS", metric="CLEAR",
                    title_km="សរសេរចំនួន & ថ្ងៃសងច្បាស់",
                    body_km="ផ្ញើសារបញ្ជាក់ដើម្បីកុំឲ្យយល់ច្រឡំគ្នា!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="STEP #3 • SAY NO", metric="KIND NO",
                    title_km="បដិសេធដោយទន់ភ្លន់",
                    body_km="ច្បាស់លាស់តាំងពីថ្ងៃដំបូង — រក្សាមិត្តយូរ!",
                ),
            ],
            stickmen=[
                TableStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_peace"},
                ),
            ],
        )

    if key == "yt_three_lending_traps":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 02 • 3 LENDING TRAPS",
            headline_km="អន្ទាក់ ៣ យ៉ាងដែលបំផ្លាញទាំង «លុយ» និង «មិត្តភាព»!",
            subtitle_km="បើអ្នកធ្លាប់ធ្វើរឿងទាំង ៣ នេះ អ្នកប្រាកដជាធ្លាប់តានតឹងចិត្តរឿងទារលុយ",
            accent_rgb=TERRACOTTA,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=TERRACOTTA,
                    tag="TRAP #1 • SHAME YES", metric="EMOTIONAL",
                    title_km="១. ឲ្យខ្ចីព្រោះ «ក្រែងចិត្ត» មិត្តភក្តិ",
                    body_km="ខ្លាចមិត្តអន់ចិត្ត ១ ថ្ងៃ — តែបែរជាតានតឹងចិត្តរាប់ខែពេលទារលុយវិញ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="TRAP #2 • VAGUE DATE", metric="NO DATE",
                    title_km="២. ពាក្យ «ពេលណាមានចាំសង»",
                    body_km="គ្មានថ្ងៃកំណត់ = បំណុលអ្នកត្រូវធ្លាក់ទៅចុងគេជានិច្ច!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=SLATE_BLUE,
                    tag="TRAP #3 • EMERGENCY FUND", metric="UNSAFE",
                    title_km="៣. យក «លុយបម្រុងបន្ទាន់» ខ្លួនឯងទៅឲ្យគេខ្ចី",
                    body_km="ពេលគ្រួសារអ្នកមានរឿងបន្ទាន់ អ្នកនឹងគ្មានខែលការពារទេ!",
                    bar_ratio=0.90,
                ),
            ],
            stickmen=[
                TableStickman(
                    name="ពិសិដ្ឋ", x=1635, foot_y=912, scale=1.08, role="piseth",
                    default_pose="phone_worry", facing=-1,
                    pose_by_slot={0: "phone_worry", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_trust_curve":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 03 • 12-MONTH TRUST CURVE",
            headline_km="ទំនុកចិត្ត ១២ ខែ៖ គ្មានព្រំដែន vs មានព្រំដែនច្បាស់!",
            subtitle_km="ស៊ូពិបាកចិត្ត ៥ នាទីដើម្បីនិយាយត្រង់ ប្រសើរជាងស៊ូស្អប់គ្នាអស់មួយជីវិត",
            accent_rgb=SAGE_OLIVE,
            curve_widget=FriendshipRiskCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TERRACOTTA,
                    tag="NO BOUNDARY", metric="BROKEN",
                    title_km="ខែទី ១ ស្និទ្ធ → ខែទី ៣ ឆ្ងាយ",
                    body_km="ពេលទារលុយមិនបាន ទំនុកចិត្តធ្លាក់ចុះយ៉ាងលឿន!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=SAGE_OLIVE,
                    tag="CLEAR RULE", metric="STRONG",
                    title_km="ខ្មាស ១ អាទិត្យ → រក្សា ១២ ខែ",
                    body_km="បដិសេធទន់ភ្លន់ ឬកិច្ចព្រមព្រៀងច្បាស់ ការពារមិត្តភាព!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=OCHRE_GOLD,
                    tag="GOLDEN QUOTE", metric="5 MIN",
                    title_km="ពិបាក ៥ នាទី ឈ្នះ ១ ជីវិត",
                    body_km="និយាយត្រង់តាំងពីដើម ល្អជាងអាក់អន់ចិត្តពេលក្រោយ!",
                ),
            ],
            stickmen=[
                TableStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_peace"},
                ),
            ],
        )

    if key == "yt_gift_vs_loan_rule":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 04 • GIFT VS LOAN",
            headline_km="ជួយចំនួនតូចដែល «ឲ្យដាច់បាន» ជាជាងខ្ចីចំនួនធំ!",
            subtitle_km="ជំនួយពិតប្រាកដមិនមែនមានតែលុយទេ — មិត្តល្អពិតនឹងយល់ពីដែនកំណត់អ្នក",
            accent_rgb=SLATE_BLUE,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=OCHRE_GOLD,
                    tag="SMALL HELP", metric="$50 GIFT",
                    title_km="១. ជួយត្រឹមចំនួនដែលមិនតានតឹង",
                    bullets_km=[
                        "• មិត្តសុំ $300 → ជួយ $50 ឲ្យដាច់បាន",
                        "• គ្មានសម្ពាធទារលុយ រក្សាទឹកចិត្តគ្នា!",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=SLATE_BLUE,
                    tag="NON-CASH HELP", metric="VALUE",
                    title_km="២. ជួយដោយវិធីផ្សេងក្រៅពីលុយ",
                    bullets_km=[
                        "• ជួយណែនាំការងារ ឬ ភ្ញៀវថ្មី",
                        "• ចំណាយពេលស្តាប់ & គិតដំណោះស្រាយ!",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="REAL FRIENDSHIP TEST", metric="RESPECT",
                    title_km="មិត្តល្អពិត នឹងគោរពដែនកំណត់ហិរញ្ញវត្ថុរបស់អ្នក!",
                    body_km="អ្នកដែលខឹងឈប់រាប់អានព្រោះអ្នកមិនឲ្យខ្ចី — គឺគាត់គ្រាន់តែត្រូវការលុយ មិនមែនត្រូវការមិត្តភាពទេ!",
                ),
            ],
            stickmen=[
                TableStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_peace"},
                ),
            ],
        )

    if key == "yt_script_matrix":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 05 • 3 REPLY SCRIPTS",
            headline_km="តារាងប្រយោគឆ្លើយតប ៣ បែប — ទន់ភ្លន់ តែច្បាស់លាស់!",
            subtitle_km="រក្សាទុកប្រយោគទាំង ៣ នេះ ដើម្បីប្រើបានភ្លាមពេលមានអ្នកសុំខ្ចីលុយ",
            accent_rgb=SAGE_OLIVE,
            matrix_widget=GracefulScriptMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=SLATE_BLUE,
                    tag="SCRIPT #1 • DECLINE", metric="HONEST",
                    title_km="ប្រាប់ត្រង់ដោយសុភាព",
                    body_km="«លុយទុកសម្រាប់គ្រួសារ សូមអភ័យទោស!»",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="SCRIPT #2 • PARTIAL", metric="NO DEBT",
                    title_km="ជួយមួយចំណែកឲ្យដាច់",
                    body_km="«$300 អត់មានទេ តែខ្ញុំជួយបាន $50 កុំបាច់សង!»",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="SCRIPT #3 • TERMS", metric="MSG LOG",
                    title_km="បញ្ជាក់ថ្ងៃសងជាសារ",
                    body_km="«វេរ $300 ជូនហើយ ថ្ងៃទី ២៥ ខែក្រោយសងវិញណា!»",
                ),
            ],
            stickmen=[
                TableStickman(
                    name="នារី", x=1650, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_peace"},
                ),
            ],
        )

    if key == "yt_how_to_collect":
        return DialogueScene(
            key=key,
            kicker="CHAPTER 06 • POLITE FOLLOW-UP",
            headline_km="ឲ្យខ្ចីរួចហើយ តែគេស្ងាត់? របៀបទារលុយដោយសុជីវធម៌!",
            subtitle_km="ប្រើសំនួរភ្ជាប់ជាមួយតម្រូវការជាក់ស្តែង ជំនួសការស្តីបន្ទោស",
            accent_rgb=OCHRE_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=SLATE_BLUE,
                    tag="SOFT REMINDER • សាររំលឹកស្រាលៗ", metric="POLITE",
                    title_km="ភ្ជាប់ជាមួយតម្រូវការផ្ទាល់ខ្លួន៖",
                    bullets_km=[
                        "• «សួស្តី! អាទិត្យនេះខ្ញុំត្រូវបង់ថ្លៃផ្ទះ»",
                        "• «តើលុយដែលខ្ចីរួចរាល់អត់? អរគុណ!»",
                        "• កាត់បន្ថយភាពខ្មាសអៀនទាំង ២ ភាគី",
                    ],
                    bar_ratio=0.72,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=OCHRE_GOLD,
                    tag="SPLIT PLAN • បែងចែកសង", metric="$50 / MO",
                    title_km="បើគេពិតជាលំបាក៖",
                    bullets_km=[
                        "• សុំបែងចែកសងជាដំណាក់កាលតូចៗ",
                        "• ឧទាហរណ៍៖ សង $50/ខែ រហូតគ្រប់",
                        "• ងាយស្រួលជាងរង់ចាំដុំធំមិនដឹងថ្ងៃ!",
                    ],
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=SAGE_OLIVE,
                    tag="LIFE LESSON • មេរៀនជីវិត", metric="WISDOM",
                    title_km="បើគេនៅតែគេចវេះ — នោះជាមេរៀនដ៏មានតម្លៃដើម្បីស្គាល់មិត្តពិតក្នុងគ្រាលំបាក!",
                ),
            ],
            stickmen=[
                TableStickman(
                    name="ពិសិដ្ឋ", x=1645, foot_y=912, scale=1.06, role="piseth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "phone_worry", 1: "explain_calm", 2: "celebrate_peace"},
                ),
            ],
        )

    # yt_five_trust_rules_outro
    return DialogueScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច មិត្តភក្តិខ្ចីលុយ — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តដើម្បីការពារទាំង «លុយ» និង «មិត្តភាពពិត» របស់អ្នក",
        accent_rgb=SAGE_OLIVE,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=TERRACOTTA,
                tag="RULES 1 – 3 • PROTECT", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់ការពារខ្លួន",
                bullets_km=[
                    "១. ឲ្យខ្ចីតែចំនួនដែលអាចឲ្យដាច់បាន",
                    "២. កុំឲ្យខ្ចីព្រោះ «ក្រែងចិត្ត»",
                    "៣. កុំប៉ះពាល់លុយបម្រុងបន្ទាន់",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=SAGE_OLIVE,
                tag="RULES 4 – 5 • RESPECT", metric="4 • 5",
                title_km="២ ច្បាប់រក្សាមិត្តភាព",
                bullets_km=[
                    "៤. សរសេរចំនួន & ថ្ងៃសងច្បាស់ជាសារ",
                    "៥. បដិសេធដោយទន់ភ្លន់ តែច្បាស់លាស់",
                    "→ រក្សាទាំងលុយ & ទំនុកចិត្ត!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=OCHRE_GOLD,
                tag="EPISODE 14 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៤៖ ទិញផ្ទះបង់រំលស់ ឬ ជួលផ្ទះសិន?",
                body_km="Comment ចែករំលែកបទពិសោធន៍ខ្ចីលុយរបស់អ្នក & Subscribe តាមដានគណនាលេខពិត 10 ឆ្នាំនៅកម្ពុជា!",
            ),
        ],
        stickmen=[
            TableStickman(name="ពិសិដ្ឋ", x=1555, foot_y=912, scale=1.02, role="piseth", default_pose="celebrate_peace", facing=-1),
            TableStickman(name="នារី", x=1705, foot_y=912, scale=1.02, role="neary", default_pose="celebrate_peace", facing=-1),
        ],
    )

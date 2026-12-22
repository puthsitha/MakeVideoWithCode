"""
Personal YouTube Season 2 — Topic 19: All 9 Warm Hearth Amber & Sage Family Ledger Studio Scenes
Topic: ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_family_ledger import (
    FAMILY_SAGE,
    HEARTH_AMBER,
    TERRA_CLAY,
    WARM_SLATE,
    EditorialCard,
    FamilyLedgerMatrixWidget,
    FamilyStickman,
    FlowArrow,
    HearthScene,
    OxygenMaskAllocationWidget,
    SupportStabilityCurveWidget,
)


def build_topic19_scene(key: str) -> HearthScene:
    if key == "yt_cold_open_family":
        return HearthScene(
            key=key,
            kicker="FAMILY LEDGER • EPISODE 19",
            headline_km="ផ្ញើលុយពាក់កណ្តាលប្រាក់ខែ — ខ្លួនឯងហូបមីកញ្ចប់?",
            subtitle_km="កតញ្ញូពិត មិនមែនលះបង់រហូតដល់ខ្លួនឯងដួលទេ — តែជួយគ្រួសារឲ្យរឹងមាំបានយូរ!",
            accent_rgb=TERRA_CLAY,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=TERRA_CLAY,
                    tag="OVER-GIVING", metric="50%+ SENT",
                    title_km="ផ្ញើអស់ពីខ្លួន ទាំងខ្វះខាត",
                    body_km="បើកប្រាក់ខែភ្លាម ផ្ញើពាក់កណ្តាល! សល់តែមីកញ្ចប់ ឈឺក៏មិនហ៊ានទៅពេទ្យ!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=HEARTH_AMBER,
                    tag="MOM'S VOICE", metric="LOVE",
                    title_km="«បើកូនដួល ម៉ែក៏មិនសប្បាយ!»",
                    body_km="ម៉ែអរគុណណាស់ដែលកូននឹកឃើញផ្ទះ — តែម៉ែចង់ឃើញកូនរឹងមាំជាងអ្វីទាំងអស់!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=FAMILY_SAGE,
                    tag="CORE TRUTH • កតញ្ញូពិត", metric="SUSTAINABLE",
                    title_km="កតញ្ញូពិត = ជួយតាមលទ្ធភាព & រឹងមាំបានយូរអង្វែង!",
                    body_km="អ្នកដែលការពារមូលដ្ឋានខ្លួនឯងមុន គឺជាអ្នកដែលអាចមើលថែគ្រួសារបានយូរបំផុត!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=HEARTH_AMBER)],
            stickmen=[
                FamilyStickman(
                    name="ដារ៉ា", x=290, foot_y=912, scale=1.08, role="dara",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_right"},
                ),
                FamilyStickman(
                    name="អ្នកម្តាយ", x=1635, foot_y=912, scale=1.08, role="mom",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return HearthScene(
            key=key,
            kicker="SEASON 2 • EPISODE 19 • FAMILY & DUTY",
            headline_km="ផ្ញើលុយជួយគ្រួសារ យ៉ាងម៉េចកុំឲ្យខ្លួនឯងដួល?",
            subtitle_km="ក្បួនម៉ាស់អុកស៊ីសែន • ក្រាហ្វស្ថិរភាព 24 ខែ • វិធីនិយាយត្រង់ជាមួយម៉ែប៉ា",
            accent_rgb=HEARTH_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=HEARTH_AMBER,
                    tag="SUSTAINABLE FILIAL DUTY", metric="LOVE + MATH",
                    title_km="ជួយគ្រួសារដោយក្តីស្រឡាញ់ តែមានគម្រោងច្បាស់លាស់!",
                    body_km="កុំឲ្យក្តីស្រឡាញ់ និងអារម្មណ៍ខុស នាំអ្នកទៅរកបំណុល និងភាពហត់នឿយ!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=FAMILY_SAGE,
                    tag="WHAT YOU WILL LEARN TODAY", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងវីដេអូនេះ៖",
                    body_km="១. ម៉ាស់អុកស៊ីសែន  •  ២. ក្រាហ្វ 24 ខែ  •  ៣. តារាងគ្រួសារ 3 ចំណុច",
                ),
            ],
            stickmen=[
                FamilyStickman(name="ដារ៉ា", x=1450, foot_y=912, scale=1.08, role="dara", default_pose="confident_up", facing=-1),
                FamilyStickman(name="អ្នកម្តាយ", x=1670, foot_y=912, scale=1.08, role="mom", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_oxygen_mask":
        return HearthScene(
            key=key,
            kicker="CHAPTER 01 • OXYGEN MASK RULE",
            headline_km="ក្បួនម៉ាស់អុកស៊ីសែន៖ ពាក់ឲ្យខ្លួនឯងមុន ទើបជួយផ្ទះបានយូរ!",
            subtitle_km="បែងចែក 100% នៃប្រាក់ខែឲ្យមានតុល្យភាព រវាងខ្លួនឯង បម្រុង & ម៉ែប៉ា",
            accent_rgb=FAMILY_SAGE,
            oxygen_widget=OxygenMaskAllocationWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=WARM_SLATE,
                    tag="STEP #1 • FLOOR", metric="50%",
                    title_km="ថ្លៃរស់នៅខ្លួនឯងមុន",
                    body_km="ផ្ទះ ម្ហូប & ការធ្វើដំណើរចាំបាច់!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=FAMILY_SAGE,
                    tag="STEP #2 • SHIELD", metric="20%",
                    title_km="មូលនិធិបម្រុង & សន្សំ",
                    body_km="ខែលការពារពេលឈឺ ឬបាត់ការងារ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=HEARTH_AMBER,
                    tag="STEP #3 • FAMILY", metric="15–20%",
                    title_km="ផ្ញើជូនម៉ែប៉ាទៀងទាត់",
                    body_km="ទោះតិច តែបានរាល់ខែ & ស្ងប់ចិត្ត!",
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="ដារ៉ា", x=1650, foot_y=912, scale=1.06, role="dara",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_three_guilt_traps":
        return HearthScene(
            key=key,
            kicker="CHAPTER 02 • THREE GUILT TRAPS",
            headline_km="អន្ទាក់អារម្មណ៍ខុស ៣ យ៉ាង ដែលធ្វើឲ្យកូនៗជំពាក់បំណុល!",
            subtitle_km="ស្គាល់អន្ទាក់ទាំង ៣ នេះ ដើម្បីការពារទាំងខ្លួនឯង ទាំងអនាគតគ្រួសារ",
            accent_rgb=TERRA_CLAY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=TERRA_CLAY,
                    tag="TRAP #1 • COMPARE", metric="NO COMPARE",
                    title_km="១. ប្រៀបធៀបចំនួនលុយផ្ញើ នឹងកូនអ្នកដទៃ",
                    body_km="គេប្រាក់ខែ $2,000 ចំណែកយើងទើបចាប់ផ្តើម — ជួយតាមកម្លាំងខ្លួនឯង!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=WARM_SLATE,
                    tag="TRAP #2 • SECRECY", metric="HONESTY",
                    title_km="២. លាក់ការលំបាក និងថ្លៃចំណាយពីអ្នកផ្ទះ",
                    body_km="ម៉ែប៉ាមិនដឹងថាយើងចំណាយប៉ុន្មានទេ បើយើងមិននិយាយត្រង់!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=HEARTH_AMBER,
                    tag="TRAP #3 • DEBT", metric="NEVER",
                    title_km="៣. ខ្ចីលុយគេដើម្បីផ្ញើទៅផ្ទះ!",
                    body_km="បំណុលនឹងស៊ីអនាគតទាំងកូន ទាំងគ្រួសារ — ហាមធ្វើដាច់ខាត!",
                    bar_ratio=0.90,
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="អ្នកម្តាយ", x=1635, foot_y=912, scale=1.08, role="mom",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_stability_curve":
        return HearthScene(
            key=key,
            kicker="CHAPTER 03 • 24-MONTH STABILITY",
            headline_km="ស្ថិរភាព ២៤ ខែ៖ ផ្ញើលើសលទ្ធភាព vs ផ្ញើថេរតាមកម្លាំង!",
            subtitle_km="ផ្ញើទៀងទាត់ & រឹងមាំបានយូរ ប្រសើរជាងផ្ញើច្រើនហើយដួលនៅខែទី 12",
            accent_rgb=FAMILY_SAGE,
            curve_widget=SupportStabilityCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=TERRA_CLAY,
                    tag="OVER-GIVING", metric="MONTH 12",
                    title_km="ដំបូងល្អ តែដល់ខែ 12 ដួល",
                    body_km="ចាប់ផ្តើមជំពាក់បំណុល & តានតឹង!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=FAMILY_SAGE,
                    tag="FIXED SUPPORT", metric="STEADY",
                    title_km="ផ្ញើថេរ → ងាយរៀបចំ",
                    body_km="ទាំងសងខាងស្ងប់ចិត្ត & រឹងមាំ!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=HEARTH_AMBER,
                    tag="INCOME GROWS", metric="SCALES UP",
                    title_km="ប្រាក់ខែឡើង ផ្ញើឡើងតាម",
                    body_km="មិនបាច់បង្ខំខ្លួនឯងឡើយ!",
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="ដារ៉ា", x=1650, foot_y=912, scale=1.06, role="dara",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_mom_real_wish":
        return HearthScene(
            key=key,
            kicker="CHAPTER 04 • PARENTS' REAL WISH",
            headline_km="អ្វីដែលម៉ែប៉ាចង់បានពិត មិនមែនលុយរហូតកូនដួលទេ!",
            subtitle_km="សុខភាពកូន & ការទូរស័ព្ទសួរសុខទុក្ខ មានតម្លៃលើសលុយរាប់រយដុល្លារ",
            accent_rgb=HEARTH_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=TERRA_CLAY,
                    tag="MOM'S WORRY • ការព្រួយបារម្ភ", metric="REALITY",
                    title_km="ម៉ែប៉ាខ្លាចអ្វីបំផុត?",
                    bullets_km=[
                        "• កូនហត់ឈឺនៅឆ្ងាយផ្ទះ",
                        "• កូនអត់បាយព្រោះសន្សំផ្ញើផ្ទះ",
                        "• កូនតានតឹងតែមិនហ៊ានប្រាប់!",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=FAMILY_SAGE,
                    tag="BEST GIFT • អំណោយធំបំផុត", metric="PRIDE",
                    title_km="អ្វីធ្វើឲ្យម៉ែប៉ាសប្បាយចិត្ត?",
                    bullets_km=[
                        "• កូនមានសុខភាព & ការងារល្អ",
                        "• កូនចេះគ្រប់គ្រងលុយរឹងមាំ",
                        "• កូនរស់នៅដោយក្តីសុខពិត!",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=HEARTH_AMBER,
                    tag="GOLDEN TRUTH • ក្តីស្រឡាញ់ពិត", metric="CALL HOME",
                    title_km="ទូរស័ព្ទសួរសុខទុក្ខម៉ែ ១ អាទិត្យម្តង មានតម្លៃជាងលុយ!",
                    body_km="ពេលខ្លះ អ្វីដែលម៉ែប៉ារង់ចាំបំផុត គឺឮសំឡេងកូនសើច & ដឹងថាកូនសុខសប្បាយ!",
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="អ្នកម្តាយ", x=1645, foot_y=912, scale=1.06, role="mom",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_family_matrix":
        return HearthScene(
            key=key,
            kicker="CHAPTER 05 • FAMILY LEDGER MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ ៣ ចំណុច ជួយគ្រួសារដោយក្តីស្ងប់!",
            subtitle_km="ប្រើគម្រោងច្បាស់លាស់ ជំនួសការផ្ញើលុយតាមអារម្មណ៍",
            accent_rgb=FAMILY_SAGE,
            matrix_widget=FamilyLedgerMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=HEARTH_AMBER,
                    tag="SWAP #1 • DATE", metric="MONTHLY",
                    title_km="កំណត់ថ្ងៃ & ចំនួនថេរ",
                    body_km="ផ្ញើទៀងទាត់ ងាយស្រួលទាំងសងខាង!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=WARM_SLATE,
                    tag="SWAP #2 • OPEN", metric="TRUTH",
                    title_km="ប្រាប់ស្ថានភាពពិត",
                    body_km="និយាយត្រង់ដោយទន់ភ្លន់ & គោរព!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=FAMILY_SAGE,
                    tag="SWAP #3 • CARE", metric="HEALTH",
                    title_km="មូលនិធិសុខភាពម៉ែប៉ា",
                    body_km="ការពារពេលឈឺថ្កាត់បន្ទាន់!",
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="ដារ៉ា", x=1650, foot_y=912, scale=1.06, role="dara",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "confident_up"},
                ),
            ],
        )

    if key == "yt_how_to_talk_parents":
        return HearthScene(
            key=key,
            kicker="CHAPTER 06 • TALK WITH LOVE",
            headline_km="របៀបនិយាយជាមួយម៉ែប៉ា ដោយកក់ក្តៅ & គោរព!",
            subtitle_km="ពាក្យសម្តីទន់ភ្លន់ ជួយឲ្យគ្រួសារយល់ និងលើកទឹកចិត្តអ្នកវិញ",
            accent_rgb=HEARTH_AMBER,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=HEARTH_AMBER,
                    tag="SCRIPT #1 • WARM TONE", metric="KIND",
                    title_km="កុំថា «កូនអត់លុយទេ» — សាកនិយាយ៖",
                    bullets_km=[
                        "• «ម៉ែ ខែនេះកូនផ្ញើជូនប៉ុណ្ណេះទៀងទាត់»",
                        "• បញ្ជាក់ថ្ងៃផ្ញើឲ្យច្បាស់លាស់",
                        "• ប្រើសំឡេងទន់ភ្លន់ & កក់ក្តៅ!",
                    ],
                    bar_ratio=0.84,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=FAMILY_SAGE,
                    tag="SCRIPT #2 • SHARE DREAM", metric="TRUST",
                    title_km="ប្រាប់ម៉ែពីគម្រោងសន្សំអនាគត៖",
                    bullets_km=[
                        "• «កូនកំពុងសន្សំបម្រុងពេលអាសន្ន»",
                        "• ម៉ែនឹងសប្បាយចិត្ត & លើកទឹកចិត្ត",
                        "• គ្រួសារយល់គ្នាជាងមុន!",
                    ],
                    bar_ratio=0.90,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=WARM_SLATE,
                    tag="TAKEAWAY • មូលដ្ឋានរឹងមាំ", metric="STRENGTH",
                    title_km="ការកសាងមូលដ្ឋានរឹងមាំឲ្យខ្លួនឯង គឺជាកាដូដ៏ល្អបំផុតសម្រាប់គ្រួសារ!",
                ),
            ],
            stickmen=[
                FamilyStickman(
                    name="អ្នកម្តាយ", x=1645, foot_y=912, scale=1.06, role="mom",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "think_chin", 2: "confident_up"},
                ),
            ],
        )

    # yt_five_duty_rules_outro
    return HearthScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច ជួយគ្រួសារកុំឲ្យដួល — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តចាប់ពីខែនេះ ដើម្បីរឹងមាំទាំងកូន ទាំងម៉ែប៉ា",
        accent_rgb=FAMILY_SAGE,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=WARM_SLATE,
                tag="RULES 1 – 3 • SYSTEM", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់បែងចែកឆ្លាត",
                bullets_km=[
                    "១. ទុកថ្លៃរស់នៅខ្លួនឯង 50% មុន",
                    "២. សន្សំមូលនិធិបម្រុង 20%",
                    "៣. ផ្ញើជូនម៉ែប៉ាថេរតាមលទ្ធភាព",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=FAMILY_SAGE,
                tag="RULES 4 – 5 • HEART", metric="4 • 5",
                title_km="២ ច្បាប់កតញ្ញូយូរអង្វែង",
                bullets_km=[
                    "៤. ហាមខ្ចីលុយគេផ្ញើទៅផ្ទះ",
                    "៥. ទូរស័ព្ទសួរសុខទុក្ខទៀងទាត់",
                    "→ កូនរឹងមាំ = គ្រួសាររឹងមាំ!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=HEARTH_AMBER,
                tag="EPISODE 20 FINALE NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ២០ (Finale)៖ អាយុ ២០–៣០ ឆ្នាំ រឿង ៥ យ៉ាងស្ដាយក្រោយបំផុត!",
                body_km="Comment ប្រាប់ថាអ្នកផ្ញើលុយជួយផ្ទះប៉ុន្មាន%? Subscribe តាមដានភាគបញ្ចប់ Season 2!",
            ),
        ],
        stickmen=[
            FamilyStickman(name="ដារ៉ា", x=1555, foot_y=912, scale=1.02, role="dara", default_pose="confident_up", facing=-1),
            FamilyStickman(name="អ្នកម្តាយ", x=1705, foot_y=912, scale=1.02, role="mom", default_pose="confident_up", facing=-1),
        ],
    )

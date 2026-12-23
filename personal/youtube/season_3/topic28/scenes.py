"""
Personal YouTube Season 3 — Topic 28 (Bubu & Dudu Edition):
9 Scene Definitions — «ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប»
"""

from __future__ import annotations

from engine_rosewood_tea import (
    AMBER_TEA,
    ROSEWOOD_MAIN,
    SAFE_X0,
    SAGE_SAFE,
    TEA_TEAL,
    EditorialCard,
    ListenLoopWidget,
    ListenMatrixWidget,
    PolaroidPanel,
    SafeSpaceCurveWidget,
    TeaScene,
)


def build_topic28_scene(key: str) -> TeaScene:
    if key == "yt_cold_open_listen":
        return TeaScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 28",
            headline_km="ដៃគូកំពុងពិបាកចិត្ត — តែអ្នកប្រញាប់កាត់ស្តី?",
            subtitle_km="មនុស្សហត់ចិត្ត មិនទាន់ត្រូវការដំបូន្មានទេ គេត្រូវការអ្នកស្តាប់ & យល់ចិត្ត!",
            accent_rgb=ROSEWOOD_MAIN,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=ROSEWOOD_MAIN, caption_km="កាត់ស្តីមុនស្តាប់ចប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=ROSEWOOD_MAIN,
                    tag="VENTING • ឌូឌូ", metric="TIRED",
                    title_km="គ្រាន់តែចង់ឲ្យស្តាប់!",
                    body_km="ជួបរឿងតានតឹងពេញមួយថ្ងៃ មកដល់ផ្ទះចង់បានអ្នកយល់ចិត្តបន្តិច!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=AMBER_TEA,
                    tag="FIX TRAP • ប៊ូប៊ូ", metric="LECTURE",
                    title_km="ប្រញាប់កាត់ & បន្ទោស!",
                    body_km="«មកពីអូនធ្វើអ៊ីចឹងខ្លួនឯង!» — គិតថាចង់ជួយ តែធ្វើឲ្យគេឈឺចិត្ត!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=TEA_TEAL,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="EMPATHY",
                    title_km="ស្តាប់ដើម្បីយល់ មុននឹងនិយាយតប!",
                    body_km="មនុស្សដែលស្តាប់ដោយមិនវិនិច្ឆ័យ គឺជាកន្លែងសុវត្ថិភាពដ៏មានតម្លៃបំផុតក្នុងជីវិត!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return TeaScene(
            key=key,
            kicker="RELATIONSHIPS & EMPATHY • EP 28",
            headline_km="ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប!",
            subtitle_km="ផ្អាកដំបូន្មាន • ទទួលស្គាល់អារម្មណ៍ • ឱបកក់ក្តៅមុនដោះស្រាយ",
            accent_rgb=TEA_TEAL,
            polaroid=PolaroidPanel("scene_08_deep_bond.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=TEA_TEAL, caption_km="កន្លែងសុវត្ថិភាព!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=TEA_TEAL,
                    tag="BUBU & DUDU • SAFE SPACE", metric="LISTEN",
                    title_km="បេះដូងដែលត្រូវបានស្តាប់ នឹងស្ងប់ចិត្តលឿនបំផុត!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីសិល្បៈនៃការស្តាប់ដែលរក្សាស្នេហាឲ្យកក់ក្តៅ!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=SAGE_SAFE,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. វដ្តស្តាប់ 3 ជំហាន  •  ២. ក្រាហ្វសុវត្ថិភាព  •  ៣. តារាងប្តូរទម្លាប់",
                ),
            ],
        )

    if key == "yt_listen_loop":
        return TeaScene(
            key=key,
            kicker="CHAPTER 01 • THE 3-STEP LOOP",
            headline_km="វដ្តស្តាប់ដោយបេះដូង៖ ផ្អាក → យល់ → ឱប!",
            subtitle_km="សាមញ្ញ តែផ្លាស់ប្តូរទំនាក់ទំនងឲ្យកក់ក្តៅភ្លាមៗ",
            accent_rgb=TEA_TEAL,
            loop_widget=ListenLoopWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_pause_listen.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=TEA_TEAL, caption_km="ផ្អាក & ស្តាប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=TEA_TEAL,
                    tag="STEP 1 • PAUSE", metric="SILENT",
                    title_km="ផ្អាកការកាត់ស្តី",
                    body_km="ស្តាប់ដោយភ្នែក & បេះដូង!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER_TEA,
                    tag="STEP 2 • VALIDATE", metric="FEEL",
                    title_km="ទទួលស្គាល់អារម្មណ៍",
                    body_km="«បងយល់ អូនហត់ណាស់!»",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_SAFE,
                    tag="STEP 3 • SUPPORT", metric="HUG",
                    title_km="ឱប & សួរមុនជួយ",
                    body_km="សួរ «ស្តាប់ ឬដោះស្រាយ?»",
                ),
            ],
        )

    if key == "yt_fix_it_trap":
        return TeaScene(
            key=key,
            kicker="CHAPTER 02 • THE FIX-IT TRAP",
            headline_km="ហេតុអ្វី «ចង់ជួយដោះស្រាយ» បែរជាធ្វើឲ្យគេបិទចិត្ត?",
            subtitle_km="ពេលដៃគូមិនទាន់ធូរអារម្មណ៍ ដំបូន្មានល្អប៉ុណ្ណាក៏ស្តាប់ទៅដូចការបន្ទោស",
            accent_rgb=ROSEWOOD_MAIN,
            polaroid=PolaroidPanel("scene_02_fix_it_lecture.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=ROSEWOOD_MAIN, caption_km="ទេសនាមុនស្តាប់ចប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=ROSEWOOD_MAIN,
                    tag="TRAP #1 • INTERRUPT", metric="CUT IN",
                    title_km="១. កាត់ស្តីទាំងមិនទាន់ស្តាប់ចប់",
                    body_km="ទុកឲ្យគេនិយាយមិនអស់ចិត្ត រួចប្រញាប់បញ្ចេញយោបល់ភ្លាម!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=AMBER_TEA,
                    tag="TRAP #2 • BLAME", metric="FAULT",
                    title_km="២. ស្តាប់ទៅដូចជាការបន្ទោស",
                    body_km="«មកពីអូនធ្វើអ៊ីចឹង! គួរធ្វើបែបនេះ!» → គាត់មានអារម្មណ៍ឯកោ!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=TEA_TEAL,
                    tag="TRAP #3 • SHUT DOWN", metric="CLOSED",
                    title_km="៣. ចុងក្រោយ គាត់លែងចង់និយាយ!",
                    body_km="បាត់កន្លែងសុវត្ថិភាពក្នុងទំនាក់ទំនង រឿងតូចៗក៏លែងហ៊ានចែករំលែក!",
                    bar_ratio=0.80,
                ),
            ],
        )

    if key == "yt_safety_curve":
        return TeaScene(
            key=key,
            kicker="CHAPTER 03 • SAFETY CURVE",
            headline_km="ក្រាហ្វសុវត្ថិភាពផ្លូវចិត្ត៖ កាត់ស្តី vs ស្តាប់យល់!",
            subtitle_km="ពេលអារម្មណ៍បានធូរស្រាល គាត់នឹងបើកចិត្តស្តាប់យោបល់អ្នកដោយស្ងប់",
            accent_rgb=TEA_TEAL,
            curve_widget=SafeSpaceCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_03_shut_down.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=ROSEWOOD_MAIN, caption_km="លែងចង់និយាយ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSEWOOD_MAIN,
                    tag="LECTURE", metric="DROP",
                    title_km="បិទបេះដូង",
                    body_km="និយាយទៅមានតែត្រូវបន្ទោស!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=TEA_TEAL,
                    tag="EMPATHY", metric="SAFE",
                    title_km="ធូរចិត្ត & ទុកចិត្ត",
                    body_km="ដឹងថាអ្នកនៅខាងគាត់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=AMBER_TEA,
                    tag="RESULT", metric="SOLVE",
                    title_km="ដោះស្រាយរួមគ្នា",
                    body_km="ស្ងប់ចិត្ត & កាន់តែស្រឡាញ់!",
                ),
            ],
        )

    if key == "yt_magic_question":
        return TeaScene(
            key=key,
            kicker="CHAPTER 04 • THE MAGIC SENTENCE",
            headline_km="ប្រយោគវេទមន្ត ១ ដែលបញ្ឈប់ការយល់ច្រឡំ!",
            subtitle_km="សួរដោយទន់ភ្លន់មុននឹងបញ្ចេញយោបល់ — គាត់នឹងអរគុណអ្នកអស់ពីចិត្ត",
            accent_rgb=AMBER_TEA,
            polaroid=PolaroidPanel("scene_05_validate_feelings.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=AMBER_TEA, caption_km="សួរមុនជួយ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=TEA_TEAL,
                    tag="OPTION A • LISTEN", metric="COMFORT",
                    title_km="ចង់ឲ្យស្តាប់សិន៖",
                    bullets_km=[
                        "• «បងនៅទីនេះស្តាប់អូន»",
                        "• មិនកាត់ស្តី មិនវិនិច្ឆ័យ",
                        "• ឱបឲ្យអារម្មណ៍ធូរស្រាល!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=AMBER_TEA,
                    tag="OPTION B • SOLVE", metric="ACTION",
                    title_km="ចង់ឲ្យជួយគិត៖",
                    bullets_km=[
                        "• ពិភាក្សាដំណោះស្រាយរួម",
                        "• គិតបែប «យើង 2 នាក់ vs បញ្ហា»",
                        "• គាំទ្រគ្នាដោយសុភាព!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=SAGE_SAFE,
                    tag="EXACT QUOTE • ប្រយោគគំរូ", metric="GOLD",
                    title_km="«អូនចង់ឲ្យបងអង្គុយស្តាប់ឲ្យធូរចិត្តសិន ឬចង់ឲ្យជួយគិតដំណោះស្រាយ?»",
                    body_km="ប្រើប្រយោគនេះម្តង — ទំនាក់ទំនងអ្នកនឹងកក់ក្តៅ និងយល់ចិត្តគ្នាខុសប្លែក!",
                ),
            ],
        )

    if key == "yt_listen_matrix":
        return TeaScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ស្តាប់ ៣ ចំណុច!",
            subtitle_km="ប្រើបានទាំងជាមួយដៃគូ គ្រួសារ និងមិត្តភក្តិជិតស្និទ្ធ",
            accent_rgb=SAGE_SAFE,
            matrix_widget=ListenMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_06_hug_before_advice.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=SAGE_SAFE, caption_km="ឱបមុនដំបូន្មាន!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSEWOOD_MAIN,
                    tag="SWAP #1 • PAUSE", metric="HEART",
                    title_km="ស្តាប់ដោយបេះដូង",
                    body_km="កុំប្រញាប់កាត់ស្តី!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER_TEA,
                    tag="SWAP #2 • ASK", metric="1 LINE",
                    title_km="សួរ «ស្តាប់ ឬជួយ?»",
                    body_km="កុំទេសនាភ្លាមៗ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_SAFE,
                    tag="SWAP #3 • HUG", metric="WARM",
                    title_km="ឱប & យល់ចិត្ត",
                    body_km="«បងយល់ អូនធ្វើល្អណាស់!»",
                ),
            ],
        )

    if key == "yt_safe_space":
        return TeaScene(
            key=key,
            kicker="CHAPTER 06 • SAFE SPACE",
            headline_km="កន្លែងសុវត្ថិភាពដ៏មានតម្លៃបំផុតក្នុងជីវិត!",
            subtitle_km="អ្នកណាក៏ចង់បានមនុស្សម្នាក់ដែលស្តាប់ដោយមិនវិនិច្ឆ័យដែរ",
            accent_rgb=TEA_TEAL,
            polaroid=PolaroidPanel("scene_07_safe_space.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=TEA_TEAL, caption_km="ធូរចិត្ត & ទុកចិត្ត!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=ROSEWOOD_MAIN,
                    tag="BEFORE • ឱបមុន", metric="HUG",
                    title_km="ធូរអារម្មណ៍សិន៖",
                    bullets_km=[
                        "• ទុកទូរស័ព្ទចុះ",
                        "• មើលភ្នែក & ឱបកក់ក្តៅ",
                        "• ឲ្យគាត់ដឹងថាគាត់មិនឯកា!",
                    ],
                    bar_ratio=0.84,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=TEA_TEAL,
                    tag="AFTER • ដោះស្រាយ", metric="CALM",
                    title_km="គិតដំណោះស្រាយ៖",
                    bullets_km=[
                        "• ពេលគាត់ស្ងប់ចិត្តហើយ",
                        "• គាត់នឹងសុំយោបល់ដោយខ្លួនឯង",
                        "• ដោះស្រាយបញ្ហាបានលឿន!",
                    ],
                    bar_ratio=0.94,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=SAGE_SAFE,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="LOVE",
                    title_km="ស្តាប់ដើម្បីយល់ មុននឹងនិយាយតប — នោះស្នេហានឹងរឹងមាំជានិច្ច!",
                ),
            ],
        )

    return TeaScene(
        key="yt_outro_s3_ep28",
        kicker="EPISODE 28 SUMMARY & OUTRO",
        headline_km="សង្ខេបវដ្តស្តាប់ ៣ ជំហាន — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 28",
        accent_rgb=TEA_TEAL,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=TEA_TEAL, caption_km="ជួបគ្នាភាគទី 29!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=TEA_TEAL,
                tag="STEPS 1–2 • PAUSE", metric="1 • 2",
                title_km="ផ្អាក & យល់ចិត្ត",
                bullets_km=[
                    "១. ស្តាប់ដោយបេះដូង កុំកាត់ស្តី",
                    "២. សួរ «ស្តាប់ ឬដោះស្រាយ?»",
                    "→ គាត់មានអារម្មណ៍កក់ក្តៅ!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=SAGE_SAFE,
                tag="STEP 3 • HUG", metric="3",
                title_km="ឱបមុនដំបូន្មាន",
                bullets_km=[
                    "៣. «បងយល់ អូនធ្វើល្អណាស់!»",
                    "→ បន្ទាប់មកដោះស្រាយរួមគ្នា",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=AMBER_TEA,
                tag="EPISODE 29 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៩៖ ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ!",
                body_km="Comment ប្រាប់៖ ពេលពិបាកចិត្ត អ្នកចង់បានអ្នកស្តាប់ ឬអ្នកឲ្យយោបល់? Like & Subscribe!",
            ),
        ],
    )

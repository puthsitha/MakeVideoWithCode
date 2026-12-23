"""
Personal YouTube Season 3 — Topic 22 (Bubu & Dudu Edition):
All 9 Blush Peach & Cocoa Cozy Cafe Studio Scenes (with live animated bokeh/hearts/sparkles!)
Topic: កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់
"""

from __future__ import annotations

from engine_blush_cafe import (
    COCOA_BROWN,
    DUSTY_ROSE,
    HONEY_AMBER,
    SAGE_MINT,
    CafeScene,
    DirectSpeakMatrixWidget,
    DistanceVsClosenessCurveWidget,
    EditorialCard,
    MindReadLoopWidget,
    PolaroidPanel,
)


def build_topic22_scene(key: str) -> CafeScene:
    if key == "yt_cold_open_read_mind":
        return CafeScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 22",
            headline_km="មាត់ថា «អត់អីទេ» តែក្នុងចិត្តចង់ឲ្យគេដឹង?",
            subtitle_km="កុំរំពឹងឱ្យដៃគូ «អានចិត្ត» អ្នក — និយាយត្រង់ៗដោយទន់ភ្លន់!",
            accent_rgb=DUSTY_ROSE,
            polaroid=PolaroidPanel(
                filename="scene_00_hook.jpg", x=160, y=300, w=470, h=620,
                border_rgb=DUSTY_ROSE, caption_km="អូនអត់អីទេ... (ខឹង!)",
            ),
            cards=[
                EditorialCard(
                    x=666, y=300, w=530, h=298, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="SILENT HINT • ឌូឌូ", metric="HINT",
                    title_km="មាត់ថា «អត់អីទេ!»",
                    body_km="តែក្នុងចិត្តសង្ឃឹមថា ប៊ូប៊ូនឹងយល់ និងមកលួងដោយខ្លួនឯង!",
                ),
                EditorialCard(
                    x=1226, y=300, w=534, h=298, focus_slot=1, accent_rgb=HONEY_AMBER,
                    tag="CONFUSED • ប៊ូប៊ូ", metric="???",
                    title_km="ប៊ូប៊ូភ័យ មិនដឹងខុសអី!",
                    body_km="ខំទាយខុសម្តងហើយម្តងទៀត → កាន់តែធុញថប់ទាំងពីរនាក់!",
                ),
                EditorialCard(
                    x=666, y=634, w=1094, h=286, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="SPEAK UP",
                    title_km="គ្មានអ្នកណាអាចអានចិត្តអ្នកដទៃបានឡើយ!",
                    body_km="ស្នេហាដែលមានក្តីសុខ គឺស្នេហាដែលហ៊ានប្រាប់ការពិតដោយភាពកក់ក្តៅ & ទន់ភ្លន់!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return CafeScene(
            key=key,
            kicker="COUPLE & COMMUNICATION • EP 22",
            headline_km="កុំរំពឹងឲ្យដៃគូ «អានចិត្ត» — និយាយត្រង់ដោយក្តីស្រឡាញ់!",
            subtitle_km="វដ្តទាយចិត្តខុស • ក្រាហ្វភាពជិតស្និទ្ធ • ប្រយោគនិយាយត្រង់ 3 បែប",
            accent_rgb=SAGE_MINT,
            polaroid=PolaroidPanel(
                filename="scene_08_easy_love.jpg", x=1220, y=300, w=540, h=620,
                border_rgb=SAGE_MINT, caption_km="ស្នេហាកក់ក្តៅ & ងាយយល់",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1024, h=290, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="BUBU & DUDU • COUPLE TALK", metric="NO GUESS",
                    title_km="ឈប់លេងល្បែងទាយចិត្តគ្នា រហូតដល់ហត់ចិត្ត!",
                    body_km="និយាយច្បាស់នូវអ្វីដែលអ្នកត្រូវការ ជួយឲ្យដៃគូថ្នាក់ថ្នមអ្នកបានចំបេះដូង!",
                ),
                EditorialCard(
                    x=160, y=624, w=1024, h=296, focus_slot=1, accent_rgb=SAGE_MINT,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. វដ្តទាយចិត្តខុស  •  ២. ក្រាហ្វភាពជិតស្និទ្ធ  •  ៣. ប្រយោគស្នេហា 3 បែប",
                ),
            ],
        )

    if key == "yt_mind_read_loop":
        return CafeScene(
            key=key,
            kicker="CHAPTER 01 • THE GUESSING TRAP",
            headline_km="វដ្តទាយចិត្តខុស៖ ពី «អត់អីទេ» ទៅជាជញ្ជាំងមើលមិនឃើញ!",
            subtitle_km="រាល់ពេលទាយខុស ទាំងសងខាងកាន់តែហត់ចិត្ត & ឆ្ងាយពីគ្នា",
            accent_rgb=HONEY_AMBER,
            loop_widget=MindReadLoopWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_02_wrong_guesses.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=HONEY_AMBER, caption_km="ទាយខុសទៀតហើយ!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=HONEY_AMBER,
                    tag="STEP 1 • HINT", metric="FINE?",
                    title_km="ឌូឌូថា «អត់អីទេ»",
                    body_km="តែក្នុងចិត្តកំពុងតូចចិត្ត!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=DUSTY_ROSE,
                    tag="STEP 2 • MISS", metric="MISS",
                    title_km="ទិញកាហ្វេទាយខុស!",
                    body_km="កាន់តែធុញថប់លើសដើម!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=COCOA_BROWN,
                    tag="STEP 3 • WALL", metric="SILENT",
                    title_km="ជញ្ជាំងមើលមិនឃើញ",
                    body_km="ឈឺចិត្ត & ឆ្ងាយពីគ្នា!",
                ),
            ],
        )

    if key == "yt_invisible_wall":
        return CafeScene(
            key=key,
            kicker="CHAPTER 02 • TWO SIDES",
            headline_km="ជញ្ជាំងរវាង «បើស្រឡាញ់ ត្រូវដឹង» & «មិនប្រាប់ ដឹងម៉េច?»",
            subtitle_km="គំនិតទាំង ២ នេះកំពុងធ្វើឲ្យគូស្នេហ៍ជាច្រើនឈ្លោះគ្នាឥតប្រយោជន៍",
            accent_rgb=DUSTY_ROSE,
            polaroid=PolaroidPanel(
                filename="scene_03_invisible_wall.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=DUSTY_ROSE, caption_km="ជញ្ជាំងមើលមិនឃើញ!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=1124, h=182, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="SIDE A • ឌូឌូ", metric="EXPECT",
                    title_km="១. «បើស្រឡាញ់ពិត ត្រូវតែដឹងចិត្តខ្ញុំ!»",
                    body_km="តែការស្រឡាញ់ មិនមែនជាវេទមន្តអានគំនិតនៅក្នុងខួរក្បាលអ្នកដទៃទេ!",
                ),
                EditorialCard(
                    x=160, y=514, w=1124, h=182, focus_slot=1, accent_rgb=HONEY_AMBER,
                    tag="SIDE B • ប៊ូប៊ូ", metric="LOST",
                    title_km="២. «បើមិនប្រាប់ តើឲ្យខ្ញុំដឹងយ៉ាងម៉េច?»",
                    body_km="ពេលទាយខុសច្រើនដង ម្ខាងទៀតនឹងចាប់ផ្តើមខ្លាចនិយាយ & ស្ងៀមតាម!",
                ),
                EditorialCard(
                    x=160, y=728, w=1124, h=192, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="SOLUTION • ដំណោះស្រាយ", metric="TEAM",
                    title_km="៣. បំបែកជញ្ជាំងដោយពាក្យ «ត្រង់ៗ & ទន់ភ្លន់»!",
                    body_km="និយាយប្រាប់ចំៗ គឺជាការជួយគ្នាឲ្យស្រឡាញ់គ្នាបានងាយស្រួលជាងមុន!",
                    bar_ratio=0.90,
                ),
            ],
        )

    if key == "yt_closeness_curve":
        return CafeScene(
            key=key,
            kicker="CHAPTER 03 • CLOSENESS CURVE",
            headline_km="ក្រាហ្វភាពជិតស្និទ្ធ៖ ទាយចិត្ត vs និយាយត្រង់ៗ!",
            subtitle_km="ប្រាប់ត្រង់ៗដោយកក់ក្តៅ ធ្វើឲ្យទំនាក់ទំនងកាន់តែរឹងមាំរៀងរាល់ថ្ងៃ",
            accent_rgb=SAGE_MINT,
            curve_widget=DistanceVsClosenessCurveWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_04_mind_reader_fail.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=DUSTY_ROSE, caption_km="អានចិត្តមិនចេញទេ!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="MIND-READING", metric="DRIFT",
                    title_km="ទាយខុស → កាន់តែឆ្ងាយ",
                    body_km="កើតភាពតានតឹង & ហត់ចិត្ត!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=SAGE_MINT,
                    tag="DIRECT & KIND", metric="CLOSER",
                    title_km="ប្រាប់ត្រង់ → កាន់តែជិត",
                    body_km="យល់ចិត្តគ្នាបានចំបេះដូង!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=HONEY_AMBER,
                    tag="REAL LOVE", metric="PEACE",
                    title_km="ស្នេហាងាយ & កក់ក្តៅ",
                    body_km="មិនបាច់ឈ្លោះរឿងតូច!",
                ),
            ],
        )

    if key == "yt_speak_kindly":
        return CafeScene(
            key=key,
            kicker="CHAPTER 04 • SPEAK KINDLY",
            headline_km="ឧទាហរណ៍ ២ ប្រយោគ ដែលថ្នាក់ថ្នមគ្នាបានចំបេះដូង!",
            subtitle_km="ប្រើសំឡេងទន់ភ្លន់ ជំនួសការស្ងៀមស្ងាត់ ឬនិយាយបញ្ឆិតបញ្ឆៀង",
            accent_rgb=SAGE_MINT,
            polaroid=PolaroidPanel(
                filename="scene_05_speak_kindly.jpg", x=160, y=300, w=440, h=620,
                border_rgb=SAGE_MINT, caption_km="និយាយត្រង់ដោយទន់ភ្លន់!",
            ),
            cards=[
                EditorialCard(
                    x=634, y=300, w=546, h=298, focus_slot=0, accent_rgb=HONEY_AMBER,
                    tag="EXAMPLE #1 • TIRED", metric="HUG",
                    title_km="ពេលហត់ ឬតូចចិត្ត៖",
                    bullets_km=[
                        "• កុំថា «អូនអត់អីទេ!»",
                        "• «ថ្ងៃនេះអូនហត់ណាស់»",
                        "• «សុំឱបមួយភ្លែតបានអត់?»",
                    ],
                ),
                EditorialCard(
                    x=1212, y=300, w=548, h=298, focus_slot=1, accent_rgb=SAGE_MINT,
                    tag="EXAMPLE #2 • BUSY", metric="TEXT",
                    title_km="ពេលបារម្ភ & រង់ចាំ៖",
                    bullets_km=[
                        "• កុំងរស្ងៀម ឬបិទទូរស័ព្ទ",
                        "• «ពេលបងរវល់ សុំផ្ញើសារមួយម៉ាត់»",
                        "• «កុំឲ្យអូនបារម្ភណា!»",
                    ],
                ),
                EditorialCard(
                    x=634, y=634, w=1126, h=286, focus_slot=2, accent_rgb=COCOA_BROWN,
                    tag="RESULT • លទ្ធផលភ្លាមៗ", metric="LOVE+",
                    title_km="ដៃគូនឹងដឹងភ្លាម ពីរបៀបមើលថែអ្នកឲ្យចំបេះដូង!",
                    body_km="ពេលយើងបើកចិត្តប្រាប់ដោយក្តីស្រឡាញ់ ដៃគូនឹងរីករាយក្នុងការធ្វើតាមដោយគ្មានសម្ពាធ!",
                ),
            ],
        )

    if key == "yt_direct_matrix":
        return CafeScene(
            key=key,
            kicker="CHAPTER 05 • SWAP MATRIX",
            headline_km="តារាងប្តូរពាក្យ ៣ បែប ដើម្បីកាត់បន្ថយការយល់ច្រឡំ!",
            subtitle_km="រក្សាទុកប្រយោគទាំង ៣ នេះ សម្រាប់ប្រើជាមួយមនុស្សដែលអ្នកស្រឡាញ់",
            accent_rgb=SAGE_MINT,
            matrix_widget=DirectSpeakMatrixWidget(x=160, y=300, w=760, h=620),
            polaroid=PolaroidPanel(
                filename="scene_06_clear_needs.jpg", x=1420, y=300, w=340, h=620,
                border_rgb=SAGE_MINT, caption_km="ប្រាប់ច្បាស់ & ទន់ភ្លន់!",
            ),
            cards=[
                EditorialCard(
                    x=952, y=300, w=436, h=190, focus_slot=0, accent_rgb=DUSTY_ROSE,
                    tag="SWAP #1 • HUG", metric="ASK",
                    title_km="សុំឱបជំនួសការងរ",
                    body_km="បំបាត់អារម្មណ៍តានតឹងភ្លាម!",
                ),
                EditorialCard(
                    x=952, y=514, w=436, h=190, focus_slot=1, accent_rgb=HONEY_AMBER,
                    tag="SWAP #2 • TEXT", metric="PING",
                    title_km="ប្រាប់មុនពេលរវល់",
                    body_km="ដៃគូស្ងប់ចិត្ត មិនបារម្ភ!",
                ),
                EditorialCard(
                    x=952, y=728, w=436, h=192, focus_slot=2, accent_rgb=SAGE_MINT,
                    tag="SWAP #3 • KIND", metric="TRUTH",
                    title_km="ការពិតដោយកក់ក្តៅ",
                    body_km="កាន់តែស្រឡាញ់ & ជិតស្និទ្ធ!",
                ),
            ],
        )

    if key == "yt_instant_hug":
        return CafeScene(
            key=key,
            kicker="CHAPTER 06 • INSTANT WARMTH",
            headline_km="និយាយច្បាស់ដោយក្តីស្រឡាញ់ → ឱបកក់ក្តៅភ្លាម!",
            subtitle_km="ស្នេហាដ៏ល្អបំផុត គឺស្នេហាដែលយើងមានអារម្មណ៍សុវត្ថិភាពក្នុងការប្រាប់ការពិត",
            accent_rgb=DUSTY_ROSE,
            polaroid=PolaroidPanel(
                filename="scene_07_instant_hug.jpg", x=1320, y=300, w=440, h=620,
                border_rgb=DUSTY_ROSE, caption_km="ឱបមួយភ្លែត បាត់ខឹង!",
            ),
            cards=[
                EditorialCard(
                    x=160, y=300, w=546, h=380, focus_slot=0, accent_rgb=SAGE_MINT,
                    tag="SAFE LOVE • សុវត្ថិភាព", metric="SAFE",
                    title_km="ហ៊ានប្រាប់ការពិត៖",
                    bullets_km=[
                        "• មិនខ្លាចគេខឹងពេលនិយាយត្រង់",
                        "• មិនបាច់ឈ្លោះរឿងទាយខុស",
                        "• យល់ចិត្តគ្នាកាន់តែជ្រៅ!",
                    ],
                    bar_ratio=0.90,
                ),
                EditorialCard(
                    x=738, y=300, w=546, h=380, focus_slot=1, accent_rgb=HONEY_AMBER,
                    tag="WARM HABIT • ទម្លាប់", metric="DAILY",
                    title_km="សួរគ្នាដោយកក់ក្តៅ៖",
                    bullets_km=[
                        "• «ថ្ងៃនេះអូន/បងហត់អត់?»",
                        "• «តើមានអ្វីឲ្យខ្ញុំជួយបានទេ?»",
                        "• ក្តីស្រឡាញ់កើនឡើងរាល់ថ្ងៃ!",
                    ],
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    x=160, y=714, w=1124, h=206, focus_slot=2, accent_rgb=COCOA_BROWN,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="EASY LOVE",
                    title_km="ស្នេហាដែលមានក្តីសុខ គឺស្នេហាដែលមិនបាច់លេងល្បែងទាយចិត្តគ្នា!",
                ),
            ],
        )

    # yt_outro_s3_ep22
    return CafeScene(
        key=key,
        kicker="EPISODE 22 SUMMARY & OUTRO",
        headline_km="សង្ខេបក្បួនស្នេហ៍កក់ក្តៅ — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 22",
        accent_rgb=SAGE_MINT,
        polaroid=PolaroidPanel(
            filename="scene_09_outro.jpg", x=1320, y=300, w=440, h=620,
            border_rgb=SAGE_MINT, caption_km="ជួបគ្នាភាគទី 23!",
        ),
        cards=[
            EditorialCard(
                x=160, y=300, w=546, h=340, focus_slot=0, accent_rgb=DUSTY_ROSE,
                tag="RULES 1 – 2 • CLEAR", metric="1 • 2",
                title_km="២ ច្បាប់ឈប់ទាយចិត្ត",
                bullets_km=[
                    "១. ឈប់ថា «អត់អីទេ» ទាំងខឹង",
                    "២. ប្រាប់តម្រូវការឲ្យច្បាស់ & ខ្លី",
                    "→ កាត់បន្ថយការយល់ច្រឡំ!",
                ],
            ),
            EditorialCard(
                x=738, y=300, w=546, h=340, focus_slot=1, accent_rgb=SAGE_MINT,
                tag="RULE 3 • WARMTH", metric="3",
                title_km="១ ច្បាប់មាសកក់ក្តៅ",
                bullets_km=[
                    "៣. និយាយត្រង់ដោយសំឡេងទន់ភ្លន់",
                    "→ ឱបកក់ក្តៅ & ជិតស្និទ្ធជាងមុន!",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                x=160, y=674, w=1124, h=246, focus_slot=2, accent_rgb=COCOA_BROWN,
                tag="EPISODE 23 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៣៖ ៣០ នាទីដំបូងពេលព្រឹក កំណត់អារម្មណ៍ពេញមួយថ្ងៃ!",
                body_km="Comment ប្រាប់៖ ធ្លាប់និយាយថា «អត់អីទេ» ទាំងកំពុងខឹងអត់? Like & Subscribe!",
            ),
        ],
    )

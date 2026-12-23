"""
Personal YouTube Season 3 — Topic 25 (Bubu & Dudu Edition):
9 Scene Definitions — «គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ!»
"""

from __future__ import annotations

from engine_honey_planner import (
    HONEY_GOLD,
    ROSE_CLASH,
    SAFE_X0,
    SAGE_GREEN,
    TEAL_CALM,
    CoupleBucketSplitWidget,
    EditorialCard,
    MoneyDateMatrixWidget,
    PlannerScene,
    PolaroidPanel,
    SilenceVsPlanCurveWidget,
)


def build_topic25_scene(key: str) -> PlannerScene:
    if key == "yt_cold_open_money_talk":
        return PlannerScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 25",
            headline_km="និយាយរឿងលុយជាមួយដៃគូ = អត់រ៉ូមែនទិក?",
            subtitle_km="ការពិតគឺ ការលាក់បាំងរឿងលុយ ទើបជាមូលហេតុធំធ្វើឲ្យឈ្លោះគ្នាពេលក្រោយ!",
            accent_rgb=ROSE_CLASH,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=ROSE_CLASH, caption_km="ខ្លាចអត់មនោសញ្ចេតនា!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=ROSE_CLASH,
                    tag="SILENT FEAR • ប៊ូប៊ូ", metric="TABOO",
                    title_km="ស្ងាត់ស្ងៀមរឿងលុយ!",
                    body_km="និយាយបានគ្រប់រឿង តែដល់រឿងសន្សំ ឬបំណុល បែរជាមិនហ៊ានបើកមាត់!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=HONEY_GOLD,
                    tag="SURPRISE • ឌូឌូ", metric="$0",
                    title_km="ដល់ចុងឆ្នាំនៅតែសូន្យ!",
                    body_km="ម្ខាងសន្សំ ម្ខាងចាយតាមចិត្ត — ពេលត្រូវការលុយបន្ទាន់ ទើបភ្ញាក់ផ្អើល!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=SAGE_GREEN,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="PROTECT",
                    title_km="និយាយរឿងលុយដោយក្តីស្រឡាញ់ = ការពារស្នេហា!",
                    body_km="ហ៊ានពិភាក្សាផែនការលុយជាមួយគ្នា ទើបដើរផ្លូវឆ្ងាយ & សុខសាន្តគ្រប់រដូវកាល!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return PlannerScene(
            key=key,
            kicker="COUPLE & FINANCE • EP 25",
            headline_km="គូស្នេហ៍និយាយរឿងលុយ៖ ប្រព័ន្ធ «៣ កែវ»!",
            subtitle_km="Money Date ខែម្តង • កែវលុយអូន / បង / រួមគ្នា • កសាងអនាគតរឹងមាំ",
            accent_rgb=HONEY_GOLD,
            polaroid=PolaroidPanel("scene_08_stronger_team.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=HONEY_GOLD, caption_km="ក្រុមតែមួយ រឹងមាំ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=HONEY_GOLD,
                    tag="BUBU & DUDU • COUPLE MONEY", metric="3 POTS",
                    title_km="រ៉ូមែនទិកពិត គឺការមើលឃើញអនាគតជាមួយគ្នា!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីវិធីនិយាយរឿងលុយដោយទន់ភ្លន់ មិនស្តីបន្ទោសគ្នា!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=SAGE_GREEN,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ប្រព័ន្ធ 3 កែវ  •  ២. ក្រាហ្វសន្សំ 12 ខែ  •  ៣. តារាង Money Date",
                ),
            ],
        )

    if key == "yt_three_pots":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 01 • THE 3-POT SYSTEM",
            headline_km="ប្រព័ន្ធ ៣ កែវ៖ កែវអូន • កែវបង • កែវរួម!",
            subtitle_km="មានលុយផ្ទាល់ខ្លួនចាយដោយសេរីផង & មានកែវសន្សំរួមគ្នាផង",
            accent_rgb=SAGE_GREEN,
            buckets_widget=CoupleBucketSplitWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_06_three_pots.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=SAGE_GREEN, caption_km="ប្រព័ន្ធ 3 កែវ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=TEAL_CALM,
                    tag="POT 1 • YOURS", metric="FREE",
                    title_km="កែវផ្ទាល់ខ្លួនរបស់អូន",
                    body_km="ចាយតាមចិត្ត មិនបាច់សុំអនុញ្ញាត!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=HONEY_GOLD,
                    tag="POT 2 • MINE", metric="FREE",
                    title_km="កែវផ្ទាល់ខ្លួនរបស់បង",
                    body_km="រក្សាសេរីភាព & ការគោរពគ្នា!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_GREEN,
                    tag="POT 3 • SHARED", metric="GOAL",
                    title_km="កែវសន្សំរួមគ្នា",
                    body_km="រៀបការ ផ្ទះ & ដំណើរកម្សាន្ត!",
                ),
            ],
        )

    if key == "yt_silent_leak":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 02 • THE SILENT LEAK",
            headline_km="ហេតុអ្វីមិននិយាយរឿងលុយ ធ្វើឲ្យលុយហូរអស់?",
            subtitle_km="ពេលគ្មានផែនការរួម ទោះស្រឡាញ់គ្នាប៉ុណ្ណាក៏ងាយយល់ច្រឡំ",
            accent_rgb=ROSE_CLASH,
            polaroid=PolaroidPanel("scene_02_silent_leak.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=ROSE_CLASH, caption_km="លុយហូរស្ងាត់ៗ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=ROSE_CLASH,
                    tag="PROBLEM #1 • AVOID", metric="SILENT",
                    title_km="១. គិតថារឿងលុយមិនសំខាន់",
                    body_km="និយាយតែរឿងទៅលេង & អាហារ តែលាក់រឿងសន្សំ និងបំណុល!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=HONEY_GOLD,
                    tag="PROBLEM #2 • MISMATCH", metric="SPLIT",
                    title_km="២. ម្ខាងសន្សំ ម្ខាងចាយតាមចិត្ត",
                    body_km="ខ្វះផែនការរួម ធ្វើឲ្យដល់ចុងឆ្នាំនៅតែមិនសល់អ្វី!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=TEAL_CALM,
                    tag="PROBLEM #3 • SHOCK", metric="STRESS",
                    title_km="៣. ដល់ថ្ងៃបន្ទាន់ ទើបឈ្លោះគ្នា!",
                    body_km="ពេលឈឺ ឬជិតរៀបការ ទើបដឹងថាម្នាក់ៗយល់ខុសគ្នាទាំងស្រុង!",
                    bar_ratio=0.82,
                ),
            ],
        )

    if key == "yt_plan_curve":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 03 • 12-MONTH CURVE",
            headline_km="ក្រាហ្វសន្សំ ១២ ខែ៖ ស្ងាត់ vs Money Date!",
            subtitle_km="ការពិភាក្សាតែ ៣០ នាទីខែម្តង ផ្លាស់ប្តូរអនាគតទាំងពីរនាក់",
            accent_rgb=SAGE_GREEN,
            curve_widget=SilenceVsPlanCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_03_surprise_shock.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=ROSE_CLASH, caption_km="កុំឲ្យភ្ញាក់ផ្អើល!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSE_CLASH,
                    tag="NO PLAN", metric="$0",
                    title_km="ស្ងាត់ & មិនដឹងគ្នា",
                    body_km="ចាយតាមអារម្មណ៍ សល់សូន្យ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=SAGE_GREEN,
                    tag="MONEY DATE", metric="GROW",
                    title_km="កើនឡើងរាល់ខែ!",
                    body_km="ច្បាស់លាស់ & គ្មានការលាក់បាំង!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=HONEY_GOLD,
                    tag="PEACE", metric="SAFE",
                    title_km="ស្នេហាស្ងប់ចិត្ត",
                    body_km="ជួបបញ្ហាបន្ទាន់ក៏មិនភ័យ!",
                ),
            ],
        )

    if key == "yt_money_date":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 04 • MONTHLY MONEY DATE",
            headline_km="បង្កើតពេល «Money Date» ខែម្តងដោយក្តីស្រឡាញ់!",
            subtitle_km="ផឹកកាហ្វេបណ្តើរ ពិភាក្សាផែនការបណ្តើរ ដោយមិនស្តីបន្ទោសគ្នា",
            accent_rgb=TEAL_CALM,
            polaroid=PolaroidPanel("scene_05_money_date.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=TEAL_CALM, caption_km="Money Date ផឹកកាហ្វេ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=HONEY_GOLD,
                    tag="RULE #1 • COZY VIBE", metric="30 MIN",
                    title_km="បរិយាកាសកក់ក្តៅ៖",
                    bullets_km=[
                        "• ជ្រើសហាងកាហ្វេដែលចូលចិត្ត",
                        "• ទុកពេលតែ 30 នាទីខែម្តង",
                        "• ញញឹម & កាន់ដៃគ្នា!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=TEAL_CALM,
                    tag="RULE #2 • NO BLAME", metric="KIND",
                    title_km="ពិភាក្សាមិនស្តីបន្ទោស៖",
                    bullets_km=[
                        "• មើលលេខពិត មិនមែនរកកំហុស",
                        "• អបអរពេលសន្សំបានតាមគោលដៅ",
                        "• កែសម្រួលដោយសុភាព!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=SAGE_GREEN,
                    tag="GOAL • SHARED DREAM", metric="TOGETHER",
                    title_km="គោលដៅរួម ធ្វើឲ្យទាំងពីរនាក់មានកម្លាំងចិត្តដូចគ្នា!",
                    body_km="ពេលដឹងថាកំពុងសន្សំដើម្បីអ្វី ការសន្សំលុយក្លាយជារឿងសប្បាយ និងរ៉ូមែនទិក!",
                ),
            ],
        )

    if key == "yt_money_matrix":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់លុយគូស្នេហ៍ ៣ ចំណុច!",
            subtitle_km="អនុវត្តចាប់ពីខែនេះទៅ — ស្នេហាកាន់តែរឹងមាំ & គ្មានការយល់ច្រឡំ",
            accent_rgb=SAGE_GREEN,
            matrix_widget=MoneyDateMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_money_clash.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=ROSE_CLASH, caption_km="ឈប់ឈ្លោះរឿងលុយ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=ROSE_CLASH,
                    tag="SWAP #1 • DATE", metric="1X/MO",
                    title_km="Money Date ខែម្តង",
                    body_km="ផឹកកាហ្វេ & ពិភាក្សាច្បាស់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=HONEY_GOLD,
                    tag="SWAP #2 • POTS", metric="3",
                    title_km="ប្រព័ន្ធ ៣ កែវ",
                    body_km="អូន • បង • កែវរួម!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_GREEN,
                    tag="SWAP #3 • TEAM", metric="US",
                    title_km="ក្រុមតែមួយ",
                    body_km="ដោះស្រាយរួមគ្នា មិនបន្ទោស!",
                ),
            ],
        )

    if key == "yt_shared_dream":
        return PlannerScene(
            key=key,
            kicker="CHAPTER 06 • SHARED FUTURE",
            headline_km="ដើរទៅរកគោលដៅរួមគ្នា → កម្លាំងចិត្តទ្វេដង!",
            subtitle_km="លុយមិនមែនជាអ្វីគ្រប់យ៉ាងទេ តែផែនការលុយល្អ ជួយការពារមនុស្សដែលអ្នកស្រឡាញ់",
            accent_rgb=HONEY_GOLD,
            polaroid=PolaroidPanel("scene_07_shared_dream.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=HONEY_GOLD, caption_km="ក្តីសុបិនរួមគ្នា!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=TEAL_CALM,
                    tag="FREEDOM • សេរីភាព", metric="CALM",
                    title_km="គ្មានការសង្ស័យ៖",
                    bullets_km=[
                        "• តម្លាភាព 100%",
                        "• មានលុយផ្ទាល់ខ្លួនចាយសេរី",
                        "• គោរពគ្នាទៅវិញទៅមក!",
                    ],
                    bar_ratio=0.84,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=SAGE_GREEN,
                    tag="FUTURE • អនាគត", metric="READY",
                    title_km="ត្រៀមខ្លួនគ្រប់រដូវកាល៖",
                    bullets_km=[
                        "• មានមូលនិធិបន្ទាន់រួម",
                        "• ត្រៀមថ្ងៃរៀបការដោយស្ងប់",
                        "• កសាងផ្ទះ & ក្តីសុបិន!",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=HONEY_GOLD,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="LOVE",
                    title_km="ហ៊ាននិយាយរឿងលុយ ទើបដើរផ្លូវឆ្ងាយជាមួយគ្នាបាន!",
                ),
            ],
        )

    return PlannerScene(
        key="yt_outro_s3_ep25",
        kicker="EPISODE 25 SUMMARY & OUTRO",
        headline_km="សង្ខេបប្រព័ន្ធ ៣ កែវ — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 25",
        accent_rgb=SAGE_GREEN,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=SAGE_GREEN, caption_km="ជួបគ្នាភាគទី 26!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=HONEY_GOLD,
                tag="SYSTEM • 3 POTS", metric="1 • 2 • 3",
                title_km="ប្រព័ន្ធ ៣ កែវ",
                bullets_km=[
                    "១. កែវផ្ទាល់ខ្លួនរបស់អូន",
                    "២. កែវផ្ទាល់ខ្លួនរបស់បង",
                    "៣. កែវសន្សំរួមគ្នាដើម្បីអនាគត!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=SAGE_GREEN,
                tag="HABIT • DATE", metric="MONTHLY",
                title_km="Money Date ខែម្តង",
                bullets_km=[
                    "• ផឹកកាហ្វេ & ពិភាក្សាច្បាស់",
                    "• មិនស្តីបន្ទោសគ្នា",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=TEAL_CALM,
                tag="EPISODE 26 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៦៖ ឈប់គិតច្រើនពេក (Overthinking) — ក្បួន ២ ចំណុចឱ្យចិត្តស្ងប់!",
                body_km="Comment ប្រាប់៖ គូអ្នកបាននិយាយរឿងផែនការសន្សំហើយឬនៅ? Like & Subscribe!",
            ),
        ],
    )

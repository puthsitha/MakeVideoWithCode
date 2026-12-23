"""
Personal YouTube Season 3 — Topic 24 (Bubu & Dudu Edition):
9 Scene Definitions — «កុំខ្លាចសួរ កុំខ្លាចខុស — របៀបរៀនលឿនជាងគេនៅកន្លែងធ្វើការ»
"""

from __future__ import annotations

from engine_oat_periwinkle import (
    AMBER_NOTE,
    PERI_INDIGO,
    SAFE_X0,
    SAGE_GROW,
    TERRA_WARN,
    AskEarlyBarWidget,
    DeskScene,
    EditorialCard,
    FeedbackGrowthCurveWidget,
    PolaroidPanel,
    SmartQuestionMatrixWidget,
)


def build_topic24_scene(key: str) -> DeskScene:
    if key == "yt_cold_open_ask":
        return DeskScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 24",
            headline_km="ខ្មាសមិនហ៊ានសួរ → ធ្វើខុសធំជាងមុន?",
            subtitle_km="រៀនពីរបៀបសួរឲ្យឆ្លាត និងរីកចម្រើនលឿន 2x នៅកន្លែងធ្វើការ!",
            accent_rgb=TERRA_WARN,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=TERRA_WARN, caption_km="ខ្លាចខ្មាសគេ មិនហ៊ានសួរ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=TERRA_WARN,
                    tag="SILENT TRAP • ប៊ូប៊ូ", metric="SHY",
                    title_km="ខ្លាចគេថាខ្មាស!",
                    body_km="មិនហ៊ានសួររៀមច្បង ព្រោះខ្លាចគេគិតថាយើងមិនចេះ ឬរំខាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=AMBER_NOTE,
                    tag="REAL COST • ឌូឌូ", metric="3 HRS",
                    title_km="ខាតពេល & ខុសធំ!",
                    body_km="អង្គុយស្មានម្នាក់ឯង 3 ម៉ោង ចុងក្រោយក៏ខុសត្រូវកែ 2 ថ្ងៃ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=SAGE_GROW,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="2X FAST",
                    title_km="សួរ ៥ នាទី ប្រសើរជាងជាប់គាំង ៥ ម៉ោង!",
                    body_km="អ្នកដែលហ៊ានសួរដោយសុជីវធម៌ & រៀនពីកំហុស តែងតែរីកចម្រើនលឿនជាងគេទ្វេដង!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return DeskScene(
            key=key,
            kicker="CAREER & GROWTH • EP 24",
            headline_km="កុំខ្លាចសួរ កុំខ្លាចខុស៖ រៀនលឿន 2x!",
            subtitle_km="ក្បួន 15 នាទី • កត់ត្រាចម្លើយ • ទទួលស្គាល់ & កែសម្រួលភ្លាម",
            accent_rgb=PERI_INDIGO,
            polaroid=PolaroidPanel("scene_08_confident_pro.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=PERI_INDIGO, caption_km="ក្លាយជាអ្នកជំនាញ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=PERI_INDIGO,
                    tag="BUBU & DUDU • WORK SMART", metric="LEARN 2X",
                    title_km="កុំខ្មាសនឹងការមិនដឹងនៅថ្ងៃនេះ!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីវិធីសួរសំណួរឲ្យចំចំណុច និងប្រែកំហុសទៅជាគ្រូ!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=SAGE_GROW,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ក្រាហ្វតម្លៃនៃភាពស្ងៀម  •  ២. ខ្សែកោងរីកចម្រើន 6 ខែ  •  ៣. តារាងប្តូរទម្លាប់",
                ),
            ],
        )

    if key == "yt_ask_early_bars":
        return DeskScene(
            key=key,
            kicker="CHAPTER 01 • COST OF SILENCE",
            headline_km="សួរ 5 នាទី vs ស្មាន 3 ម៉ោង vs កែ 2 ថ្ងៃ!",
            subtitle_km="កំហុសធំនៅកន្លែងធ្វើការ ភាគច្រើនកើតពីការមិនហ៊ានសួរតាំងពីដំបូង",
            accent_rgb=TERRA_WARN,
            bar_widget=AskEarlyBarWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_03_costly_crash.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=TERRA_WARN, caption_km="ខុសធំ ត្រូវកែ 2 ថ្ងៃ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=SAGE_GROW,
                    tag="ASK EARLY", metric="5 MIN",
                    title_km="សួរចំចំណុចភ្លាម",
                    body_km="បានទិសដៅច្បាស់ មិនខាតពេល!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER_NOTE,
                    tag="GUESS ALONE", metric="3 HRS",
                    title_km="ស្មានធ្វើម្នាក់ឯង",
                    body_km="វិលវល់ ខាតកម្លាំង & ស្ត្រេស!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=TERRA_WARN,
                    tag="BIG REWORK", metric="2 DAYS",
                    title_km="កែឡើងវិញ 2 ថ្ងៃ!",
                    body_km="ប៉ះពាល់ក្រុម & ទំនុកចិត្ត!",
                ),
            ],
        )

    if key == "yt_pretend_trap":
        return DeskScene(
            key=key,
            kicker="CHAPTER 02 • THE NOD TRAP",
            headline_km="ហេតុអ្វីយើងចូលចិត្តងក់ក្បាលថា «យល់ហើយ»?",
            subtitle_km="ទម្លាប់លាក់ការមិនដឹង ធ្វើឲ្យការងារយឺត និងបាត់ឱកាសរៀនពិតប្រាកដ",
            accent_rgb=AMBER_NOTE,
            polaroid=PolaroidPanel("scene_01_pretend_know.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=AMBER_NOTE, caption_km="មាត់ថា «យល់ហើយៗ»!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=TERRA_WARN,
                    tag="TRAP #1 • EGO", metric="FAKE OK",
                    title_km="១. ងក់ក្បាលទាំងមិនទាន់យល់",
                    body_km="ខ្លាចគេថាខ្មាស ទើបញញឹមថា «យល់ហើយៗ» ទាំងក្នុងចិត្តវិលវល់!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=AMBER_NOTE,
                    tag="TRAP #2 • DELAY", metric="HIDDEN",
                    title_km="២. អង្គុយជាប់គាំងម្នាក់ឯង",
                    body_km="មិនហ៊ានប្រាប់រៀមច្បង ទុកបញ្ហាឲ្យរីកធំរហូតជិត Deadline!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=PERI_INDIGO,
                    tag="TRAP #3 • TRUST", metric="LOW",
                    title_km="៣. ធ្វើខុសដោយសារស្មាន",
                    body_km="បើសួរដំបូង គេជួយបានភ្លាម។ លាក់ទុកយូរ គេកាន់តែពិបាកទុកចិត្ត!",
                    bar_ratio=0.78,
                ),
            ],
        )

    if key == "yt_growth_curve":
        return DeskScene(
            key=key,
            kicker="CHAPTER 03 • 6-MONTH CURVE",
            headline_km="ខ្សែកោងរីកចម្រើន៖ លាក់សំណួរ vs សួរត្រង់ៗ!",
            subtitle_km="រាល់សំណួរឆ្លាតៗ និងកំហុសដែលបានកែ គឺជាជណ្តើរឡើងជំនាញ",
            accent_rgb=SAGE_GROW,
            curve_widget=FeedbackGrowthCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_07_fast_growth.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=SAGE_GROW, caption_km="រីកចម្រើនលឿន 2x!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=TERRA_WARN,
                    tag="STUCK", metric="SLOW",
                    title_km="លាក់សំណួរ រៀនយឺត",
                    body_km="៦ ខែក្រោយ នៅតែធ្វើខុសដដែល!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=SAGE_GROW,
                    tag="ASK & LOG", metric="2X",
                    title_km="សួរ & កត់ត្រាទុក",
                    body_km="ដឹងលឿន ធ្វើត្រូវ ជឿជាក់ខ្ពស់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=PERI_INDIGO,
                    tag="RESULT", metric="PRO",
                    title_km="ក្លាយជាអ្នកជំនាញ",
                    body_km="ក្រុមទុកចិត្ត & ឱកាសឡើងតំណែង!",
                ),
            ],
        )

    if key == "yt_15min_rule":
        return DeskScene(
            key=key,
            kicker="CHAPTER 04 • SMART FORMULA",
            headline_km="ក្បួន 15 នាទី៖ សួរយ៉ាងម៉េចឲ្យគេចង់ជួយ?",
            subtitle_km="បង្ហាញថាអ្នកបានសាកគិតមុនសិន រួចសួរឲ្យខ្លី & ចំចំណុច",
            accent_rgb=PERI_INDIGO,
            polaroid=PolaroidPanel("scene_04_ask_smart.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=PERI_INDIGO, caption_km="សួរឲ្យចំចំណុច!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=AMBER_NOTE,
                    tag="STEP A • TRY FIRST", metric="15 MIN",
                    title_km="សាកគិតខ្លួនឯង ១៥ នាទី៖",
                    bullets_km=[
                        "• សាករកចម្លើយសិន កុំសួរភ្លាមៗ",
                        "• កត់អ្វីដែលអ្នកបានសាករួច",
                        "• សង្ខេបបញ្ហាឲ្យខ្លី & ច្បាស់!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=PERI_INDIGO,
                    tag="STEP B • ASK CLEAR", metric="SPECIFIC",
                    title_km="ប្រយោគគំរូ៖",
                    bullets_km=[
                        "• «ខ្ញុំបានសាកវិធី A ហើយតែជាប់...»",
                        "• «តើខ្ញុំគួរជ្រើស A ឬ B?»",
                        "• រៀមច្បងឆ្លើយបានក្នុង 1 នាទី!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=SAGE_GROW,
                    tag="BONUS • WRITE DOWN", metric="ONCE",
                    title_km="កត់ត្រាចម្លើយទុក → កុំសួរសំណួរដដែលជាលើកទីពីរ!",
                    body_km="អ្នកជំនាញមិនមែនជាមនុស្សមិនដែលសួរទេ តែជាមនុស្សដែលសួរម្តង ហើយចាំរហូត!",
                ),
            ],
        )

    if key == "yt_smart_matrix":
        return DeskScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់នៅកន្លែងធ្វើការ ៣ ចំណុច!",
            subtitle_km="ចាប់ផ្តើមអនុវត្តថ្ងៃស្អែកភ្លាម — មេ និងរៀមច្បងនឹងពេញចិត្តអ្នក",
            accent_rgb=SAGE_GROW,
            matrix_widget=SmartQuestionMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_05_write_down.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=SAGE_GROW, caption_km="កត់ត្រាចម្លើយទុក!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=TERRA_WARN,
                    tag="SWAP #1 • ASK", metric="15M",
                    title_km="គិត 15m រួចសួរ",
                    body_km="កុំងក់ក្បាលទាំងមិនយល់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER_NOTE,
                    tag="SWAP #2 • LOG", metric="NOTE",
                    title_km="កត់ត្រាទុកភ្លាម",
                    body_km="កុំសួរសំណួរដដែល ២ ដង!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_GROW,
                    tag="SWAP #3 • OWN", metric="FIX",
                    title_km="ទទួលស្គាល់កំហុស",
                    body_km="កែភ្លាម រៀនបានលឿន!",
                ),
            ],
        )

    if key == "yt_mistake_brick":
        return DeskScene(
            key=key,
            kicker="CHAPTER 06 • MISTAKES AS BRICKS",
            headline_km="កំហុសថ្ងៃនេះ = គ្រូបង្រៀនល្អបំផុតថ្ងៃស្អែក!",
            subtitle_km="អ្នកដែលរីកចម្រើនលឿនបំផុត មិនមែនអ្នកមិនដែលខុសទេ តែជាអ្នកហ៊ានកែលឿន",
            accent_rgb=PERI_INDIGO,
            polaroid=PolaroidPanel("scene_06_mistake_brick.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=PERI_INDIGO, caption_km="កំហុសជាជណ្តើរ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=TERRA_WARN,
                    tag="STEP 1 • OWN IT", metric="FAST",
                    title_km="ទទួលស្គាល់ភ្លាម៖",
                    bullets_km=[
                        "• កុំរត់គេច ឬបន្ទោសគេ",
                        "• ប្រាប់មេ & ក្រុមឲ្យលឿន",
                        "• រកដំណោះស្រាយភ្លាម!",
                    ],
                    bar_ratio=0.80,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=SAGE_GROW,
                    tag="STEP 2 • LEARN", metric="BRICK",
                    title_km="រៀនពីមូលហេតុ៖",
                    bullets_km=[
                        "• កត់មូលហេតុដែលខុស",
                        "• បង្កើត checklist ការពារ",
                        "• កុំខុសរឿងដដែលទៀត!",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=PERI_INDIGO,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="GROW",
                    title_km="កុំខ្មាសនឹងការមិនដឹងនៅថ្ងៃនេះ — វាជាជំហានទី ១ នៃអ្នកជំនាញ!",
                ),
            ],
        )

    return DeskScene(
        key="yt_outro_s3_ep24",
        kicker="EPISODE 24 SUMMARY & OUTRO",
        headline_km="សង្ខេបក្បួនរៀនលឿន 2x — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 24",
        accent_rgb=SAGE_GROW,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=SAGE_GROW, caption_km="ជួបគ្នាភាគទី 25!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=PERI_INDIGO,
                tag="STEPS 1 – 2 • ASK", metric="1 • 2",
                title_km="២ ជំហានសួរឲ្យឆ្លាត",
                bullets_km=[
                    "១. គិត 15 នាទី រួចសួរចំចំណុច",
                    "២. កត់ត្រាចម្លើយទុកភ្លាម",
                    "→ កុំសួរសំណួរដដែល 2 ដង!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=SAGE_GROW,
                tag="STEP 3 • MISTAKES", metric="3",
                title_km="១ ជំហានរៀនពីកំហុស",
                bullets_km=[
                    "៣. ទទួលស្គាល់ & ជួសជុលភ្លាម",
                    "→ សួរ 5m > ស្មានខុស 2 ថ្ងៃ!",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=AMBER_NOTE,
                tag="EPISODE 25 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៥៖ គូស្នេហ៍និយាយរឿងលុយ មិនមែនអត់មនោសញ្ចេតនាទេ!",
                body_km="Comment ប្រាប់៖ អ្នកធ្លាប់ខ្មាសមិនហ៊ានសួរនៅកន្លែងធ្វើការទេ? Like & Subscribe!",
            ),
        ],
    )

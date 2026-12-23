"""
Personal YouTube Season 3 — Topic 27 (Bubu & Dudu Edition):
9 Scene Definitions — «ទម្លាប់ «ធ្វើលើស ១០%» ដែលធ្វើឱ្យមេ និងភ្ញៀវចាំអ្នក»
"""

from __future__ import annotations

from engine_caramel_craft import (
    CARAMEL_MAIN,
    EMERALD_TRUST,
    RUST_WARN,
    SAFE_X0,
    SLATE_PRO,
    CraftHabitMatrixWidget,
    CraftScene,
    EditorialCard,
    Extra10BarWidget,
    PolaroidPanel,
    TrustCompoundCurveWidget,
)


def build_topic27_scene(key: str) -> CraftScene:
    if key == "yt_cold_open_10pct":
        return CraftScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 27",
            headline_km="ធ្វើការត្រឹមរួចដៃ vs ធ្វើលើស ១០%!",
            subtitle_km="មនុស្សភាគច្រើនធ្វើបានដូចគ្នា — តែ 10% តូចៗនេះទើបមេ និងភ្ញៀវចាំឈ្មោះអ្នក!",
            accent_rgb=CARAMEL_MAIN,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=CARAMEL_MAIN, caption_km="10% ធ្វើឲ្យគេចាំឈ្មោះ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=RUST_WARN,
                    tag="BARE MINIMUM • ប៊ូប៊ូ", metric="100%",
                    title_km="ធ្វើត្រឹមរួចដៃ!",
                    body_km="ធ្វើតាមបញ្ជា ផ្ញើឯកសារស្ងៀមៗ មិនពិនិត្យឡើងវិញ — អ្នកណាក៏ជំនួសបាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=SLATE_PRO,
                    tag="FORGOTTEN • ឌូឌូ", metric="BLUR",
                    title_km="ឈ្មោះមិនលោតឡើង!",
                    body_km="ពេលរើសអ្នកដឹកនាំ ឬភ្ញៀវណែនាំការងារបន្ត ឈ្មោះអ្នកមិនត្រូវបានគេនឹកឃើញ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=EMERALD_TRUST,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="110%",
                    title_km="ដាក់ចិត្តលម្អិត +១០% រាល់ថ្ងៃ → ឱកាសស្វែងរកអ្នកមុនគេ!",
                    body_km="មិនមែនថែមម៉ោងដល់យប់ជ្រៅទេ តែជាការដាក់ចិត្តលើចំណុចតូចៗដែលអ្នកដទៃមើលរំលង!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return CraftScene(
            key=key,
            kicker="CAREER & CRAFT • EP 27",
            headline_km="ទម្លាប់ «ធ្វើលើស ១០%» ឲ្យមេ និងភ្ញៀវចាំអ្នក!",
            subtitle_km="ពិនិត្យ & សង្ខេប 3 បន្ទាត់ • នាំជម្រើសដោះស្រាយ • កសាងទំនុកចិត្ត",
            accent_rgb=SLATE_PRO,
            polaroid=PolaroidPanel("scene_08_opportunities_knock.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=SLATE_PRO, caption_km="ឱកាសរត់មករកអ្នក!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=CARAMEL_MAIN,
                    tag="BUBU & DUDU • STAND OUT", metric="+10%",
                    title_km="គុណភាពតូចៗ ប្រមូលផ្តុំជាកេរ្តិ៍ឈ្មោះធំ!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីរបៀបធ្វើឲ្យលេចធ្លោដោយមិនបាច់ធ្វើការលើសម៉ោង!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=EMERALD_TRUST,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ភាពខុសគ្នា 100% vs 110%  •  ២. ក្រាហ្វទំនុកចិត្ត 12 ខែ  •  ៣. តារាង +10%",
                ),
            ],
        )

    if key == "yt_extra_10_bars":
        return CraftScene(
            key=key,
            kicker="CHAPTER 01 • THE +10% SECRET",
            headline_km="អាថ៌កំបាំង «ធ្វើលើស ១០%» ដោយមិនថែមម៉ោង!",
            subtitle_km="អ្នកដទៃធ្វើត្រឹមចប់ — អ្នកដាក់ចិត្តលម្អិត ១០% ដែលគេមើលឃើញភ្លាម",
            accent_rgb=CARAMEL_MAIN,
            bar_widget=Extra10BarWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_plus_ten_secret.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=CARAMEL_MAIN, caption_km="ដាក់ចិត្ត +10%!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=RUST_WARN,
                    tag="100% ONLY", metric="SAME",
                    title_km="ត្រឹមរួចដៃ",
                    body_km="ដូចគេគ្រប់គ្នា ងាយជំនួស!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=CARAMEL_MAIN,
                    tag="+10% CARE", metric="110%",
                    title_km="លម្អិតតូចៗ",
                    body_km="ពិនិត្យ & សង្ខេបឲ្យងាយអាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=EMERALD_TRUST,
                    tag="RESULT", metric="REMEMBER",
                    title_km="ឱកាសរត់មករក",
                    body_km="មេ & ភ្ញៀវចាំឈ្មោះអ្នកមុន!",
                ),
            ],
        )

    if key == "yt_sea_of_same":
        return CraftScene(
            key=key,
            kicker="CHAPTER 02 • SEA OF SAME",
            headline_km="ហេតុអ្វីធ្វើការត្រឹមល្អធម្មតា មិនគ្រប់គ្រាន់?",
            subtitle_km="ពេលគ្រប់គ្នាធ្វើបានកម្រិតដូចគ្នា ការងារក្លាយជាការប្រកួតតម្លៃ មិនមែនគុណភាព",
            accent_rgb=RUST_WARN,
            polaroid=PolaroidPanel("scene_02_sea_of_same.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=RUST_WARN, caption_km="ដូចគ្នាទាំងអស់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=RUST_WARN,
                    tag="RISK #1 • COPY", metric="SAME",
                    title_km="១. ធ្វើត្រឹមតាមបញ្ជា",
                    body_km="គ្មានការគិតបន្ថែម គ្មានការសង្ខេប — ផ្ញើរួចហើយចប់!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=CARAMEL_MAIN,
                    tag="RISK #2 • REPLACE", metric="EASY",
                    title_km="២. អ្នកណាក៏ជំនួសបាន",
                    body_km="បើគ្មានចំណុចលេចធ្លោ ក្រុមហ៊ុនមិនឃើញតម្លៃពិសេសរបស់អ្នកទេ!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=SLATE_PRO,
                    tag="RISK #3 • MISSED", metric="LOST",
                    title_km="៣. បាត់ឱកាសដឹកនាំ & ណែនាំបន្ត",
                    body_km="ឱកាសធំតែងតែហៅឈ្មោះមនុស្សដែលគេជឿជាក់បំផុតមុនគេ!",
                    bar_ratio=0.78,
                ),
            ],
        )

    if key == "yt_trust_curve":
        return CraftScene(
            key=key,
            kicker="CHAPTER 03 • COMPOUND TRUST",
            headline_km="ក្រាហ្វទំនុកចិត្ត ១២ ខែ៖ 100% vs 110%!",
            subtitle_km="ភាពល្អិតល្អន់តូចៗរាល់ថ្ងៃ កើនឡើងជាកេរ្តិ៍ឈ្មោះដែលមិនអាចទិញបាន",
            accent_rgb=EMERALD_TRUST,
            curve_widget=TrustCompoundCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_07_trust_compound.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=EMERALD_TRUST, caption_km="ទំនុកចិត្តកើនទ្វេ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=RUST_WARN,
                    tag="FLAT LINE", metric="100%",
                    title_km="នៅដដែល 12 ខែ",
                    body_km="គ្មានអ្នកណានឹកឃើញឈ្មោះ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=EMERALD_TRUST,
                    tag="COMPOUND", metric="110%",
                    title_km="កេរ្តិ៍ឈ្មោះល្អឡើង",
                    body_km="មេ & ភ្ញៀវទុកចិត្តពេញទំហឹង!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=CARAMEL_MAIN,
                    tag="PAYOFF", metric="MAGNET",
                    title_km="ឱកាសមករកអ្នក",
                    body_km="មិនបាច់រត់ដេញតាមទៀត!",
                ),
            ],
        )

    if key == "yt_clean_detail":
        return CraftScene(
            key=key,
            kicker="CHAPTER 04 • CLEAN DETAILS",
            headline_km="ឧទាហរណ៍ជាក់ស្តែង៖ 3 ចំណុច +10% ងាយធ្វើភ្លាម!",
            subtitle_km="ចំណាយពេលថែមតែ ៣ នាទី — តែលទ្ធផលខុសគ្នាដូចមេឃ និងដី",
            accent_rgb=SLATE_PRO,
            polaroid=PolaroidPanel("scene_05_clean_detail.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=SLATE_PRO, caption_km="ពិនិត្យលម្អិត 3 នាទី!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=SLATE_PRO,
                    tag="DETAIL #1 • CHECK", metric="0 ERR",
                    title_km="ពិនិត្យមុនផ្ញើ៖",
                    bullets_km=[
                        "• ពិនិត្យអក្ខរាវិរុទ្ធ & លេខ",
                        "• រៀបចំ format ឲ្យស្អាតភ្នែក",
                        "• ភ្ជាប់ file ឲ្យត្រូវឈ្មោះ!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=CARAMEL_MAIN,
                    tag="DETAIL #2 • SUMMARY", metric="3 LINES",
                    title_km="សង្ខេប ៣ បន្ទាត់៖",
                    bullets_km=[
                        "• សង្ខេបចំណុចសំខាន់ឲ្យមេ",
                        "• ងាយអានក្នុង ១០ វិនាទី",
                        "• បញ្ជូនមុនម៉ោងកំណត់បន្តិច!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=EMERALD_TRUST,
                    tag="BONUS • SOLUTION", metric="2–3 OPT",
                    title_km="ពេលមានបញ្ហា រាយការណ៍ជាមួយជម្រើសដោះស្រាយ ២–៣ រួចរាល់!",
                    body_km="មេស្រឡាញ់បំផុតគឺបុគ្គលិកដែលមិននាំតែបញ្ហាទៅទទេ តែនាំដំណោះស្រាយទៅជាមួយ!",
                ),
            ],
        )

    if key == "yt_craft_matrix":
        return CraftScene(
            key=key,
            kicker="CHAPTER 05 • HABIT MATRIX",
            headline_km="តារាងប្តូរទម្លាប់ +10% នៅកន្លែងធ្វើការ!",
            subtitle_km="ចាប់ផ្តើមអនុវត្តចាប់ពីថ្ងៃស្អែក — មេ & ភ្ញៀវនឹងសរសើរអ្នកភ្លាម",
            accent_rgb=EMERALD_TRUST,
            matrix_widget=CraftHabitMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_06_follow_through.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=EMERALD_TRUST, caption_km="នាំដំណោះស្រាយទៅ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=RUST_WARN,
                    tag="SWAP #1 • POLISH", metric="3 MIN",
                    title_km="ពិនិត្យ & សង្ខេប",
                    body_km="កុំផ្ញើឯកសារស្ងៀមៗ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=CARAMEL_MAIN,
                    tag="SWAP #2 • SOLVE", metric="OPTIONS",
                    title_km="ជម្រើសដោះស្រាយ",
                    body_km="កុំយកតែបញ្ហាទៅទទេ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=EMERALD_TRUST,
                    tag="SWAP #3 • TIMING", metric="EARLY",
                    title_km="រាយការណ៍មុនម៉ោង",
                    body_km="បង្កើតភាពជឿជាក់ 100%!",
                ),
            ],
        )

    if key == "yt_stand_out":
        return CraftScene(
            key=key,
            kicker="CHAPTER 06 • STAND OUT",
            headline_km="លេចធ្លោដោយគុណភាព → ឱកាសស្វែងរកអ្នកមុនគេ!",
            subtitle_km="ភាពជោគជ័យមិនមែនកើតពីរឿងធំមួយថ្ងៃទេ តែពី +10% តូចៗរាល់ថ្ងៃ",
            accent_rgb=CARAMEL_MAIN,
            polaroid=PolaroidPanel("scene_03_forgotten_crowd.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=SLATE_PRO, caption_km="កុំបាត់ក្នុងហ្វូងមនុស្ស!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=SLATE_PRO,
                    tag="REPUTATION • កេរ្តិ៍ឈ្មោះ", metric="TRUST",
                    title_km="ទំនុកចិត្តខ្ពស់៖",
                    bullets_km=[
                        "• មេមិនបារម្ភពេលដាក់ការងារ",
                        "• ភ្ញៀវចងចាំ & ណែនាំបន្ត",
                        "• មិនអាចទិញបានដោយលុយ!",
                    ],
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=EMERALD_TRUST,
                    tag="OPPORTUNITY • ឱកាស", metric="FIRST",
                    title_km="ឱកាសរត់មករក៖",
                    bullets_km=[
                        "• ឈ្មោះអ្នកលោតឡើងមុនគេ",
                        "• ឱកាសឡើងតំណែង & ប្រាក់ខែ",
                        "• មានជម្រើសល្អៗក្នុងជីវិត!",
                    ],
                    bar_ratio=0.94,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=CARAMEL_MAIN,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="+10%",
                    title_km="ដាក់ចិត្តធ្វើលើស ១០% រាល់ថ្ងៃ — កុំបាត់ក្នុងហ្វូងមនុស្ស!",
                ),
            ],
        )

    return CraftScene(
        key="yt_outro_s3_ep27",
        kicker="EPISODE 27 SUMMARY & OUTRO",
        headline_km="សង្ខេបទម្លាប់ +10% — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 27",
        accent_rgb=EMERALD_TRUST,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=EMERALD_TRUST, caption_km="ជួបគ្នាភាគទី 28!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=SLATE_PRO,
                tag="DETAILS • 1–2", metric="1 • 2",
                title_km="ពិនិត្យ & សង្ខេប",
                bullets_km=[
                    "១. ពិនិត្យមុនផ្ញើជានិច្ច",
                    "២. សង្ខេប 3 បន្ទាត់ងាយអាន",
                    "→ មេឃើញគុណភាពភ្លាម!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=EMERALD_TRUST,
                tag="MINDSET • 3", metric="3",
                title_km="នាំដំណោះស្រាយ",
                bullets_km=[
                    "៣. ជម្រើស 2–3 ពេលមានបញ្ហា",
                    "→ កេរ្តិ៍ឈ្មោះកើនឡើង 12 ខែ",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=CARAMEL_MAIN,
                tag="EPISODE 28 NEXT • SUBSCRIBE", metric="COMMENT",
                title_km="ភាគទី ២៨៖ ស្តាប់ដើម្បីយល់ មិនមែនស្តាប់ដើម្បីតប!",
                body_km="Comment ប្រាប់៖ អ្នកមានទម្លាប់ +10% អ្វីខ្លះនៅកន្លែងធ្វើការ? Like & Subscribe!",
            ),
        ],
    )

"""
Personal YouTube Season 3 — Topic 29 (Bubu & Dudu Edition):
9 Scene Definitions — «ទិញ «ទ្រព្យ» ឬទិញ «បន្ទុក»? សំណួរ ១ មុនចាយលុយធំ»
"""

from __future__ import annotations

from engine_olive_vault import (
    BULLION_GOLD,
    CRIMSON_DRAIN,
    FOREST_ASSET,
    OLIVE_SLATE,
    SAFE_X0,
    AssetVsLiabilityScaleWidget,
    EditorialCard,
    PolaroidPanel,
    PurchaseFilterMatrixWidget,
    VaultScene,
    WealthGapCurveWidget,
)


def build_topic29_scene(key: str) -> VaultScene:
    if key == "yt_cold_open_asset":
        return VaultScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 • EP 29",
            headline_km="មុនចាយលុយធំ៖ វាជា «ទ្រព្យ» ឬ «បន្ទុក»?",
            subtitle_km="សំណួរ ១ ងាយៗនេះ អាចសន្សំលុយ & ការពារសេរីភាពអ្នកពេញមួយជីវិត!",
            accent_rgb=BULLION_GOLD,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=BULLION_GOLD, caption_km="ទ្រព្យ ឬបន្ទុក?"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=CRIMSON_DRAIN,
                    tag="LIABILITY • បន្ទុក", metric="-DRAIN",
                    title_km="ដកលុយចេញរាល់ខែ!",
                    body_km="ទិញរបស់ហ៊ឺហា ថយតម្លៃរាល់ខែ ថែមអស់លុយថែទាំទៀត!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=FOREST_ASSET,
                    tag="ASSET • ទ្រព្យ", metric="+INCOME",
                    title_km="ដាក់លុយចូលហោប៉ៅ!",
                    body_km="ជំនាញ ឧបករណ៍ធ្វើការ ឬការវិនិយោគដែលបង្កើតផលចំណេញ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=BULLION_GOLD,
                    tag="CORE TRUTH • មេរៀនស្នូល", metric="ORDER",
                    title_km="ប្រមូល «ទ្រព្យ» មុន — ទិញ «បន្ទុក» ក្រោយ!",
                    body_km="ពេលទ្រព្យច្រើនជាងបន្ទុក លុយនឹងចាប់ផ្តើមធ្វើការជំនួសអ្នក!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return VaultScene(
            key=key,
            kicker="PERSONAL FINANCE • EP 29",
            headline_km="ទិញ «ទ្រព្យ» ឬ «បន្ទុក»? សំណួរ ១ មុនចាយធំ!",
            subtitle_km="និយមន័យងាយចាំ • ក្រាហ្វ 10 ឆ្នាំ • តារាងពិនិត្យមុនទិញ",
            accent_rgb=FOREST_ASSET,
            polaroid=PolaroidPanel("scene_08_compound_wealth.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=FOREST_ASSET, caption_km="លុយធ្វើការជំនួសអ្នក!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=FOREST_ASSET,
                    tag="BUBU & DUDU • SMART MONEY", metric="FREEDOM",
                    title_km="ចង់បានរបស់ល្អៗមិនខុសទេ — តែរៀបលំដាប់ឲ្យត្រូវ!",
                    body_km="រៀនពីប៊ូប៊ូ និងឌូឌូ ពីវិធីឲ្យចំណេញពីទ្រព្យ ជាអ្នកចេញថ្លៃរបស់ដែលអ្នកស្រឡាញ់!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=BULLION_GOLD,
                    tag="WHAT YOU WILL LEARN", metric="3 TOOLS",
                    title_km="ឧបករណ៍ទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. ជញ្ជីងទ្រព្យ vs បន្ទុក  •  ២. ក្រាហ្វ 10 ឆ្នាំ  •  ៣. តារាងពិនិត្យមុនទិញ",
                ),
            ],
        )

    if key == "yt_asset_scale":
        return VaultScene(
            key=key,
            kicker="CHAPTER 01 • THE 1 QUESTION",
            headline_km="និយមន័យងាយចាំ៖ ទ្រព្យ vs បន្ទុក!",
            subtitle_km="សួរតែ ១ សំណួរមុនចាយលុយធំ៖ តើវាដាក់លុយចូល ឬដកលុយចេញពីហោប៉ៅ?",
            accent_rgb=FOREST_ASSET,
            scale_widget=AssetVsLiabilityScaleWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_05_one_question.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=BULLION_GOLD, caption_km="សំណួរ ១ មុនទិញ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=FOREST_ASSET,
                    tag="ASSET • ទ្រព្យ", metric="+IN",
                    title_km="ដាក់លុយចូលហោប៉ៅ",
                    body_km="បង្កើតចំណូល & តម្លៃកើន!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=CRIMSON_DRAIN,
                    tag="LIABILITY • បន្ទុក", metric="-OUT",
                    title_km="ដកលុយចេញរាល់ខែ",
                    body_km="ថយតម្លៃ & អស់ថ្លៃថែទាំ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=BULLION_GOLD,
                    tag="SMART ORDER", metric="WIN",
                    title_km="ទ្រព្យ → ចេញថ្លៃបន្ទុក",
                    body_km="សុខចិត្ត & សេរីភាព!",
                ),
            ],
        )

    if key == "yt_shiny_trap":
        return VaultScene(
            key=key,
            kicker="CHAPTER 02 • SHINY BUY TRAP",
            headline_km="ហេតុអ្វីរបស់ហ៊ឺហា ក្លាយជាទម្ងន់ធ្ងន់?",
            subtitle_km="សន្សំបានលុយមួយកញ្ចប់ ប្រញាប់ទិញរបស់ថយតម្លៃ ដោយគិតថាជាទ្រព្យសម្បត្តិ",
            accent_rgb=CRIMSON_DRAIN,
            polaroid=PolaroidPanel("scene_01_shiny_buy.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=CRIMSON_DRAIN, caption_km="របស់ហ៊ឺហា ថយតម្លៃ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 1086, 182, focus_slot=0, accent_rgb=CRIMSON_DRAIN,
                    tag="TRAP #1 • SHINY", metric="LUXURY",
                    title_km="១. ទិញម៉ូតូទំនើប ឬគ្រឿងអលង្ការថ្លៃ",
                    body_km="គិតថាជាទ្រព្យសម្បត្តិ តែពេលលក់វិញខាតពាក់កណ្តាល!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 504, 1086, 182, focus_slot=1, accent_rgb=BULLION_GOLD,
                    tag="TRAP #2 • UPKEEP", metric="MONTHLY",
                    title_km="២. អស់លុយថែទាំ & សេវាប្រចាំខែ",
                    body_km="តម្លៃធ្លាក់ចុះរាល់ខែ ថែមទាំងត្រូវបង់ថ្លៃថែទាំមិនចេះចប់!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 716, 1086, 194, focus_slot=2, accent_rgb=OLIVE_SLATE,
                    tag="TRAP #3 • LOOP", metric="10 YRS",
                    title_km="៣. រត់តាមលុយដប់ឆ្នាំមិនឈប់!",
                    body_km="បើប្រាក់ខែចូលមកតែទិញបន្ទុក អ្នកនឹងធ្វើការរហូតមិនមានសេរីភាព!",
                    bar_ratio=0.80,
                ),
            ],
        )

    if key == "yt_wealth_curve":
        return VaultScene(
            key=key,
            kicker="CHAPTER 03 • 10-YEAR CURVE",
            headline_km="ក្រាហ្វទ្រព្យ ១០ ឆ្នាំ៖ បន្ទុក vs ទ្រព្យ!",
            subtitle_km="ការសម្រេចចិត្តមុនទិញតែមួយដង បង្កើតគម្លាតជីវិតធំធេងក្នុង ១០ ឆ្នាំ",
            accent_rgb=FOREST_ASSET,
            curve_widget=WealthGapCurveWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_drain_trap.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=CRIMSON_DRAIN, caption_km="លុយហូរចេញមិនឈប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=CRIMSON_DRAIN,
                    tag="DRAIN", metric="FLAT",
                    title_km="រត់តាមលុយ 10 ឆ្នាំ",
                    body_km="ហត់នឿយ & គ្មានទ្រព្យសល់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=FOREST_ASSET,
                    tag="COMPOUND", metric="UP",
                    title_km="ប្រមូលទ្រព្យមុន",
                    body_km="លុយធ្វើការជំនួសអ្នក!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=BULLION_GOLD,
                    tag="FREEDOM", metric="LIFE",
                    title_km="ជីវិតមានសេរីភាព",
                    body_km="ជ្រើសរើសបានដោយស្ងប់ចិត្ត!",
                ),
            ],
        )

    if key == "yt_smart_assets":
        return VaultScene(
            key=key,
            kicker="CHAPTER 04 • SMART ASSETS",
            headline_km="ឧទាហរណ៍ «ទ្រព្យ» ៣ ប្រភេទដែលអ្នកចាប់ផ្តើមបាន!",
            subtitle_km="មិនចាំបាច់មានលុយរាប់ម៉ឺនដុល្លារទេ — ចាប់ផ្តើមពីទ្រព្យតូចៗថ្ងៃនេះ",
            accent_rgb=OLIVE_SLATE,
            polaroid=PolaroidPanel("scene_06_smart_asset.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=FOREST_ASSET, caption_km="ទ្រព្យបង្កើតចំណូល!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=FOREST_ASSET,
                    tag="ASSET #1 • SKILL", metric="ROI++",
                    title_km="វគ្គសិក្សាបង្កើនជំនាញ៖",
                    bullets_km=[
                        "• រៀនជំនាញថ្មីដែលទីផ្សារត្រូវការ",
                        "• បង្កើនប្រាក់ខែ & ឱកាសការងារ",
                        "• គ្មានអ្នកណាដកយកបាន!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=OLIVE_SLATE,
                    tag="ASSET #2 • TOOL", metric="EARN",
                    title_km="ឧបករណ៍ធ្វើការរកចំណូល៖",
                    bullets_km=[
                        "• កុំព្យូទ័រសម្រាប់ធ្វើការ & freelance",
                        "• ឧបករណ៍បង្កើនផលិតភាព",
                        "• ចំណូល > ថ្លៃទិញ!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=BULLION_GOLD,
                    tag="ASSET #3 • INVEST", metric="GROW",
                    title_km="មូលនិធិវិនិយោគ & ប្រាក់សន្សំដែលបង្កើតផលចំណេញ!",
                    body_km="ដាក់លុយឲ្យធ្វើការជំនួសអ្នកបន្តិចម្តងៗ — ១០ ឆ្នាំក្រោយអ្នកនឹងអរគុណខ្លួនឯង!",
                ),
            ],
        )

    if key == "yt_filter_matrix":
        return VaultScene(
            key=key,
            kicker="CHAPTER 05 • PURCHASE FILTER",
            headline_km="តារាងប្តូរការចាយលុយធំ ៣ ចំណុច!",
            subtitle_km="ប្រមូលទ្រព្យសិន — ឲ្យចំណេញពីទ្រព្យចេញថ្លៃរបស់ដែលអ្នកស្រឡាញ់",
            accent_rgb=BULLION_GOLD,
            matrix_widget=PurchaseFilterMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_07_money_back.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=BULLION_GOLD, caption_km="ឲ្យទ្រព្យចេញថ្លៃ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=CRIMSON_DRAIN,
                    tag="SWAP #1 • SKILL", metric="LEARN",
                    title_km="ទិញជំនាញមុន",
                    body_km="កុំប្រញាប់ទិញរបស់ហ៊ឺហា!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=BULLION_GOLD,
                    tag="SWAP #2 • TOOL", metric="EARN",
                    title_km="ឧបករណ៍រកចំណូល",
                    body_km="ជៀសវាងថ្លៃថែទាំឥតប្រយោជន៍!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=FOREST_ASSET,
                    tag="SWAP #3 • PAY", metric="FREE",
                    title_km="ទ្រព្យចេញថ្លៃជំនួស",
                    body_km="ទិញអ្វីដែលស្រឡាញ់ដោយស្ងប់!",
                ),
            ],
        )

    if key == "yt_hidden_cost":
        return VaultScene(
            key=key,
            kicker="CHAPTER 06 • HIDDEN UPKEEP",
            headline_km="កុំភ្លេចមើល «ថ្លៃលាក់ខ្លួន» ក្រោយទិញរួច!",
            subtitle_km="របស់ខ្លះថ្លៃទិញតែម្តង តែថ្លៃថែទាំបឺតលុយអ្នករាប់ឆ្នាំ",
            accent_rgb=CRIMSON_DRAIN,
            polaroid=PolaroidPanel("scene_02_hidden_upkeep.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=CRIMSON_DRAIN, caption_km="ថ្លៃថែទាំលាក់ខ្លួន!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=CRIMSON_DRAIN,
                    tag="CHECK #1 • COST", metric="TOTAL",
                    title_km="គណនាថ្លៃសរុប៖",
                    bullets_km=[
                        "• ថ្លៃទិញដំបូង",
                        "• + ថ្លៃថែទាំ & ប្រេង/សេវា",
                        "• + តម្លៃធ្លាក់ចុះរាល់ឆ្នាំ!",
                    ],
                    bar_ratio=0.82,
                ),
                EditorialCard(
                    SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=FOREST_ASSET,
                    tag="CHECK #2 • RULE", metric="ASSET",
                    title_km="ចាំទុករហូត៖",
                    bullets_km=[
                        "• ទ្រព្យ = ដាក់លុយចូល",
                        "• បន្ទុក = ដកលុយចេញ",
                        "• សួរខ្លួនឯងមុនចុចបង់!",
                    ],
                    bar_ratio=0.94,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=BULLION_GOLD,
                    tag="TAKEAWAY • ប៊ូប៊ូ & ឌូឌូ", metric="GOLD",
                    title_km="ប្រមូលទ្រព្យមុន ទិញបន្ទុកក្រោយ — ជីវិតអ្នកនឹងមានសេរីភាព!",
                ),
            ],
        )

    return VaultScene(
        key="yt_outro_s3_ep29",
        kicker="EPISODE 29 SUMMARY & OUTRO",
        headline_km="សង្ខេបសំណួរ ១ មុនចាយលុយធំ — Pause & Screenshot!",
        subtitle_km="អរគុណដែលបានទស្សនា Bubu & Dudu Edition • Season 3 ភាគទី 29",
        accent_rgb=FOREST_ASSET,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=FOREST_ASSET, caption_km="ភាគបញ្ចប់ EP 30!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=FOREST_ASSET,
                tag="CHECK • 1 Q", metric="ASSET",
                title_km="ដាក់លុយចូល = ទ្រព្យ",
                bullets_km=[
                    "• ជំនាញ & វគ្គសិក្សា",
                    "• ឧបករណ៍រកចំណូល",
                    "• ការវិនិយោគល្អៗ!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 572, 292, 534, 326, focus_slot=1, accent_rgb=CRIMSON_DRAIN,
                tag="CHECK • ORDER", metric="LATER",
                title_km="ដកលុយចេញ = បន្ទុក",
                bullets_km=[
                    "• ទិញពេលទ្រព្យចេញថ្លៃឲ្យ",
                    "• ប្រមូលទ្រព្យមុន បន្ទុកក្រោយ",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 650, 1086, 260, focus_slot=2, accent_rgb=BULLION_GOLD,
                tag="SEASON 3 FINALE NEXT • EP 30", metric="FINALE",
                title_km="ភាគទី ៣០ (Finale)៖ ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ!",
                body_km="Comment ប្រាប់៖ របស់ធំបន្ទាប់អ្នក ជាទ្រព្យ ឬបន្ទុក? Like & Subscribe!",
            ),
        ],
    )

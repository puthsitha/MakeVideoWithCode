"""
Personal YouTube Season 1 — Topic 6: 9 Cool Alabaster-Silver & Architectural Slate-Mist Scenes
Topic: សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះ ជាប់បំណុលពេញខ្លួន?
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_stealth_wealth import (
    ALERT_CRIMSON,
    CHAMPAGNE_GOLD,
    FLASHY_MAGENTA,
    REAL_EMERALD,
    VAULT_NAVY,
    AssetVsLiabilitySwapWidget,
    EditorialCard,
    FlowArrow,
    IcebergNetWorthWidget,
    TenYearWealthDivergenceWidget,
    WealthDualStickman,
    WealthScene,
)


def build_topic6_scene(key: str) -> WealthScene:
    # ───────── SCENE 1: COLD OPEN — LOOKING RICH VS BEING RICH ILLUSION ─────────
    if key == "yt_cold_open_illusion":
        return WealthScene(
            key=key,
            kicker="STEALTH WEALTH • EPISODE 06",
            headline_km="ប្រើទូរស័ព្ទសេរីថ្មី ឡានទំនើប & នាឡិកាប្រ៊េន... តែគេងមិនលក់ចុងខែ?",
            subtitle_km="ភាពខុសគ្នាដ៏គួរឲ្យភ្ញាក់ផ្អើលរវាង «អ្នកមើលទៅមានខាងក្រៅ» និង «អ្នកមានទ្រព្យពិតប្រាកដ»",
            accent_rgb=FLASHY_MAGENTA,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=FLASHY_MAGENTA,
                    tag="OUTSIDE LOOK", metric="FLASHY GEAR",
                    title_km="ទូរស័ព្ទថ្មី • ប្រ៊េនថ្លៃ • ឡានស្អាត",
                    body_km="មើលពីចម្ងាយដូចសេដ្ឋីគ្រប់គ្រាន់ — អ្នកជុំវិញខ្លួននាំគ្នាសរសើរមិនដាច់ពីមាត់!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=ALERT_CRIMSON,
                    tag="BEHIND SCENES", metric="DEBT STRESS",
                    title_km="ក្រោយឆាក៖ បំណុលបង់រំលស់រាល់ខែ!",
                    body_km="ដល់ថ្ងៃបង់ប្រាក់ខែម្ដងៗ កាត់បំណុលអស់ស្ទើរគ្មានសល់ — ស្ត្រេសស្ងាត់ៗតែម្នាក់ឯង!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=REAL_EMERALD,
                    tag="CORE TRUTH • ការពិតនៃទ្រព្យពិត", metric="NET WORTH",
                    title_km="អ្នកមានពិតភាគច្រើន រស់នៅសាមញ្ញបំផុត!",
                    body_km="ព្រោះទ្រព្យពិតគឺលុយដែលអ្នកសល់ និងកំពុងបង្កើតចំណូល — មិនមែនលុយដែលអ្នកចាយអួតគេទេ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=ALERT_CRIMSON),
            ],
            stickmen=[
                WealthDualStickman(
                    name="តារា", x=290, foot_y=912, scale=1.04, role="dara",
                    default_pose="flex_phone",
                    poses_by_slot={0: "flex_phone", 1: "debt_sweat", 2: "point_right"},
                    facing=1,
                ),
                WealthDualStickman(
                    name="សុខា", x=1630, foot_y=912, scale=1.04, role="sokha",
                    default_pose="calm_sip",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "stealth_shield"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return WealthScene(
            key=key,
            kicker="SEASON 1 • EPISODE 6 • LOOKING RICH VS BEING RICH",
            headline_km="សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ! កសាងទ្រព្យស្ងាត់ៗ",
            subtitle_km="ហេតុអ្វីអ្នកប្រើរបស់ប្រ៊េនខ្លះជាប់បំណុលពេញខ្លួន និងរបៀបបង្កើតសេរីភាពហិរញ្ញវត្ថុពិត",
            accent_rgb=VAULT_NAVY,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=REAL_EMERALD,
                    tag="QUIET WEALTH OVER LOUD LOGOS", metric="REAL ASSETS",
                    title_km="មើលទៅមាន = ចំណាយលុយឲ្យគេឃើញ • មានពិត = រក្សាលុយឲ្យបង្កើតលុយ",
                    body_km="ឈប់ចាញ់អន្ទាក់ប្រៀបធៀបមុខមាត់ — ផ្តោតលើសុវត្ថិភាពហិរញ្ញវត្ថុ និងអនាគតគ្រួសាររយៈពេលវែង!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=CHAMPAGNE_GOLD,
                    tag="WHAT YOU WILL MASTER TODAY", metric="3 FRAMEWORKS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកនឹងទទួលបានក្នុងភាគទី ៦ នេះ",
                    body_km="១. ភ្នំទឹកកកទ្រព្យ & អន្ទាក់ ៣ យ៉ាង  •  ២. គណិតវិទ្យា ១០ ឆ្នាំ ($60,000+)  •  ៣. ទម្លាប់អ្នកមានស្ងាត់ៗ",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="តារា", x=1445, foot_y=912, scale=0.98, role="dara",
                    default_pose="flex_phone",
                    poses_by_slot={0: "point_left", 1: "stealth_shield"},
                    facing=-1,
                ),
                WealthDualStickman(
                    name="សុខា", x=1650, foot_y=912, scale=0.98, role="sokha",
                    default_pose="stealth_shield",
                    poses_by_slot={0: "stealth_shield", 1: "celebrate_freedom"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE NET WORTH ICEBERG ─────────
    if key == "yt_iceberg_networth":
        return WealthScene(
            key=key,
            kicker="CHAPTER 01 • THE WEALTH ICEBERG",
            headline_km="ភ្នំទឹកកកនៃទ្រព្យសម្បត្តិ៖ កុំជឿ ២០% លើផ្ទៃទឹក ត្រូវមើល ៨០% ក្រោមទឹក!",
            subtitle_km="សម្ភារៈទំនើបអាចបង្ហាញលើបណ្តាញសង្គមបាន — តែទ្រព្យពិតប្រាកដលាក់ខ្លួនក្នុងគណនីស្ងាត់ៗ",
            accent_rgb=VAULT_NAVY,
            iceberg_widget=IcebergNetWorthWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=FLASHY_MAGENTA,
                    tag="ABOVE WATER", metric="20% VISIBLE",
                    title_km="របស់ភ្លឺចែងចាំងលើផ្ទៃទឹក",
                    body_km="ទូរស័ព្ទសេរីចុងក្រោយ នាឡិកាប្រ៊េន និងរថយន្តទំនើប!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=ALERT_CRIMSON,
                    tag="HIDDEN DEBT", metric="-$15,000",
                    title_km="សម្បកក្រៅលាក់បំណុលធំក្រោមទឹក",
                    body_km="កម្ចី និងបង់រំលស់ច្រើនផ្លូវ ធ្វើឲ្យទ្រព្យសុទ្ធជាប់អវិជ្ជមាន!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=REAL_EMERALD,
                    tag="STEALTH ASSETS", metric="+$60,000+",
                    title_km="ទ្រព្យស្ងាត់ៗរបស់អ្នកមានពិត",
                    body_km="ប្រាក់បម្រុង ដីធ្លី ភាគហ៊ុន & ចំណូលអកម្មរឹងមាំ!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="សុខា", x=1650, foot_y=912, scale=0.95, role="sokha",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "stealth_shield"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — 3 STATUS SPENDING TRAPS IN CAMBODIA ─────────
    if key == "yt_three_status_traps":
        return WealthScene(
            key=key,
            kicker="CHAPTER 02 • 3 STATUS TRAPS",
            headline_km="អន្ទាក់សម្បកក្រៅទាំង ៣ ដែលធ្វើឲ្យមនុស្សធ្វើការហត់ តែនៅតែគ្មានសល់!",
            subtitle_km="ទម្លាប់ចាយវាយដើម្បីមុខមាត់ខាងក្រៅ ដែលបំផ្លាញសក្តានុពលកសាងទ្រព្យរបស់អ្នករាល់ខែ",
            accent_rgb=ALERT_CRIMSON,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=ALERT_CRIMSON,
                    tag="TRAP #1 • HIGH-INTEREST INSTALLMENTS", metric="LOSE 2X",
                    title_km="១. បង់រំលស់របស់ធ្លាក់តម្លៃ (ទូរស័ព្ទ / ឡាន) ដើម្បីឲ្យមើលទៅឡូយ",
                    body_km="ត្រូវបង់ការប្រាក់ខ្ពស់រាល់ខែ ខណៈតម្លៃសម្ភារៈនោះធ្លាក់ចុះជារៀងរាល់ថ្ងៃ!",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=FLASHY_MAGENTA,
                    tag="TRAP #2 • LIFESTYLE INFLATION", metric="ZERO SAVED",
                    title_km="២. ឡើងប្រាក់ខែភ្លាម ដំឡើងកម្រិតចាយភ្លាម → ចុងខែសល់ $0 ដដែល",
                    body_km="ប្រាក់ខែឡើងពី $500 ទៅ $1,000 តែចំណាយហាង ផ្ទះ & សម្ភារៈកើនតាម ២ ដង!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=VAULT_NAVY,
                    tag="TRAP #3 • IMPRESSING STRANGERS", metric="5-MIN CLAP",
                    title_km="៣. ចាយលុយញើសឈាមបង្អួតមនុស្សមិនស្គាល់មុខ ដែលភ្លេចក្នុង ៥ នាទី!",
                    body_km="សំឡេងសរសើរលើអនឡាញមិនអាចបង់ថ្លៃព្យាបាលជំងឺ ឬ ជួយគ្រួសារពេលអាសន្នបានឡើយ!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="តារា", x=1625, foot_y=912, scale=0.98, role="dara",
                    default_pose="debt_sweat",
                    poses_by_slot={0: "flex_phone", 1: "debt_sweat", 2: "explain_calm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE 10-YEAR NET WORTH DIVERGENCE ─────────
    if key == "yt_ten_year_divergence":
        return WealthScene(
            key=key,
            kicker="CHAPTER 03 • 10-YEAR MATH",
            headline_km="ប្រាក់ខែ $1,000/ខែ ដូចគ្នា — តែ ១០ ឆ្នាំក្រោយ ខុសគ្នាដល់ $60,000+!",
            subtitle_km="ការសម្រេចចិត្តតូចៗប្រចាំខែ បំបែកវាសនាហិរញ្ញវត្ថុមនុស្ស ២ នាក់ដាច់ស្រឡះពីគ្នា",
            accent_rgb=REAL_EMERALD,
            divergence_widget=TenYearWealthDivergenceWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=VAULT_NAVY,
                    tag="SAME START", metric="$1,000/MO",
                    title_km="ប្រាក់ខែ $1,000 ដូចគ្នាបេះបិទ",
                    body_km="ចំណូលស្មើគ្នា តែផ្នត់គំនិតចាយលុយដើរផ្លូវផ្ទុយគ្នា!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=FLASHY_MAGENTA,
                    tag="FLASHY PATH", metric="-$5K DEBT",
                    title_km="ចាយអួត ១០ ឆ្នាំ → សល់តែបំណុល",
                    body_km="សម្ភារៈប្រ៊េនក្លាយជារបស់ចាស់ហួសសម័យ ឯលុយសល់ស្មើសូន្យ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=REAL_EMERALD,
                    tag="QUIET PATH", metric="+$60,000+",
                    title_km="សន្សំ $350/ខែ → ក្លាយជា $60K+",
                    body_km="ការប្រាក់សមាស ១០ ឆ្នាំប្រែក្លាយទម្លាប់សាមញ្ញទៅជាទ្រព្យធំ!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="សុខា", x=1650, foot_y=912, scale=0.95, role="sokha",
                    default_pose="celebrate_freedom",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "celebrate_freedom"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — 4 QUIET TRAITS OF TRULY RICH PEOPLE ─────────
    if key == "yt_stealth_wealth_habits":
        return WealthScene(
            key=key,
            kicker="CHAPTER 04 • STEALTH WEALTH TRAITS",
            headline_km="ទម្លាប់ស្ងាត់ៗទាំង ៤ របស់អ្នកមានពិតប្រាកដ ដែលមិនចូលចិត្តអួត",
            subtitle_km="ហេតុអ្វីអ្នកមានទ្រព្យធំភាគច្រើនស្លៀកពាក់សាមញ្ញ តែគណនីធនាគាររឹងមាំ?",
            accent_rgb=CHAMPAGNE_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=CHAMPAGNE_GOLD,
                    tag="TRAITS #1 – #2 • ASSETS & QUALITY", metric="01 • 02",
                    title_km="១–២. ទ្រព្យបង្កើតលុយ & គុណភាពធន់",
                    body_km="• ទិញទ្រព្យផលិតចំណូលមុននឹងទិញរបស់ប្រើបង្អួតគេ\n• ជ្រើសរើសរបស់មានគុណភាពប្រើបានយូរ មិនដេញតាមឡូហ្គោ!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=REAL_EMERALD,
                    tag="TRAIT #3 • 6-MONTH SHIELD", metric="03",
                    title_km="៣. មូលនិធិបម្រុងបន្ទាន់ ៦ ខែពេញ",
                    body_km="• ត្រៀមលុយសាច់ទុកការពារការចំណាយគ្រួសារ ៦ ខែ\n• ទោះមានវិបត្តិ ឬ បាត់ចំណូលភ្លាម ក៏គេងលក់ស្រួល!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=VAULT_NAVY,
                    tag="TRAIT #4 • TIME & INNER PEACE", metric="04 • FREEDOM",
                    title_km="៤. ឲ្យតម្លៃពេលវេលា សុខភាព និងសន្តិភាពផ្លូវចិត្ត ជាងពាក្យសរសើរលើអនឡាញ!",
                    body_km="គាត់ប្រើលុយដើម្បីទិញពេលវេលាជួបជុំគ្រួសារ និងសេរីភាពផ្លូវចិត្ត — មិនមែនដើម្បីទិញក្រសែភ្នែកច្រណែនពីអ្នកដទៃទេ!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="សុខា", x=1625, foot_y=912, scale=0.98, role="sokha",
                    default_pose="stealth_shield",
                    poses_by_slot={0: "point_left", 1: "stealth_shield", 2: "calm_sip"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3 SWAPS FROM LOOKING RICH TO BEING RICH ─────────
    if key == "yt_asset_swap_matrix":
        return WealthScene(
            key=key,
            kicker="CHAPTER 05 • 3 PRACTICAL SWAPS",
            headline_km="ជំហានប្តូរខ្លួន ៣ យ៉ាង៖ ពី «សម្បកក្រៅអួតគេ» មកជា «អ្នកមានពិតប្រាកដ»",
            subtitle_km="ចាប់ផ្តើមអនុវត្តចាប់ពីប្រាក់ខែខែនេះ ដើម្បីផ្លាស់ប្តូរទិសដៅទ្រព្យសុទ្ធរបស់អ្នក",
            accent_rgb=REAL_EMERALD,
            swap_widget=AssetVsLiabilitySwapWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=FLASHY_MAGENTA,
                    tag="SWAP #1 • CASH RULE", metric="NO DEBT",
                    title_km="គ្មានលុយសុទ្ធ → កុំបង់រំលស់ហ៊ឺហា",
                    body_km="កុំបង់ការប្រាក់ខ្ពស់លើទូរស័ព្ទ ឬ របស់ប្រ៊េនធ្លាក់តម្លៃ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=CHAMPAGNE_GOLD,
                    tag="SWAP #2 • PAY FIRST", metric="AUTO SAVE",
                    title_km="បាញ់លុយសន្សំចូលកុងមុនគេ",
                    body_km="បើកប្រាក់ខែភ្លាម ទុក ២០–៣០% សម្រាប់ខ្លួនឯងមុនចាយ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=REAL_EMERALD,
                    tag="SWAP #3 • BUILD ASSETS", metric="COMPOUND",
                    title_km="សាងមូលនិធិ + ទ្រព្យបង្កើតចំណូល",
                    body_km="បង្វែរប្រាក់សន្សំឲ្យបង្កើតលុយជំនួសកម្លាំងញើសឈាម!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="តារា", x=1650, foot_y=912, scale=0.95, role="dara",
                    default_pose="stealth_shield",
                    poses_by_slot={0: "point_left", 1: "explain_calm", 2: "stealth_shield"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — THE REAL FREEDOM TEST ─────────
    if key == "yt_true_freedom_test":
        return WealthScene(
            key=key,
            kicker="CHAPTER 06 • THE TRUE WEALTH TEST",
            headline_km="តេស្តវាស់ភាពមានបានពិត៖ បើស្អែកឈប់ធ្វើការ រស់ស្ងប់ចិត្តបានប៉ុន្មានខែ?",
            subtitle_km="ទ្រព្យពិតមិនវាស់ដោយចំនួនលុយដែលអ្នកហ៊ានចាយថ្ងៃនេះទេ — តែវាស់ដោយរយៈពេលសេរីភាពរបស់អ្នក",
            accent_rgb=VAULT_NAVY,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=VAULT_NAVY,
                    tag="THE REAL METRIC • រង្វាស់ពិតប្រាកដ", metric="RUNWAY TEST",
                    title_km="សំណួរវាស់ទ្រព្យពិតរបស់បុគ្គលម្នាក់",
                    body_km="• មិនមែន៖ ថ្ងៃនេះកាន់ទូរស័ព្ទសេរីអ្វី ឬ ជិះឡានអ្វី?\n• តែគឺ៖ បើឈប់ធ្វើការស្អែក គ្រួសាររស់បានប៉ុន្មានខែ?\n• រយៈពេលរស់បានដោយស្ងប់ចិត្ត = ទ្រព្យពិត!",
                    bar_ratio=0.72,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=REAL_EMERALD,
                    tag="TRUE POWER • អំណាចលុយ", metric="FREEDOM",
                    title_km="សេរីភាពជ្រើសរើស & ការពារគ្រួសារ",
                    body_km="• អាចដើរចេញពីការងារពុលអារម្មណ៍ដោយមិនភ័យ\n• មានលទ្ធភាពមើលថែឪពុកម្ដាយភ្លាមពេលឈឺថ្កាត់\n• ដេកលក់ស្រួលរាល់យប់ ដោយគ្មានទូរស័ព្ទទារបំណុល!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=CHAMPAGNE_GOLD,
                    tag="SILENT SHIELD • ខែលការពារអនាគត", metric="QUIET WEALTH",
                    title_km="ទ្រព្យពិត គឺលុយដែលអ្នកមិនបានចាយអួតគេ — តែកំពុងស្ងាត់ៗការពារអនាគតអ្នក!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="សុខា", x=1625, foot_y=912, scale=0.98, role="sokha",
                    default_pose="calm_sip",
                    poses_by_slot={0: "explain_calm", 1: "stealth_shield", 2: "celebrate_freedom"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN WEALTH RULES & OUTRO ─────────
    if key == "yt_five_wealth_rules_outro":
        return WealthScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN WEALTH RULES & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចនៃអ្នកមានពិតប្រាកដ — Pause & Screenshot!",
            subtitle_km="រក្សាទុកអនុវត្តចាប់ពីខែនេះ ដើម្បីផ្លាស់ប្តូរជីវិតហិរញ្ញវត្ថុរយៈពេល ១០ ឆ្នាំខាងមុខ",
            accent_rgb=CHAMPAGNE_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=FLASHY_MAGENTA,
                    tag="RULES 1 – 3 • STOP STATUS LEAKS", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់បិទអន្ទាក់សម្បកក្រៅ",
                    body_km="១. កុំបង់រំលស់របស់ហ៊ឺហាដើម្បីមុខមាត់ខាងក្រៅ\n២. ឡើងប្រាក់ខែ រក្សារបៀបចាយឲ្យសាមញ្ញដដែល\n៣. បាញ់លុយសន្សំចូលកុងមុនពេលចាប់ផ្តើមចាយ",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=REAL_EMERALD,
                    tag="RULES 4 – 5 • BUILD FREEDOM", metric="4 • 5",
                    title_km="២ ច្បាប់កសាងទ្រព្យស្ងាត់ៗ",
                    body_km="៤. កសាងមូលនិធិបម្រុង ៦ ខែ + ទ្រព្យបង្កើតចំណូល\n៥. វាស់ជោគជ័យដោយសេរីភាព មិនមែនឡូហ្គោ\n→ កសាងទ្រព្យ $60,000+ ដោយស្ងប់ចិត្ត!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=VAULT_NAVY,
                    tag="COMMUNITY QUESTION • EPISODE 7 NEXT", metric="LIKE & SUB",
                    title_km="តើអ្នកជ្រើសរើសមើលទៅមានតែមួយភ្លែត ឬ មានពិតប្រាកដពេញមួយជីវិត?",
                    body_km="Comment ចែករំលែកខាងក្រោម & Subscribe តាមដានភាគទី ៧៖ កុំប្រៀបធៀបជីវិតខ្លួនឯងនឹងអ្នកដទៃ!",
                ),
            ],
            stickmen=[
                WealthDualStickman(
                    name="តារា", x=1532, foot_y=912, scale=0.88, role="dara",
                    default_pose="stealth_shield",
                    poses_by_slot={0: "point_left", 1: "stealth_shield", 2: "celebrate_freedom"},
                    facing=-1,
                ),
                WealthDualStickman(
                    name="សុខា", x=1684, foot_y=912, scale=0.88, role="sokha",
                    default_pose="celebrate_freedom",
                    poses_by_slot={0: "explain_calm", 1: "stealth_shield", 2: "celebrate_freedom"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 6 scene key: {key}")

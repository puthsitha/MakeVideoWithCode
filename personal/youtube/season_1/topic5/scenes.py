"""
Personal YouTube Season 1 — Topic 5: 9 Honey-Linen & Botanical Sage Editorial Studio Scenes
Topic: ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! ហេតុអ្វីកាដូថ្លៃមិនអាចទិញសុភមង្គលពិតបាន?
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_love_value import (
    BOTANICAL_SAGE,
    CORAL_BLUSH,
    GOLD_HONEY,
    SLATE_NAVY,
    WARM_BERRY,
    CoupleValueStickman,
    EditorialCard,
    FlowArrow,
    HappinessDecayCurveWidget,
    LoveScene,
    PriceVsValueScaleWidget,
    ZeroCostLoveMatrixWidget,
)


def build_topic5_scene(key: str) -> LoveScene:
    # ───────── SCENE 1: COLD OPEN — THE SCROLL & QUIET COMPARISON ─────────
    if key == "yt_cold_open_feed":
        return LoveScene(
            key=key,
            kicker="HEART & MONEY • EPISODE 05",
            headline_km="ឃើញគេបង្ហោះកាដូថ្លៃៗលើ Social Media... តើលួចតូចចិត្តមែនទេ?",
            subtitle_km="បាច់ផ្កាធំៗ កាបូបប្រ៊េន និងហាងប្រណីត — តែតើកាដូថ្លៃពិតជាវាស់ក្តីស្រឡាញ់បានមែនឬ?",
            accent_rgb=WARM_BERRY,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=SLATE_NAVY,
                    tag="ONLINE FEED", metric="LUXURY POSTS",
                    title_km="បាច់ផ្កាធំៗ & កាបូបប្រ៊េនថ្លៃៗ",
                    body_km="បើកទូរស័ព្ទម្ដងៗឃើញតែរូបភាពល្អឥតខ្ចោះ ហាងថ្លៃៗ និងការសម្ដែងកាដូធំដុំ!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=WARM_BERRY,
                    tag="QUIET DOUBT", metric="FEEL SMALL?",
                    title_km="ងាកមកមើលខ្លួនឯង ស្រាប់តែតូចចិត្ត...",
                    body_km="ជិះម៉ូតូហូបអាហារធម្មតា រួចលួចសួរខ្លួនឯងថា៖ «តើគាត់ស្រឡាញ់យើងគ្រប់គ្រាន់អត់?»",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=BOTANICAL_SAGE,
                    tag="REALITY CHECK • ការពិតដែលមនុស្សភ្លេច", metric="VALUE ≠ PRICE",
                    title_km="ស្នេហាពិតមិនមែនវាស់ដោយវិក្កយបត្រថ្លៃទេ!",
                    body_km="ថ្ងៃនេះពួកយើងនឹងបកស្រាយហេតុផលចិត្តសាស្ត្រ និងទម្លាប់កក់ក្តៅពិតប្រាកដ!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=WARM_BERRY),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="កញ្ញា", x=290, foot_y=912, scale=1.04, role="kanha",
                    default_pose="phone_envy",
                    poses_by_slot={0: "phone_envy", 1: "phone_envy", 2: "heart_warm"},
                    facing=1,
                ),
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1630, foot_y=912, scale=1.04, role="vannak",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "warm_explain", 2: "heart_warm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return LoveScene(
            key=key,
            kicker="SEASON 1 • EPISODE 5 • LOVE & TRUE VALUE",
            headline_km="ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ! សុភមង្គលពិតទិញអត់បានទេ",
            subtitle_km="ហេតុអ្វីទង្វើតូចៗប្រចាំថ្ងៃ ឈ្នះកាដូថ្លៃៗ និងកសាងស្នេហារឹងមាំយូរអង្វែង",
            accent_rgb=BOTANICAL_SAGE,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=BOTANICAL_SAGE,
                    tag="LOVE BEYOND PRICE TAGS", metric="REAL CARE",
                    title_km="កាដូថ្លៃផ្ដល់ក្តីរំភើបមួយឆាវ — ការយកចិត្តទុកដាក់ផ្ដល់ភាពកក់ក្តៅមួយជីវិត",
                    body_km="ឈប់ឲ្យសម្ពាធបណ្តាញសង្គមមកបំផ្លាញសុភមង្គលសាមញ្ញ និងកាបូបលុយរបស់អ្នកទាំងពីរ!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=GOLD_HONEY,
                    tag="WHAT YOU WILL DISCOVER TODAY", metric="3 CORE LESSONS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៣ ដែលអ្នកនឹងទទួលបានក្នុងភាគទី ៥ នេះ",
                    body_km="១. អន្ទាក់ Social Media  •  ២. ចិត្តសាស្ត្រសុភមង្គល & ជញ្ជីងតម្លៃពិត  •  ៣. ទម្លាប់កក់ក្តៅ ៥ យ៉ាង",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1445, foot_y=912, scale=0.98, role="vannak",
                    default_pose="heart_warm",
                    poses_by_slot={0: "warm_explain", 1: "celebrate"},
                    facing=-1,
                ),
                CoupleValueStickman(
                    name="កញ្ញា", x=1650, foot_y=912, scale=0.98, role="kanha",
                    default_pose="celebrate",
                    poses_by_slot={0: "point_left", 1: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE SOCIAL MEDIA HIGHLIGHT TRAP ─────────
    if key == "yt_social_media_trap":
        return LoveScene(
            key=key,
            kicker="CHAPTER 01 • SOCIAL MEDIA ILLUSION",
            headline_km="អន្ទាក់ Social Media៖ Highlight ១៥ វិនាទី vs ជីវិតពិត ២៤ ម៉ោង",
            subtitle_km="កុំយកឈុតឆាកល្អបំផុតរបស់អ្នកដទៃ មកប្រៀបធៀបជាមួយការពិតប្រចាំថ្ងៃរបស់យើង",
            accent_rgb=SLATE_NAVY,
            cards=[
                EditorialCard(
                    x=160, y=298, w=1296, h=184, focus_slot=0, accent_rgb=SLATE_NAVY,
                    tag="HIGHLIGHT REEL • ១៥ វិនាទីដ៏ល្អឥតខ្ចោះ", metric="15s vs 24h",
                    title_km="១. គេបង្ហោះតែឈុតឆាកល្អបំផុត មិនមែនបង្ហោះរឿងឈ្លោះឬខ្វះខាតទេ!",
                    body_km="រូបភាពមួយសន្លឹកអាចថតតែ ១០ នាទីពេលដើរលេង — តែមិនបង្ហាញពីការរស់នៅទាំងមូលឡើយ។",
                ),
                EditorialCard(
                    x=160, y=508, w=1296, h=188, focus_slot=1, accent_rgb=WARM_BERRY,
                    tag="DEBT STRESS • បំណុលក្រោយកាមេរ៉ា", metric="HIDDEN COST",
                    title_km="២. បង្ខំចិត្តបង់រំលស់ទិញរបស់ថ្លៃឲ្យស្អាតមុខគេ តែចុងខែឈ្លោះគ្នា!",
                    body_km="ពេលចាយហួសសមត្ថភាពដើម្បីបង្អួត សម្ពាធលុយក្លាយជាដើមហេតុបំបែកបំបាក់ស្ងាត់ៗ!",
                ),
                EditorialCard(
                    x=160, y=722, w=1296, h=196, focus_slot=2, accent_rgb=BOTANICAL_SAGE,
                    tag="PEACE AT HOME • សន្តិភាពក្នុងផ្ទះ", metric="SAFE LOVE",
                    title_km="៣. ស្នេហាពិតគឺភាពស្ងប់ចិត្តពេលនៅជាមួយគ្នា — មិនមែនសម្ដែងឲ្យគេសរសើរ!",
                    body_km="ជីវិតស្នេហាមានសុភមង្គល ពេលអ្នកទាំងពីរសើចបានស្មោះមុខបាយសាមញ្ញជាមួយគ្នា!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1625, foot_y=912, scale=0.98, role="vannak",
                    default_pose="warm_explain",
                    poses_by_slot={0: "point_left", 1: "warm_explain", 2: "heart_warm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — PRICE TAG VS TRUE VALUE SCALE ─────────
    if key == "yt_price_vs_value_scale":
        return LoveScene(
            key=key,
            kicker="CHAPTER 02 • PRICE VS TRUE VALUE",
            headline_km="ជញ្ជីងប្រៀបធៀប៖ កាដូថ្លៃ $500 vs ការជិះម៉ូតូកាត់ភ្លៀងមករកអ្នក",
            subtitle_km="លុយអាចទិញវត្ថុប្រ៊េនបានភ្លាមៗ — តែមិនអាចទិញការលះបង់ពេលវេលាបានឡើយ",
            accent_rgb=GOLD_HONEY,
            scale_widget=PriceVsValueScaleWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=WARM_BERRY,
                    tag="PRICE TAG • កាដូថ្លៃ", metric="$500 GIFT",
                    title_km="កាដូថ្លៃ តែរវល់រហូតគ្មានពេល",
                    body_km="ពេលអ្នកឈឺ ឬ ហត់នឿយ គាត់គ្មានពេលស្ដាប់ ឬ សួរសុខទុក្ខ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=BOTANICAL_SAGE,
                    tag="RAINY RESCUE • ទង្វើពិត", metric="SHOWS UP",
                    title_km="ជិះម៉ូតូកាត់ភ្លៀងយកអាវភ្លៀងមកឲ្យ",
                    body_km="បារម្ភខ្លាចអ្នកទទឹក និងពាក់មួកសុវត្ថិភាពឲ្យដោយផ្ទាល់ដៃ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=GOLD_HONEY,
                    tag="UNFAKEABLE PROOF", metric="PRICELESS",
                    title_km="ពេលវេលា & ភាពស្មោះត្រង់ទិញអត់បាន!",
                    body_km="មនុស្សមិនស្រឡាញ់ពិត មិនអាចធ្វើរឿងតូចៗនេះបានយូរទេ!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1650, foot_y=912, scale=0.95, role="vannak",
                    default_pose="rain_umbrella",
                    poses_by_slot={0: "point_left", 1: "rain_umbrella", 2: "heart_warm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — HEDONIC ADAPTATION CURVE ─────────
    if key == "yt_hedonic_decay_chart":
        return LoveScene(
            key=key,
            kicker="CHAPTER 03 • HAPPINESS PSYCHOLOGY",
            headline_km="ចិត្តសាស្ត្រសុភមង្គល៖ ហេតុអ្វីវត្ថុថ្លៃរសាយលឿន តែភាពកក់ក្តៅកើនរាល់ឆ្នាំ?",
            subtitle_km="បាតុភូត Hedonic Adaptation៖ ខួរក្បាលមនុស្សស៊ាំនឹងរបស់ប្រ៊េនក្នុងរយៈពេលត្រឹម ២–៤ សប្តាហ៍",
            accent_rgb=BOTANICAL_SAGE,
            curve_widget=HappinessDecayCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=GOLD_HONEY,
                    tag="BRAIN HABIT • ស៊ាំលឿន", metric="DAY 01",
                    title_km="ខួរក្បាលស៊ាំនឹងវត្ថុថ្មីយ៉ាងរហ័ស",
                    body_km="របស់ថ្មីធ្វើឲ្យដូប៉ាមីនហក់ឡើងខ្លាំងតែមួយភ្លែតដំបូង!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=WARM_BERRY,
                    tag="HEDONIC DECAY • រំភើបមួយឆាវ", metric="2 WKS → 0",
                    title_km="២ សប្តាហ៍រំភើប → ១ ខែស៊ាំធម្មតា",
                    body_km="តម្លៃកាដូថ្លៃមិនអាចរក្សាកម្រិតសុភមង្គលឲ្យខ្ពស់រហូតឡើយ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=BOTANICAL_SAGE,
                    tag="COMPOUNDING SAFETY", metric="+YEARLY",
                    title_km="ភាពកក់ក្តៅកើនឡើងដូចការប្រាក់សមាស!",
                    body_km="ការស្ដាប់យល់ចិត្ត & ជឿជាក់គ្នា កាន់តែចំណាស់ឆ្នាំកាន់តែរឹងមាំ!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="កញ្ញា", x=1650, foot_y=912, scale=0.95, role="kanha",
                    default_pose="warm_explain",
                    poses_by_slot={0: "point_left", 1: "warm_explain", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — 5 SILENT PROOFS OF REAL LOVE ─────────
    if key == "yt_five_silent_proofs":
        return LoveScene(
            key=key,
            kicker="CHAPTER 04 • 5 SILENT PROOFS",
            headline_km="ភស្តុតាងស្ងាត់ៗទាំង ៥ បង្ហាញថាស្នេហាអ្នកមានតម្លៃមហាសាល",
            subtitle_km="ទង្វើប្រចាំថ្ងៃដែលចំណាយ $0 តែបង្ហាញពីការយកចិត្តទុកដាក់ពិតប្រាកដពីបេះដូង",
            accent_rgb=WARM_BERRY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=308, focus_slot=0, accent_rgb=BOTANICAL_SAGE,
                    tag="PROOFS #1 – #2 • PRESENCE & MEMORY", metric="01 • 02",
                    title_km="១–២. នៅក្បែរពេលពិបាក & ចាំរឿងតូចៗ",
                    body_km="• មិនរត់ចោលពេលអ្នកឈឺ ឬ ជួបបញ្ហាការងារ\n• ចាំមុខម្ហូប អាហារ ឬ កាហ្វេដែលអ្នកចូលចិត្តដោយមិនបាច់រំឭក!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=308, focus_slot=1, accent_rgb=SLATE_NAVY,
                    tag="PROOFS #3 – #4 • PEACE & HONESTY", metric="03 • 04",
                    title_km="៣–៤. ការពារចិត្ត & ស្មោះត្រង់រឿងលុយ",
                    body_km="• មិននិយាយពាក្យឈឺចាប់មើលងាយពេលខឹង\n• ហ៊ានបើកចំហផែនការលុយកាក់ និងអនាគតគ្រួសាររួមគ្នា!",
                ),
                EditorialCard(
                    x=160, y=640, w=1296, h=280, focus_slot=2, accent_rgb=WARM_BERRY,
                    tag="PROOF #5 • YOUR BIGGEST CHEERLEADER", metric="COST: $0",
                    title_km="៥. អបអរគ្រប់ជំហានជោគជ័យតូចៗរបស់អ្នកជារៀងរាល់ថ្ងៃ!",
                    body_km="សប្បាយចិត្តពេលអ្នករីកចម្រើន និងជាកម្លាំងចិត្តដំបូងពេលអ្នកហត់ — ទាំង ៥ ចំណុចនេះអស់ $0 តែគ្មានលុយទិញបាន!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="កញ្ញា", x=1625, foot_y=912, scale=0.98, role="kanha",
                    default_pose="heart_warm",
                    poses_by_slot={0: "point_left", 1: "warm_explain", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — 3 LOW-COST HIGH-HEART RITUALS IN CAMBODIA ─────────
    if key == "yt_zero_cost_matrix":
        return LoveScene(
            key=key,
            kicker="CHAPTER 05 • LOW-COST HIGH-HEART",
            headline_km="ទម្លាប់កក់ក្តៅ ៣ យ៉ាងនៅកម្ពុជា — ចំណាយតិច តែសុភមង្គលពេញបេះដូង!",
            subtitle_km="បង្កើតអនុស្សាវរីយ៍ផ្អែមល្ហែមជុំគ្នាដោយមិនចាំបាច់ចាយលុយខ្ជះខ្ជាយចុងខែអស់លុយ",
            accent_rgb=GOLD_HONEY,
            matrix_widget=ZeroCostLoveMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=GOLD_HONEY,
                    tag="RITUAL #1 • RIVERSIDE DATE", metric="$3 – $5",
                    title_km="ដើរលេងមាត់ទន្លេ & អាហារផ្លូវ",
                    body_km="សើចសប្បាយ & សន្ទនាក្រោមខ្យល់ល្ងាច!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=CORAL_BLUSH,
                    tag="RITUAL #2 • HOME WARMTH", metric="HOME CARE",
                    title_km="ឆុងតែក្តៅ & ម្ហូបផ្ទះពេលហត់",
                    body_km="ស្វាគមន៍ពេលត្រឡប់ពីធ្វើការ កក់ក្តៅជាងហាងថ្លៃ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=BOTANICAL_SAGE,
                    tag="RITUAL #3 • NO PHONE", metric="20 MIN",
                    title_km="២០ នាទីរៀងរាល់យប់គ្មានទូរស័ព្ទ",
                    body_km="ស្ដាប់គ្នាដោយអស់ពីចិត្ត → ពង្រឹងចំណងស្នេហ៍!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1650, foot_y=912, scale=0.95, role="vannak",
                    default_pose="offer_tea",
                    poses_by_slot={0: "point_left", 1: "offer_tea", 2: "heart_warm"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — HEALTHY GIFTING WITHOUT DEBT ─────────
    if key == "yt_healthy_balance":
        return LoveScene(
            key=key,
            kicker="CHAPTER 06 • HEALTHY GIFTING",
            headline_km="វិធីឲ្យកាដូដ៏ឆ្លាតវៃ៖ ចេញពីក្តីរីករាយពិត មិនមែនចេញពីបំណុល!",
            subtitle_km="កាដូក្នុងថ្ងៃពិសេសពិតជាគួរឲ្យស្រឡាញ់ ឲ្យតែស្របតាមលទ្ធភាព និងផែនការអនាគត",
            accent_rgb=BOTANICAL_SAGE,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=WARM_BERRY,
                    tag="JOY NOT PRESSURE • ចេញពីចិត្តស្មោះ", metric="NO DEBT",
                    title_km="កាដូថ្ងៃពិសេស គឺត្រូវផ្ដល់ដោយក្តីសុខ",
                    body_km="• ឲ្យកាដូព្រោះចង់ឃើញស្នាមញញឹមគាត់\n• មិនមែនឲ្យព្រោះភ័យខ្លាចខ្មាសគេលើ Facebook\n• ហាមដាច់ខាតខ្ចីលុយ ឬ បង់រំលស់ទិញកាដូ!",
                    bar_ratio=0.72,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=BOTANICAL_SAGE,
                    tag="SMART GIFT BUDGET • កញ្ចប់ថវិកាពិត", metric="HEART + NOTE",
                    title_km="កំណត់ថវិកា & ភ្ជាប់កាតសរសេរដៃ",
                    body_km="• កំណត់កញ្ចប់លុយកាដូដោយមិនប៉ះប្រាក់សន្សំ\n• សរសេរកាត ឬ ផ្ដល់អនុស្សាវរីយ៍មានន័យជ្រាលជ្រៅ\n• គុណភាពអារម្មណ៍សំខាន់ជាងតម្លៃវិក្កយបត្រ!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=2, accent_rgb=GOLD_HONEY,
                    tag="SHARED FUTURE • អនាគតរួមគ្នា", metric="DREAM HOME",
                    title_km="សន្សំលុយមិនអួតគេ → កសាងផ្ទះ កសាងអនាគតគ្រួសារ និងដើរកម្សាន្តរួមគ្នា!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="កញ្ញា", x=1625, foot_y=912, scale=0.98, role="kanha",
                    default_pose="warm_explain",
                    poses_by_slot={0: "warm_explain", 1: "offer_tea", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN RULES & OUTRO ─────────
    if key == "yt_five_love_rules_outro":
        return LoveScene(
            key=key,
            kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
            headline_km="គោលការណ៍មាស ៥ ចំណុចនៃស្នេហាកក់ក្តៅ — Pause & Screenshot!",
            subtitle_km="រក្សាទុកដើម្បីអនុវត្តរួមគ្នា ចាប់ពីល្ងាចថ្ងៃនេះតទៅ",
            accent_rgb=GOLD_HONEY,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=SLATE_NAVY,
                    tag="RULES 1 – 3 • MINDSET & PRESENCE", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ផ្លូវចិត្ត & ពេលវេលា",
                    body_km="១. ឈប់ប្រៀបធៀបស្នេហាខ្លួនឯងនឹងរូបភាពអនឡាញ\n២. វាស់តម្លៃតាមទង្វើប្រចាំថ្ងៃ មិនមែនតាមវិក្កយបត្រ\n៣. រក្សាពេលវេលា ២០ នាទីរាល់យប់គ្មានទូរស័ព្ទ",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=BOTANICAL_SAGE,
                    tag="RULES 4 – 5 • JOY & GRATITUDE", metric="4 • 5",
                    title_km="២ ច្បាប់ក្តីរីករាយ & ការដឹងគុណ",
                    body_km="៤. ឲ្យកាដូតាមលទ្ធភាពពិត ដោយគ្មានបំណុល\n៥. អរគុណដៃគូរាល់ថ្ងៃចំពោះទង្វើតូចៗ\n→ ស្នេហារឹងមាំ & កាបូបលុយមានសុវត្ថិភាព!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=WARM_BERRY,
                    tag="COMMUNITY QUESTION • EPISODE 6 NEXT", metric="LIKE & SUB",
                    title_km="តើទង្វើតូចៗអ្វីដែលមនុស្សជាទីស្រឡាញ់ធ្លាប់ធ្វើ ហើយអ្នកចាំអត់ភ្លេច?",
                    body_km="Comment ចែករំលែកខាងក្រោម & Subscribe តាមដានភាគទី ៦៖ សម្បកក្រៅអ្នកមាន vs អ្នកមានពិតប្រាកដ!",
                ),
            ],
            stickmen=[
                CoupleValueStickman(
                    name="វណ្ណៈ", x=1532, foot_y=912, scale=0.88, role="vannak",
                    default_pose="hold_hands",
                    poses_by_slot={0: "point_left", 1: "hold_hands", 2: "celebrate"},
                    facing=-1,
                ),
                CoupleValueStickman(
                    name="កញ្ញា", x=1684, foot_y=912, scale=0.88, role="kanha",
                    default_pose="heart_warm",
                    poses_by_slot={0: "warm_explain", 1: "hold_hands", 2: "celebrate"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 5 scene key: {key}")

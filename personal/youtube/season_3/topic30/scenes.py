"""
Personal YouTube Season 3 — Topic 30 (Season 3 Finale — Bubu & Dudu Edition):
9 Scene Definitions — «ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ»
Uses all 10 vertical Bubu & Dudu illustrations from personal/reels/season_3/topic30/topic30_scenes/!
"""

from __future__ import annotations

from engine_sunset_finale import (
    BERRY_ROSE,
    PLUM_INK,
    SAFE_X0,
    SAGE_PEACE,
    SUNSET_GOLD,
    EditorialCard,
    FinaleScene,
    PolaroidPanel,
    Season3RecapMatrixWidget,
    StormToCalmBalanceWidget,
    TogetherGrowthTimelineWidget,
)


def build_topic30_scene(key: str) -> FinaleScene:
    if key == "yt_cold_open_finale":
        return FinaleScene(
            key=key,
            kicker="BUBU & DUDU • SEASON 3 FINALE • EP 30",
            headline_km="ក្តីសុខពិត គឺរីកចម្រើនជាមួយគ្នា!",
            subtitle_km="មិនមែនគ្មានបញ្ហាទេ — តែជាការកាន់ដៃគ្នាម្តងមួយជំហាន!",
            accent_rgb=SUNSET_GOLD,
            polaroid=PolaroidPanel("scene_00_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=SUNSET_GOLD, caption_km="កាន់ដៃគ្នាម្តងមួយជំហាន!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=BERRY_ROSE,
                    tag="REALITY • ជីវិតពិត", metric="TOGETHER",
                    title_km="មិនមែនគ្មានបញ្ហាទេ!",
                    body_km="ជីវិតមានថ្ងៃហត់ ថ្ងៃខ្វល់ & ថ្ងៃភ្លាត់ខុសតូចតាច — តែយើងមិនដើរតែម្នាក់ឯង!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=SAGE_PEACE,
                    tag="GROWTH • រីកចម្រើន", metric="+1% / DAY",
                    title_km="កាន់ដៃគ្នាម្តងមួយជំហាន!",
                    body_km="ប្រមូលទម្លាប់ល្អតូចៗរាល់ថ្ងៃ រហូតក្លាយជាជីវិតកក់ក្តៅ & រឹងមាំ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="SEASON 3 FINALE • EP 30", metric="FINALE",
                    title_km="អរគុណដែលបានដើរជាមួយប៊ូប៊ូ & ឌូឌូ ពេញ Season 3!",
                    body_km="ភាគបញ្ចប់នេះ ជាកាដូសង្ខេបមេរៀនទាំងអស់ ដើម្បីឱ្យអ្នករីកចម្រើនរាល់ថ្ងៃ!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return FinaleScene(
            key=key,
            kicker="SEASON 3 FINALE • EP 30",
            headline_km="ក្តីសុខពិត គឺការរីកចម្រើនជាមួយគ្នា មួយជំហានម្តងៗ!",
            subtitle_km="ចាប់ផ្តើមពីតូច • បើកឆ័ត្រពេលព្យុះ • សង្ខេប Season 3 ទាំង ៤ វិស័យ",
            accent_rgb=BERRY_ROSE,
            polaroid=PolaroidPanel("scene_01_start_small.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=BERRY_ROSE, caption_km="ចាប់ផ្តើមពីតូចៗ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=BERRY_ROSE,
                    tag="BUBU & DUDU • START SMALL", metric="JOURNEY",
                    title_km="ពីកាបូបតូចមួយ → ជីវិតកក់ក្តៅ & ស្ងប់សុខ!",
                    body_km="អ្នកមិនចាំបាច់ចាប់ផ្តើមដោយល្អឥតខ្ចោះទេ — ត្រឹមតែចាប់ផ្តើមជាមួយគ្នា!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=SUNSET_GOLD,
                    tag="FINALE HIGHLIGHTS", metric="3 GIFTS",
                    title_km="អ្វីដែលយើងរំលឹកក្នុងភាគបញ្ចប់៖",
                    body_km="១. បើកឆ័ត្រពេលមានព្យុះ  •  ២. ក្រាហ្វ Y1→Y5  •  ៣. សង្ខេប ៤ វិស័យ Season 3",
                ),
            ],
        )

    if key == "yt_hard_days":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 01 • REAL DAYS",
            headline_km="តាមផ្លូវជីវិត៖ ថ្ងៃហត់ ថ្ងៃខ្វល់ & ថ្ងៃភ្លាត់ខុស!",
            subtitle_km="គ្មានគូស្នេហ៍ ឬជីវិតណាដែលគ្មានព្យុះភ្លៀងឡើយ — សំខាន់គឺយើងឆ្លងកាត់យ៉ាងម៉េច",
            accent_rgb=PLUM_INK,
            polaroid=PolaroidPanel("scene_02_work_and_tired.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=PLUM_INK, caption_km="ថ្ងៃហត់នឹងការងារ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 1070, 182, focus_slot=0, accent_rgb=PLUM_INK,
                    tag="DAY 1 • TIRED", metric="WORK",
                    title_km="១. ថ្ងៃហត់នឹងការងារ & សម្ពាធប្រចាំខែ",
                    body_km="ពេលអស់កម្លាំង សូមសម្រាកដង្ហើមធំ និងនិយាយប្រាប់គ្នាដោយទន់ភ្លន់!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 504, 1070, 182, focus_slot=1, accent_rgb=SUNSET_GOLD,
                    tag="DAY 2 • WORRY", metric="MONEY",
                    title_km="២. ថ្ងៃខ្វល់រឿងលុយសន្សំ & អនាគត",
                    body_km="មិនចាំបាច់លាក់ទុក្ខតែម្នាក់ឯងទេ — និយាយគ្នាត្រង់ៗជួយកាត់បន្ថយបន្ទុកពាក់កណ្តាល!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 716, 1070, 194, focus_slot=2, accent_rgb=BERRY_ROSE,
                    tag="DAY 3 • TIFFS", metric="CARE",
                    title_km="៣. ថ្ងៃយល់ច្រឡំ ងរគ្នាតូចតាច",
                    body_km="ខុសបន្តិចបន្តួចមិនមែនជាទីបញ្ចប់ទេ — សុំទោស និងស្តាប់គ្នាវិញ ទើបកាន់តែជិតស្និទ្ធ!",
                    bar_ratio=0.78,
                ),
            ],
        )

    if key == "yt_storm_umbrella":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 02 • STORM UMBRELLA",
            headline_km="បើកឆ័ត្រឱ្យគ្នា ពេលមានព្យុះភ្លៀង!",
            subtitle_km="ការលួងលោម & មិនលែងដៃ មានតម្លៃធំជាងការឈ្នះសម្តីឆ្ងាយណាស់",
            accent_rgb=BERRY_ROSE,
            balance_widget=StormToCalmBalanceWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_04_storm_umbrella.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=BERRY_ROSE, caption_km="បើកឆ័ត្រឱ្យគ្នា!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=BERRY_ROSE,
                    tag="SMALL TIFFS", metric="HOLD",
                    title_km="ងរគ្នា តែមិនលែងដៃ",
                    body_km="កុំយកកំហឹងឈ្នះក្តីស្រឡាញ់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=PLUM_INK,
                    tag="STORM • ព្យុះ", metric="SHELTER",
                    title_km="បើកឆ័ត្រឱ្យគ្នា",
                    body_km="នៅក្បែរគ្នាពេលលំបាក!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SAGE_PEACE,
                    tag="PEACE • ស្ងប់", metric="WIN",
                    title_km="ឈ្នះបញ្ហាជាមួយគ្នា",
                    body_km="យើង ២ នាក់ vs បញ្ហា!",
                ),
            ],
        )

    if key == "yt_daily_habits":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 03 • DAILY HABITS",
            headline_km="ទម្លាប់តូចៗ ៣ យ៉ាងដែលបង្កើតក្តីសុខរាល់ថ្ងៃ!",
            subtitle_km="ក្តីសុខមិនមែនរង់ចាំថ្ងៃពិសេសទេ — វាកើតឡើងលើតុបាយ និងរៀងរាល់ល្ងាច",
            accent_rgb=SAGE_PEACE,
            polaroid=PolaroidPanel("scene_05_daily_habits.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=SAGE_PEACE, caption_km="ទម្លាប់កក់ក្តៅរាល់ថ្ងៃ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 294, focus_slot=0, accent_rgb=SAGE_PEACE,
                    tag="HABIT #1 • PRESENT", metric="OFF",
                    title_km="ទុកទូរស័ព្ទចុះពេលញ៉ាំបាយ៖",
                    bullets_km=[
                        "• ផ្តល់ពេលវេលាពិតឱ្យគ្នា",
                        "• ស្តាប់រឿងរ៉ាវប្រចាំថ្ងៃ",
                        "• បង្កើនភាពកក់ក្តៅក្នុងផ្ទះ!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 570, 292, 536, 294, focus_slot=1, accent_rgb=SUNSET_GOLD,
                    tag="HABIT #2 • SAVE", metric="POT",
                    title_km="សន្សំប្រាក់បម្រុងជាប្រចាំ៖",
                    bullets_km=[
                        "• ទុកសុវត្ថិភាពមុនចាយ",
                        "• កាត់បន្ថយការឈ្លោះរឿងលុយ",
                        "• ដេកលក់ស្ងប់ចិត្តរាល់យប់!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 20, 616, 1086, 294, focus_slot=2, accent_rgb=BERRY_ROSE,
                    tag="HABIT #3 • WORDS", metric="LOVE",
                    title_km="និយាយ «អរគុណ» និង «សុំទោស» ជារៀងរាល់ថ្ងៃ!",
                    body_km="ពាក្យខ្លី ២ នេះ ជាថ្នាំព្យាបាលចិត្តដ៏មានតម្លៃបំផុត មិនអស់លុយ តែរក្សាទំនាក់ទំនងឱ្យរឹងមាំ!",
                ),
            ],
        )

    if key == "yt_growth_timeline":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 04 • TOGETHER CURVE",
            headline_km="មួយជំហានតូចៗ ពី Y1 → Y5!",
            subtitle_km="ប្រមូលផ្តុំពីមួយខែទៅមួយឆ្នាំ ធ្វើឱ្យជីវិតកាន់តែរឹងមាំទាំង ៤ វិស័យ",
            accent_rgb=SAGE_PEACE,
            timeline_widget=TogetherGrowthTimelineWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_06_tiny_wins.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=SUNSET_GOLD, caption_km="ជ័យជម្នះតូចៗ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=BERRY_ROSE,
                    tag="YEAR 1 • START", metric="STEP 1",
                    title_km="ចាប់ផ្តើមពីតូចៗ",
                    body_km="រៀនយល់គ្នា & បង្កើតទម្លាប់!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=SAGE_PEACE,
                    tag="YEAR 3 • BUILD", metric="STEP 2",
                    title_km="រឹងមាំឡើងជាលំដាប់",
                    body_km="ការងារ • ហិរញ្ញវត្ថុ • សុខភាព!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="YEAR 5 • BLOOM", metric="PEACE",
                    title_km="ជីវិតពេញលេញ & កក់ក្តៅ",
                    body_km="រីកចម្រើនជាមួយគ្នារៀងរាល់ថ្ងៃ!",
                ),
            ],
        )

    if key == "yt_money_heart":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 05 • ENOUGH & PEACE",
            headline_km="មិនចាំបាច់ជាមហាសេដ្ឋីទេ ដើម្បីមានក្តីសុខ!",
            subtitle_km="មានលុយបម្រុងគ្រប់គ្រាន់ + ចិត្តស្ងប់ + មនុស្សយល់ចិត្ត = ពេញលេញ!",
            accent_rgb=SUNSET_GOLD,
            polaroid=PolaroidPanel("scene_07_money_and_heart.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=SUNSET_GOLD, caption_km="លុយបម្រុង & បេះដូងស្ងប់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 326, focus_slot=0, accent_rgb=SAGE_PEACE,
                    tag="ENOUGH • គ្រប់គ្រាន់", metric="SAFE",
                    title_km="លុយបម្រុងគ្រប់គ្រាន់៖",
                    bullets_km=[
                        "• មិនភ័យពេលមានហេតុបន្ទាន់",
                        "• ទ្រព្យច្រើនជាងបន្ទុក",
                        "• ដឹងថាអ្វីគឺ «គ្រប់គ្រាន់»!",
                    ],
                    bar_ratio=0.88,
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 326, focus_slot=1, accent_rgb=BERRY_ROSE,
                    tag="HEART • ចិត្តស្ងប់", metric="WARM",
                    title_km="មនុស្សយល់ចិត្តដើរជាមួយគ្នា៖",
                    bullets_km=[
                        "• ស្តាប់គ្នាដោយមិនកាត់សេចក្តី",
                        "• គាំទ្រគ្នាក្នុងថ្ងៃពិបាក",
                        "• អរគុណរាល់ពេលមានគ្នា!",
                    ],
                    bar_ratio=0.94,
                ),
                EditorialCard(
                    SAFE_X0 + 492, 648, 1070, 262, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="GOLDEN TRUTH", metric="FULL",
                    title_km="លុយគ្រប់គ្រាន់ + ចិត្តស្ងប់សុខ + ដៃគូយល់ចិត្ត = ជីវិតពេញលេញ!",
                ),
            ],
        )

    if key == "yt_season3_recap":
        return FinaleScene(
            key=key,
            kicker="CHAPTER 06 • SEASON 3 RECAP",
            headline_km="សង្ខេប ៤ វិស័យ Season 3 (EP 21–30)!",
            subtitle_km="អរគុណអ្នកទាំងអស់គ្នា ដែលបានរៀន អនុវត្ត & រីកចម្រើនជាមួយ «បទពិសោធន៍ខ្ញុំ»",
            accent_rgb=PLUM_INK,
            recap_widget=Season3RecapMatrixWidget(SAFE_X0 + 20, 292, 740, 618),
            polaroid=PolaroidPanel("scene_08_grow_together.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=PLUM_INK, caption_km="រីកចម្រើនជាមួយគ្នា!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=SAGE_PEACE,
                    tag="FINANCE & CAREER", metric="EP 21–29",
                    title_km="លុយ & ការងាររឹងមាំ",
                    body_km="Lifestyle • 3 Pots • 10% Extra!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=BERRY_ROSE,
                    tag="COUPLE & MIND", metric="EP 22–28",
                    title_km="ស្នេហា & ចិត្តស្ងប់",
                    body_km="និយាយត្រង់ • ស្តាប់យល់ • 30m!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=SUNSET_GOLD,
                    tag="THANK YOU!", metric="10 / 10",
                    title_km="បញ្ចប់ Season 3!",
                    body_km="អរគុណសម្រាប់ការគាំទ្រ!",
                ),
            ],
        )

    # yt_outro_s3_finale
    return FinaleScene(
        key=key,
        kicker="SEASON 3 FINALE • THANK YOU",
        headline_km="អរគុណ & ជួបគ្នានៅ Season 4!",
        subtitle_km="Bubu & Dudu Edition • Season 3 (EP 21 – EP 30 Complete)",
        accent_rgb=SUNSET_GOLD,
        polaroid=PolaroidPanel("scene_09_outro.jpg", SAFE_X0 + 1120, 292, 440, 618, border_rgb=BERRY_ROSE, caption_km="ជួបគ្នាឆាប់ៗណា!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 316, focus_slot=0, accent_rgb=BERRY_ROSE,
                tag="CHECK • FAVORITE", metric="EP ?",
                title_km="តើអ្នកចូលចិត្តភាគណា?",
                bullets_km=[
                    "• ហិរញ្ញវត្ថុ (EP 21, 25, 29)",
                    "• ការងារ (EP 24, 27)",
                    "• ស្នេហា & ចិត្ត (EP 22, 23, 26, 28, 30)",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 570, 292, 520, 316, focus_slot=1, accent_rgb=SAGE_PEACE,
                tag="KEEP GOING", metric="+1%",
                title_km="មួយជំហានម្តងៗ!",
                bullets_km=[
                    "• អនុវត្តមេរៀនតូច ១ ថ្ងៃនេះ",
                    "• ថែរក្សាមនុស្សដែលអ្នកស្រឡាញ់",
                    "→ ប៊ូប៊ូ & ឌូឌូគាំទ្រអ្នក!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 638, 1070, 272, focus_slot=2, accent_rgb=SUNSET_GOLD,
                tag="NEXT CHAPTER • SEASON 4", metric="SOON",
                title_km="Season 4 (Doomsday Mindset) កំពុងមកដល់ឆាប់ៗនេះ!",
                body_km="Comment ប្រាប់ភាគដែលអ្នកចូលចិត្តជាងគេ! Like • Share • Subscribe!",
            ),
        ],
    )

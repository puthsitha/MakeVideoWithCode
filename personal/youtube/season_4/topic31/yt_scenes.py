"""
Personal YouTube Season 4 — Topic #31 (Doomsday Mindset):
9 War-Room Evidence Board Scenes — «ផែនការការពារខ្លួនមុនវិបត្តិសេដ្ឋកិច្ច & បាត់បង់ការងារ!»
"""

from __future__ import annotations

from yt_engine_warroom import (
    AMBER,
    COBALT,
    CRIMSON,
    EMERALD,
    SAFE_X0,
    DoomsdayChecklistWidget,
    EditorialCard,
    EvidencePanel,
    SurvivalClockWidget,
    ThreeBucketVaultWidget,
    WarRoomScene,
)


def build_topic31_yt_scene(key: str) -> WarRoomScene:
    if key == "yt_cold_open_warroom":
        return WarRoomScene(
            key=key,
            kicker="DOOMSDAY MINDSET • SEASON 4 • EP 31",
            headline_km="បើស្អែកបាត់ប្រាក់ខែ តើអ្នករស់បានប៉ុន្មានខែ?",
            subtitle_km="ផែនការការពារខ្លួនមុនវិបត្តិសេដ្ឋកិច្ច & ការកាត់បុគ្គលិក",
            accent_rgb=EMERALD,
            evidence=EvidencePanel("scene_a0_hook.jpg", SAFE_X0 + 20, 290, 440, 620, border_rgb=EMERALD, caption_km="នាឡិកាកំពុងរាប់ថយក្រោយ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 290, 520, 286, focus_slot=0, accent_rgb=CRIMSON,
                    tag="RISK • ហានិភ័យ", metric="< 1 MO",
                    title_km="តំបន់គ្រោះថ្នាក់!",
                    body_km="ពឹងប្រាក់ខែ ១ ប្រភព & គ្មានលុយបម្រុង — បាត់មួយដងរង្គោះរង្គើអស់!",
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 290, 520, 286, focus_slot=1, accent_rgb=EMERALD,
                    tag="SHIELD • ខែល", metric="6 MO+",
                    title_km="ខែលដែកពិតប្រាកដ!",
                    body_km="អ្នកដែលត្រៀមទុក ៦ ខែ អាចសម្រេចចិត្តដោយចិត្តស្ងប់!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 608, 1070, 302, focus_slot=2, accent_rgb=AMBER,
                    tag="MISSION • គោលដៅ", metric="DOOMSDAY",
                    title_km="កុំចាំព្យុះមកដល់ទើបរៀបចំ!",
                    body_km="ភាគបើកឆាក Season 4 នេះ នឹងផ្តល់ផែនការការពារខ្លួនពេញលេញឱ្យអ្នក!",
                ),
            ],
        )

    if key == "yt_title_cover":
        return WarRoomScene(
            key=key,
            kicker="SEASON 4 PREMIERE • EP 31",
            headline_km="ផែនការ «Doomsday Plan» សម្រាប់ជីវិត & លុយ!",
            subtitle_km="នាឡិការស់រាន • កំហុស ៣ យ៉ាង • ប្រព័ន្ធ ៣ កញ្ចប់ • តារាង ៤ ចំណុច",
            accent_rgb=AMBER,
            evidence=EvidencePanel("scene_d3_calm.jpg", SAFE_X0 + 1080, 290, 480, 620, border_rgb=EMERALD, caption_km="ស្ងប់ចិត្តកណ្តាលព្យុះ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 290, 1020, 286, focus_slot=0, accent_rgb=EMERALD,
                    tag="VOX WAR ROOM • EP 31", metric="STRATEGY",
                    title_km="យើងមិនរស់ក្នុងការភ័យខ្លាច — យើងរស់ក្នុងការត្រៀមខ្លួន!",
                    body_km="រៀនពីយុទ្ធសាស្ត្រការពារហិរញ្ញវត្ថុ & អាជីព ដើម្បីកុំឱ្យវិបត្តិណាមកបំផ្លាញអ្នកបាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 20, 608, 1020, 302, focus_slot=1, accent_rgb=AMBER,
                    tag="WAR-ROOM TOOLS", metric="3 SYSTEMS",
                    title_km="ឧបករណ៍ស្នូលទាំង ៣ ក្នុងភាគនេះ៖",
                    body_km="១. នាឡិការស់រាន (<1 / 3 / 6 ខែ)  •  ២. លុយ ៣ កញ្ចប់  •  ៣. Checklist ៤ ចំណុច",
                ),
            ],
        )

    if key == "yt_survival_clock":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 01 • SURVIVAL CLOCK",
            headline_km="តើលុយបម្រុងអ្នក ទប់ទល់បានប៉ុន្មានខែ?",
            subtitle_km="វាស់កម្រិតសុវត្ថិភាពពិតប្រាកដរបស់អ្នក នៅយប់នេះ",
            accent_rgb=EMERALD,
            clock_widget=SurvivalClockWidget(SAFE_X0 + 20, 292, 740, 618),
            evidence=EvidencePanel("scene_a3_tier3.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=EMERALD, caption_km="ខែលដែក ៦ ខែ!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=CRIMSON,
                    tag="TIER 1 • DANGER", metric="< 1 MO",
                    title_km="ក្រោម ១ ខែ",
                    body_km="បាត់ប្រាក់ខែ ១ ដង រង្គោះរង្គើ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER,
                    tag="TIER 2 • BUFFER", metric="3 MO",
                    title_km="៣ ខែ",
                    body_km="មានពេលដកដង្ហើម & រកថ្មី!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=EMERALD,
                    tag="TIER 3 • SHIELD", metric="6 MO+",
                    title_km="៦ ខែឡើងទៅ",
                    body_km="ជ្រើសរើសដោយចិត្តស្ងប់!",
                ),
            ],
        )

    if key == "yt_three_mistakes":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 02 • HIDDEN TRAPS",
            headline_km="កំហុស ៣ យ៉ាងពេលសេដ្ឋកិច្ចយឺត!",
            subtitle_km="មនុស្សភាគច្រើនបង្កើតគ្រោះថ្នាក់ឱ្យខ្លួនឯង មុនពេលវិបត្តិមកដល់",
            accent_rgb=CRIMSON,
            evidence=EvidencePanel("scene_b0_hook.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=CRIMSON, caption_km="ភស្តុតាងទាំង ៣!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 1070, 182, focus_slot=0, accent_rgb=CRIMSON,
                    tag="TRAP #1 • EMOTION", metric="SPEND",
                    title_km="១. ចាយលុយតាមអារម្មណ៍ពេលតានតឹង",
                    body_km="ទិញរបស់មិនចាំបាច់ ដើម្បីលួងចិត្តខ្លួនឯង តែបន្ថែមសម្ពាធចុងខែ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 504, 1070, 182, focus_slot=1, accent_rgb=AMBER,
                    tag="TRAP #2 • DEBT", metric="APR",
                    title_km="២. ទុកបំណុលការប្រាក់ខ្ពស់ចោល",
                    body_km="បង់តែអប្បបរមា ឱ្យការប្រាក់ស៊ីលំហូរសាច់ប្រាក់រាល់ខែ!",
                ),
                EditorialCard(
                    SAFE_X0 + 492, 716, 1070, 194, focus_slot=2, accent_rgb=COBALT,
                    tag="TRAP #3 • SINGLE", metric="1 SOURCE",
                    title_km="៣. ពឹងផ្អែកតែប្រាក់ខែ ១ ប្រភព",
                    body_km="គ្មានជំនាញបម្រុង ឬផ្លូវចំណូលទីពីរ — ស្ពានទ្រទម្ងន់តែ ១ ដើម!",
                    bar_ratio=0.82,
                ),
            ],
        )

    if key == "yt_debt_risk":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 03 • CASE FILE",
            headline_km="មើលឱ្យច្បាស់ពី «ច្រវាក់លេចធ្លាយ» ទាំង ២!",
            subtitle_km="បំណុលការប្រាក់ខ្ពស់ & ចំណូលប្រភពតែ ១",
            accent_rgb=CRIMSON,
            evidence=EvidencePanel("scene_b2_mistake2.jpg", SAFE_X0 + 1140, 292, 430, 618, border_rgb=CRIMSON, caption_km="ការប្រាក់ទាញទម្លាក់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 20, 292, 520, 326, focus_slot=0, accent_rgb=CRIMSON,
                    tag="LEAK #1 • DEBT", metric="-CASH",
                    title_km="បំណុលការប្រាក់ខ្ពស់៖",
                    bullets_km=[
                        "• កាន់តែយូរ កាន់តែធ្ងន់",
                        "• កាត់បន្ថយសេរីភាពជ្រើសរើស",
                        "• បញ្ឈប់ការខ្ចីថ្មីបិទចាស់!",
                    ],
                    bar_ratio=0.86,
                ),
                EditorialCard(
                    SAFE_X0 + 570, 292, 536, 326, focus_slot=1, accent_rgb=COBALT,
                    tag="LEAK #2 • SKILL", metric="BACKUP",
                    title_km="គ្មានជំនាញបម្រុង៖",
                    bullets_km=[
                        "• ទីផ្សារផ្លាស់ប្តូរលឿន",
                        "• កសាងជំនាញទី ២ ថ្ងៃនេះ",
                        "• បង្កើនតម្លៃខ្លួន 2–3×!",
                    ],
                    bar_ratio=0.72,
                ),
                EditorialCard(
                    SAFE_X0 + 20, 648, 1086, 262, focus_slot=2, accent_rgb=EMERALD,
                    tag="STRATEGIC FIX", metric="SAFE",
                    title_km="បិទរន្ធលេចធ្លាយ ១ មុខ + កសាងជំនាញបម្រុង ១ មុខ = សុវត្ថិភាពពិត!",
                ),
            ],
        )

    if key == "yt_three_buckets":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 04 • CRISIS MATH",
            headline_km="ប្រព័ន្ធលុយ ៣ កញ្ចប់៖ ជម្រក • ស្នូល • បម្រុង!",
            subtitle_km="បែងចែកភ្លាមពេលមានអាសន្ន ឱ្យ $100 ប្រើបានយូរជាងមុន 2 ដង",
            accent_rgb=COBALT,
            bucket_widget=ThreeBucketVaultWidget(SAFE_X0 + 20, 292, 740, 618),
            evidence=EvidencePanel("scene_c0_hook.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=COBALT, caption_km="កញ្ចប់ទាំង ៣!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=EMERALD,
                    tag="BUCKET 1", metric="SHELTER",
                    title_km="ជម្រក & អាហារ",
                    body_km="ផ្ទះ ទឹកភ្លើង & អាហារមូលដ្ឋាន!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER,
                    tag="BUCKET 2", metric="CORE",
                    title_km="ចំណាយស្នូល",
                    body_km="ធ្វើដំណើរ & បង់បំណុលអប្បបរមា!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=COBALT,
                    tag="BUCKET 3", metric="2× LIFE",
                    title_km="បង្កករបស់ហ៊ឺហា",
                    body_km="ពន្យារលុយបាន 2 ដង!",
                ),
            ],
        )

    if key == "yt_freeze_extras":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 05 • STRETCH CASH",
            headline_km="វិធីបង្កើនអាយុលុយបម្រុង ២ ដង!",
            subtitle_km="ផ្អាករបស់មិនចាំបាច់ភ្លាមៗ ដោយមិនប៉ះពាល់សុវត្ថិភាពជីវិត",
            accent_rgb=EMERALD,
            evidence=EvidencePanel("scene_c3_reserve.jpg", SAFE_X0 + 20, 292, 440, 618, border_rgb=EMERALD, caption_km="ចាក់សោចំណាយលើស!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 492, 292, 520, 294, focus_slot=0, accent_rgb=CRIMSON,
                    tag="PAUSE • ផ្អាក", metric="NOW",
                    title_km="បង្កកភ្លាមៗ៖",
                    bullets_km=[
                        "• Subscription ដែលអត់ប្រើ",
                        "• ទិញអីវ៉ាន់តាមអារម្មណ៍",
                        "• ញ៉ាំក្រៅថ្លៃៗប្រចាំសប្តាហ៍!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 1042, 292, 520, 294, focus_slot=1, accent_rgb=EMERALD,
                    tag="PROTECT • ការពារ", metric="SAFE",
                    title_km="រក្សាទុកជាដាច់ខាត៖",
                    bullets_km=[
                        "• សុខភាព & ធានារ៉ាប់រង",
                        "• អាហារល្អ & ផ្ទះស្នាក់នៅ",
                        "• ប្រវត្តិឥណទានស្អាត!",
                    ],
                ),
                EditorialCard(
                    SAFE_X0 + 492, 616, 1070, 294, focus_slot=2, accent_rgb=AMBER,
                    tag="RESULT • លទ្ធផល", metric="2×",
                    title_km="លុយបម្រុង ៣ ខែ → អាចរស់បាន ៥–៦ ខែភ្លាមៗ!",
                    body_km="គ្រប់គ្រងចំណាយបាន ទើបគ្រប់គ្រងអារម្មណ៍ និងអនាគតបាន!",
                ),
            ],
        )

    if key == "yt_action_checklist":
        return WarRoomScene(
            key=key,
            kicker="CHAPTER 06 • DOOMSDAY CHECKLIST",
            headline_km="តារាងការពារខ្លួន ៤ ចំណុច — Pause & Save!",
            subtitle_km="អនុវត្តតែ ១ ចំណុចក្នុងសប្តាហ៍នេះ អ្នកនឹងឈានមុខគេឆ្ងាយ",
            accent_rgb=EMERALD,
            check_widget=DoomsdayChecklistWidget(SAFE_X0 + 20, 292, 740, 618),
            evidence=EvidencePanel("scene_d0_hook.jpg", SAFE_X0 + 1234, 292, 336, 618, border_rgb=EMERALD, caption_km="ត្រៀមខ្លួនរួចរាល់!"),
            cards=[
                EditorialCard(
                    SAFE_X0 + 792, 292, 412, 188, focus_slot=0, accent_rgb=EMERALD,
                    tag="STEP 1 & 2", metric="AUDIT",
                    title_km="ដឹង Burn & កាត់ ១",
                    body_km="ច្បាស់ពីលេខអប្បបរមា!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 507, 412, 188, focus_slot=1, accent_rgb=AMBER,
                    tag="STEP 3", metric="AUTO",
                    title_km="សន្សំស្វ័យប្រវត្តិ",
                    body_km="ដកទុកមុនចាយរាល់ខែ!",
                ),
                EditorialCard(
                    SAFE_X0 + 792, 722, 412, 188, focus_slot=2, accent_rgb=COBALT,
                    tag="STEP 4", metric="READY",
                    title_km="CV & Portfolio",
                    body_km="រួចរាល់គ្រប់ឱកាសថ្មី!",
                ),
            ],
        )

    # yt_outro_s4_ep31
    return WarRoomScene(
        key=key,
        kicker="EPISODE 31 SUMMARY & NEXT",
        headline_km="មនុស្សត្រៀមខ្លួនរួច ដើរឆ្លងព្យុះដោយស្ងប់!",
        subtitle_km="Season 4 • Topic #31 — Personal Doomsday Plan",
        accent_rgb=AMBER,
        evidence=EvidencePanel("scene_d4_outro.jpg", SAFE_X0 + 1120, 292, 440, 618, border_rgb=AMBER, caption_km="ជួបគ្នា EP 32!"),
        cards=[
            EditorialCard(
                SAFE_X0 + 20, 292, 520, 316, focus_slot=0, accent_rgb=EMERALD,
                tag="CHECK • SHIELD", metric="6 MO",
                title_km="គោលដៅខែលដែក៖",
                bullets_km=[
                    "• ដឹងពីចំណាយអប្បបរមា",
                    "• បែងចែកលុយ ៣ កញ្ចប់",
                    "• បង្កើនជំនាញបម្រុង!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 570, 292, 520, 316, focus_slot=1, accent_rgb=COBALT,
                tag="4 SYNCED REELS", metric="A–D",
                title_km="ទស្សនា Micro-Reels៖",
                bullets_km=[
                    "• Part A: នាឡិការស់រាន",
                    "• Part B: កំហុស ៣ យ៉ាង",
                    "• Part C & D: ប្រព័ន្ធ & Checklist!",
                ],
            ),
            EditorialCard(
                SAFE_X0 + 20, 638, 1070, 272, focus_slot=2, accent_rgb=AMBER,
                tag="NEXT SUNDAY • EP 32", metric="SOON",
                title_km="ភាគទី ៣២៖ គ្មាននរណាមកជួយសង្គ្រោះអ្នកទេ — ក្រៅពីខ្លួនអ្នកផ្ទាល់!",
                body_km="Comment ប្រាប់៖ លុយបម្រុងអ្នកទប់ទល់បានប៉ុន្មានខែ? Like • Share • Subscribe!",
            ),
        ],
    )

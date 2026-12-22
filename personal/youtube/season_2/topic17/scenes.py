"""
Personal YouTube Season 2 — Topic 17: All 9 Crisp Slate-Teal & Gold Vault Shield Scenes
Topic: មូលនិធិបម្រុង ៦ ខែ៖ ហេតុអ្វីអ្នកប្រាក់ខែ $1,000 ក៏នៅតែខ្លាចឈឺ?
Strict Safe Area X=[160..1760], Y=[96..984] — 100% matched to generate_vo.py visual keys & focus_slots!
"""

from __future__ import annotations

from engine_vault_shield import (
    ALERT_CORAL,
    ICE_TEAL,
    SHIELD_EMERALD,
    VAULT_GOLD,
    EditorialCard,
    EmergencyResilienceCurveWidget,
    FlowArrow,
    SixMonthRunwayTankWidget,
    VaultBucketMatrixWidget,
    VaultScene,
    VaultStickman,
)


def build_topic17_scene(key: str) -> VaultScene:
    if key == "yt_cold_open_vault":
        return VaultScene(
            key=key,
            kicker="VAULT SHIELD • EPISODE 17",
            headline_km="ប្រាក់ខែ $1,000 តែពេលឈឺភ្លាមៗ បែរជារត់ខ្ចីលុយគេ?",
            subtitle_km="បញ្ហាមិនមែនប្រាក់ខែអ្នកតិចទេ — តែមកពីអ្នកគ្មាន «ខែលមូលនិធិបម្រុង» ការពារជីវិត!",
            accent_rgb=ALERT_CORAL,
            cards=[
                EditorialCard(
                    x=420, y=300, w=505, h=300, focus_slot=0, accent_rgb=ALERT_CORAL,
                    tag="ONE EMERGENCY", metric="$0 BUFFER",
                    title_km="ម៉ូតូខូច • អ្នកផ្ទះឈឺភ្លាម!",
                    body_km="ប្រាក់ខែ $1,000/ខែ — តែពេលមានអាសន្ន បែរជាភ័យរត់ខ្ចីលុយគេទាំងយប់!",
                ),
                EditorialCard(
                    x=995, y=300, w=505, h=300, focus_slot=1, accent_rgb=VAULT_GOLD,
                    tag="MISSING SHIELD", metric="NO ARMOR",
                    title_km="គ្មាន «ខែលបម្រុង» ការពារ",
                    body_km="ចំណូលខ្ពស់ប៉ុណ្ណាក៏នៅភ័យដែរ បើចាយអស់រៀងរាល់ខែគ្មានសល់!",
                ),
                EditorialCard(
                    x=420, y=640, w=1080, h=280, focus_slot=2, accent_rgb=SHIELD_EMERALD,
                    tag="CORE TRUTH • បន្ទាយសុវត្ថិភាព", metric="PEACE",
                    title_km="មូលនិធិបម្រុង ៦ ខែ = «ដេកលក់ស្រួល» រាល់យប់!",
                    body_km="មិនមែនដើម្បីក្លាយជាអ្នកមានភ្លាមៗទេ — តែជាការទិញសន្តិភាពផ្លូវចិត្តឲ្យគ្រួសារ!",
                ),
            ],
            arrows=[FlowArrow(x0=934, y0=448, x1=985, y1=448, focus_slot=1, color_rgb=VAULT_GOLD)],
            stickmen=[
                VaultStickman(
                    name="សេដ្ឋ", x=290, foot_y=912, scale=1.08, role="seth",
                    default_pose="think_chin", facing=1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_right"},
                ),
                VaultStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "explain_calm", 1: "point_left", 2: "shield_up"},
                ),
            ],
        )

    if key == "yt_title_cover":
        return VaultScene(
            key=key,
            kicker="SEASON 2 • EPISODE 17 • FINANCIAL SAFETY",
            headline_km="មូលនិធិបម្រុង ៦ ខែ៖ កសាងពី $0 នៅកម្ពុជា!",
            subtitle_km="ធុងសុវត្ថិភាព 3 កម្រិត • ក្រាហ្វភាពធន់ 12 ខែ • គណនីបំបែក 3 កញ្ចប់",
            accent_rgb=SHIELD_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1160, h=280, focus_slot=0, accent_rgb=VAULT_GOLD,
                    tag="EMERGENCY FUND", metric="6 MONTHS",
                    title_km="សន្សំខែលការពារជីវិត មុនចាប់ផ្តើមវិនិយោគធំ!",
                    body_km="លុយបម្រុង 6 ខែជួយឲ្យអ្នកឈររឹងមាំ ទោះបីជួបវិបត្តិសុខភាព ឬបាត់ការងារ!",
                ),
                EditorialCard(
                    x=160, y=620, w=1160, h=300, focus_slot=1, accent_rgb=SHIELD_EMERALD,
                    tag="WHAT YOU WILL BUILD TODAY", metric="3 TIERS",
                    title_km="ប្លង់មេទាំង ៣ ក្នុងវីដេអូនេះ៖",
                    body_km="១. ធុងសុវត្ថិភាព 3 កម្រិត  •  ២. ក្រាហ្វភាពធន់ 12 ខែ  •  ៣. គណនីបំបែក 3 កញ្ចប់",
                ),
            ],
            stickmen=[
                VaultStickman(name="នារី", x=1450, foot_y=912, scale=1.08, role="neary", default_pose="shield_up", facing=-1),
                VaultStickman(name="សេដ្ឋ", x=1670, foot_y=912, scale=1.08, role="seth", default_pose="explain_calm", facing=-1),
            ],
        )

    if key == "yt_runway_tank":
        return VaultScene(
            key=key,
            kicker="CHAPTER 01 • RUNWAY TANK",
            headline_km="ធុងសុវត្ថិភាព ៣ កម្រិត៖ ពី $0 ដល់ $3,000+!",
            subtitle_km="ឧទាហរណ៍ចំណាយចាំបាច់ $500/ខែ — កសាងម្តងមួយជំហានដោយមិនតានតឹង",
            accent_rgb=VAULT_GOLD,
            tank_widget=SixMonthRunwayTankWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=ICE_TEAL,
                    tag="TIER #1 • STARTER", metric="$500",
                    title_km="1 ខែដំបូង — ឈប់ភ័យ",
                    body_km="ការពាររឿងតូចតាចប្រចាំថ្ងៃ!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=VAULT_GOLD,
                    tag="TIER #2 • SHIELD", metric="$1,500",
                    title_km="3 ខែ — ខែលការងារ",
                    body_km="មានពេលរកការងារថ្មីស្រួល!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SHIELD_EMERALD,
                    tag="TIER #3 • FORTRESS", metric="$3,000",
                    title_km="6 ខែ — បន្ទាយសេរីភាព",
                    body_km="មិនបាច់ទ្រាំការងារពុលទៀត!",
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_up"},
                ),
            ],
        )

    if key == "yt_three_fund_mistakes":
        return VaultScene(
            key=key,
            kicker="CHAPTER 02 • 3 MISTAKES",
            headline_km="កំហុស ៣ យ៉ាងដែលធ្វើឲ្យលុយបម្រុងអ្នករលាយអស់!",
            subtitle_km="បើអ្នកធ្វើរឿងទាំង ៣ នេះ ពេលមានអាសន្នពិតប្រាកដ អ្នកនឹងគ្មានលុយប្រើទេ",
            accent_rgb=ALERT_CORAL,
            cards=[
                EditorialCard(
                    x=160, y=300, w=1295, h=182, focus_slot=0, accent_rgb=ALERT_CORAL,
                    tag="MISTAKE #1 • MIXING", metric="ACCIDENTAL",
                    title_km="១. ទុកលុយបម្រុងលាយជាមួយកាតចាយប្រចាំថ្ងៃ",
                    body_km="ពេលឃើញលេខធំក្នុងអែប អ្នកនឹងច្រឡំចាយទិញរបស់លេងអស់ដោយមិនដឹងខ្លួន!",
                ),
                EditorialCard(
                    x=160, y=514, w=1295, h=182, focus_slot=1, accent_rgb=VAULT_GOLD,
                    tag="MISTAKE #2 • LOCKED", metric="ILLIQUID",
                    title_km="២. យកលុយបម្រុងទៅកប់ក្នុងដី ឬភាគហ៊ុនប្រថុយ",
                    body_km="ពេលត្រូវការលុយម៉ោង ២ យប់ ដកមកបង់មន្ទីរពេទ្យភ្លាមៗមិនបានទេ!",
                ),
                EditorialCard(
                    x=160, y=728, w=1295, h=192, focus_slot=2, accent_rgb=ICE_TEAL,
                    tag="MISTAKE #3 • FAKE NEED", metric="PROMO TRAP",
                    title_km="៣. ច្រឡំថា «ប្រូម៉ូសិនបញ្ចុះតម្លៃ» ជារឿងបន្ទាន់!",
                    body_km="មូលនិធិបម្រុងគឺសម្រាប់តែសុខភាព ផ្ទះ & ការងារប៉ុណ្ណោះ!",
                    bar_ratio=0.88,
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="នារី", x=1635, foot_y=912, scale=1.08, role="neary",
                    default_pose="think_chin", facing=-1,
                    pose_by_slot={0: "think_chin", 1: "explain_calm", 2: "point_left"},
                ),
            ],
        )

    if key == "yt_resilience_curve":
        return VaultScene(
            key=key,
            kicker="CHAPTER 03 • 12-MONTH STRESS CURVE",
            headline_km="កម្រិតស្ត្រេស ១២ ខែ៖ គ្មានបម្រុង vs មានបម្រុង ៦ ខែ!",
            subtitle_km="លុយបម្រុង = ការទិញ «សន្តិភាពផ្លូវចិត្ត» សម្រាប់ខ្លួនឯង & គ្រួសារ",
            accent_rgb=SHIELD_EMERALD,
            curve_widget=EmergencyResilienceCurveWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=ALERT_CORAL,
                    tag="$0 BUFFER", metric="PANIC",
                    title_km="ស្ត្រេស & បំណុលឡើងខ្ពស់",
                    body_km="រឿងអាសន្នតែ 1 ធ្វើឲ្យជាប់បំណុល!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=SHIELD_EMERALD,
                    tag="6-MO SHIELD", metric="CALM",
                    title_km="ចិត្តស្ងប់ & ដោះស្រាយឆ្លាត",
                    body_km="គ្មានការប្រាក់កាត • ខួរក្បាលត្រជាក់!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=VAULT_GOLD,
                    tag="REAL WEALTH", metric="SLEEP",
                    title_km="សន្តិភាពចិត្ត គឺទ្រព្យធំបំផុត",
                    body_km="មិនមែនដើម្បីបង្អួតអ្នកណាទេ!",
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_up"},
                ),
            ],
        )

    if key == "yt_start_from_zero":
        return VaultScene(
            key=key,
            kicker="CHAPTER 04 • START FROM $0",
            headline_km="របៀបចាប់ផ្តើមពី $0 — គ្មានអាថ៌កំបាំងទេ មានតែប្រព័ន្ធ!",
            subtitle_km="ចាប់ផ្តើមតូច + ជាប់លាប់ = ផ្លាស់ប្តូរជីវិតក្នុង ១ ឆ្នាំ",
            accent_rgb=ICE_TEAL,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=298, focus_slot=0, accent_rgb=ICE_TEAL,
                    tag="STEP #1 • BARE MINIMUM", metric="NEEDS ONLY",
                    title_km="គណនាតែចំណាយចាំបាច់៖",
                    bullets_km=[
                        "• ថ្លៃផ្ទះ • អាហារ • ទឹកភ្លើង • ធ្វើដំណើរ",
                        "• មិនបូកកាហ្វេប្រចាំថ្ងៃ ឬដើរលេង!",
                        "• ឧទាហរណ៍៖ $500/ខែ → គោលដៅ $3,000",
                    ],
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=298, focus_slot=1, accent_rgb=VAULT_GOLD,
                    tag="STEP #2 • AUTO-SAVE", metric="PAYDAY 1ST",
                    title_km="កាត់ស្វ័យប្រវត្តិថ្ងៃបើកប្រាក់ខែ៖",
                    bullets_km=[
                        "• កាត់ 10% ឬ $50 ភ្លាមពេលលុយចូល",
                        "• «ចាំសល់ទើបសន្សំ» = មិនដែលសល់!",
                        "• ធ្វើឲ្យងាយស្រួល មិនបាច់គិតច្រើន",
                    ],
                ),
                EditorialCard(
                    x=160, y=640, w=1356, h=280, focus_slot=2, accent_rgb=SHIELD_EMERALD,
                    tag="CONSISTENCY • ថាមពលនៃភាពជាប់លាប់", metric="1 YEAR",
                    title_km="ចាប់ផ្តើមពីតូចក៏បាន — ឲ្យតែធ្វើជាប់លាប់រាល់ខែ!",
                    body_km="១ ឆ្នាំក្រោយ អ្នកនឹងភ្ញាក់ផ្អើលនឹងសន្តិភាពផ្លូវចិត្តដែលលេខក្នុងគណនីបម្រុងផ្តល់ឲ្យ!",
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_up"},
                ),
            ],
        )

    if key == "yt_vault_matrix":
        return VaultScene(
            key=key,
            kicker="CHAPTER 05 • 3 BUCKETS",
            headline_km="តារាងបំបែកគណនី ៣ កញ្ចប់ — សុវត្ថិភាព + មានផល!",
            subtitle_km="បំពេញបន្ទាយ 6 ខែឲ្យពេញសិន មុនវិនិយោគលុយធំ",
            accent_rgb=SHIELD_EMERALD,
            matrix_widget=VaultBucketMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1016, y=300, w=510, h=190, focus_slot=0, accent_rgb=ICE_TEAL,
                    tag="BUCKET #1 • LIQUID", metric="24 / 7",
                    title_km="គណនីបំបែកដាច់ពីកាត",
                    body_km="ទុក 1 ខែដំបូង — ដកប្រើបានភ្លាម!",
                ),
                EditorialCard(
                    x=1016, y=514, w=510, h=190, focus_slot=1, accent_rgb=VAULT_GOLD,
                    tag="BUCKET #2 • YIELD", metric="HIGH INT",
                    title_km="គណនីការប្រាក់ខ្ពស់ / ខ្លី",
                    body_km="ទុកខែទី 2–3 កុំឲ្យលុយដេកស្ងៀម!",
                ),
                EditorialCard(
                    x=1016, y=728, w=510, h=192, focus_slot=2, accent_rgb=SHIELD_EMERALD,
                    tag="BUCKET #3 • INVEST", metric="6 MO FULL",
                    title_km="ពេញ 6 ខែ → ទើបវិនិយោគ",
                    body_km="វិនិយោគដោយគ្មានភាពភ័យខ្លាច!",
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="សេដ្ឋ", x=1650, foot_y=912, scale=1.06, role="seth",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "explain_calm", 2: "shield_up"},
                ),
            ],
        )

    if key == "yt_real_vs_fake_emergency":
        return VaultScene(
            key=key,
            kicker="CHAPTER 06 • REAL VS FAKE",
            headline_km="តើពេលណាទើប «អាចដកប្រើ» មូលនិធិបម្រុងបាន?",
            subtitle_km="ប្រើឲ្យត្រូវគោលបំណង ហើយបំពេញឡើងវិញភ្លាមពេលមានលទ្ធភាព!",
            accent_rgb=VAULT_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=660, h=380, focus_slot=0, accent_rgb=SHIELD_EMERALD,
                    tag="REAL EMERGENCY • ប្រើបាន", metric="YES ✓",
                    title_km="ករណីអាសន្នពិតប្រាកដ៖",
                    bullets_km=[
                        "• ឈឺថ្កាត់ ឬ ចូលមន្ទីរពេទ្យបន្ទាន់",
                        "• បាត់បង់ការងារ / កាត់ប្រាក់ខែ",
                        "• ជួសជុលម៉ូតូ/ផ្ទះចាំបាច់",
                    ],
                    bar_ratio=0.92,
                ),
                EditorialCard(
                    x=856, y=300, w=660, h=380, focus_slot=1, accent_rgb=ALERT_CORAL,
                    tag="FAKE EMERGENCY • ហាមប្រើ", metric="NO ✕",
                    title_km="រឿងមិនមែនអាសន្ន៖",
                    bullets_km=[
                        "• ទូរស័ព្ទម៉ូដថ្មី ឬ កាបូបប្រ៊េន",
                        "• ដើរលេងវិស្សមកាលក្រៅប្រទេស",
                        "• ប្រូម៉ូសិនបញ្ចុះតម្លៃចុងឆ្នាំ",
                    ],
                    bar_ratio=0.25,
                ),
                EditorialCard(
                    x=160, y=714, w=1356, h=206, focus_slot=2, accent_rgb=VAULT_GOLD,
                    tag="REFILL RULE • ច្បាប់បំពេញវិញ", metric="PRIORITY #1",
                    title_km="ដកប្រើរួច សូមបំពេញវាឡើងវិញជាអាទិភាពទី ១ ដើម្បីឲ្យខែលនៅតែរឹងមាំ!",
                ),
            ],
            stickmen=[
                VaultStickman(
                    name="នារី", x=1645, foot_y=912, scale=1.06, role="neary",
                    default_pose="explain_calm", facing=-1,
                    pose_by_slot={0: "point_left", 1: "think_chin", 2: "shield_up"},
                ),
            ],
        )

    # yt_five_vault_rules_outro
    return VaultScene(
        key=key,
        kicker="CHAPTER 07 • 5 GOLDEN RULES & OUTRO",
        headline_km="ច្បាប់មាស ៥ ចំណុច មូលនិធិបម្រុង ៦ ខែ — Pause & Screenshot!",
        subtitle_km="រក្សាទុកអនុវត្តចាប់ពីថ្ងៃបើកប្រាក់ខែក្រោយនេះទៅ!",
        accent_rgb=SHIELD_EMERALD,
        cards=[
            EditorialCard(
                x=160, y=300, w=630, h=350, focus_slot=0, accent_rgb=ICE_TEAL,
                tag="RULES 1 – 3 • BUILD", metric="1 • 2 • 3",
                title_km="៣ ច្បាប់កសាងខែល",
                bullets_km=[
                    "១. គណនាតែចំណាយចាំបាច់ប្រចាំខែ",
                    "២. បំពេញ 1 ខែដំបូង → 3 ខែ → 6 ខែ",
                    "៣. បំបែកគណនីដាច់ពីកាតចាយ!",
                ],
            ),
            EditorialCard(
                x=822, y=300, w=630, h=350, focus_slot=1, accent_rgb=SHIELD_EMERALD,
                tag="RULES 4 – 5 • PROTECT", metric="4 • 5",
                title_km="២ ច្បាប់ការពារបន្ទាយ",
                bullets_km=[
                    "៤. Auto-Save ភ្លាមថ្ងៃបើកប្រាក់ខែ",
                    "៥. ប្រើតែអាសន្នពិត & បំពេញវិញភ្លាម",
                    "→ ដេកលក់ស្រួលរាល់យប់!",
                ],
            ),
            EditorialCard(
                x=160, y=684, w=1292, h=236, focus_slot=2, accent_rgb=VAULT_GOLD,
                tag="EPISODE 18 NEXT • SUBSCRIBE", metric="LIKE & SUB",
                title_km="ភាគទី ១៨៖ ចេះនិយាយពាក្យ «ទេ» ដោយមិនមានអារម្មណ៍ខុស!",
                body_km="Comment ប្រាប់ថាមូលនិធិបម្រុងអ្នកបានប៉ុន្មានខែហើយ? Subscribe តាមដានភាគបន្ទាប់!",
            ),
        ],
        stickmen=[
            VaultStickman(name="នារី", x=1555, foot_y=912, scale=1.02, role="neary", default_pose="shield_up", facing=-1),
            VaultStickman(name="សេដ្ឋ", x=1705, foot_y=912, scale=1.02, role="seth", default_pose="shield_up", facing=-1),
        ],
    )

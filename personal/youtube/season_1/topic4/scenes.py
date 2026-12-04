"""
Personal YouTube Season 1 — Topic 4: 9 Warm Terracotta Craft Studio Scenes
Topic: លុយតូចៗដែលស៊ីលុយធំ! របៀបបិទរន្ធលេចធ្លាយលុយ & សល់ជាង $2,000 ក្នុង ១ ឆ្នាំ
All visual elements strictly respect Safe Area X=[160..1760], Y=[96..984] with zero overlap.
"""

from __future__ import annotations

from engine_leaks import (
    LEAK_CRIMSON,
    LEAK_EMERALD,
    LEAK_ESPRESSO,
    LEAK_GOLD,
    LEAK_RUST,
    LEAK_SKY,
    CompoundLeakChartWidget,
    EditorialCard,
    FlowArrow,
    LeakScene,
    LeakStickman,
    LeakyBucketWidget,
    SwapMatrixWidget,
)


def build_topic4_scene(key: str) -> LeakScene:
    # ───────── SCENE 1: COLD OPEN — THE MYSTERY OF VANISHING MONEY ─────────
    if key == "yt_cold_open_receipt":
        return LeakScene(
            key=key,
            kicker="SMART MONEY • EPISODE 04",
            headline_km="អត់បានទិញអីធំដុំសោះ តែចុងខែបាត់ $150–$200 ទៅណាអស់?",
            subtitle_km="អាថ៌កំបាំងនៃប្រវត្តិស្កេន KHQR៖ លុយតូចៗដែលមើលទៅដូចគ្មានតម្លៃ កំពុងលេបលុយធំរាល់ថ្ងៃ!",
            accent_rgb=LEAK_RUST,
            cards=[
                EditorialCard(
                    x=430, y=300, w=500, h=305, focus_slot=0, accent_rgb=LEAK_RUST,
                    tag="MONTH-END SHOCK", metric="-$200?!",
                    title_km="មិនបានទិញរបស់ថ្លៃ តែលុយរលាយបាត់!",
                    body_km="អត់ទិញទូរស័ព្ទថ្មី អត់ទិញកាបូបប្រ៊េន តែបើកមើលកុងធនាគារចុងខែ ស្រាប់តែបាត់លុយ!",
                ),
                EditorialCard(
                    x=990, y=300, w=500, h=305, focus_slot=1, accent_rgb=LEAK_CRIMSON,
                    tag="KHQR HISTORY • ប្រវត្តិស្កេន", metric="$1 – $3",
                    title_km="ភ្ញាក់ផ្អើល៖ សុទ្ធតែលុយតូចៗ!",
                    body_km="កាហ្វេ $2.50  •  ថ្លៃដឹកជញ្ជូន $1  •  នំហូបលេង $2 — ឃើញតិចៗ តែបូកគ្នាមិននឹកស្មាន!",
                ),
                EditorialCard(
                    x=430, y=638, w=1060, h=280, focus_slot=2, accent_rgb=LEAK_EMERALD,
                    tag="CORE PRINCIPLE • គោលការណ៍ពិត", metric="PLUG LEAKS",
                    title_km="នាវាមិនដែលលិចដោយសាររលកធំតែ ១ មុខទេ!",
                    body_km="តែវាលិចដោយសារប្រហោងលេចទឹកតូចៗ ដែលយើងមើលរំលងរាល់ថ្ងៃ — បិទវាឲ្យទាន់!",
                ),
            ],
            arrows=[
                FlowArrow(x0=936, y0=452, x1=984, y1=452, focus_slot=1, color_rgb=LEAK_CRIMSON),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=290, foot_y=912, scale=1.04, role="rith",
                    default_pose="holding_coffee",
                    poses_by_slot={0: "holding_coffee", 1: "shocked_receipt", 2: "plug_leak"},
                    facing=1,
                ),
                LeakStickman(
                    name="ស្រីនាង", x=1630, foot_y=912, scale=1.04, role="sreyneang",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_smart", 2: "plug_leak"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 2: EDITORIAL TITLE COVER ─────────
    if key == "yt_title_cover":
        return LeakScene(
            key=key,
            kicker="SEASON 1 • EPISODE 4 • MICRO-LEAKS AUDIT",
            headline_km="លុយតូចៗដែលស៊ីលុយធំ! បិទរន្ធលេចធ្លាយ សល់ $2,000+/ឆ្នាំ",
            subtitle_km="វិធីឈប់ឲ្យលុយរលាយបាត់រាល់ខែ ដោយមិនបាច់ត្បិតត្បៀតរហូតរស់ពិបាកចិត្ត",
            accent_rgb=LEAK_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=1140, h=290, focus_slot=0, accent_rgb=LEAK_EMERALD,
                    tag="KEEP MORE OF YOUR SALARY", metric="+$2,160 / YR",
                    title_km="សន្សំបានជាង $2,000 ក្នុង ១ ឆ្នាំដោយមិនបាច់រកប្រាក់ខែថែម",
                    body_km="ដឹងមុខប្រហោងលុយសម្ងាត់ទាំង ៥ នៅកម្ពុជា និងដូរទម្លាប់តែបន្តិចដើម្បីរក្សាលុយធំ!",
                ),
                EditorialCard(
                    x=160, y=630, w=1140, h=290, focus_slot=1, accent_rgb=LEAK_GOLD,
                    tag="WHAT YOU WILL LEARN TODAY", metric="4 CHAPTERS",
                    title_km="មេរៀនសំខាន់ៗទាំង ៤ ដែលអ្នកនឹងទទួលបានក្នុងវីដេអូនេះ",
                    body_km="១. ធុងប្រាក់ខែធ្លុះ  •  ២. រន្ធលុយទាំង ៥  •  ៣. គណិតវិទ្យា $10,800  •  ៤. ដោះដូរឆ្លាតវៃ & ត្រួតពិនិត្យ ៣ ថ្ងៃ",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=1445, foot_y=912, scale=0.98, role="rith",
                    default_pose="holding_coffee",
                    poses_by_slot={0: "plug_leak", 1: "celebrate_vault"},
                    facing=-1,
                ),
                LeakStickman(
                    name="ស្រីនាង", x=1650, foot_y=912, scale=0.98, role="sreyneang",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "celebrate_vault"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 3: CH 1 — THE LEAKY SALARY BUCKET ─────────
    if key == "yt_leaky_bucket":
        return LeakScene(
            key=key,
            kicker="CHAPTER 01 • THE LEAKY BUCKET",
            headline_km="ធុងប្រាក់ខែធ្លុះ៖ ហេតុអ្វីឡើងប្រាក់ខែហើយ នៅតែអស់លុយ?",
            subtitle_km="មុននឹងដាក់ទឹកបន្ថែមចូលក្នុងធុង ត្រូវបិទប្រហោងនៅបាតធុងជាមុនសិន!",
            accent_rgb=LEAK_RUST,
            bucket_widget=LeakyBucketWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LEAK_SKY,
                    tag="SALARY INFLOW", metric="DAY 01",
                    title_km="ខំដងទឹកដាក់ចូលធុងរាល់ខែ",
                    body_km="ធ្វើការហត់ពេញ ១ ខែ តែបាតធុងកំពុងស្រក់ចេញរាល់ម៉ោង!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=LEAK_CRIMSON,
                    tag="THE EARNING TRAP", metric="$500 → $1K",
                    title_km="ធុងធ្លុះ = ដាក់បន្ថែមក៏អស់ដដែល",
                    body_km="ឡើងប្រាក់ខែ ២ ដង ក៏ទម្លាប់លេចធ្លាយកើនតាម ២ ដង!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=LEAK_EMERALD,
                    tag="THE REAL FIX", metric="SEAL HOLES",
                    title_km="បិទរន្ធតូចៗ = លុយសល់កើនភ្លាម!",
                    body_km="មិនបាច់ធ្វើការថែមម៉ោង ក៏សល់លុយសន្សំរាល់ខែ!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="ស្រីនាង", x=1650, foot_y=912, scale=0.95, role="sreyneang",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_smart", 2: "plug_leak"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 4: CH 2 — THE 5 MICRO-LEAKS IN CAMBODIA ─────────
    if key == "yt_five_micro_leaks":
        return LeakScene(
            key=key,
            kicker="CHAPTER 02 • 5 HIDDEN MICRO-LEAKS",
            headline_km="រន្ធលេចលុយសម្ងាត់ទាំង ៥ ដែលស៊ីប្រាក់ខែនៅកម្ពុជា",
            subtitle_km="ចំណាយប្រចាំថ្ងៃដែលមើលទៅតូចតាច តែកាត់បំបែកគណនីធនាគារអ្នកជារៀងរាល់សប្តាហ៍",
            accent_rgb=LEAK_CRIMSON,
            cards=[
                EditorialCard(
                    x=160, y=300, w=630, h=296, focus_slot=0, accent_rgb=LEAK_RUST,
                    tag="LEAK #1 • 2 CUPS / DAY", metric="$180 / MO",
                    title_km="១. កាហ្វេព្រឹក + តែគុជរសៀល",
                    body_km="$2.50–$3.50/កែវ × ២ កែវ/ថ្ងៃ ≈ $6/ថ្ងៃ → បាត់ $180 ក្នុង ១ ខែដោយអត់ដឹង!",
                ),
                EditorialCard(
                    x=826, y=300, w=630, h=296, focus_slot=1, accent_rgb=LEAK_GOLD,
                    tag="LEAK #2 • DELIVERY FEES", metric="$30–$50/MO",
                    title_km="២. ថ្លៃដឹកអាហារ & ទិញថែមឲ្យ Free Ship",
                    body_km="ម្តងតែ $1.50 តែកម្ម៉ង់ ២០ ដង/ខែ + ទិញអាហារបន្ថែមឲ្យគ្រប់លក្ខខណ្ឌ Free ដឹក!",
                ),
                EditorialCard(
                    x=160, y=624, w=630, h=296, focus_slot=2, accent_rgb=LEAK_ESPRESSO,
                    tag="LEAK #3 • SILENT SUBS", metric="AUTO-PAY",
                    title_km="៣. សេវាកម្មប្រចាំខែដែលឈប់ប្រើហើយ",
                    body_km="App កែរូប ភាពយន្ត Cloud ឬហ្គេម ដែលភ្លេច Cancel → កាត់កុងស្វ័យប្រវត្តិរាល់ខែ!",
                ),
                EditorialCard(
                    x=826, y=624, w=630, h=296, focus_slot=3, accent_rgb=LEAK_CRIMSON,
                    tag="LEAKS #4–5 • MART & FLASH SALE", metric="$5–$10/TIME",
                    title_km="៤–៥. ចូលម៉ាតទិញនំ & Flash Sale ពេលយប់",
                    body_km="ចូលម៉ាតទិញតែទឹក ១ ដប តែចេញមកកាន់ថង់នំ + ទិញរបស់អនឡាញតូចៗពេលយប់!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=1625, foot_y=912, scale=0.98, role="rith",
                    default_pose="shocked_receipt",
                    poses_by_slot={0: "holding_coffee", 1: "shocked_receipt", 2: "point_left", 3: "shocked_receipt"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 5: CH 3 — THE SCARY COMPOUND MATH ($6 -> $10,800) ─────────
    if key == "yt_compound_math":
        return LeakScene(
            key=key,
            kicker="CHAPTER 03 • COMPOUND LEAK MATH",
            headline_km="គណិតវិទ្យាគួរឲ្យភ្ញាក់ផ្អើល៖ ពី $6/ថ្ងៃ → ក្លាយជា $10,800!",
            subtitle_km="លុយធំមិនដែលបាត់ដោយសារការទិញធំ ១ លើកទេ — តែបាត់ពីលុយតូចៗគុណនឹងពេលវេលា",
            accent_rgb=LEAK_ESPRESSO,
            chart_widget=CompoundLeakChartWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LEAK_GOLD,
                    tag="DAY TO MONTH", metric="$6 → $180",
                    title_km="តូចក្នុង ១ ថ្ងៃ តែធំពេលចុងខែ",
                    body_km="ចំណាយតែ $6/ថ្ងៃ ក្លាយជា $180 រាល់ចុងខែ!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=LEAK_CRIMSON,
                    tag="1 YEAR OPPORTUNITY COST", metric="$2,160 / YR",
                    title_km="១ ឆ្នាំ = ម៉ូតូថ្មី ឬ ទុនរកស៊ី!",
                    body_km="បើកាត់បន្ថយតែពាក់កណ្តាល ក៏សល់ជាង $1,000 ដែរ!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=LEAK_ESPRESSO,
                    tag="5-YEAR WEALTH DRAIN", metric="$10,800!",
                    title_km="៥ ឆ្នាំបាត់ជាង ១ ម៉ឺនដុល្លារ!",
                    body_km="ប្ដូរទម្លាប់តូចថ្ងៃនេះ = ការពារទ្រព្យ $10,800!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="ស្រីនាង", x=1650, foot_y=912, scale=0.95, role="sreyneang",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "explain_smart", 2: "celebrate_vault"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 6: CH 4 — 3 SMART SWAPS (NOT MISERABLE CUTTING) ─────────
    if key == "yt_smart_swaps":
        return LeakScene(
            key=key,
            kicker="CHAPTER 04 • SMART SWAPS SYSTEM",
            headline_km="វិធីដោះដូរឆ្លាតវៃ ៣ យ៉ាង — សន្សំ $150+/ខែ ដោយមិនវេទនា!",
            subtitle_km="មិនបាច់ឈប់ចាយទាំងស្រុងទេ — គ្រាន់តែប្តូរទម្លាប់តែបន្តិច អ្នកនៅតែរីករាយហើយសល់លុយច្រើន!",
            accent_rgb=LEAK_EMERALD,
            swap_widget=SwapMatrixWidget(x=160, y=300, w=820, h=620),
            cards=[
                EditorialCard(
                    x=1012, y=300, w=508, h=192, focus_slot=0, accent_rgb=LEAK_RUST,
                    tag="SWAP #1 • WEEKDAY BREW", metric="+$70 / MO",
                    title_km="កាហ្វេប្រចាំថ្ងៃ → ឆុងនៅផ្ទះ ៥ ថ្ងៃ",
                    body_km="ទុកផឹកកាហ្វេប្រ៊េនឆ្ងាញ់នៅចុងសប្តាហ៍!",
                ),
                EditorialCard(
                    x=1012, y=514, w=508, h=192, focus_slot=1, accent_rgb=LEAK_GOLD,
                    tag="SWAP #2 • GROUP ORDER", metric="+$30 / MO",
                    title_km="បំបែកថ្លៃដឹក & ដើរទិញជិតៗ",
                    body_km="កម្ម៉ង់ជុំមិត្តរួមការងារ កុំទិញថែមឲ្យគ្រប់ Free Ship!",
                ),
                EditorialCard(
                    x=1012, y=728, w=508, h=192, focus_slot=2, accent_rgb=LEAK_EMERALD,
                    tag="SWAP #3 • 48-HR WAIT RULE", metric="+$50 / MO",
                    title_km="រង់ចាំ ៤៨ ម៉ោងមុនចុចទិញ",
                    body_km="២ ថ្ងៃក្រោយលែងចង់បាន = សល់ $50 ភ្លាមៗ!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=1650, foot_y=912, scale=0.95, role="rith",
                    default_pose="plug_leak",
                    poses_by_slot={0: "plug_leak", 1: "explain_smart", 2: "celebrate_vault"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 7: CH 5 — THE 3-DAY ZERO-JUDGMENT LEAK AUDIT ─────────
    if key == "yt_three_day_audit":
        return LeakScene(
            key=key,
            kicker="CHAPTER 05 • 3-DAY AUDIT",
            headline_km="វិធីត្រួតពិនិត្យលុយលេចធ្លាយ ៣ ថ្ងៃ — រកឃើញប្រហោងភ្លាម!",
            subtitle_km="មិនបាច់ធ្វើបញ្ជីស្មុគស្មាញ ១ ខែទេ — គ្រាន់តែកត់ការចាយក្រោម $10 ចំនួន ៣ ថ្ងៃប៉ុណ្ណោះ",
            accent_rgb=LEAK_RUST,
            cards=[
                EditorialCard(
                    x=160, y=296, w=1298, h=174, focus_slot=0, accent_rgb=LEAK_GOLD,
                    tag="DAY 1–3 • TRACK UNDER $10", metric="3 DAYS ONLY",
                    title_km="១. កត់ទុករាល់ការចាយក្រោម $10 រយៈពេល ៣ ថ្ងៃជាប់គ្នា",
                    body_km="កត់ក្នុង Notes ទូរស័ព្ទភ្លាមៗពេលស្កេន (កុំទាន់ស្តីបន្ទោសខ្លួនឯង ឬកាត់បន្ថយអីទាំងអស់!)",
                ),
                EditorialCard(
                    x=160, y=502, w=1298, h=188, focus_slot=1, accent_rgb=LEAK_CRIMSON,
                    tag="NIGHT 3 • CIRCLE LOW-JOY SPENDS", metric="PLUG TOP 2",
                    title_km="២. យប់ថ្ងៃទី ៣ គូសរង្វង់ការចាយ «ចាយហើយអត់សូវមានន័យ»",
                    body_km="ជ្រើសរើសបិទតែ ២ ចំណុចធំបំផុតសិន — ងាយធ្វើជាប់ & សល់លុយភ្លាមដោយមិនធុញថប់!",
                ),
                EditorialCard(
                    x=160, y=722, w=1298, h=196, focus_slot=2, accent_rgb=LEAK_EMERALD,
                    tag="10-MIN BANK AUDIT • CANCEL AUTO-PAY", metric="SAVE $100+",
                    title_km="៣. បើកមើលកន្លែងកាត់លុយស្វ័យប្រវត្តិក្នុង Bank App រួច Cancel ចោល!",
                    body_km="ចំណាយពេលតែ ១០ នាទីលុប App ដែលឈប់ប្រើ → ជួយសង្គ្រោះលុយរាប់រយដុល្លារក្នុង ១ ឆ្នាំ!",
                    bar_ratio=1.0,
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=1625, foot_y=912, scale=0.98, role="rith",
                    default_pose="explain_smart",
                    poses_by_slot={0: "explain_smart", 1: "point_left", 2: "plug_leak"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 8: CH 6 — THE GUILT-FREE FUN BUDGET ─────────
    if key == "yt_guilt_free_treat":
        return LeakScene(
            key=key,
            kicker="CHAPTER 06 • GUILT-FREE SYSTEM",
            headline_km="កុំត្បិតរហូតវេទនា៖ រក្សា «កញ្ចប់លុយរីករាយ» & ប្រមូលលុយសុក្រ!",
            subtitle_km="វិធីសន្សំដែលធ្វើឲ្យអ្នករស់នៅសប្បាយចិត្តផង និងឃើញលុយសន្សំកើនឡើងរាល់សប្តាហ៍ផង",
            accent_rgb=LEAK_EMERALD,
            cards=[
                EditorialCard(
                    x=160, y=306, w=630, h=438, focus_slot=0, accent_rgb=LEAK_GOLD,
                    tag="WEEKLY FUN POCKET • រីករាយដោយឥតខុស", metric="$20–$25/WK",
                    title_km="កញ្ចប់ចាយរីករាយប្រចាំសប្តាហ៍",
                    body_km="• ដាក់ $20–$25 ទុកសម្រាប់កាហ្វេប្រ៊េន ឬ នំចំណី\n• ចាយក្នុងដែនកំណត់ដោយអត់មានអារម្មណ៍ខុស\n• រីករាយបានយូរ មិនបោះបង់កណ្តាលទី!",
                    bar_ratio=0.75,
                ),
                EditorialCard(
                    x=826, y=306, w=630, h=438, focus_slot=1, accent_rgb=LEAK_EMERALD,
                    tag="FRIDAY SWEEP • បាញ់លុយសល់ថ្ងៃសុក្រ", metric="AUTO SAVE",
                    title_km="ប្រមូលលុយសល់ល្ងាចថ្ងៃសុក្រ!",
                    body_km="• រៀងរាល់ល្ងាចថ្ងៃសុក្រ ឆែកមើលកុងស្កេនប្រចាំថ្ងៃ\n• បាញ់លុយតូចៗដែលសល់ចូលកុងសន្សំភ្លាម\n• ១ ខែ + $200 → ១ ឆ្នាំ + $2,400!",
                    bar_ratio=1.0,
                ),
                EditorialCard(
                    x=160, y=776, w=1296, h=144, focus_slot=-1, accent_rgb=LEAK_RUST,
                    tag="GOLDEN MINDSET", metric="JOY + WEALTH",
                    title_km="សន្សំលុយឆ្លាតវៃ មិនមែនរស់វេទនាទេ — តែគឺការឈប់ចាយលើរឿងអត់បានការ ដើម្បីទិញក្តីសុបិនធំ!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="ស្រីនាង", x=1625, foot_y=912, scale=0.98, role="sreyneang",
                    default_pose="explain_smart",
                    poses_by_slot={0: "holding_coffee", 1: "celebrate_vault"},
                    facing=-1,
                ),
            ],
        )

    # ───────── SCENE 9: CH 7 — 5 GOLDEN LEAK-PLUGGING RULES & OUTRO ─────────
    if key == "yt_five_leak_rules":
        return LeakScene(
            key=key,
            kicker="CHAPTER 07 • ACTION CHECKLIST & OUTRO",
            headline_km="ច្បាប់មាស ៥ ចំណុចបិទរន្ធលេចលុយ — Pause & Screenshot!",
            subtitle_km="ចាប់ផ្តើមពីថ្ងៃស្អែក ដើម្បីរក្សាលុយ $2,000+ ទុកសម្រាប់អនាគតរបស់អ្នក",
            accent_rgb=LEAK_GOLD,
            cards=[
                EditorialCard(
                    x=160, y=300, w=612, h=394, focus_slot=0, accent_rgb=LEAK_RUST,
                    tag="RULES 1 – 3 • FIND & STOP LEAKS", metric="1 • 2 • 3",
                    title_km="៣ ច្បាប់ស្វែងរក & បិទរន្ធលេចលុយ",
                    body_km="១. ត្រួតពិនិត្យការចាយក្រោម $10 ចំនួន ៣ ថ្ងៃ\n២. Cancel សេវាកម្មប្រចាំខែដែលឈប់ប្រើ\n៣. អនុវត្តច្បាប់រង់ចាំ ៤៨ ម៉ោងមុនទិញអនឡាញ",
                ),
                EditorialCard(
                    x=804, y=300, w=612, h=394, focus_slot=1, accent_rgb=LEAK_EMERALD,
                    tag="RULES 4 – 5 • SMART HABITS", metric="4 • 5",
                    title_km="២ ច្បាប់សន្សំដោយក្តីរីករាយ",
                    body_km="៤. ដោះដូរឆ្លាតវៃ កុំរឹតត្បិតរហូតវេទនាចិត្ត\n៥. ទុកកញ្ចប់សប្បាយ & បាញ់លុយសល់ថ្ងៃសុក្រ\n→ សល់ជាង $2,000+ ក្នុង ១ ឆ្នាំ!",
                ),
                EditorialCard(
                    x=160, y=724, w=1256, h=196, focus_slot=2, accent_rgb=LEAK_ESPRESSO,
                    tag="COMMUNITY QUESTION • EPISODE 5 NEXT", metric="LIKE & SUB",
                    title_km="រាល់ថ្ងៃលុយតូចមួយណាដែលស៊ីលុយអ្នកច្រើនជាងគេ? Comment ខាងក្រោម!",
                    body_km="កុំភ្លេចចុច Like & Subscribe ដើម្បីតាមដានភាគទី ៥៖ ក្តីស្រឡាញ់មិនមែនទាល់តែរបស់ថ្លៃ!",
                ),
            ],
            stickmen=[
                LeakStickman(
                    name="រិទ្ធ", x=1532, foot_y=912, scale=0.88, role="rith",
                    default_pose="plug_leak",
                    poses_by_slot={0: "plug_leak", 1: "explain_smart", 2: "celebrate_vault"},
                    facing=-1,
                ),
                LeakStickman(
                    name="ស្រីនាង", x=1684, foot_y=912, scale=0.88, role="sreyneang",
                    default_pose="point_left",
                    poses_by_slot={0: "point_left", 1: "plug_leak", 2: "celebrate_vault"},
                    facing=-1,
                ),
            ],
        )

    raise ValueError(f"Unknown Personal YouTube Topic 4 scene key: {key}")

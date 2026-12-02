"""
YouTube Topic 9 — All 12 Modern Stickman Documentary Scenes (100% Voice-Synced!)
Topic: ឈប់វង្វេង State Management! Bloc vs Riverpod vs Zustand vs ViewModel — មួយណាល្អបំផុត?!
Skill: https://vidraft-ai.com/skills/modern-stickman-documentary-engine
"""

from __future__ import annotations

from typing import List, Tuple

from PIL import Image, ImageDraw

from engine_doc import (
    CARD_DARK,
    CARD_DEEP,
    DOC_BLUE,
    DOC_CYAN,
    DOC_EMERALD,
    DOC_GOLD,
    DOC_ROSE,
    DOC_VIOLET,
    TEXT_MUTED,
    TEXT_WHITE,
    DocArrow,
    DocScene,
    DocStickman,
    MotionLayer,
    draw_doc_pill,
    draw_dossier_card,
    draw_score_bar,
    load_font,
    make_doc_header,
    make_floating_logo,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _dossier_panel(
    w: int,
    h: int,
    pill_text: str,
    emoji: str,
    khmer_body: str,
    code_hint: str,
    accent: Tuple[int, int, int],
) -> Image.Image:
    c, d = draw_dossier_card(w, h, accent_col=accent, fill=CARD_DARK, radius=20, shadow_offset=8)
    pw = draw_doc_pill(d, 24, 18, pill_text, accent, font_size=17, height=34, solid=True)
    if code_hint:
        d.text((24 + pw + 18, 25), code_hint, font=load_font(17, mono=True, bold=True), fill=TEXT_MUTED + (255,))
    paste_emoji(c, emoji, w - 46, 36, size=36)
    km = render_khmer_png(khmer_body, font_size=26, max_width=w - 56, hex_color="F8FAFC", align="left")
    by = max(62, 62 + (h - 74 - km.height) // 2)
    c.alpha_composite(km, (24, by))
    return c


def _law_row(
    num: str,
    tag: str,
    desc_km: str,
    y: int,
    accent: Tuple[int, int, int],
    focus_slot: int,
    delay: float,
) -> MotionLayer:
    w, h = 1340, 102
    c, d = draw_dossier_card(w, h, accent_col=accent, fill=CARD_DARK, radius=18, shadow_offset=6)
    d.rounded_rectangle((16, 16, 86, 86), radius=14, fill=accent + (255,))
    fn = load_font(28, bold=True)
    bb = d.textbbox((0, 0), num, font=fn)
    fg = (10, 16, 22, 255) if (accent[0] * 0.3 + accent[1] * 0.6 + accent[2] * 0.1) > 135 else (255, 255, 255, 255)
    d.text((51 - (bb[2] - bb[0]) // 2, 51 - (bb[3] - bb[1]) // 2 - 3), num, font=fn, fill=fg)
    draw_doc_pill(d, 104, 34, tag, accent, font_size=16, height=34, solid=False)
    km = render_khmer_png(desc_km, font_size=24, max_width=920, hex_color="F8FAFC", align="left")
    c.alpha_composite(km, (382, (h - km.height) // 2))
    return MotionLayer(
        pil_to_bgra(c), 400, y, delay=delay, dur=0.36, anim="slide_left",
        focus_slot=focus_slot, glow_rgb=accent, border_radius=18, content_pad_br=6,
    )


def build_topic9_scene(visual_key: str) -> DocScene:
    # =========================================================================
    # 01. doc_cold_open_war — Cold Open: The YouTube State Management War!
    # =========================================================================
    if visual_key == "doc_cold_open_war":
        layers = make_doc_header(
            "TECH DOCUMENTARY  •  CASE FILE #09",
            DOC_ROSE,
            "បើក YouTube រៀន State Management — វីដេអូ 3 ស្រែក 3 បែប!",
            "Why junior mobile developers lose weeks watching framework wars instead of shipping apps",
        )
        # Slot 0: Conflicting YouTube Shout Cards!
        c0, d0 = draw_dossier_card(1060, 290, accent_col=DOC_ROSE, fill=CARD_DARK, radius=22, shadow_offset=8, header_bar_h=50)
        d0.text((24, 15), "YOUTUBE FEED  •  THE DAILY STATE MANAGEMENT WAR", font=load_font(18, mono=True, bold=True), fill=DOC_ROSE + (255,))
        shouts = [
            (26, "VIDEO #1", '"USE BLOC OR FAIL!"', DOC_CYAN),
            (366, "VIDEO #2", '"BLOC DEAD! RIVERPOD!"', DOC_BLUE),
            (706, "VIDEO #3", '"TRY ZUSTAND NOW!"', DOC_GOLD),
        ]
        for sx, st, sq, sc in shouts:
            d0.rounded_rectangle((sx, 74, sx + 324, 212), radius=16, fill=CARD_DEEP + (255,), outline=sc + (240,), width=3)
            draw_doc_pill(d0, sx + 18, 90, st, sc, font_size=15, height=30, solid=True)
            d0.text((sx + 18, 142), sq, font=load_font(20, bold=True), fill=TEXT_WHITE + (255,))
        km0 = render_khmer_png("វីដេអូមួយណាក៏ថាខ្លួនឯងល្អជាងគេ — Junior ឈ្មោះ តារា មើលឡើងវិលមុខ!", font_size=24, max_width=1000, hex_color="F8FAFC", align="center")
        c0.alpha_composite(km0, ((1060 - km0.width) // 2, 226))
        layers.append(MotionLayer(pil_to_bgra(c0), 430, 298, delay=0.14, dur=0.42, anim="pop", focus_slot=0, glow_rgb=DOC_ROSE, border_radius=22, content_pad_br=8))

        # Slot 1: The Documentary Truth!
        c1, d1 = draw_dossier_card(1060, 224, accent_col=DOC_CYAN, fill=CARD_DARK, radius=22, shadow_offset=8)
        draw_doc_pill(d1, 26, 20, "THE DOCUMENTARY TRUTH", DOC_CYAN, font_size=17, height=34, solid=True)
        paste_emoji(c1, "🧭", 1004, 40, size=40)
        km1 = render_khmer_png(
            "ជាប់គាំង 3 សប្តាហ៍ពេញ មិនទាន់សរសេរបានសូម្បីតែ 1 Screen!\n"
            "ការពិត៖ គ្មាន Library ណាល្អដាច់គេ 100% ទេ — វាអាស្រ័យលើគម្រោង និងក្រុមការងារ!",
            font_size=26, max_width=1000, hex_color="F8FAFC", align="left",
        )
        c1.alpha_composite(km1, (26, 74))
        layers.append(MotionLayer(pil_to_bgra(c1), 430, 616, delay=0.26, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=DOC_CYAN, border_radius=22, content_pad_br=8))

        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.06, facing=1, role_tag="DARA • JUNIOR", accent_rgb=DOC_CYAN,
                slot_poses={0: "overwhelmed", 1: "facepalm"},
                slot_badges={0: ("WHICH ONE?!", DOC_ROSE), 1: ("3 WEEKS LOST", DOC_GOLD)},
            ),
            DocStickman(
                x=1650, floor_y=892, scale=1.06, facing=-1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_GOLD,
                slot_poses={0: "analyzing", 1: "presenting"},
                slot_targets={0: (1100, 440), 1: (1100, 720)},
                slot_badges={0: ("STOP THE WAR", DOC_CYAN), 1: ("IT DEPENDS!", DOC_EMERALD)},
            ),
        ]
        return DocScene(accent_rgb=DOC_ROSE, layers=layers, actors=actors)

    # =========================================================================
    # 02. doc_title_poster — Documentary Main Title Poster
    # =========================================================================
    if visual_key == "doc_title_poster":
        layers: List[MotionLayer] = []
        # Slot 0: Hero Title Dossier
        hero, dh = draw_dossier_card(1160, 412, accent_col=DOC_CYAN, fill=CARD_DARK, radius=26, shadow_offset=10, header_bar_h=54)
        dh.text((290, 17), "MODERN STICKMAN DOCUMENTARY  •  STATE ARCHITECTURE", font=load_font(19, mono=True, bold=True), fill=DOC_CYAN + (255,))
        km1 = render_khmer_png("ឈប់វង្វេង State Management!", font_size=56, max_width=1080, hex_color="06B6D4", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km1, ((1160 - km1.width) // 2, 86))
        km2 = render_khmer_png("BLoC vs Riverpod vs Zustand vs ViewModel — មួយណាល្អបំផុត?!", font_size=34, max_width=1080, hex_color="F8FAFC", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km2, ((1160 - km2.width) // 2, 200))
        dh.rounded_rectangle((110, 304, 1050, 372), radius=16, fill=CARD_DEEP + (255,), outline=DOC_GOLD + (220,), width=2)
        dh.text((178, 327), "3 State Types  •  4 Framework Dossiers  •  Scorecard  •  10s Decision Rule", font=load_font(21, bold=True), fill=DOC_GOLD + (255,))
        layers.append(MotionLayer(pil_to_bgra(hero), 380, 128, delay=0.06, dur=0.44, anim="pop", focus_slot=0, glow_rgb=DOC_CYAN, border_radius=26, content_pad_br=10))

        # Slot 1: 4 Frameworks Arena Strip!
        bar, db = draw_dossier_card(1160, 224, accent_col=DOC_EMERALD, fill=CARD_DARK, radius=24, shadow_offset=8)
        km_b = render_khmer_png("មើលចប់ 6 នាទី ដឹងភ្លាមក្នុង 10 វិនាទី ថាគួររើសមួយណាគ្រប់ Stack!", font_size=26, max_width=1100, hex_color="F8FAFC", align="center")
        bar.alpha_composite(km_b, ((1160 - km_b.width) // 2, 20))
        quads = [("BLoC / Cubit", DOC_CYAN), ("Riverpod", DOC_BLUE), ("Zustand + Query", DOC_GOLD), ("ViewModel / iOS", DOC_EMERALD)]
        for i, (lbl, col) in enumerate(quads):
            px = 38 + i * 278
            db.rounded_rectangle((px, 104, px + 256, 184), radius=16, fill=CARD_DEEP + (255,), outline=col + (240,), width=3)
            db.text((px + 68, 132), lbl, font=load_font(20, bold=True), fill=col + (255,))
        layers.append(MotionLayer(pil_to_bgra(bar), 380, 588, delay=0.22, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=DOC_EMERALD, border_radius=24, content_pad_br=8))

        for i, (nm, sp) in enumerate([("flutter", False), ("dart", False), ("react", True), ("android", False)]):
            layers.append(make_floating_logo(nm, 418 + i * 278 + 34, 732, size=44, delay=0.34 + i * 0.06, spin=sp, phase=i * 0.8))

        actors = [
            DocStickman(
                x=250, floor_y=892, scale=1.08, facing=1, role_tag="DARA • JUNIOR", accent_rgb=DOC_CYAN,
                slot_poses={0: "waving", 1: "eureka"},
                slot_badges={0: ("READY TO LEARN", DOC_CYAN), 1: ("10s RULE!", DOC_EMERALD)},
            ),
            DocStickman(
                x=1670, floor_y=892, scale=1.06, facing=-1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_GOLD,
                slot_poses={0: "presenting", 1: "analyzing"},
                slot_targets={0: (1000, 340), 1: (1000, 700)},
                slot_badges={0: ("4 DOSSIERS", DOC_GOLD), 1: ("ZERO HYPE", DOC_EMERALD)},
            ),
        ]
        return DocScene(accent_rgb=DOC_CYAN, layers=layers, actors=actors)

    # =========================================================================
    # 03. doc_what_is_state — Chapter 1: 3 Types of State (No Jargon!)
    # =========================================================================
    if visual_key == "doc_what_is_state":
        layers = make_doc_header(
            "CHAPTER 01  •  FOUNDATION FIRST",
            DOC_CYAN,
            "មុនរើស Library ត្រូវស្គាល់ប្រភេទ State ទាំង ៣ សិន!",
            "Half of state management confusion disappears once you separate UI, App, and Server state",
        )
        cards = [
            (0, "TYPE 1 • LOCAL UI STATE", "🎛️", "ប៊ូតុង Toggle, Checkbox, អក្សរក្នុង TextField, Tab បច្ចុប្បន្ន\n→ ប្រើ setState() ឬ useState() ធម្មតាបានហើយ! កុំធ្វើឲ្យស្មុគស្មាញ!", "setState / useState", DOC_EMERALD),
            (1, "TYPE 2 • SHARED APP STATE", "🛒", "គណនី User Session, កន្ត្រកទំនិញ Cart, អត្រាប្តូរប្រាក់ USD ⇄ KHR\n→ ចែករំលែកគ្រប់អេក្រង់! ត្រង់នេះហើយដែលត្រូវការ State Management!", "BLoC / Riverpod / Zustand", DOC_CYAN),
            (2, "TYPE 3 • SERVER CACHE STATE", "☁️", "ទិន្នន័យទាញពី REST API / GraphQL, Loading, Error Retry & Offline Cache\n→ ប្រើ AsyncValue, TanStack Query ឬ Repository Cache ឲ្យស្អាតដាច់!", "AsyncValue / Query Cache", DOC_GOLD),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _dossier_panel(1320, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 420, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=8))

        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.08, facing=1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_CYAN,
                slot_poses={0: "presenting", 1: "presenting", 2: "analyzing"},
                slot_targets={0: (480, 385), 1: (480, 585), 2: (480, 785)},
                slot_badges={0: ("KEEP IT LOCAL", DOC_EMERALD), 1: ("SHARED STORE", DOC_CYAN), 2: ("API CACHE", DOC_GOLD)},
            )
        ]
        return DocScene(accent_rgb=DOC_CYAN, layers=layers, actors=actors)

    # =========================================================================
    # 04. doc_bloc_dossier — Chapter 2: Flutter BLoC / Cubit Dossier
    # =========================================================================
    if visual_key == "doc_bloc_dossier":
        layers = make_doc_header(
            "CHAPTER 02  •  DOSSIER #1: FLUTTER BLOC & CUBIT",
            DOC_CYAN,
            "Flutter BLoC / Cubit — ស្តង់ដារធនាគារ និងក្រុមហ៊ុន Fintech កម្ពុជា!",
            "Strict unidirectional Event -> BLoC -> State streams loved by enterprise mobile teams",
        )
        cards = [
            (0, "ARCHITECTURE • STRICT 1-WAY FLOW", "🔄", "UI បញ្ជូន Event ចូល BLoC → BLoC គណនា → បញ្ចេញ New State ត្រឡប់មក UI\nងាយដេញ Trace គ្រប់ប្រតិបត្តិការ និងមិនច្របូកច្របល់ទោះ App មាន 100 Screens!", "UI -> Event -> BLoC -> State", DOC_CYAN),
            (1, "STRENGTH • CAMBODIA BANKING KING", "🏦", "ធនាគារ ក្រុមហ៊ុន Fintech និងក្រុម Dev 10+ នាក់នៅភ្នំពេញនិយម BLoC បំផុត!\nគ្រប់គ្នាសរសេរតាម Pattern តែមួយ + សរសេរ bloc_test Unit Test ស្រួល 100%!", "Enterprise & Bank Standard", DOC_EMERALD),
            (2, "THE CATCH & PRO TIP • USE CUBIT!", "⚡", "គុណវិបត្តិ៖ Boilerplate ច្រើន (បង្កើត 3–4 Files សម្រាប់តែ 1 Feature)\nគន្លឹះ Pro៖ Screen ធម្មតាប្រើ Cubit កាត់កូដ 50% — ទុក BLoC ឲ្យ Flow ស្មុគស្មាញ!", "Cubit = 50% Less Code!", DOC_GOLD),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _dossier_panel(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=8))

        layers.append(make_floating_logo("flutter", 1635, 195, size=62, delay=0.20, spin=False, phase=0.3))
        actors = [
            DocStickman(
                x=1635, floor_y=892, scale=1.08, facing=-1, role_tag="DARA • FLUTTER", accent_rgb=DOC_CYAN,
                slot_poses={0: "analyzing", 1: "eureka", 2: "coding"},
                slot_targets={0: (1400, 385), 1: (1400, 585), 2: (1400, 785)},
                slot_badges={0: ("STRICT FLOW", DOC_CYAN), 1: ("BANK JOBS!", DOC_EMERALD), 2: ("TRY CUBIT!", DOC_GOLD)},
            )
        ]
        return DocScene(accent_rgb=DOC_CYAN, layers=layers, actors=actors)

    # =========================================================================
    # 05. doc_riverpod_dossier — Chapter 3: Flutter Riverpod Dossier
    # =========================================================================
    if visual_key == "doc_riverpod_dossier":
        layers = make_doc_header(
            "CHAPTER 03  •  DOSSIER #2: FLUTTER RIVERPOD",
            DOC_BLUE,
            "Flutter Riverpod — Compile-Safe, លឿនទំនើប និង AsyncValue កំពូល!",
            "Modern reactive caching and dependency injection built for fast Flutter iteration",
        )
        cards = [
            (0, "MODERN POWER • COMPILE-TIME SAFE", "🛡️", "បង្កើតឡើងដើម្បីជួសជុល Provider ចាស់៖ មិនបាច់ពឹង BuildContext ទៀតទេ!\nលុបបំបាត់ Runtime Crash 'ProviderNotFoundException' ទាំងស្រុង!", "Zero BuildContext Pain", DOC_BLUE),
            (1, "SUPERPOWER • ASYNCVALUE & AUTODISPOSE", "🚀", "AsyncValue ចែក Loading / Data / Error ឲ្យស្រាប់ពេលទាញ API!\nបូក AutoDispose សម្អាត RAM ស្វ័យប្រវត្តិពេលបិទអេក្រង់ — លឿនខ្លាំងសម្រាប់ Startup!", "AsyncValue.when(...)", DOC_EMERALD),
            (2, "THE CATCH • DISCIPLINE REQUIRED", "⚠️", "ដោយសារវាបត់បែនខ្ពស់ និងមាន Provider ច្រើនប្រភេទ (Notifier, Future, Stream)\nបើ Junior គ្មានវិន័យបែងចែក Folder ច្បាស់ ងាយបែក Providers រាយប៉ាយពេញ Project!", "Keep Clean Feature Folders!", DOC_ROSE),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _dossier_panel(1320, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 420, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=8))

        layers.append(make_floating_logo("dart", 1670, 195, size=62, delay=0.20, spin=False, phase=0.8))
        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.08, facing=1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_BLUE,
                slot_poses={0: "presenting", 1: "eureka", 2: "analyzing"},
                slot_targets={0: (480, 385), 1: (480, 585), 2: (480, 785)},
                slot_badges={0: ("COMPILE SAFE", DOC_BLUE), 1: ("FAST SHIP!", DOC_EMERALD), 2: ("STAY CLEAN!", DOC_ROSE)},
            )
        ]
        return DocScene(accent_rgb=DOC_BLUE, layers=layers, actors=actors)

    # =========================================================================
    # 06. doc_zustand_dossier — Chapter 4: React Native Zustand + TanStack Query
    # =========================================================================
    if visual_key == "doc_zustand_dossier":
        layers = make_doc_header(
            "CHAPTER 04  •  DOSSIER #3: REACT NATIVE ZUSTAND",
            DOC_GOLD,
            "React Native Zustand — 1KB ស្រាលស្ងើក & គ្មាន Redux Boilerplate!",
            "Why modern React Native teams ditched Redux nesting hell for Zustand + TanStack Query",
        )
        cards = [
            (0, "ULTRA-LIGHT • 1KB ZERO BOILERPLATE", "🐻", "លាហើយ Redux Actions / Reducers / Provider រុំ 5 ជាន់!\nZustand ទំហំត្រឹម ~1KB សរសេរ Store ត្រឹម 10 បន្ទាត់ ហៅប្រើបានគ្រប់ Screen!", "create((set) => ({ ... }))", DOC_GOLD),
            (1, "PERFORMANCE • SELECTIVE RE-RENDER", "⚡", "Component ណា Select តែ userName → វា Re-render តែពេល userName ប្តូរ!\nជួយឲ្យ React Native ដើររលូន 60fps លើទូរស័ព្ទ Android តម្លៃថោក!", "useStore(s => s.userName)", DOC_CYAN),
            (2, "GOLDEN COMBO • + TANSTACK QUERY", "🏆", "រូបមន្តមាស React Native៖ ទុក Zustand សម្រាប់ Client App State\nផ្គូផ្គងជាមួយ TanStack Query សម្រាប់ API Cache, Auto-Retry & Pagination!", "Zustand + TanStack Query", DOC_EMERALD),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _dossier_panel(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=8))

        layers.append(make_floating_logo("react", 1635, 195, size=62, delay=0.20, spin=True, phase=0.2))
        actors = [
            DocStickman(
                x=1635, floor_y=892, scale=1.08, facing=-1, role_tag="DARA • RN DEV", accent_rgb=DOC_GOLD,
                slot_poses={0: "coding", 1: "presenting", 2: "eureka"},
                slot_targets={0: (1400, 385), 1: (1400, 585), 2: (1400, 785)},
                slot_badges={0: ("ONLY 1KB!", DOC_GOLD), 1: ("60 FPS!", DOC_CYAN), 2: ("RN GOLD!", DOC_EMERALD)},
            )
        ]
        return DocScene(accent_rgb=DOC_GOLD, layers=layers, actors=actors)

    # =========================================================================
    # 07. doc_viewmodel_dossier — Chapter 5: Native ViewModel / @Observable
    # =========================================================================
    if visual_key == "doc_viewmodel_dossier":
        layers = make_doc_header(
            "CHAPTER 05  •  DOSSIER #4: NATIVE VIEWMODEL & @OBSERVABLE",
            DOC_EMERALD,
            "Native ViewModel — ហេតុអ្វី Android & iOS Devs មិនឈ្លោះគ្នា?!",
            "First-party OS architecture built straight into Jetpack Compose and SwiftUI",
        )
        # Slot 0: Android Jetpack ViewModel + StateFlow
        c0, d0 = draw_dossier_card(640, 336, accent_col=DOC_EMERALD, fill=CARD_DARK, radius=22, shadow_offset=8)
        draw_doc_pill(d0, 22, 20, "ANDROID • VIEWMODEL + STATEFLOW", DOC_EMERALD, font_size=16, height=34, solid=True)
        d0.rounded_rectangle((22, 74, 616, 150), radius=12, fill=CARD_DEEP + (255,), outline=DOC_EMERALD + (200,), width=2)
        d0.text((38, 92), "val uiState: StateFlow<UiState>", font=load_font(18, mono=True, bold=True), fill=DOC_EMERALD + (255,))
        d0.text((38, 120), "Survives rotation • Official Google MVVM", font=load_font(16, mono=True), fill=TEXT_MUTED + (255,))
        km0 = render_khmer_png("Jetpack ViewModel + Kotlin StateFlow\nរក្សាទិន្នន័យមិនបាត់ទោះបង្វិលអេក្រង់!", font_size=24, max_width=590, hex_color="F8FAFC", align="left")
        c0.alpha_composite(km0, (24, 174))
        layers.append(MotionLayer(pil_to_bgra(c0), 420, 300, delay=0.12, dur=0.40, anim="pop", focus_slot=0, glow_rgb=DOC_EMERALD, border_radius=22, content_pad_br=8))

        # Slot 1: iOS SwiftUI @Observable
        c1, d1 = draw_dossier_card(640, 336, accent_col=DOC_BLUE, fill=CARD_DARK, radius=22, shadow_offset=8)
        draw_doc_pill(d1, 22, 20, "IOS • SWIFTUI @OBSERVABLE", DOC_BLUE, font_size=16, height=34, solid=True)
        d1.rounded_rectangle((22, 74, 616, 150), radius=12, fill=CARD_DEEP + (255,), outline=DOC_BLUE + (200,), width=2)
        d1.text((38, 92), "@Observable final class AppStore", font=load_font(18, mono=True, bold=True), fill=DOC_CYAN + (255,))
        d1.text((38, 120), "Fine-grained tracking • Zero @Published", font=load_font(16, mono=True), fill=TEXT_MUTED + (255,))
        km1 = render_khmer_png("Apple Macro ថ្មី @Observable (iOS 17+)\nតាមដានតែ Property ដែល View ប្រើពិត!", font_size=24, max_width=590, hex_color="F8FAFC", align="left")
        c1.alpha_composite(km1, (24, 174))
        layers.append(MotionLayer(pil_to_bgra(c1), 1094, 300, delay=0.22, dur=0.40, anim="pop", focus_slot=1, glow_rgb=DOC_BLUE, border_radius=22, content_pad_br=8))

        # Slot 2: The Universal Engineering Truth!
        c2 = _dossier_panel(
            1314, 198,
            "UNIVERSAL TRUTH • ALL 4 SHARE ONE HEART", "🧠",
            "មិនថា BLoC, Riverpod, Zustand ឬ ViewModel ទេ — បេះដូងវិស្វកម្មដូចគ្នាទាំង 4!\nគឺបំបែក Business Logic ចេញពី UI + បញ្ជូនទិន្នន័យតាមទិសដៅតែមួយ (Unidirectional Data Flow)!",
            "Separation of Concerns + UDF", DOC_VIOLET,
        )
        layers.append(MotionLayer(pil_to_bgra(c2), 420, 666, delay=0.32, dur=0.40, anim="slide_up", focus_slot=2, glow_rgb=DOC_VIOLET, border_radius=20, content_pad_br=8))

        layers.append(make_floating_logo("android", 1012, 338, size=44, delay=0.20))
        layers.append(make_floating_logo("swift", 1686, 338, size=44, delay=0.28))

        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.08, facing=1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_EMERALD,
                slot_poses={0: "presenting", 1: "presenting", 2: "eureka"},
                slot_targets={0: (600, 420), 1: (1250, 420), 2: (760, 760)},
                slot_badges={0: ("STATEFLOW", DOC_EMERALD), 1: ("@OBSERVABLE", DOC_BLUE), 2: ("ONE PRINCIPLE!", DOC_VIOLET)},
            )
        ]
        return DocScene(accent_rgb=DOC_EMERALD, layers=layers, actors=actors)

    # =========================================================================
    # 08. doc_4way_matrix — Chapter 6: 4-Way Documentary Scorecard Matrix!
    # =========================================================================
    if visual_key == "doc_4way_matrix":
        layers = make_doc_header(
            "CHAPTER 06  •  DOCUMENTARY BENCHMARK SCORECARD",
            DOC_GOLD,
            "តារាងពិន្ទុប្រៀបធៀបទាំង ៤ — មើលច្បាស់កុំស្មាន!",
            "Real-world engineering scorecard tailored for Cambodia's mobile job & startup market",
        )
        cols = [
            (180, "BLoC / Cubit", "FLUTTER ENTERPRISE", DOC_CYAN, [
                ("KH Bank Jobs", 95), ("Team Scale", 95), ("Coding Speed", 70), ("Easy to Learn", 68),
            ], 0),
            (576, "Riverpod", "FLUTTER MODERN", DOC_BLUE, [
                ("Async API UX", 96), ("Startup Fit", 95), ("Coding Speed", 92), ("Team Guardrails", 76),
            ], 1),
            (972, "Zustand+Query", "REACT NATIVE", DOC_GOLD, [
                ("Easy to Learn", 96), ("Coding Speed", 95), ("RN Default", 95), ("Bundle Size", 98),
            ], 2),
            (1368, "ViewModel", "NATIVE OS", DOC_EMERALD, [
                ("Official OS", 100), ("Stability", 98), ("Zero 3rd-Party", 96), ("Lifecycle Safe", 98),
            ], 3),
        ]
        for cx, title, sub, col, metrics, slot in cols:
            c, d = draw_dossier_card(372, 356, accent_col=col, fill=CARD_DARK, radius=22, shadow_offset=8)
            draw_doc_pill(d, 20, 16, sub, col, font_size=14, height=28, solid=True)
            d.text((22, 52), title, font=load_font(26, bold=True), fill=TEXT_WHITE + (255,))
            d.line((20, 88, 350, 88), fill=col + (180,), width=2)
            my = 102
            for mlbl, mpct in metrics:
                draw_score_bar(d, 22, my, 328, mlbl, mpct, col)
                my += 60
            layers.append(MotionLayer(pil_to_bgra(c), cx, 286, delay=0.10 + slot * 0.09, dur=0.40, anim="pop", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=8))

        actors = [
            DocStickman(
                x=460, floor_y=892, scale=0.76, facing=1, role_tag="DARA • JUNIOR", accent_rgb=DOC_CYAN,
                slot_poses={0: "analyzing", 1: "analyzing", 2: "eureka", 3: "eureka"},
                slot_badges={0: ("BANKS LOVE IT", DOC_CYAN), 1: ("SO FAST!", DOC_BLUE), 2: ("SO CLEAN!", DOC_GOLD), 3: ("OFFICIAL!", DOC_EMERALD)},
            ),
            DocStickman(
                x=1460, floor_y=892, scale=0.76, facing=-1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_GOLD,
                slot_poses={0: "presenting", 1: "presenting", 2: "presenting", 3: "presenting"},
                slot_targets={0: (360, 480), 1: (760, 480), 2: (1160, 480), 3: (1550, 480)},
                slot_badges={0: ("SCORE #1", DOC_CYAN), 1: ("SCORE #2", DOC_BLUE), 2: ("SCORE #3", DOC_GOLD), 3: ("SCORE #4", DOC_EMERALD)},
            ),
        ]
        return DocScene(accent_rgb=DOC_GOLD, layers=layers, actors=actors)

    # =========================================================================
    # 09. doc_3_deadly_mistakes — Chapter 7: 3 Deadly Junior State Mistakes!
    # =========================================================================
    if visual_key == "doc_3_deadly_mistakes":
        layers = make_doc_header(
            "CHAPTER 07  •  DARK-HUMOR REALITY CHECK",
            DOC_ROSE,
            "កំហុសធំទាំង ៣ ដែលធ្វើឲ្យ Junior ឈឺក្បាលរៀងរាល់ថ្ងៃ!",
            "The library rarely breaks your app — these three junior architecture habits do",
        )
        cards = [
            (0, "MISTAKE #1 • OVER-ENGINEERING", "🤯", "App មានតែ 3 Screens តែបង្កើត 40 BLoC Files + Clean Architecture 5 ជាន់!\nសរសេរបានពាក់កណ្តាល ឈឺក្បាលបោះបង់ Project ចោលមុនចប់!", "Keep Architecture Pragmatic", DOC_ROSE),
            (1, "MISTAKE #2 • ONE GIANT GOD-STORE", "💣", "ញាត់គ្រប់យ៉ាងចូល Global Store តែមួយ៖ Checkbox, User, API Lists, Modals!\nប្តូរតម្លៃតែ 1 កន្លែង → Trigger Rebuild ពេញ App ឡើង Lag ភ្លាម!", "Split State By Feature!", DOC_GOLD),
            (2, "MISTAKE #3 • LIBRARY HOPPING", "🔁", "សប្តាហ៍នេះរៀន GetX • សប្តាហ៍ក្រោយដូរ Riverpod • ខែក្រោយដូរ BLoC!\nរៀន 1 ឲ្យច្បាស់ដល់ឫសគល់ ឈ្នះស្គាល់ 5 លំៗ 100 ដង!", "Master 1 -> Ship Real App!", DOC_VIOLET),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _dossier_panel(1320, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 420, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=8))

        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.08, facing=1, role_tag="DARA • JUNIOR", accent_rgb=DOC_ROSE,
                slot_poses={0: "overwhelmed", 1: "facepalm", 2: "overwhelmed"},
                slot_badges={0: ("40 FILES?!", DOC_ROSE), 1: ("GOD STORE!", DOC_GOLD), 2: ("STOP HOPPING!", DOC_VIOLET)},
            )
        ]
        return DocScene(accent_rgb=DOC_ROSE, layers=layers, actors=actors)

    # =========================================================================
    # 10. doc_decision_tree — Chapter 8: The 10-Second Decision Rule!
    # =========================================================================
    if visual_key == "doc_decision_tree":
        layers = make_doc_header(
            "CHAPTER 08  •  THE 10-SECOND DECISION RULE",
            DOC_EMERALD,
            "រូបមន្តសម្រេចចិត្តក្នុង 10 វិនាទី — ឈប់ស្មានជារៀងរហូត!",
            "Pick the exact match for your stack & career target, then never second-guess again",
        )
        branches = [
            (180, "IF FLUTTER", "flutter", DOC_CYAN,
             "• ដាក់ការងារធនាគារ / ក្រុមធំ\n   → BLoC / Cubit!\n• Startup / Portfolio លឿន\n   → Riverpod!", 0),
            (726, "IF REACT NATIVE", "react", DOC_GOLD,
             "• Client App State\n   → Zustand (1KB)!\n• API Cache & Pagination\n   → TanStack Query!", 1),
            (1272, "IF NATIVE OS", "android", DOC_EMERALD,
             "• Android Kotlin / Compose\n   → ViewModel + StateFlow!\n• iOS SwiftUI\n   → @Observable!", 2),
        ]
        for cx, pill, lg_name, col, body, slot in branches:
            c, d = draw_dossier_card(468, 336, accent_col=col, fill=CARD_DARK, radius=22, shadow_offset=8)
            draw_doc_pill(d, 22, 18, pill, col, font_size=18, height=36, solid=True)
            d.line((22, 68, 446, 68), fill=col + (170,), width=2)
            km = render_khmer_png(body, font_size=24, max_width=424, hex_color="F8FAFC", align="left")
            c.alpha_composite(km, (22, 84))
            layers.append(MotionLayer(pil_to_bgra(c), cx, 294, delay=0.12 + slot * 0.10, dur=0.40, anim="pop", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=8))
            lg_ly = make_floating_logo(lg_name, cx + 420, 330, size=44, delay=0.22 + slot * 0.10, spin=(lg_name == "react"))
            lg_ly.focus_slot = slot
            layers.append(lg_ly)

        arrows = [
            DocArrow((656, 462), (718, 462), -18, "OR", DOC_GOLD, trigger_slot=1),
            DocArrow((1202, 462), (1264, 462), -18, "OR", DOC_EMERALD, trigger_slot=2),
        ]
        actors = [
            DocStickman(
                x=460, floor_y=892, scale=0.80, facing=1, role_tag="DARA • CLEAR!", accent_rgb=DOC_EMERALD,
                slot_poses={0: "presenting", 1: "presenting", 2: "eureka"},
                slot_targets={0: (410, 460), 1: (960, 460), 2: (1500, 460)},
                slot_badges={0: ("FLUTTER PICK", DOC_CYAN), 1: ("RN PICK", DOC_GOLD), 2: ("CRYSTAL CLEAR!", DOC_EMERALD)},
            ),
            DocStickman(
                x=1460, floor_y=892, scale=0.80, facing=-1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_GOLD,
                slot_poses={0: "analyzing", 1: "analyzing", 2: "eureka"},
                slot_badges={0: ("JOB MATCH", DOC_CYAN), 1: ("95% COVERED", DOC_GOLD), 2: ("GO SHIP IT!", DOC_EMERALD)},
            ),
        ]
        return DocScene(accent_rgb=DOC_EMERALD, layers=layers, actors=actors, arrows=arrows)

    # =========================================================================
    # 11. doc_5_golden_rules — Pause & Screenshot: 5 Timeless State Laws!
    # =========================================================================
    if visual_key == "doc_5_golden_rules":
        layers = make_doc_header(
            "PAUSE & SCREENSHOT  •  5 TIMELESS STATE LAWS",
            DOC_CYAN,
            "ច្បាប់មាសទាំង ៥ នៃ State Management (ប្រើបានគ្រប់ Framework!)",
            "Save this documentary blueprint — these 5 laws outlive every framework trend",
        )
        rows = [
            ("01", "Local Stays Local", "ទុក UI State (Tabs, Toggles) ក្នុង Widget ដោយ setState / useState", DOC_EMERALD),
            ("02", "Separate Logic", "បំបែក Business Logic & API Calls ចេញពី UI Screen ដើម្បីងាយ Unit Test", DOC_CYAN),
            ("03", "Selective Listen", "ប្រើ Selector / select() ជានិច្ច ដើម្បី Rebuild តែផ្នែកតូចដែលផ្លាស់ប្តូរ", DOC_BLUE),
            ("04", "4 Async States", "គ្រប់ API Call ត្រូវគ្រប់ 4 ស្ថានភាព៖ Loading • Data • Empty • Error Retry", DOC_GOLD),
            ("05", "Pick 1 & Ship", "រើស 1 ឲ្យត្រូវ Stack ហើយសង់ App ពិតឲ្យចប់ — កុំដូរតាម Trend រាល់សប្តាហ៍", DOC_VIOLET),
        ]
        for idx, (num, tag, desc, col) in enumerate(rows):
            layers.append(_law_row(num, tag, desc, 294 + idx * 120, col, focus_slot=idx, delay=0.08 + idx * 0.08))

        actors = [
            DocStickman(
                x=270, floor_y=892, scale=1.06, facing=1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_CYAN,
                slot_poses={0: "presenting", 1: "presenting", 2: "analyzing", 3: "presenting", 4: "eureka"},
                slot_targets={0: (430, 346), 1: (430, 466), 2: (430, 586), 3: (430, 706), 4: (430, 826)},
                slot_badges={
                    0: ("LAW #1", DOC_EMERALD),
                    1: ("LAW #2", DOC_CYAN),
                    2: ("LAW #3", DOC_BLUE),
                    3: ("LAW #4", DOC_GOLD),
                    4: ("MASTERED!", DOC_VIOLET),
                },
            )
        ]
        return DocScene(accent_rgb=DOC_CYAN, layers=layers, actors=actors)

    # =========================================================================
    # 12. doc_outro_cta — Documentary Finale & Next-Video Vote!
    # =========================================================================
    if visual_key == "doc_outro_cta":
        layers: List[MotionLayer] = []
        hero, dh = draw_dossier_card(1180, 276, accent_col=DOC_CYAN, fill=CARD_DARK, radius=26, shadow_offset=8)
        draw_doc_pill(dh, 388, 22, "CASE CLOSED!  •  LIKE, SHARE & SUBSCRIBE", DOC_CYAN, font_size=17, height=34, solid=True)
        km_h = render_khmer_png("🙏 អរគុណសម្រាប់ការទស្សនា! Comment ប្រាប់ State ដែលអ្នកប្រើ!", font_size=36, max_width=1120, hex_color="F8FAFC", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_h, ((1180 - km_h.width) // 2, 86))
        km_s = render_khmer_png("បោះឆ្នោតវីដេអូក្រោយខាងក្រោម — តើចង់មើលប្រធានបទមួយណា?", font_size=26, max_width=1120, hex_color="F59E0B", align="center")
        hero.alpha_composite(km_s, ((1180 - km_s.width) // 2, 178))
        layers.append(MotionLayer(pil_to_bgra(hero), 370, 118, delay=0.06, dur=0.42, anim="pop", content_pad_br=8))

        # Slot 0: Vote 1 (Topic 10: AI Coding)
        v1, dv1 = draw_dossier_card(570, 316, accent_col=DOC_GOLD, fill=CARD_DARK, radius=24, shadow_offset=8)
        draw_doc_pill(dv1, 24, 22, "COMMENT: 1", DOC_GOLD, font_size=18, height=36, solid=True)
        paste_emoji(v1, "🤖", 516, 44, size=44)
        km_v1 = render_khmer_png("AI Coding (Cursor / Copilot / Gemini)\nធ្វើឲ្យ Junior Dev ថយចុះមែនទេ?!\nវិធីប្រើឲ្យឆ្លាតជាងមុន!", font_size=25, max_width=520, hex_color="F8FAFC", align="left")
        v1.alpha_composite(km_v1, (24, 88))
        layers.append(MotionLayer(pil_to_bgra(v1), 370, 442, delay=0.18, dur=0.40, anim="pop", focus_slot=0, glow_rgb=DOC_GOLD, border_radius=24, content_pad_br=8))

        # Slot 1: Vote 2 (Crashlytics & Sentry)
        v2, dv2 = draw_dossier_card(570, 316, accent_col=DOC_EMERALD, fill=CARD_DARK, radius=24, shadow_offset=8)
        draw_doc_pill(dv2, 24, 22, "COMMENT: 2", DOC_EMERALD, font_size=18, height=36, solid=True)
        paste_emoji(v2, "🔥", 516, 44, size=44)
        km_v2 = render_khmer_png("របៀបចាប់ & ជួសជុល Production Crash\nពិតៗដោយ Firebase Crashlytics\nនិង Sentry ដូច Senior Dev!", font_size=25, max_width=520, hex_color="F8FAFC", align="left")
        v2.alpha_composite(km_v2, (24, 88))
        layers.append(MotionLayer(pil_to_bgra(v2), 980, 442, delay=0.28, dur=0.40, anim="pop", focus_slot=1, glow_rgb=DOC_EMERALD, border_radius=24, content_pad_br=8))

        for idx, (nm, sp) in enumerate([("flutter", False), ("dart", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False)]):
            layers.append(make_floating_logo(nm, 460 + idx * 200, 826, size=52, delay=0.38 + idx * 0.05, spin=sp, phase=idx * 0.7))

        actors = [
            DocStickman(
                x=245, floor_y=892, scale=1.06, facing=1, role_tag="DARA • SHIPPED!", accent_rgb=DOC_CYAN,
                slot_poses={0: "presenting", 1: "eureka"},
                slot_targets={0: (560, 580), 1: (1160, 580)},
                slot_badges={0: ("VOTE 1!", DOC_GOLD), 1: ("SEE YOU!", DOC_CYAN)},
            ),
            DocStickman(
                x=1675, floor_y=892, scale=1.06, facing=-1, role_tag="TECH LEAD", is_lead=True, accent_rgb=DOC_EMERALD,
                slot_poses={0: "waving", 1: "presenting"},
                slot_targets={0: (560, 580), 1: (1260, 580)},
                slot_badges={0: ("SUBSCRIBE!", DOC_CYAN), 1: ("VOTE 2!", DOC_EMERALD)},
            ),
        ]
        return DocScene(accent_rgb=DOC_CYAN, layers=layers, actors=actors)

    raise ValueError(f"Unknown Topic 9 visual key: {visual_key}")

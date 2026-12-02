"""
YouTube Topic 10 — All 12 3D Mannequin Documentary Scenes (100% Voice-Synced!)
Topic: AI Coding (Cursor / Copilot / Gemini) កំពុងធ្វើឲ្យ Junior Mobile Dev ថយចុះមែនទេ?! វិធីប្រើឲ្យឆ្លាត 10X!
Skill: https://vidraft-ai.com/skills/vidraft-3d-mannequin-documentary-video-engine
"""

from __future__ import annotations

from typing import List, Tuple

from PIL import Image, ImageDraw

from engine_mannequin3d import (
    CARD_INSET,
    CARD_PLUM,
    M3D_AMBER,
    M3D_CORAL,
    M3D_GOLD,
    M3D_MINT,
    M3D_SKY,
    M3D_VIOLET,
    TEXT_IVORY,
    TEXT_MUTED,
    DioramaScene,
    HoloArrow,
    Mannequin3D,
    MotionLayer,
    draw_3d_pill,
    draw_diorama_card,
    load_font,
    make_diorama_header,
    make_floating_logo,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _diorama_slab(
    w: int,
    h: int,
    pill_text: str,
    emoji: str,
    khmer_body: str,
    code_hint: str,
    accent: Tuple[int, int, int],
) -> Image.Image:
    c, d = draw_diorama_card(w, h, accent_col=accent, fill=CARD_PLUM, radius=20, shadow_offset=9)
    pw = draw_3d_pill(d, 24, 18, pill_text, accent, font_size=17, height=34, solid=True)
    if code_hint:
        d.text((24 + pw + 18, 25), code_hint, font=load_font(17, mono=True, bold=True), fill=TEXT_MUTED + (255,))
    paste_emoji(c, emoji, w - 46, 36, size=36)
    km = render_khmer_png(khmer_body, font_size=26, max_width=w - 56, hex_color="FAF8FF", align="left")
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
    w, h = 1330, 102
    c, d = draw_diorama_card(w, h, accent_col=accent, fill=CARD_PLUM, radius=18, shadow_offset=7)
    d.rounded_rectangle((16, 16, 86, 86), radius=14, fill=accent + (255,))
    fn = load_font(28, bold=True)
    bb = d.textbbox((0, 0), num, font=fn)
    lum = accent[0] * 0.3 + accent[1] * 0.6 + accent[2] * 0.1
    fg = (18, 12, 32, 255) if lum > 135 else (255, 255, 255, 255)
    d.text((51 - (bb[2] - bb[0]) // 2, 51 - (bb[3] - bb[1]) // 2 - 3), num, font=fn, fill=fg)
    draw_3d_pill(d, 104, 34, tag, accent, font_size=16, height=34, solid=False)
    km = render_khmer_png(desc_km, font_size=24, max_width=900, hex_color="FAF8FF", align="left")
    c.alpha_composite(km, (388, (h - km.height) // 2))
    return MotionLayer(
        pil_to_bgra(c), 410, y, delay=delay, dur=0.36, anim="slide_left",
        focus_slot=focus_slot, glow_rgb=accent, border_radius=18, content_pad_br=7,
    )


def build_topic10_scene(visual_key: str) -> DioramaScene:
    # =========================================================================
    # 01. m3d_cold_open — 45-Second AI Code vs 5-Second Interview Freeze!
    # =========================================================================
    if visual_key == "m3d_cold_open":
        layers = make_diorama_header(
            "3D MANNEQUIN INVESTIGATION  •  2027 REALITY",
            M3D_CORAL,
            "សង់ 1 Screen ក្នុង 45 វិនាទីដោយ AI — តែ Interview គាំងក្នុង 5 វិនាទី!",
            "The silent crisis affecting junior mobile developers across Cambodia in 2027",
        )
        # Slot 0: 45-Second AI Magic Card
        c0, d0 = draw_diorama_card(1040, 272, accent_col=M3D_VIOLET, fill=CARD_PLUM, radius=22, shadow_offset=9, header_bar_h=50)
        d0.text((24, 15), "IDE  •  CURSOR / COPILOT / GEMINI AGENT MODE", font=load_font(18, mono=True, bold=True), fill=M3D_SKY + (255,))
        d0.rounded_rectangle((26, 70, 1012, 148), radius=14, fill=CARD_INSET + (255,), outline=M3D_VIOLET + (220,), width=2)
        d0.text((44, 88), "> Prompt: 'Build complete Flutter checkout screen'", font=load_font(19, mono=True, bold=True), fill=M3D_AMBER + (255,))
        d0.text((44, 116), "[Tab] -> [Tab] -> [Accept All]   +340 lines generated in 45s!", font=load_font(18, mono=True), fill=M3D_MINT + (255,))
        km0 = render_khmer_png("ចុច Tab → Tab → Accept All ឡើងរលូនដូចវេទមន្ត — មានអារម្មណ៍ដូច Senior ភ្លាម!", font_size=26, max_width=980, hex_color="FAF8FF", align="left")
        c0.alpha_composite(km0, (28, 174))
        layers.append(MotionLayer(pil_to_bgra(c0), 440, 300, delay=0.14, dur=0.42, anim="pop", focus_slot=0, glow_rgb=M3D_VIOLET, border_radius=22, content_pad_br=9))

        # Slot 1: Next Day Interview Freeze!
        c1, d1 = draw_diorama_card(1040, 232, accent_col=M3D_CORAL, fill=CARD_PLUM, radius=22, shadow_offset=9)
        draw_3d_pill(d1, 26, 20, "TOMORROW'S TECHNICAL INTERVIEW  •  WI-FI OFF", M3D_CORAL, font_size=17, height=34, solid=True)
        paste_emoji(c1, "🥶", 984, 40, size=40)
        km1 = render_khmer_png(
            "Senior សួរ៖ «ហេតុអ្វីកូដបន្ទាត់ទី 14 នេះធ្វើឲ្យ Memory Leak?»\n"
            "ស្រាប់តែស្ងាត់ជ្រងំ — គាំងខួរក្បាលឆ្លើយមិនចេញសូម្បី 1 ម៉ាត់!",
            font_size=27, max_width=980, hex_color="FAF8FF", align="left",
        )
        c1.alpha_composite(km1, (28, 76))
        layers.append(MotionLayer(pil_to_bgra(c1), 440, 606, delay=0.26, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=M3D_CORAL, border_radius=22, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=270, floor_y=892, scale=1.06, facing=1, material="porcelain", role_tag="JUNIOR DEV", rim_rgb=M3D_AMBER,
                slot_poses={0: "blind_copy", 1: "interview_freeze"},
                slot_badges={0: ("TAB TAB TAB!", M3D_VIOLET), 1: ("BLANK MIND!", M3D_CORAL)},
            ),
            Mannequin3D(
                x=1650, floor_y=892, scale=1.06, facing=-1, material="obsidian", role_tag="INTERVIEWER", rim_rgb=M3D_SKY,
                slot_poses={0: "thinking", 1: "architect"},
                slot_targets={0: (1000, 420), 1: (1000, 720)},
                slot_badges={0: ("45s CODE...", M3D_SKY), 1: ("EXPLAIN LINE 14!", M3D_CORAL)},
            ),
        ]
        return DioramaScene(accent_rgb=M3D_CORAL, layers=layers, actors=actors)

    # =========================================================================
    # 02. m3d_title_diorama — 3D Mannequin Documentary Title Poster!
    # =========================================================================
    if visual_key == "m3d_title_diorama":
        layers: List[MotionLayer] = []
        # Slot 0: Grand 3D Title Diorama Slab
        hero, dh = draw_diorama_card(1160, 412, accent_col=M3D_VIOLET, fill=CARD_PLUM, radius=26, shadow_offset=10, header_bar_h=54)
        dh.text((298, 17), "3D MANNEQUIN DOCUMENTARY  •  SEASON 1 FINALE (10/10)", font=load_font(19, mono=True, bold=True), fill=M3D_GOLD + (255,))
        km1 = render_khmer_png("AI Coding ធ្វើឲ្យ Junior ថយចុះមែនទេ?!", font_size=52, max_width=1080, hex_color="FACC15", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km1, ((1160 - km1.width) // 2, 86))
        km2 = render_khmer_png("វិធីប្រើ Cursor, Copilot & Gemini ឲ្យឆ្លាតជាងមុន 10X!", font_size=36, max_width=1080, hex_color="FAF8FF", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km2, ((1160 - km2.width) // 2, 198))
        dh.rounded_rectangle((110, 304, 1050, 372), radius=16, fill=CARD_INSET + (255,), outline=M3D_VIOLET + (220,), width=2)
        dh.text((146, 327), "3 Vibe-Coding Traps  •  3 Senior AI Habits  •  5 Golden Rules for 2027", font=load_font(21, bold=True), fill=M3D_SKY + (255,))
        layers.append(MotionLayer(pil_to_bgra(hero), 380, 128, delay=0.06, dur=0.44, anim="pop", focus_slot=0, glow_rgb=M3D_VIOLET, border_radius=26, content_pad_br=10))

        # Slot 1: All Mobile Stacks Supported!
        bar, db = draw_diorama_card(1160, 224, accent_col=M3D_MINT, fill=CARD_PLUM, radius=24, shadow_offset=9)
        km_b = render_khmer_png("បកអាក្រាតអន្ទាក់ទាំង 3 នៃ Vibe Coding + ក្បួនប្រើ AI ដូច Senior Dev គ្រប់ Stack!", font_size=26, max_width=1100, hex_color="FAF8FF", align="center")
        bar.alpha_composite(km_b, ((1160 - km_b.width) // 2, 20))
        pills = [("Flutter / Dart", M3D_SKY), ("React Native", M3D_VIOLET), ("iOS SwiftUI", M3D_AMBER), ("Android Kotlin", M3D_MINT)]
        for i, (lbl, col) in enumerate(pills):
            px = 38 + i * 278
            db.rounded_rectangle((px, 104, px + 256, 184), radius=16, fill=CARD_INSET + (255,), outline=col + (240,), width=3)
            db.text((px + 72, 132), lbl, font=load_font(20, bold=True), fill=col + (255,))
        layers.append(MotionLayer(pil_to_bgra(bar), 380, 588, delay=0.22, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=M3D_MINT, border_radius=24, content_pad_br=9))

        for i, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False)]):
            layers.append(make_floating_logo(nm, 418 + i * 278 + 34, 732, size=44, delay=0.34 + i * 0.06, spin=sp, phase=i * 0.8))

        actors = [
            Mannequin3D(
                x=250, floor_y=892, scale=1.08, facing=1, material="porcelain", role_tag="JUNIOR DEV", rim_rgb=M3D_AMBER,
                slot_poses={0: "waving", 1: "victory"},
                slot_badges={0: ("2027 GUIDE", M3D_GOLD), 1: ("10X SMARTER", M3D_MINT)},
            ),
            Mannequin3D(
                x=1670, floor_y=892, scale=1.06, facing=-1, material="obsidian", role_tag="AI ENGINE", rim_rgb=M3D_VIOLET,
                slot_poses={0: "architect", 1: "architect"},
                slot_targets={0: (1000, 340), 1: (1000, 700)},
                slot_badges={0: ("TOOL NOT BRAIN", M3D_VIOLET), 1: ("USE WISELY", M3D_SKY)},
            ),
        ]
        return DioramaScene(accent_rgb=M3D_VIOLET, layers=layers, actors=actors)

    # =========================================================================
    # 03. m3d_illusion_speed — Chapter 1: The Illusion of Speed (Vibe Coding!)
    # =========================================================================
    if visual_key == "m3d_illusion_speed":
        layers = make_diorama_header(
            "CHAPTER 01  •  THE ILLUSION OF SPEED",
            M3D_AMBER,
            "អន្ទាក់នៃល្បឿនក្លែងក្លាយ៖ វាយកូដលឿន តែជាប់ Bug 6 ម៉ោង!",
            "Why generating 300 lines in 3 seconds often costs 6 hours of blind debugging later",
        )
        cards = [
            (0, "PHASE 1 • DOPAMINE RUSH", "⚡", "AI សរសេរកូដ 300 បន្ទាត់ឲ្យក្នុង 3 វិនាទី — UI លោតចេញស្អាតភ្លាម!\nខួរក្បាល Junior មានអារម្មណ៍ថា ខ្លួនឯងរៀនលឿនដូច Senior Dev 10X!", "+300 lines in 3s", M3D_VIOLET),
            (1, "PHASE 2 • THE 6-HOUR PROMPT LOOP", "🌀", "ពេល App ធំ ហើយលោត Bug ស្មុគស្មាញ → វាយប្រាប់ AI វិលវល់ 6 ម៉ោងពេញ៖\n'please fix error' → 'still error' → 'fix again' ព្រោះអត់យល់កូដខ្លួនឯង!", "Infinite Prompt Hell", M3D_CORAL),
            (2, "THE 20 / 80 ENGINEERING REALITY", "📊", "ការពិត៖ ការវាយកូដមានត្រឹម 20% នៃការងារ Mobile Dev ប៉ុណ្ណោះ!\n80% ទៀតគឺ អានកូដ, រចនាប្លង់ Architecture និងដោះស្រាយ Bug ពិតប្រាកដ!", "20% Typing • 80% Thinking", M3D_MINT),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 430, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=275, floor_y=892, scale=1.08, facing=1, material="porcelain", role_tag="JUNIOR DEV", rim_rgb=M3D_AMBER,
                slot_poses={0: "blind_copy", 1: "interview_freeze", 2: "thinking"},
                slot_badges={0: ("SO FAST!", M3D_VIOLET), 1: ("6 HRS STUCK!", M3D_CORAL), 2: ("80% THINKING", M3D_MINT)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_AMBER, layers=layers, actors=actors)

    # =========================================================================
    # 04. m3d_trap1_brain_atrophy — Chapter 2: Danger #1 Debugging Muscle Atrophy
    # =========================================================================
    if visual_key == "m3d_trap1_brain_atrophy":
        layers = make_diorama_header(
            "CHAPTER 02  •  DANGER #1: BRAIN ATROPHY",
            M3D_CORAL,
            "គ្រោះថ្នាក់ #1៖ សាច់ដុំ Debugging ចុះខ្សោយព្រោះមិនអាន Error!",
            "Skipping stack traces prevents your brain from ever building real mental models",
        )
        cards = [
            (0, "1A • BLIND ERROR PASTE", "📋", "លោតអក្សរក្រហមក្នុង Terminal ភ្លាម → មិនអានសូម្បី 1 បន្ទាត់!\nCopy ទាំងដុលបោះចូល Cursor / ChatGPT ឲ្យជួសជុលជំនួសភ្លាមៗ!", "Copy -> Paste -> Pray", M3D_CORAL),
            (1, "1B • ZERO MENTAL MODEL AFTER 1 YEAR", "🧠", "រៀនកូដ 1 ឆ្នាំពេញ តែនៅតែមិនយល់ថា Widget Lifecycle ដើរយ៉ាងម៉េច\nហេតុអ្វី Async/Await ជាប់គាំង ឬហេតុអ្វីរូបភាពពេញ RAM ធ្វើឲ្យ App Crash!", "No Core Foundations", M3D_AMBER),
            (2, "1C • THE 10-MINUTE DEBUGGING RULE", "⏱️", "ជួប Error ត្រូវអាន Stack Trace & សាកល្បងរកមូលហេតុខ្លួនឯង 10 នាទីសិន!\nការខំគិត 10 នាទីមុនសួរ AI ហ្នឹងហើយ ដែលបង្កើតសមត្ថភាព Senior ពិតប្រាកដ!", "Think 10m -> Then Ask AI", M3D_MINT),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1300, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=1635, floor_y=892, scale=1.08, facing=-1, material="porcelain", role_tag="JUNIOR DEV", rim_rgb=M3D_CORAL,
                slot_poses={0: "blind_copy", 1: "interview_freeze", 2: "debug_detective"},
                slot_badges={0: ("DON'T READ?!", M3D_CORAL), 1: ("NO BASICS!", M3D_AMBER), 2: ("10-MIN RULE!", M3D_MINT)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_CORAL, layers=layers, actors=actors)

    # =========================================================================
    # 05. m3d_trap2_hallucinated_deps — Chapter 3: Danger #2 Silent Bugs & Security
    # =========================================================================
    if visual_key == "m3d_trap2_hallucinated_deps":
        layers = make_diorama_header(
            "CHAPTER 03  •  DANGER #2: HALLUCINATIONS & SECURITY",
            M3D_VIOLET,
            "គ្រោះថ្នាក់ #2៖ កូដហួសសម័យ, លេចធ្លាយ API Key & App ដើរគាំង!",
            "AI writes insecure, deprecated, and slow mobile code with 100% confidence",
        )
        cards = [
            (0, "2A • DEPRECATED APIS & OLD PACKAGES", "📦", "AI ឧស្សាហ៍សរសេរ Package ចាស់ៗ ឬ Method ដែល Deprecated លើ Flutter & RN ថ្មី\nដោយទំនុកចិត្ត 100% — Junior មិនផ្ទៀង Docs ដាក់តាមភ្លាម Build Fail!", "Deprecated / Hallucinated", M3D_VIOLET),
            (1, "2B • SILENT SECURITY & $100 PHONE LAG", "🔓", "ដាក់ Secret API Key ត្រង់ៗក្នុង App • រក្សា Token ក្នុង SharedPreferences អត់ Encrypt\nឬសរសេរ O(N²) Loop ធ្ងន់ៗធ្វើឲ្យទូរស័ព្ទ Android $100 គាំងភ្លាម!", "Hardcoded Keys + Lag", M3D_CORAL),
            (2, "2C • VERIFY OFFICIAL DOCS & SECURITY", "🛡️", "ផ្ទៀង Package លើ pub.dev / Official Docs ជានិច្ច + ប្រើ Secure Storage\nកុំឲ្យ AI សម្រេចចិត្តរឿង Auth, Security ឬ Payment ដោយគ្មានការពិនិត្យ!", "Always Audit Critical Code", M3D_MINT),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 430, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=275, floor_y=892, scale=1.08, facing=1, material="obsidian", role_tag="SECURITY AUDIT", rim_rgb=M3D_VIOLET,
                slot_poses={0: "thinking", 1: "interview_freeze", 2: "debug_detective"},
                slot_badges={0: ("OLD API!", M3D_VIOLET), 1: ("KEY LEAKED!", M3D_CORAL), 2: ("CHECK DOCS!", M3D_MINT)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_VIOLET, layers=layers, actors=actors)

    # =========================================================================
    # 06. m3d_trap3_interview_exposure — Chapter 4: Danger #3 Exposed in Interviews!
    # =========================================================================
    if visual_key == "m3d_trap3_interview_exposure":
        layers = make_diorama_header(
            "CHAPTER 04  •  DANGER #3: INTERVIEW EXPOSURE",
            M3D_AMBER,
            "គ្រោះថ្នាក់ #3៖ បែកធ្លាយក្នុង 5 នាទីពេលសម្ភាសន៍ការងារ!",
            "Why Phnom Penh Tech Leads instantly spot blind AI copy-paste portfolios",
        )
        cols = [
            (180, "STEP 1 • GITHUB LOOKS PRO", "✨", "Clean Repo Illusion", M3D_SKY,
             "GitHub មើលទៅកូដស្អាតខ្លាំង\nComments ពេញលេញដូច Senior\nតែ Tech Lead នៅភ្នំពេញ\nដឹងភ្លាមពេលសួរផ្ទាល់មាត់!", 0),
            (726, "STEP 2 • 3 KILLER QUESTIONS", "❓", "5-Minute Exposure", M3D_CORAL,
             "• ហេតុអ្វីរើស BLoC ត្រង់នេះ?\n• បើ API ដាច់ State ម៉េច?\n• សាកកែប៊ូតុងនេះ Live មើល!\nឆ្លើយមិនចេញ = ធ្លាក់ 100%!", 1),
            (1272, "STEP 3 • WHY COMPANIES HIRE", "🎯", "Real Engineering Value", M3D_MINT,
             "ក្រុមហ៊ុនមិនជួលអ្នកមក\nចុច Copy-Paste ជំនួស AI ទេ!\nគេជួលអ្នកឲ្យ គិត, Design\nនិងទទួលខុសត្រូវលើកូដពិត!", 2),
        ]
        for cx, pill, em, sub, col, body, slot in cols:
            c, d = draw_diorama_card(468, 326, accent_col=col, fill=CARD_PLUM, radius=22, shadow_offset=9)
            draw_3d_pill(d, 20, 16, pill, col, font_size=15, height=32, solid=True)
            paste_emoji(c, em, 424, 34, size=36)
            d.text((22, 62), sub, font=load_font(24, bold=True), fill=TEXT_IVORY + (255,))
            d.line((20, 96, 444, 96), fill=col + (180,), width=2)
            km = render_khmer_png(body, font_size=22, max_width=424, hex_color="FAF8FF", align="left")
            c.alpha_composite(km, (22, 110))
            layers.append(MotionLayer(pil_to_bgra(c), cx, 286, delay=0.10 + slot * 0.10, dur=0.40, anim="pop", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=9))

        arrows = [
            HoloArrow((656, 450), (718, 450), -20, "ASK", M3D_CORAL, trigger_slot=1),
            HoloArrow((1202, 450), (1264, 450), -20, "TRUTH", M3D_MINT, trigger_slot=2),
        ]
        actors = [
            Mannequin3D(
                x=460, floor_y=892, scale=0.78, facing=1, material="porcelain", role_tag="CANDIDATE", rim_rgb=M3D_AMBER,
                slot_poses={0: "waving", 1: "interview_freeze", 2: "thinking"},
                slot_badges={0: ("LOOKS PRO!", M3D_SKY), 1: ("CAUGHT!", M3D_CORAL), 2: ("OWN THE CODE", M3D_MINT)},
            ),
            Mannequin3D(
                x=1460, floor_y=892, scale=0.78, facing=-1, material="obsidian", role_tag="TECH LEAD", rim_rgb=M3D_SKY,
                slot_poses={0: "debug_detective", 1: "architect", 2: "victory"},
                slot_targets={0: (460, 450), 1: (960, 450), 2: (1500, 450)},
                slot_badges={0: ("REVIEWING...", M3D_SKY), 1: ("LIVE TEST!", M3D_CORAL), 2: ("HIRE THINKERS", M3D_MINT)},
            ),
        ]
        return DioramaScene(accent_rgb=M3D_AMBER, layers=layers, actors=actors, arrows=arrows)

    # =========================================================================
    # 07. m3d_rule1_architect_first — Chapter 5: Pro Habit #1 Architect First!
    # =========================================================================
    if visual_key == "m3d_rule1_architect_first":
        layers = make_diorama_header(
            "CHAPTER 05  •  PRO HABIT #1: ARCHITECT FIRST",
            M3D_SKY,
            "ទម្លាប់ប្រូ #1៖ អ្នកជា Architect — AI ជាអ្នកជួយវាយកូដ!",
            "Stop writing vague 3-word prompts — design a crisp 3-bullet spec before prompting",
        )
        cards = [
            (0, "STOP • LAZY VAGUE PROMPTS", "❌", "ឈប់វាយ Prompt ខ្លីៗគ្មានទិសដៅ៖ 'make login screen' ឬ 'fix my app'!\nPrompt មិនច្បាស់ → AI ស្មានផ្តេសផ្តាស ចេញកូដរញ៉េរញ៉ៃពេញ Project!", 'Bad: "make login screen"', M3D_CORAL),
            (1, "DO THIS • WRITE 3-BULLET SPEC FIRST", "📐", "មុនសួរ Cursor / Gemini សរសេរ Spec 3 ចំណុចខ្លួនឯងសិន៖\n1. Data Model មានអ្វីខ្លះ? • 2. Folder Layer ណា? • 3. Edge Cases (Offline / Null)?", "Model + Layer + Edge Cases", M3D_SKY),
            (2, "RESULT • SENIOR-GRADE OUTPUT", "🚀", "ពេលផ្តល់ប្លង់ Spec ច្បាស់លាស់ → AI បង្កើតកូដស្អាតដូច Senior សរសេរ\nហើយអ្នកក្តាប់ Architecture ទាំងមូលក្នុងដៃបាន 100%!", "Clean Code + Full Control", M3D_MINT),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 430, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=275, floor_y=892, scale=1.08, facing=1, material="porcelain", role_tag="ARCHITECT", rim_rgb=M3D_SKY,
                slot_poses={0: "thinking", 1: "architect", 2: "victory"},
                slot_targets={0: (500, 385), 1: (500, 585), 2: (500, 785)},
                slot_badges={0: ("NO VAGUE PROMPT", M3D_CORAL), 1: ("3-BULLET SPEC!", M3D_SKY), 2: ("100% CONTROL!", M3D_MINT)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_SKY, layers=layers, actors=actors)

    # =========================================================================
    # 08. m3d_rule2_explain_before_accept — Chapter 6: Pro Habit #2 No Blind Accept!
    # =========================================================================
    if visual_key == "m3d_rule2_explain_before_accept":
        layers = make_diorama_header(
            "CHAPTER 06  •  PRO HABIT #2: NO BLIND ACCEPT",
            M3D_VIOLET,
            "ទម្លាប់ប្រូ #2៖ ហាមចុច Accept ទាំងបិទភ្នែក — សួរ AI ឲ្យបង្រៀនវិញ!",
            "Turn every single AI code diff into a private 1-on-1 senior mentorship session",
        )
        cards = [
            (0, "RULE • READ EVERY DIFF LINE BY LINE", "👀", "រាល់ពេល AI បង្កើត Diff មក ត្រូវអានម្តងមួយបន្ទាត់ដោយយកចិត្តទុកដាក់!\nបើបន្ទាត់ណាមិនអាចពន្យល់ជាភាសាខ្មែរឲ្យមិត្តភក្តិស្តាប់យល់ → កុំទាន់ Accept!", "Explain In Khmer First!", M3D_AMBER),
            (1, "GOLDEN PROMPT • ASK 'WHY & WHAT BREAKS?'", "💬", "សួរ AI វិញ៖ «ពន្យល់ខ្ញុំផង ហេតុអ្វីប្រើវិធីនេះ ហើយមានអ្វីខូចបើលុបបន្ទាត់នេះចោល?»\nភ្លាមៗ AI ក្លាយជាគ្រូបង្រៀន Senior ផ្ទាល់ខ្លួន 24 ម៉ោង!", "AI = Personal Senior Tutor", M3D_VIOLET),
            (2, "PAYOFF • 5X FASTER SKILL GROWTH", "📈", "អនុវត្តទម្លាប់នេះតែ 3 ខែ → អ្នករៀន Architecture & Debugging ពិតប្រាកដ\nបានលឿនជាងការអង្គុយមើល Tutorial ធម្មតាដល់ទៅ 5 ដង!", "5x Learning Velocity!", M3D_MINT),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1300, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=1635, floor_y=892, scale=1.08, facing=-1, material="porcelain", role_tag="SMART JUNIOR", rim_rgb=M3D_VIOLET,
                slot_poses={0: "debug_detective", 1: "thinking", 2: "victory"},
                slot_badges={0: ("READ DIFF!", M3D_AMBER), 1: ("ASK WHY!", M3D_VIOLET), 2: ("5X FASTER!", M3D_MINT)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_VIOLET, layers=layers, actors=actors)

    # =========================================================================
    # 09. m3d_rule3_ai_as_mentor — Chapter 7: Pro Habit #3 AI as Strict Reviewer & Tester
    # =========================================================================
    if visual_key == "m3d_rule3_ai_as_mentor":
        layers = make_diorama_header(
            "CHAPTER 07  •  PRO HABIT #3: STRICT REVIEWER & TESTER",
            M3D_MINT,
            "ទម្លាប់ប្រូ #3៖ ប្រើ AI ធ្វើ Code Reviewer & បង្កើត Unit Tests!",
            "Flip the script: write the core code yourself, then let AI hunt bugs and generate tests",
        )
        cards = [
            (0, "3A • AI AS STRICT SENIOR REVIEWER", "🔍", "សរសេរកូដដោយខ្លួនឯងសិន រួចឲ្យ AI ជួយត្រួតពិនិត្យដូច Senior Reviewer!\nឲ្យវាជួយរក Memory Leak, Race Condition, និងបញ្ហាអក្សរខ្មែរ!", "Find Leaks & Race Conditions", M3D_SKY),
            (1, "3B • AUTO-GENERATE UNIT TESTS & EDGE CASES", "🧪", "ប្រើ AI ជួយបង្កើត Unit Tests សម្រាប់ USD ⇄ KHR, ដាច់ 4G & Null Safety!\nសន្សំពេលច្រើន ហើយកូដរបស់អ្នករឹងមាំ 100% មុន Push ឡើង GitHub!", "USD/KHR + Offline Tests", M3D_MINT),
            (2, "3C • COPY-PASTE THIS PRO PROMPT!", "⭐", "Prompt គំរូ៖ «Act as a Senior Mobile Engineer — review my code, find 3 flaws\nand write 5 Unit Tests covering edge cases!»", "Ready-To-Use Senior Prompt", M3D_GOLD),
        ]
        for slot, pill, em, body, hint, col in cards:
            y = 300 + slot * 198
            im = _diorama_slab(1310, 178, pill, em, body, hint, col)
            layers.append(MotionLayer(pil_to_bgra(im), 430, y, delay=0.10 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=275, floor_y=892, scale=1.08, facing=1, material="obsidian", role_tag="AI REVIEWER", rim_rgb=M3D_MINT,
                slot_poses={0: "debug_detective", 1: "architect", 2: "victory"},
                slot_targets={0: (500, 385), 1: (500, 585), 2: (500, 785)},
                slot_badges={0: ("3 FLAWS FOUND", M3D_SKY), 1: ("5 TESTS PASS", M3D_MINT), 2: ("SHIP PRO!", M3D_GOLD)},
            )
        ]
        return DioramaScene(accent_rgb=M3D_MINT, layers=layers, actors=actors)

    # =========================================================================
    # 10. m3d_compare_vibe_vs_10x — Chapter 8: Blind Copy Junior vs 10x Junior!
    # =========================================================================
    if visual_key == "m3d_compare_vibe_vs_10x":
        layers = make_diorama_header(
            "CHAPTER 08  •  TWO CAREERS IN 2027",
            M3D_GOLD,
            "Junior ប្រើ AI បិទខួរក្បាល vs Junior 10X ប្រើ AI ជាខួរក្បាលជំនួយ!",
            "Same AI tools, completely opposite career outcomes in Cambodia's 2027 tech market",
        )
        # Slot 0: Blind AI Junior
        c0, d0 = draw_diorama_card(580, 520, accent_col=M3D_CORAL, fill=CARD_PLUM, radius=24, shadow_offset=9)
        draw_3d_pill(d0, 24, 22, "BLIND COPY-PASTE JUNIOR", M3D_CORAL, font_size=18, height=36, solid=True)
        paste_emoji(c0, "❌", 528, 42, size=40)
        b_bad = [
            "• វាយ Prompt ខ្លីៗ → Accept All មិនអាន",
            "• Copy Error បោះចូល AI មិនអាន Stack Trace",
            "• ភ័យគាំងពេល Interview បិទ Wi-Fi",
            "• ជាប់គាំងពេលជួប Bug ពិតលើ Production!",
        ]
        by0 = 88
        for bt in b_bad:
            kb = render_khmer_png(bt, font_size=24, max_width=530, hex_color="FAF8FF", align="left")
            c0.alpha_composite(kb, (24, by0))
            by0 += kb.height + 6
        layers.append(MotionLayer(pil_to_bgra(c0), 366, 316, delay=0.14, dur=0.42, anim="pop", focus_slot=0, glow_rgb=M3D_CORAL, border_radius=24, content_pad_br=9))

        # Slot 1: 10x AI-Augmented Junior!
        c1, d1 = draw_diorama_card(580, 520, accent_col=M3D_MINT, fill=CARD_PLUM, radius=24, shadow_offset=9)
        draw_3d_pill(d1, 24, 22, "10X AI-AUGMENTED JUNIOR", M3D_MINT, font_size=18, height=36, solid=True)
        paste_emoji(c1, "🏆", 528, 42, size=40)
        b_pro = [
            "• គូរ 3-Bullet Spec មុនសួរ Cursor / Gemini",
            "• អានគ្រប់ Diff + សួរ 'Why?' មុន Accept",
            "• ប្រើ AI ធ្វើ Strict Reviewer & Unit Tests",
            "• ធ្វើការលឿន & ជាប់ការងារភ្លាមៗ 2027!",
        ]
        by1 = 88
        for bt in b_pro:
            kb = render_khmer_png(bt, font_size=24, max_width=530, hex_color="FAF8FF", align="left")
            c1.alpha_composite(kb, (24, by1))
            by1 += kb.height + 6
        layers.append(MotionLayer(pil_to_bgra(c1), 978, 316, delay=0.26, dur=0.42, anim="pop", focus_slot=1, glow_rgb=M3D_MINT, border_radius=24, content_pad_br=9))

        actors = [
            Mannequin3D(
                x=250, floor_y=892, scale=1.04, facing=1, material="porcelain", role_tag="BLIND COPY", rim_rgb=M3D_CORAL,
                slot_poses={0: "interview_freeze", 1: "thinking"},
                slot_badges={0: ("STUCK!", M3D_CORAL), 1: ("CHANGE NOW", M3D_AMBER)},
            ),
            Mannequin3D(
                x=1670, floor_y=892, scale=1.04, facing=-1, material="obsidian", role_tag="10X DEV", rim_rgb=M3D_MINT,
                slot_poses={0: "thinking", 1: "victory"},
                slot_badges={0: ("BE SMART", M3D_SKY), 1: ("HIRED 2027!", M3D_MINT)},
            ),
        ]
        return DioramaScene(accent_rgb=M3D_GOLD, layers=layers, actors=actors)

    # =========================================================================
    # 11. m3d_5_ai_laws — Pause & Screenshot: 5 Golden AI Coding Laws!
    # =========================================================================
    if visual_key == "m3d_5_ai_laws":
        layers = make_diorama_header(
            "PAUSE & SCREENSHOT  •  5 GOLDEN AI CODING LAWS",
            M3D_VIOLET,
            "ច្បាប់មាសទាំង ៥ ប្រើ AI Coding ឲ្យកាន់តែពូកែ (មិនបាត់សមត្ថភាព!)",
            "Save this 2027 AI blueprint — build faster while getting smarter every single week",
        )
        rows = [
            ("01", "10-Min Debug Rule", "ជួប Error អាន Stack Trace & គិតរកមូលហេតុខ្លួនឯង 10 នាទីសិន មុនសួរ AI", M3D_CORAL),
            ("02", "Architect First", "សរសេរ 3-Bullet Spec (Model, Layer, Edge Cases) ជានិច្ច មុនឲ្យ AI សរសេរកូដ", M3D_SKY),
            ("03", "No Blind Accept", "អាន Diff គ្រប់បន្ទាត់ — បើពន្យល់ជាខ្មែរមិនចេញ សួរ AI ឲ្យបកស្រាយសិន", M3D_VIOLET),
            ("04", "AI Review & Test", "ប្រើ AI ធ្វើ Strict Reviewer រក Memory Leak / Security & បង្កើត Unit Tests", M3D_MINT),
            ("05", "AI-Off Practice", "ហាត់សរសេរកូដដោយបិទ AI 1 ដង/សប្តាហ៍ ដើម្បីរក្សាខួរក្បាលមុតស្រួចពេល Interview", M3D_GOLD),
        ]
        for idx, (num, tag, desc, col) in enumerate(rows):
            layers.append(_law_row(num, tag, desc, 294 + idx * 120, col, focus_slot=idx, delay=0.08 + idx * 0.08))

        actors = [
            Mannequin3D(
                x=275, floor_y=892, scale=1.06, facing=1, material="porcelain", role_tag="10X ARCHITECT", rim_rgb=M3D_VIOLET,
                slot_poses={0: "debug_detective", 1: "architect", 2: "thinking", 3: "architect", 4: "victory"},
                slot_targets={0: (440, 346), 1: (440, 466), 2: (440, 586), 3: (440, 706), 4: (440, 826)},
                slot_badges={
                    0: ("RULE #1", M3D_CORAL),
                    1: ("RULE #2", M3D_SKY),
                    2: ("RULE #3", M3D_VIOLET),
                    3: ("RULE #4", M3D_MINT),
                    4: ("UNSTOPPABLE!", M3D_GOLD),
                },
            )
        ]
        return DioramaScene(accent_rgb=M3D_VIOLET, layers=layers, actors=actors)

    # =========================================================================
    # 12. m3d_series_finale — Season 1 Finale (10/10) & Season 2 Vote!
    # =========================================================================
    if visual_key == "m3d_series_finale":
        layers: List[MotionLayer] = []
        hero, dh = draw_diorama_card(1180, 276, accent_col=M3D_GOLD, fill=CARD_PLUM, radius=26, shadow_offset=9)
        draw_3d_pill(dh, 360, 22, "SEASON 1 COMPLETE (10/10)  •  THANK YOU!", M3D_GOLD, font_size=17, height=34, solid=True)
        km_h = render_khmer_png("🎉 អរគុណសម្រាប់ការតាមដានទាំង 10 ភាគ! Like & Subscribe!", font_size=36, max_width=1120, hex_color="FAF8FF", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_h, ((1180 - km_h.width) // 2, 86))
        km_s = render_khmer_png("Comment បោះឆ្នោតសម្រាប់ Season 2 ខាងក្រោម — ចង់មើលប្រធានបទមួយណា?", font_size=26, max_width=1120, hex_color="2DD4BF", align="center")
        hero.alpha_composite(km_s, ((1180 - km_s.width) // 2, 178))
        layers.append(MotionLayer(pil_to_bgra(hero), 370, 118, delay=0.06, dur=0.42, anim="pop", content_pad_br=9))

        # Slot 0: Season 2 Vote 1
        v1, dv1 = draw_diorama_card(570, 316, accent_col=M3D_CORAL, fill=CARD_PLUM, radius=24, shadow_offset=9)
        draw_3d_pill(dv1, 24, 22, "COMMENT: 1", M3D_CORAL, font_size=18, height=36, solid=True)
        paste_emoji(v1, "🔥", 516, 44, size=44)
        km_v1 = render_khmer_png("របៀបចាប់ & ជួសជុល Production Crash\nពិតៗដោយ Firebase Crashlytics\nនិង Sentry ដូច Senior Dev!", font_size=25, max_width=520, hex_color="FAF8FF", align="left")
        v1.alpha_composite(km_v1, (24, 88))
        layers.append(MotionLayer(pil_to_bgra(v1), 370, 442, delay=0.18, dur=0.40, anim="pop", focus_slot=0, glow_rgb=M3D_CORAL, border_radius=24, content_pad_br=9))

        # Slot 1: Season 2 Vote 2
        v2, dv2 = draw_diorama_card(570, 316, accent_col=M3D_VIOLET, fill=CARD_PLUM, radius=24, shadow_offset=9)
        draw_3d_pill(dv2, 24, 22, "COMMENT: 2", M3D_VIOLET, font_size=18, height=36, solid=True)
        paste_emoji(v2, "🏗️", 516, 44, size=44)
        km_v2 = render_khmer_png("Mobile System Design (Junior → Senior)\nការរចនា Caching, Pagination &\nOffline-First Architecture!", font_size=25, max_width=520, hex_color="FAF8FF", align="left")
        v2.alpha_composite(km_v2, (24, 88))
        layers.append(MotionLayer(pil_to_bgra(v2), 980, 442, delay=0.28, dur=0.40, anim="pop", focus_slot=1, glow_rgb=M3D_VIOLET, border_radius=24, content_pad_br=9))

        for idx, (nm, sp) in enumerate([("flutter", False), ("dart", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False)]):
            layers.append(make_floating_logo(nm, 460 + idx * 200, 822, size=52, delay=0.38 + idx * 0.05, spin=sp, phase=idx * 0.7))

        actors = [
            Mannequin3D(
                x=245, floor_y=892, scale=1.06, facing=1, material="porcelain", role_tag="10/10 DONE!", rim_rgb=M3D_GOLD,
                slot_poses={0: "victory", 1: "waving"},
                slot_badges={0: ("SEASON 1!", M3D_GOLD), 1: ("SEE YOU S2!", M3D_MINT)},
            ),
            Mannequin3D(
                x=1675, floor_y=892, scale=1.06, facing=-1, material="obsidian", role_tag="AI MENTOR", rim_rgb=M3D_VIOLET,
                slot_poses={0: "architect", 1: "victory"},
                slot_targets={0: (560, 580), 1: (1260, 580)},
                slot_badges={0: ("VOTE 1!", M3D_CORAL), 1: ("VOTE 2!", M3D_VIOLET)},
            ),
        ]
        return DioramaScene(accent_rgb=M3D_GOLD, layers=layers, actors=actors)

    raise ValueError(f"Unknown Topic 10 visual key: {visual_key}")

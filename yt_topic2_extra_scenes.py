"""
Dynamic Expansion Scenes for YouTube Topic 2 (1920x1080 Pro Kinetic Renderer)
Adds 18 wording-synced scenes so EVERY narration segment gets fresh, fast-paced visuals
(including a 2-beat expansion for `00d_hook_intro` & `00b_hook_kh_break`, plus splits
for every long 15-39s hold across Chapters 1-6).

All elements stay strictly inside the invisible Safe Area: X=[160..1760], Y=[96..984],
using Google Font Battambang, full-color Apple Emojis, official transparent logos,
rounded neon glows, typewriter text motion, and animated pointer choreography.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple


def build_extra_scene(visual_key: str, m) -> Optional[object]:
    """
    Build any of the 18 expansion scenes using helpers from render_yt_topic2_1080p module `m`.
    Returns MotionScene or None if visual_key belongs to the core builder.
    """
    SX, SY = m.SAFE_X0, 272
    W = m.W
    SAFE_X1, SAFE_Y0, SAFE_W = m.SAFE_X1, m.SAFE_Y0, m.SAFE_W
    CYAN, EMERALD, ROSE, AMBER, VIOLET, PINK = m.CYAN, m.EMERALD, m.ROSE, m.AMBER, m.VIOLET, m.PINK
    TEXT_WHITE, TEXT_MUTED = m.TEXT_WHITE, m.TEXT_MUTED

    # ── HOOK EXPANSION A (00b second half): 2x2 Magnified Glitch Showcase ──
    if visual_key == "hook_kh_zoom_pain":
        sc = m.MotionScene(ROSE, fx_mode="glitch", focus_step_sec=1.6)
        sc.layers.extend(
            m.make_header_layers(
                "🔍 CLOSE-UP  •  REAL KHMER UI GLITCHES",
                ROSE,
                "😱 មើលជិតៗ... 4 កំហុសដែលធ្វើឲ្យភ្ញៀវឈប់ប្រើ App!",
                "Clipped vowels, chopped subscripts, broken line wraps & 0-result Khmer search",
            )
        )
        quads = [
            ("✂️", "1. ដាច់សក់ & ដាច់ជើង", "CLIPPED BUTTON", ROSE, True, "បញ្ជាក់ការទូទាត់"),
            ("🧩", "2. បាក់បន្ទាត់ខុស", "MID-WORD BREAK", AMBER, False, "ប្រទេសកម្◌..."),
            ("🎨", "3. លាយអង់គ្លេសមិនស្អាត", "FONT MISMATCH", VIOLET, False, "ទូទាត់ $25.00 □□"),
            ("🔍", "4. Search រកមិនឃើញ", "0 RESULTS BUG", CYAN, False, "ភ្នំពេញ -> 0 Found"),
        ]
        qw, qh, gx, gy = 780, 294, 40, 34
        for idx, (emo, title, tag, col, is_clip, sample) in enumerate(quads):
            col_i, row_i = idx % 2, idx // 2
            qx = SX + col_i * (qw + gx)
            qy = SY + 14 + row_i * (qh + gy)
            im, d = m.make_card(qw, qh, col, fill=(30, 18, 32, 245))
            m.paste_emoji(im, emo, 46, 44, 34)
            im.alpha_composite(m.render_khmer_png(title, 33, 460, "F8FAFC", "left"), (66, 12))
            bw = int(d.textlength(tag, font=m.load_font(17, bold=True))) + 24
            m.draw_box(d, (qw - bw - 22, 22, qw - 22, 56), 14, (col[0], col[1], col[2], 50), col + (255,), 2)
            d.text((qw - bw - 10, 28), tag, font=m.load_font(17, bold=True), fill=col + (255,))
            m.draw_box(d, (26, 108, qw - 26, 256), 18, (15, 20, 36, 255), col + (200,), 2)
            if is_clip:
                m.paste_clipped_into(im, sample, (40, 148, qw - 40, 214), font_size=40)
            else:
                sm = m.render_khmer_png(sample, 42, qw - 80, "FDA4AF" if idx == 1 else "FDE047", "center", 1)
                im.alpha_composite(sm, ((qw - sm.width) // 2, 108 + (148 - sm.height) // 2))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), qx, qy,
                    delay=0.10 + idx * 0.14, dur=0.42, anim="pop_spring",
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.76, 0.62),
                )
            )
        return sc

    # ── HOOK EXPANSION B (00d first half): 4-Step Mission Roadmap ──
    if visual_key == "hook_roadmap_4bugs":
        sc = m.MotionScene(AMBER, focus_step_sec=1.35)
        sc.layers.extend(
            m.make_header_layers(
                "🗺️ TODAY'S ROADMAP  •  4 FIXES IN 8 MINUTES",
                AMBER,
                "🎯 បញ្ហាអក្សរខ្មែរធំៗទាំង 4 ដែលយើងនឹងកែថ្ងៃនេះ!",
                "Step-by-step production fixes for Flutter, React Native, iOS & Android",
            )
        )
        steps = [
            ("01", "✂️", "ដាច់សក់ & ដាច់ជើង", "lineHeight 1.7 + FontPadding", ROSE),
            ("02", "🧩", "បាក់បន្ទាត់ & កាត់ពាក្យ", "ZWSP + Grapheme Cluster", CYAN),
            ("03", "🎨", "Font & iOS/Android", "Battambang + PostScript Fix", AMBER),
            ("04", "🔍", "Search & លេខខ្មែរ", "Normalize + KHQR Digits", EMERALD),
        ]
        cw, gap = 382, 24
        for idx, (num, emo, km, sub, col) in enumerate(steps):
            im, d = m.make_card(cw, 520, col, fill=(19, 28, 49, 245), radius=24, border_w=3)
            m.draw_box(d, (24, 24, 102, 78), 16, (col[0], col[1], col[2], 50), col + (255,), 2)
            d.text((40, 36), num, font=m.load_font(28, mono=True, bold=True), fill=col + (255,))
            m.paste_emoji(im, emo, cw // 2, 168, 76)
            km_im = m.render_khmer_png(km, 34, cw - 36, "F8FAFC", "center", 1)
            im.alpha_composite(km_im, ((cw - km_im.width) // 2, 244))
            m.draw_box(d, (22, 390, cw - 22, 474), 16, (11, 17, 32, 255), col + (160,), 2)
            fs = m.load_font(20, mono=True, bold=True)
            tw = int(d.textlength(sub, font=fs))
            d.text(((cw - tw) // 2, 420), sub, font=fs, fill=col + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX + idx * (cw + gap), SY + 36,
                    delay=0.10 + idx * 0.14, dur=0.42, anim="pop_spring", float_amp=4.0, float_phase=idx * 0.7,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.55, 0.56), border_radius=24,
                )
            )
        return sc

    # ── HOOK EXPANSION C (00d second half): Banking & Super-App Pro Polish Showcase ──
    if visual_key == "hook_bank_superapp":
        sc = m.MotionScene(EMERALD, focus_step_sec=2.4)
        sc.layers.extend(
            m.make_header_layers(
                "🏦 PRODUCTION QUALITY  •  CAMBODIA SUPER-APP STANDARD",
                EMERALD,
                "🚀 កែឲ្យស្អាតដូច App ធនាគារ & Super-App ធំៗ! តោះចាប់ផ្តើម!",
                "Zero clipping • Crisp Khmer typography • Bulletproof KHQR & Search",
            )
        )
        # Animated official logos top-right
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 306, SAFE_Y0 + 16, 62, 0.12, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 228, SAFE_Y0 + 14, 66, 0.20, True, 0.8))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 150, SAFE_Y0 + 16, 62, 0.28, False, 1.6))
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 74, SAFE_Y0 + 16, 62, 0.36, False, 2.4))

        # Left side: Before (Broken Mini Card) -> Arrow -> Right: Clean Banking Super-App Phone!
        left, d = m.make_card(940, 588, EMERALD, fill=(14, 34, 38, 245), radius=26, border_w=3)
        m.paste_emoji(left, "✨", 52, 52, 40)
        left.alpha_composite(m.render_khmer_png("កម្រិត App ធនាគារ & Super-App កម្ពុជា", 38, 820, "34D399", "left", 1), (82, 16))
        perks = [
            ("✅", "អក្សរខ្មែរពេញជើង ពេញសក់ គ្រប់ទំហំអេក្រង់ iOS & Android"),
            ("✅", "បាក់បន្ទាត់ត្រឹមត្រូវ មិនកាត់ដាច់ព្យាង្គ ឬលេចរង្វង់ចុចៗ"),
            ("✅", "Search ភ្នំពេញ និងបញ្ចូលលេខ KHQR ដើរ 100% ឥត Error"),
        ]
        for pi, (pe, pt) in enumerate(perks):
            py = 138 + pi * 102
            m.draw_box(d, (28, py, 912, py + 84), 16, (15, 23, 42, 255), EMERALD + (160,), 2)
            m.paste_emoji(left, pe, 68, py + 42, 32)
            left.alpha_composite(m.render_khmer_png(pt, 27, 780, "F8FAFC", "left"), (96, py + 4))

        # Big launch CTA banner inside left card
        m.draw_box(d, (28, 464, 912, 558), 20, (16, 185, 129, 255))
        go_im = m.render_khmer_png("🔥 តោះ ចាប់ផ្តើមសរសេរកូដ!  LET'S GO!", 36, 840, "042F24", "center", 0, "Battambang-Black")
        left.alpha_composite(go_im, ((940 - go_im.width) // 2, 464 + (94 - go_im.height) // 2))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 22,
                delay=0.14, dur=0.45, anim="slide_left", slide_dist=56,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.62, 0.86), border_radius=26,
            )
        )

        # Right side: Ultra-clean Cambodian Banking / KHQR Phone Mockup
        ph, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(590, 610, EMERALD, "KHQR PRO")
        m.draw_box(d, (sx0 + 18, sy0 + 18, sx1 - 18, sy0 + 182), 20, (18, 44, 48, 255), EMERALD + (220,), 2)
        ph.alpha_composite(m.render_khmer_png("💳 គណនីសន្សំ • សមតុល្យ", 26, 480, "6EE7B7", "left"), (sx0 + 30, sy0 + 20))
        d.text((sx0 + 44, sy0 + 96), "$1,250.00 USD", font=m.load_font(46, bold=True), fill=TEXT_WHITE + (255,))
        m.draw_box(d, (sx0 + 18, sy0 + 204, sx1 - 18, sy0 + 382), 20, (24, 34, 56, 255), CYAN + (190,), 2)
        ph.alpha_composite(m.render_khmer_png("✅ ទូទាត់ KHQR ជោគជ័យ!", 32, 480, "34D399", "center"), (sx0 + 30, sy0 + 214))
        ph.alpha_composite(m.render_khmer_png("ហាងកាហ្វេ ភ្នំពេញ • 012 345 678", 25, 480, "CBD5E1", "center"), (sx0 + 30, sy0 + 298))
        m.draw_box(d, (sx0 + 18, sy0 + 414, sx1 - 18, sy0 + 506), 18, (16, 185, 129, 255))
        b_im = m.render_khmer_png("បញ្ជាក់ការទូទាត់ប្រាក់", 32, 460, "042F24", "center")
        ph.alpha_composite(b_im, (sx0 + 18 + (sx1 - sx0 - 36 - b_im.width) // 2, sy0 + 414 + (92 - b_im.height) // 2))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(ph), SAFE_X1 - 595, SY + 12,
                delay=0.22, dur=0.48, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.55, 0.78), border_radius=42,
            )
        )
        return sc

    # ── CHAPTER 1 EXPANSION (01c): Magnified Double-Stacked Subscript Anatomy (`ស្ត្រី`) ──
    if visual_key == "anatomy_double_stack":
        sc = m.MotionScene(ROSE, focus_step_sec=3.2)
        sc.layers.extend(
            m.make_header_layers(
                "🔬 DOUBLE-STACKED SUBSCRIPTS",
                ROSE,
                "⚠️ ពាក្យដូច «ស្ត្រី» ត្រួតជើងដល់ទៅ 2 ជាន់!",
                "Why default English line-height (1.15x - 1.25x) ALWAYS slices Khmer!",
            )
        )
        left, d = m.make_card(720, 624, ROSE, fill=(32, 18, 32, 245))
        d.text((34, 28), "WORD SPECIMEN: 4 STACKED GLYPHS", font=m.load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        # Red English clipping lines slicing top & bottom!
        d.rectangle((36, 214, 684, 376), fill=(64, 18, 36, 255), outline=ROSE + (255,), width=3)
        d.text((44, 180), "English Default Box (1.2x) -> CUTS TOP & BOTTOM!", font=m.load_font(18, mono=True, bold=True), fill=ROSE + (255,))
        big = m.render_khmer_png("ស្ត្រី", 172, 600, "FFFFFF", "center", 1, "Battambang-Black")
        left.alpha_composite(big, ((720 - big.width) // 2, 106))
        left.alpha_composite(m.render_khmer_png("ស + ្ដ + ្រ + ី  = កម្ពស់ជិត 2 ដងនៃអង់គ្លេស!", 28, 660, "FDE047", "center"), (30, 514))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 16,
                delay=0.16, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.52, 0.50),
            )
        )

        # Right: 4 stacked layers breakdown cards
        parts = [
            ("⬆️", "ស្រៈលើ (ី)", "Pushes above Latin cap-height", AMBER),
            ("🔤", "ព្យញ្ជនៈគោល (ស)", "Base letter on baseline", CYAN),
            ("⬇️", "ជើងទី ១ (្ដ)", "First subscript below baseline", VIOLET),
            ("💥", "ជើងទី ២ (្រ)", "Second subscript pushes even lower!", ROSE),
        ]
        for idx, (emo, km, en, col) in enumerate(parts):
            im, d = m.make_card(835, 138, col)
            m.paste_emoji(im, emo, 54, 69, 40)
            im.alpha_composite(m.render_khmer_png(km, 34, 700, "F8FAFC", "left"), (92, 6))
            d.text((112, 92), en, font=m.load_font(22), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SAFE_X1 - 835, SY + 16 + idx * 162,
                    delay=0.22 + idx * 0.18, dur=0.44, anim="slide_right", slide_dist=52,
                    focus_slot=idx + 1, glow_rgb=col, pointer_anchor=(0.82, 0.52),
                )
            )
        return sc

    # ── CHAPTER 2 EXPANSION A (02b): Dedicated 2 Root Causes Visual ──
    if visual_key == "bug1_root_causes":
        sc = m.MotionScene(AMBER, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "🔎 ROOT CAUSE ANALYSIS  •  BUG #1",
                AMBER,
                "⚠️ មូលហេតុធំបំផុត 2 ដែលធ្វើឲ្យដាច់សក់ & ដាច់ជើង!",
                "Check these 2 properties first whenever Khmer text clips on mobile",
            )
        )
        cards = [
            (
                "📏", "CAUSE #1 — FIXED HEIGHT", "ដាក់កម្ពស់ថេរ (Fixed Height) តូចពេក!", ROSE,
                ["SizedBox(height: 36, ...)", "style={{ height: 24 }}", ".frame(height: 22)"],
                "Use minHeight + vertical padding instead!",
            ),
            (
                "📐", "CAUSE #2 — TIGHT LINE HEIGHT", "គម្លាតបន្ទាត់ (lineHeight) ជិតគ្នាពេក!", AMBER,
                ["TextStyle(height: 1.0)", "lineHeight: 18 // too tight!", "includeFontPadding: false"],
                "Set lineHeight >= 1.6x–1.8x fontSize!",
            ),
        ]
        for idx, (emo, tag, km, col, bads, tip) in enumerate(cards):
            im, d = m.make_card(778, 620, col, fill=(28, 18, 30, 245) if idx == 0 else (30, 24, 18, 245))
            m.paste_emoji(im, emo, 54, 48, 38)
            d.text((92, 34), tag, font=m.load_font(22, mono=True, bold=True), fill=col + (255,))
            im.alpha_composite(m.render_khmer_png(km, 36, 720, "F8FAFC", "left", 1), (18, 86))
            for bi, bcode in enumerate(bads):
                by = 212 + bi * 86
                m.draw_box(d, (30, by, 748, by + 68), 14, (52, 20, 34, 255), ROSE + (230,), 2)
                d.text((52, by + 20), f"X  {bcode}", font=m.load_font(23, mono=True, bold=True), fill=(253, 164, 175, 255))
            m.draw_box(d, (30, 502, 748, 586), 16, (14, 42, 38, 255), EMERALD + (230,), 2)
            d.text((52, 530), f"FIX -> {tip}", font=m.load_font(23, bold=True), fill=EMERALD + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX if idx == 0 else SAFE_X1 - 778, SY + 16,
                    delay=0.18 + idx * 0.28, dur=0.48, anim="slide_left" if idx == 0 else "slide_right",
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.68, 0.56),
                )
            )
        return sc

    # ── CHAPTER 2 EXPANSION B (02d): Dedicated Flutter StrutStyle Danger Card ──
    if visual_key == "bug1_flutter_strut":
        sc = m.MotionScene(AMBER, focus_step_sec=3.2)
        sc.layers.extend(
            m.make_header_layers(
                "⚠️ FLUTTER PRO WARNING  •  STRUTSTYLE",
                AMBER,
                "🚨 ប្រយ័ត្ន StrutStyle(forceStrutHeight: true) ក្នុង Flutter!",
                "Forcing a tight strut height slices Khmer subscripts even when height looks okay",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 92, SAFE_Y0 + 14, 76, 0.16, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1010, 620, "strut_warning.dart",
                [
                    ("// DANGER: Tight forceStrutHeight CHOPS Khmer!", "comment"),
                    ("Text(", "bad"),
                    ("  khmerText,", "bad"),
                    ("  strutStyle: const StrutStyle(", "bad"),
                    ("    height: 1.1,", "bad"),
                    ("    forceStrutHeight: true, // Slices subscripts!", "bad"),
                    ("  ),", "bad"),
                    (");", "bad"),
                    ("", "normal"),
                    ("// SAFE: Disable forceStrutHeight or use >= 1.7", "comment"),
                    ("Text(", "normal"),
                    ("  khmerText,", "normal"),
                    ("  style: const TextStyle(height: 1.7),", "good"),
                    ("  textHeightBehavior: const TextHeightBehavior(", "highlight"),
                    ("    applyHeightToFirstAscent: true,", "highlight"),
                    ("    applyHeightToLastDescent: true,", "highlight"),
                    ("  ),", "highlight"),
                    (");", "normal"),
                ],
                font_size=20, badge=("STRUTSTYLE TIP", AMBER), delay=0.14, line_stagger=0.14,
                focus_slot=0, glow_rgb=AMBER, pointer_anchor=(0.56, 0.72),
            )
        )
        card, d = m.make_card(548, 620, EMERALD)
        d.text((30, 32), "VISUAL DIFFERENCE", font=m.load_font(22, mono=True, bold=True), fill=CYAN + (255,))
        d.text((30, 96), "forceStrutHeight: true (1.1) [X]", font=m.load_font(20, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (30, 134, 518, 210), 14, (42, 18, 30, 255), ROSE + (255,), 2)
        m.paste_clipped_into(card, "ស្ត្រី និង ក្រុមហ៊ុន", (40, 144, 508, 200), font_size=34)

        d.text((30, 276), "height: 1.7 + Ascent/Descent [OK]", font=m.load_font(20, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (30, 316, 518, 434), 16, (14, 42, 38, 255), EMERALD + (255,), 2)
        ok = m.render_khmer_png("ស្ត្រី និង ក្រុមហ៊ុន", 36, 460, "ECFDF5", "center")
        card.alpha_composite(ok, ((548 - ok.width) // 2, 316 + (118 - ok.height) // 2))
        m.paste_emoji(card, "💡", 54, 520, 34)
        card.alpha_composite(m.render_khmer_png("ទុក space លើ & ក្រោមជានិច្ច!", 28, 440, "FDE047", "left"), (80, 488))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(card), SAFE_X1 - 548, SY + 16,
                delay=0.28, dur=0.46, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.58),
            )
        )
        return sc

    # ── CHAPTER 2 EXPANSION C (02e): Dedicated React Native Android Trap ──
    if visual_key == "bug1_rn_trap":
        sc = m.MotionScene(ROSE, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "🚨 REACT NATIVE ANDROID TRAP",
                ROSE,
                "❌ កុំធ្វើតាម Tutorial បរទេសដាក់ includeFontPadding: false!",
                "Great for English centering — disastrous for Khmer ascenders & subscripts!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 170, SAFE_Y0 + 10, 76, 0.14, True))
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 80, SAFE_Y0 + 14, 70, 0.24, False))

        left, d = m.make_card(778, 616, CYAN)
        m.paste_emoji(left, "🌎", 54, 48, 36)
        d.text((88, 34), "FOREIGN ENGLISH TUTORIALS", font=m.load_font(23, mono=True, bold=True), fill=CYAN + (255,))
        m.draw_box(d, (32, 114, 746, 250), 16, (15, 23, 42, 255), CYAN + (180,), 2)
        d.text((54, 152), "includeFontPadding: false", font=m.load_font(30, mono=True, bold=True), fill=CYAN + (255,))
        d.text((54, 200), "// Centers flat English text neatly", font=m.load_font(21, mono=True), fill=TEXT_MUTED + (255,))
        m.draw_box(d, (32, 294, 746, 444), 18, (16, 42, 42, 255), EMERALD + (220,), 2)
        d.text((220, 342), "Submit Order", font=m.load_font(44, bold=True), fill=TEXT_WHITE + (255,))
        d.text((34, 494), "Works ONLY because English has no stacked glyphs!", font=m.load_font(23), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 16,
                delay=0.16, dur=0.46, anim="slide_left",
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.56, 0.56),
            )
        )

        right, d = m.make_card(778, 616, ROSE, fill=(36, 16, 28, 246))
        m.paste_emoji(right, "💥", 54, 48, 36)
        d.text((88, 34), "IN CAMBODIAN KHMER APPS", font=m.load_font(23, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (32, 114, 746, 250), 16, (52, 18, 32, 255), ROSE + (255,), 2)
        d.text((54, 152), "includeFontPadding: false", font=m.load_font(30, mono=True, bold=True), fill=ROSE + (255,))
        d.text((54, 200), "// CHOPS Khmer top vowels & subscripts!", font=m.load_font(21, mono=True), fill=(253, 164, 175, 255))
        m.draw_box(d, (32, 294, 746, 412), 18, (190, 18, 60, 255), (253, 164, 175, 255), 3)
        m.paste_clipped_into(right, "បញ្ជាក់ការបញ្ជាទិញឥឡូវនេះ", (48, 314, 730, 392), font_size=40)
        right.alpha_composite(m.render_khmer_png("👉 ត្រូវទុក includeFontPadding: true ជានិច្ច!", 32, 700, "FDE047", "left", 1), (22, 474))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(right), SAFE_X1 - 778, SY + 16,
                delay=0.34, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.56, 0.56),
            )
        )
        return sc

    # ── CHAPTER 2 EXPANSION D (02g split): Android Compose Dedicated + iOS SwiftUI Dedicated ──
    if visual_key == "bug1_native_android":
        sc = m.MotionScene(EMERALD, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "BUG #1 FIX  •  ANDROID JETPACK COMPOSE",
                EMERALD,
                "✅ កែដាច់ជើងអក្សរក្នុង Android Jetpack Compose",
                "Keep PlatformTextStyle(includeFontPadding = true) + generous lineHeight",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 166, SAFE_Y0 + 14, 72, 0.14, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("kotlin", SAFE_X1 - 80, SAFE_Y0 + 18, 66, 0.24, False, 1.2))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1080, 620, "KhmerText.kt (Jetpack Compose)",
                [
                    ("// Keep Android font padding ON for Khmer!", "comment"),
                    ("@Composable", "keyword"),
                    ("fun KhmerPrimaryText(label: String) {", "keyword"),
                    ("  Text(", "normal"),
                    ("    text = label,", "normal"),
                    ("    fontSize = 16.sp,", "normal"),
                    ("    lineHeight = 28.sp, // 1.75x safe room", "good"),
                    ("    style = LocalTextStyle.current.copy(", "normal"),
                    ("      platformStyle = PlatformTextStyle(", "highlight"),
                    ("        includeFontPadding = true", "highlight"),
                    ("      )", "highlight"),
                    ("    ),", "normal"),
                    ("    modifier = Modifier.padding(vertical = 4.dp)", "good"),
                    ("  )", "normal"),
                    ("}", "keyword"),
                ],
                font_size=21, badge=("KOTLIN COMPOSE", EMERALD), delay=0.14, line_stagger=0.16,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.52, 0.62),
            )
        )
        card, d = m.make_card(480, 620, EMERALD)
        d.text((30, 32), "ANDROID RESULT", font=m.load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (28, 96, 452, 224), 18, (14, 42, 38, 255), EMERALD + (255,), 2)
        t_im = m.render_khmer_png("បញ្ជាក់ការទូទាត់ប្រាក់", 34, 400, "ECFDF5", "center")
        card.alpha_composite(t_im, ((480 - t_im.width) // 2, 96 + (128 - t_im.height) // 2))
        d.text((30, 276), "16.sp  ->  28.sp lineHeight", font=m.load_font(22, mono=True, bold=True), fill=CYAN + (255,))
        d.text((30, 324), "includeFontPadding = true", font=m.load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        d.text((30, 382), "Zero clipped ascenders across\nSamsung, Xiaomi, Pixel & Oppo!", font=m.load_font(22), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(card), SAFE_X1 - 480, SY + 16,
                delay=0.28, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.30),
            )
        )
        return sc

    if visual_key == "bug1_native_ios":
        sc = m.MotionScene(PINK, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "BUG #1 FIX  •  iOS SWIFTUI",
                PINK,
                "🍎 កែដាច់ជើងអក្សរក្នុង iOS SwiftUI",
                "Avoid tight .frame(height:) — use .lineSpacing(6) + .padding(.vertical, 4)",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 84, SAFE_Y0 + 14, 74, 0.14, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1080, 620, "KhmerView.swift (iOS SwiftUI)",
                [
                    ("// BAD: Tight fixed frame clips Khmer!", "comment"),
                    ("Text(label).frame(height: 20) // Clipped!", "bad"),
                    ("", "normal"),
                    ("// GOOD: Natural vertical room in SwiftUI", "comment"),
                    ("Text(khmerButtonLabel)", "normal"),
                    ("  .font(.custom(\"Battambang-Bold\", size: 16))", "good"),
                    ("  .lineSpacing(6)", "highlight"),
                    ("  .padding(.vertical, 4)", "highlight"),
                    ("  .fixedSize(", "normal"),
                    ("    horizontal: false,", "normal"),
                    ("    vertical: true // Never truncate vertically!", "good"),
                    ("  )", "normal"),
                ],
                font_size=21, badge=("iOS SWIFTUI", PINK), delay=0.14, line_stagger=0.16,
                focus_slot=0, glow_rgb=PINK, pointer_anchor=(0.48, 0.56),
            )
        )
        card, d = m.make_card(480, 620, PINK)
        d.text((30, 32), "iOS SWIFTUI RESULT", font=m.load_font(22, mono=True, bold=True), fill=PINK + (255,))
        m.draw_box(d, (28, 96, 452, 224), 18, (46, 20, 42, 255), PINK + (255,), 2)
        t_im = m.render_khmer_png("បញ្ជាក់ការទូទាត់ប្រាក់", 34, 400, "FFF1F2", "center")
        card.alpha_composite(t_im, ((480 - t_im.width) // 2, 96 + (128 - t_im.height) // 2))
        d.text((30, 276), ".lineSpacing(6)", font=m.load_font(23, mono=True, bold=True), fill=AMBER + (255,))
        d.text((30, 324), ".padding(.vertical, 4)", font=m.load_font(23, mono=True, bold=True), fill=EMERALD + (255,))
        d.text((30, 382), "Crisp CoreText Khmer shaping\non every iPhone & iPad size!", font=m.load_font(22), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(card), SAFE_X1 - 480, SY + 16,
                delay=0.28, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=PINK, pointer_anchor=(0.56, 0.30),
            )
        )
        return sc

    # ── CHAPTER 3 EXPANSION A (03a): Bug #2 Intro Slam ──
    if visual_key == "bug2_wrap_intro":
        sc = m.MotionScene(ROSE, focus_step_sec=2.6)
        sc.layers.extend(
            m.make_header_layers(
                "🧩 CHAPTER 03  •  BUG #2",
                ROSE,
                "✂️ បញ្ហាទី 2: បាក់បន្ទាត់ខុស & កាត់អក្សរដាច់ជើង!",
                "Why Khmer sentences wrap awkwardly or break mid-syllable on mobile cards",
            )
        )
        left, d = m.make_card(778, 560, ROSE, fill=(34, 16, 28, 245))
        m.paste_emoji(left, "❌", 52, 46, 36)
        d.text((88, 32), "BROKEN WRAP / CUT ON MOBILE CARD", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (32, 114, 746, 404), 18, (18, 12, 24, 255), ROSE + (230,), 2)
        b_im = m.render_khmer_png("សេវាកម្មដឹកជញ្ជូនរហ័សនៅកម្◌...", 42, 680, "FDA4AF", "left", 1)
        left.alpha_composite(b_im, (42, 194))
        d.text((34, 444), "Orphan subscript '្' & dotted circle '◌' ruin UI!", font=m.load_font(23), fill=(253, 164, 175, 255))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 36,
                delay=0.14, dur=0.44, anim="slide_left",
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.68, 0.48),
            )
        )
        right, d = m.make_card(778, 560, EMERALD, fill=(14, 38, 36, 245))
        m.paste_emoji(right, "✅", 52, 46, 36)
        d.text((88, 32), "CLEAN NATIVE WRAPPING & ELLIPSIS", font=m.load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (32, 114, 746, 404), 18, (15, 23, 42, 255), EMERALD + (230,), 2)
        g_im = m.render_khmer_png("សេវាកម្មដឹកជញ្ជូនរហ័សនៅកម្ពុជា...", 42, 680, "A7F3D0", "left", 1)
        right.alpha_composite(g_im, (42, 194))
        d.text((34, 444), "Zero broken clusters with ZWSP + Grapheme APIs!", font=m.load_font(23), fill=(110, 231, 183, 255))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(right), SAFE_X1 - 778, SY + 36,
                delay=0.30, dur=0.46, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.68, 0.48),
            )
        )
        return sc

    # ── CHAPTER 3 EXPANSION B (03c): Junior .substring() Mistake Card ──
    if visual_key == "bug2_substring_trap":
        sc = m.MotionScene(ROSE, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "🚫 COMMON JUNIOR MISTAKE",
                ROSE,
                "✂️ កុំកាត់អក្សរខ្មែរដាក់លើ Card ដោយ .substring(0, 10)!",
                "Counting UTF-16 code units breaks right through the middle of Khmer syllables",
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1000, 616, "product_card.dart",
                [
                    ("// Junior tries to shorten a long Khmer product title:", "comment"),
                    ("String shortenTitle(String title) {", "keyword"),
                    ("  if (title.length > 10) {", "bad"),
                    ("    // DANGER: Slices raw UTF-16 code units!", "comment"),
                    ("    return '${title.substring(0, 10)}...';", "bad"),
                    ("  }", "bad"),
                    ("  return title;", "normal"),
                    ("}", "keyword"),
                    ("", "normal"),
                    ("// Output on screen -> BROKEN COENG / DOTTED CIRCLE!", "comment"),
                    ("// Output -> broken dangling Coeng / dotted circle!", "bad"),
                ],
                font_size=21, badge=("AVOID THIS!", ROSE), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.56, 0.42),
            )
        )
        card, d = m.make_card(558, 616, ROSE, fill=(36, 16, 28, 246))
        m.paste_emoji(card, "💥", 54, 48, 36)
        d.text((90, 34), "WHAT USERS SEE ON CARD", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (28, 114, 530, 336), 20, (18, 12, 24, 255), ROSE + (255,), 3)
        im_b = m.render_khmer_png("ប្រទេសកម្◌...", 52, 460, "FDA4AF", "center", 1)
        card.alpha_composite(im_b, ((558 - im_b.width) // 2, 162))
        d.text((34, 384), "Why? One Khmer syllable is NOT\n1 character in UTF-16 memory!", font=m.load_font(24, bold=True), fill=AMBER + (255,))
        d.text((34, 476), "Next -> See how UTF-16 splits\na single syllable into 4+ pieces!", font=m.load_font(22), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(card), SAFE_X1 - 558, SY + 16,
                delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.55, 0.42),
            )
        )
        return sc

    # ── CHAPTER 3 EXPANSION C (03e): Step 1 UI Ellipsis Dedicated Scene ──
    if visual_key == "bug2_ui_ellipsis":
        sc = m.MotionScene(CYAN, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "✅ STEP 1 FIX  •  LET THE UI ENGINE TRUNCATE",
                CYAN,
                "📱 វិធីទី 1: កុំកាត់ String ដោយដៃ — ប្រើ maxLines & Ellipsis!",
                "Modern iOS CoreText & Android ICU automatically find safe Khmer word boundaries",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 16, 68, 0.14, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 80, SAFE_Y0 + 14, 72, 0.24, True, 0.8))

        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1045, 618, "ui_truncate_best_practice.dart",
                [
                    ("// FLUTTER: Native ICU Khmer truncation", "comment"),
                    ("Text(", "normal"),
                    ("  longKhmerDescription,", "normal"),
                    ("  maxLines: 2,", "highlight"),
                    ("  overflow: TextOverflow.ellipsis,", "highlight"),
                    (");", "normal"),
                    ("", "normal"),
                    ("// REACT NATIVE: Native OS truncation", "comment"),
                    ("<Text", "normal"),
                    ("  numberOfLines={2}", "good"),
                    ("  ellipsizeMode=\"tail\"", "good"),
                    (">", "normal"),
                    ("  {longKhmerDescription}", "normal"),
                    ("</Text>", "normal"),
                ],
                font_size=21, badge=("ZERO MANUAL CUT", EMERALD), delay=0.16, line_stagger=0.18,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.48, 0.34),
            )
        )
        ph, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(505, 618, EMERALD, "ICU AUTO")
        d.text((sx0 + 18, sy0 + 24), "CLEAN 2-LINE CARD PREVIEW", font=m.load_font(19, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (sx0 + 16, sy0 + 68, sx1 - 16, sy0 + 284), 18, (22, 34, 54, 255), CYAN + (190,), 2)
        p1 = m.render_khmer_png("សេវាកម្មដឹកជញ្ជូនរហ័សនៅភ្នំពេញ\nធានាសុវត្ថិភាព និងទាន់ពេល...", 29, 430, "F8FAFC", "left")
        ph.alpha_composite(p1, (sx0 + 24, sy0 + 88))
        m.draw_box(d, (sx0 + 16, sy0 + 318, sx1 - 16, sy0 + 474), 18, (14, 42, 38, 255), EMERALD + (220,), 2)
        m.paste_emoji(ph, "✅", sx0 + 54, sy0 + 362, 30)
        d.text((sx0 + 84, sy0 + 348), "Zero dangling Coeng!", font=m.load_font(22, bold=True), fill=EMERALD + (255,))
        d.text((sx0 + 34, sy0 + 402), "Android ICU & iOS CoreText break\ncleanly at syllable boundaries!", font=m.load_font(20), fill=TEXT_MUTED + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(ph), SAFE_X1 - 505, SY + 16,
                delay=0.32, dur=0.50, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.36), border_radius=42,
            )
        )
        return sc

    # ── CHAPTER 4 EXPANSION A (04a): Ugly Mixed Khmer + English Mismatch ──
    if visual_key == "bug3_font_mismatch":
        sc = m.MotionScene(AMBER, focus_step_sec=3.0)
        sc.layers.extend(
            m.make_header_layers(
                "🎨 CHAPTER 04  •  BUG #3",
                AMBER,
                "😵 បញ្ហាទី 3: Font ខ្មែរលាយអង់គ្លេសមិនស៊ីគ្នា!",
                "Giant Khmer + tiny misaligned English numbers make your UI look amateur",
            )
        )
        left, d = m.make_card(778, 560, ROSE, fill=(34, 16, 28, 245))
        m.paste_emoji(left, "❌", 52, 46, 36)
        d.text((88, 32), "MISMATCHED BASELINE & SIZE", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (32, 114, 746, 380), 18, (18, 12, 24, 255), ROSE + (220,), 2)
        left.alpha_composite(m.render_khmer_png("ទូទាត់ប្រាក់", 48, 360, "FDA4AF", "left"), (48, 180))
        d.text((345, 226), "$25.00", font=m.load_font(26, bold=True), fill=(148, 163, 184, 255))
        left.alpha_composite(m.render_khmer_png("ជោគជ័យ", 48, 260, "FDA4AF", "left"), (466, 180))
        d.text((34, 434), "Tiny $25.00 & uneven vertical baseline!", font=m.load_font(23), fill=(253, 164, 175, 255))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 36,
                delay=0.14, dur=0.46, anim="slide_left",
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.52, 0.48),
            )
        )
        right, d = m.make_card(778, 560, EMERALD, fill=(14, 38, 36, 245))
        m.paste_emoji(right, "✅", 52, 46, 36)
        d.text((88, 32), "BALANCED MODERN UNICODE UI", font=m.load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (32, 114, 746, 380), 18, (15, 23, 42, 255), EMERALD + (230,), 2)
        g_im = m.render_khmer_png("ទូទាត់ប្រាក់ $25.00 ជោគជ័យ", 46, 680, "A7F3D0", "center", 1)
        right.alpha_composite(g_im, ((778 - g_im.width) // 2, 188))
        d.text((34, 434), "Clean vertical alignment across Khmer & Latin!", font=m.load_font(23), fill=(110, 231, 183, 255))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(right), SAFE_X1 - 778, SY + 36,
                delay=0.30, dur=0.46, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.52, 0.48),
            )
        )
        return sc

    # ── CHAPTER 4 EXPANSION B (04b): Stop Using Legacy Non-Unicode Fonts ──
    if visual_key == "bug3_legacy_warning":
        sc = m.MotionScene(ROSE, focus_step_sec=3.2)
        sc.layers.extend(
            m.make_header_layers(
                "🚫 LEGACY FONT WARNING",
                ROSE,
                "❌ ឈប់ប្រើ Font ចាស់ៗ (Limon / ABC) ក្នុង Mobile App!",
                "Non-Unicode fonts lack OpenType GSUB/GPOS shaping tables -> broken glyphs & □□□",
            )
        )
        bad_items = [
            ("📦", "TOFU BOXES  □□□", "Missing glyphs turn into empty white squares on Android/iOS"),
            ("💔", "DETACHED SUBSCRIPTS", "ក ្ រ ុ ម renders disconnected instead of ក្រុម"),
            ("🔍", "UNSEARCHABLE TEXT", "Legacy encodings corrupt database storage & search forever"),
        ]
        for idx, (emo, title, desc) in enumerate(bad_items):
            im, d = m.make_card(SAFE_W, 178, ROSE, fill=(34, 16, 28, 245))
            m.draw_box(d, (26, 44, 114, 132), 20, (244, 63, 94, 55), ROSE + (255,), 2)
            m.paste_emoji(im, emo, 70, 88, 46)
            d.text((144, 38), title, font=m.load_font(34, mono=True, bold=True), fill=ROSE + (255,))
            d.text((144, 96), desc, font=m.load_font(25), fill=TEXT_WHITE + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX, SY + 22 + idx * 208,
                    delay=0.14 + idx * 0.22, dur=0.46, anim="slide_left", slide_dist=58,
                    focus_slot=idx, glow_rgb=ROSE, pointer_anchor=(0.84, 0.52),
                )
            )
        return sc

    # ── CHAPTER 4 EXPANSION C (04f): Android fontWeight: 'bold' Reset Trap ──
    if visual_key == "bug3_rn_bold_trap":
        sc = m.MotionScene(EMERALD, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "⚡ REACT NATIVE & NATIVE BOLD FONT FIX",
                EMERALD,
                "✅ កុំដាក់ fontWeight: 'bold' ជាន់លើ Custom Font លើ Android!",
                "Map directly to Battambang-Bold | Native: Info.plist (iOS) & res/font/ XML (Android)",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 246, SAFE_Y0 + 12, 68, 0.14, True))
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 160, SAFE_Y0 + 16, 64, 0.24, False))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, 64, 0.34, False))

        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1025, 620, "khmerFont.ts",
                [
                    ("// BAD ON ANDROID: Resets custom font back to Roboto!", "comment"),
                    ("const brokenBold = {", "bad"),
                    ("  fontFamily: 'Battambang-Regular',", "bad"),
                    ("  fontWeight: 'bold', // Breaks custom Khmer font!", "bad"),
                    ("};", "bad"),
                    ("", "normal"),
                    ("// GOOD: Map each weight directly, NO fontWeight!", "comment"),
                    ("export const khmerFont = {", "keyword"),
                    ("  regular: { fontFamily: 'Battambang-Regular' },", "good"),
                    ("  bold:    { fontFamily: 'Battambang-Bold' },", "highlight"),
                    ("  black:   { fontFamily: 'Battambang-Black' },", "good"),
                    ("};", "keyword"),
                ],
                font_size=21, badge=("ANDROID SAFE", EMERALD), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.72),
            )
        )
        nat, d = m.make_card(535, 620, CYAN)
        d.text((28, 30), "NATIVE APP CHECKLIST", font=m.load_font(22, mono=True, bold=True), fill=CYAN + (255,))
        m.draw_box(d, (26, 94, 508, 316), 18, (22, 28, 56, 255), CYAN + (220,), 2)
        d.text((84, 118), "iOS Info.plist", font=m.load_font(24, bold=True), fill=CYAN + (255,))
        d.text((46, 168), "<key>UIAppFonts</key>\n<array>\n  <string>Battambang-Bold.ttf</string>\n</array>", font=m.load_font(17, mono=True), fill=TEXT_WHITE + (255,))
        m.draw_box(d, (26, 352, 508, 578), 18, (14, 38, 36, 255), EMERALD + (220,), 2)
        d.text((84, 376), "Android res/font/", font=m.load_font(24, bold=True), fill=EMERALD + (255,))
        d.text((46, 426), "res/font/battambang.xml\n  weight 400 -> battambang_regular\n  weight 700 -> battambang_bold\n  weight 900 -> battambang_black", font=m.load_font(17, mono=True), fill=TEXT_WHITE + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(nat), SAFE_X1 - 535, SY + 16,
                delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=CYAN, pointer_anchor=(0.58, 0.52),
                inner_logo=("swift", 36, 54, 130, "wobble"),
            )
        )
        return sc

    # ── CHAPTER 5 EXPANSION A (05a): Bug #4 Search Mystery Intro ──
    if visual_key == "bug4_search_intro":
        sc = m.MotionScene(ROSE, focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "👻 CHAPTER 05  •  BUG #4",
                ROSE,
                "🔍 បញ្ហាទី 4: Bug លាក់មុខ — Search អក្សរខ្មែររកមិនឃើញ!",
                "The #1 invisible bug that keeps junior mobile developers awake at night",
            )
        )
        ph, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(660, 580, ROSE, "SEARCH BUG")
        m.draw_box(d, (sx0 + 24, sy0 + 34, sx1 - 24, sy0 + 118), 18, (42, 18, 30, 255), ROSE + (255,), 3)
        ph.alpha_composite(m.render_khmer_png("🔍  ភ្នំពេញ", 38, 520, "F8FAFC", "left"), (sx0 + 40, sy0 + 32))
        m.paste_emoji(ph, "😢", (sx0 + sx1) // 2, sy0 + 258, 92)
        ph.alpha_composite(m.render_khmer_png("រកមិនឃើញលទ្ធផល (0 Results)", 36, 560, "FDA4AF", "center", 1), (sx0 + 30, sy0 + 332))
        d.text((sx0 + 104, sy0 + 432), "Even though Phnom Penh IS in your DB!", font=m.load_font(22, bold=True), fill=AMBER + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(ph), (W - 660) // 2, SY + 26,
                delay=0.14, dur=0.50, anim="pop_spring", float_amp=5.0,
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.56, 0.22), border_radius=42,
            )
        )
        return sc

    # ── CHAPTER 5 EXPANSION B (05e): Real KHQR / OTP Khmer Digits Crash Demo ──
    if visual_key == "bug4_digits_problem":
        sc = m.MotionScene(ROSE, focus_step_sec=3.2)
        sc.layers.extend(
            m.make_header_layers(
                "💳 CAMBODIA FINTECH GOTCHA  •  KHMER DIGITS",
                ROSE,
                "💥 ភ្ញៀវវាយលេខខ្មែរ (០១២ ៣៤៥...) ក្នុង Phone / OTP / KHQR!",
                "Passing Khmer numerals straight into int.parse() or Number() crashes or returns NaN!",
            )
        )
        left, d = m.make_card(778, 610, AMBER)
        m.paste_emoji(left, "📱", 54, 48, 36)
        d.text((90, 34), "USER TYPES ON KHMER KEYBOARD", font=m.load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        # Visual Khmer keypad mock
        m.draw_box(d, (32, 108, 746, 214), 16, (15, 23, 42, 255), AMBER + (220,), 2)
        dig = m.render_khmer_png("០១២ ៣៤៥ ៦៧៨", 46, 680, "FDE047", "center", 1)
        left.alpha_composite(dig, ((778 - dig.width) // 2, 104))
        keys = ["១", "២", "៣", "៤", "៥", "៦", "៧", "៨", "៩", "០"]
        for ki, kch in enumerate(keys):
            kx = 52 + (ki % 5) * 140
            ky = 256 + (ki // 5) * 124
            m.draw_box(d, (kx, ky, kx + 116, ky + 98), 16, (30, 41, 59, 255), (71, 85, 105, 230), 2)
            kim = m.render_khmer_png(kch, 44, 90, "F8FAFC", "center")
            left.alpha_composite(kim, (kx + (116 - kim.width) // 2, ky + (98 - kim.height) // 2))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(left), SX, SY + 18,
                delay=0.14, dur=0.46, anim="slide_left",
                focus_slot=0, glow_rgb=AMBER, pointer_anchor=(0.50, 0.28),
            )
        )

        right, d = m.make_card(778, 610, ROSE, fill=(36, 16, 28, 246))
        m.paste_emoji(right, "🚨", 54, 48, 36)
        d.text((90, 34), "WHAT HAPPENS IN YOUR CODE", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        crashes = [
            ("Dart / Flutter", "int.parse(khmerDigits) -> FormatException!"),
            ("JS / React Native", "Number(khmerDigits)    -> NaN!"),
            ("Kotlin / Swift", "toInt() / Int(...)     -> null / nil!"),
        ]
        for ci, (st, err) in enumerate(crashes):
            cy = 122 + ci * 136
            m.draw_box(d, (30, cy, 748, cy + 108), 16, (52, 18, 32, 255), ROSE + (240,), 2)
            d.text((52, cy + 16), st, font=m.load_font(21, bold=True), fill=AMBER + (255,))
            d.text((52, cy + 54), err, font=m.load_font(22, mono=True, bold=True), fill=(253, 164, 175, 255))
        d.text((34, 540), "Next -> 3-line auto-formatter fixes ALL 4 stacks!", font=m.load_font(23, bold=True), fill=EMERALD + (255,))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(right), SAFE_X1 - 778, SY + 18,
                delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.62, 0.45),
            )
        )
        return sc

    # ── CHAPTER 6 EXPANSION A (06a): Big Zoomed Checklist Points 1 & 2 ──
    if visual_key == "outro_checklist_12":
        sc = m.MotionScene(CYAN, focus_step_sec=4.2)
        sc.layers.extend(
            m.make_header_layers(
                "📋 RECAP PART 1  •  RULES 01 & 02",
                CYAN,
                "✅ សង្ខេបចំណុចទី 1 & ទី 2 ដែលត្រូវចាំជានិច្ច!",
                "Fix clipping & broken truncation across Flutter, React Native, iOS & Android",
            )
        )
        big_items = [
            ("📏", "01", "ដាក់ lineHeight 1.6–1.8x + ទុក includeFontPadding: true", "Never wrap Khmer Buttons or TextFields in tight fixed height — give 3 vertical layers room to breathe!", CYAN),
            ("✂️", "02", "កុំកាត់ String ដោយ .substring() — ប្រើ Grapheme Cluster!", "Use maxLines / numberOfLines on UI, or characters / Intl.Segmenter / BreakIterator in code!", VIOLET),
        ]
        for idx, (emo, num, km, en, col) in enumerate(big_items):
            im, d = m.make_card(SAFE_W, 276, col, radius=26, border_w=3)
            m.draw_box(d, (28, 74, 176, 202), 24, (col[0], col[1], col[2], 50), col + (255,), 3)
            m.paste_emoji(im, emo, 76, 138, 46)
            d.text((112, 114), num, font=m.load_font(38, mono=True, bold=True), fill=col + (255,))
            im.alpha_composite(m.render_khmer_png(km, 40, 1340, "F8FAFC", "left", 1), (200, 38))
            d.text((220, 172), en, font=m.load_font(25), fill=TEXT_MUTED + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX, SY + 26 + idx * 316,
                    delay=0.16 + idx * 0.34, dur=0.50, anim="slide_left", slide_dist=64,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.86, 0.52), border_radius=26,
                )
            )
        return sc

    # ── CHAPTER 6 EXPANSION B (06c): Energetic Like & Share Splash ──
    if visual_key == "outro_like_share":
        sc = m.MotionScene(EMERALD, focus_step_sec=1.9)
        frame, d = m.make_card(1480, 680, EMERALD, fill=(14, 34, 38, 240), radius=34, border_w=3)
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(frame), (W - 1480) // 2, 180, delay=0.0, dur=0.40, anim="fade", border_radius=34))

        t1 = m.render_khmer_png("🙌 ជួយសន្សំពេល Debug របស់អ្នកមែនទេ?", 56, 1360, "F8FAFC", "center", 1, "Battambang-Black")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t1), (W - t1.width) // 2, 248, delay=0.10, dur=0.72, anim="typewriter", caret_color_bgr=(153, 211, 52)))

        t2 = m.render_khmer_png("កុំភ្លេចចុច Like & Share ទៅមិត្តភក្តិ Dev យើងផង!", 42, 1340, "FDE047", "center", 1, "Battambang-Bold")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t2), (W - t2.width) // 2, 388, delay=0.42, dur=0.68, anim="typewriter", caret_color_bgr=(36, 191, 251)))

        btns = [
            ("👍", "LIKE", CYAN),
            ("🔄", "SHARE TO DEV", EMERALD),
            ("🔔", "SUBSCRIBE", ROSE),
        ]
        bw, gap = 370, 34
        bx0 = (W - (3 * bw + 2 * gap)) // 2
        for idx, (emo, lbl, col) in enumerate(btns):
            bm, bd = m.make_card(bw, 118, col, fill=(col[0], col[1], col[2], 45), radius=26, border_w=3)
            m.paste_emoji(bm, emo, 68, 59, 46)
            bd.text((112, 40), lbl, font=m.load_font(32, bold=True), fill=TEXT_WHITE + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(bm), bx0 + idx * (bw + gap), 584,
                    delay=0.35 + idx * 0.16, dur=0.46, anim="pop_spring", float_amp=5.0, float_phase=idx * 0.9,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.62, 0.54), border_radius=26,
                )
            )
        return sc

    return None


# Exact wording-synced dynamic visual schedule for all 36 segments!
# Maps segment_id -> list of (end_fraction_of_segment, visual_key).
# Every single narration segment gets its own visual (and 3 long/hook segments split into 2 dynamic beats!).
DYNAMIC_BEAT_MAP: Dict[str, List[Tuple[float, str]]] = {
    # Scene 00 — Cold Open Hook (6 rapid-fire visual changes across 41.8s!)
    "00a_hook_en":             [(1.00, "hook_en_clean")],
    "00b_hook_kh_break":       [(0.52, "hook_kh_broken"), (1.00, "hook_kh_zoom_pain")],
    "00c_hook_promise":        [(1.00, "hook_title_slam")],
    "00d_hook_intro":          [(0.50, "hook_roadmap_4bugs"), (1.00, "hook_bank_superapp")],

    # Chapter 1 — Khmer 3-Layer Anatomy (3 distinct scenes)
    "01a_anatomy_intro":       [(1.00, "anatomy_en_vs_kh")],
    "01b_anatomy_3layers":     [(1.00, "anatomy_3zones")],
    "01c_anatomy_stack":       [(1.00, "anatomy_double_stack")],

    # Chapter 2 — Bug #1 Clipping (8 distinct scenes!)
    "02a_clip_intro":          [(1.00, "bug1_clip_problem")],
    "02b_clip_cause":          [(1.00, "bug1_root_causes")],
    "02c_clip_flutter":        [(1.00, "bug1_flutter_code")],
    "02d_clip_flutter_strut":  [(1.00, "bug1_flutter_strut")],
    "02e_clip_rn":             [(1.00, "bug1_rn_trap")],
    "02f_clip_rn_fix":         [(1.00, "bug1_rn_code")],
    "02g_clip_native":         [(0.52, "bug1_native_android"), (1.00, "bug1_native_ios")],

    # Chapter 3 — Bug #2 Wrapping & Substring (6 distinct scenes!)
    "03a_wrap_intro":          [(1.00, "bug2_wrap_intro")],
    "03b_wrap_zwsp":           [(1.00, "bug2_zwsp_diagram")],
    "03c_wrap_substring_bug":  [(1.00, "bug2_substring_trap")],
    "03d_wrap_cluster_explain":[(1.00, "bug2_scissor_demo")],
    "03e_wrap_ui_fix":         [(1.00, "bug2_ui_ellipsis")],
    "03f_wrap_grapheme_fix":   [(1.00, "bug2_grapheme_code")],

    # Chapter 4 — Bug #3 Fonts & iOS/Android (6 distinct scenes!)
    "04a_font_intro":          [(1.00, "bug3_font_mismatch")],
    "04b_font_legacy_warn":    [(1.00, "bug3_legacy_warning")],
    "04c_font_recommend":      [(1.00, "bug3_font_showdown")],
    "04d_font_flutter":        [(1.00, "bug3_flutter_fallback")],
    "04e_font_rn_gotcha":      [(1.00, "bug3_rn_ios_android")],
    "04f_font_rn_bold":        [(1.00, "bug3_rn_bold_trap")],

    # Chapter 5 — Bug #4 Search & Khmer Digits (6 distinct scenes!)
    "05a_search_intro":        [(1.00, "bug4_search_intro")],
    "05b_search_telegram":     [(1.00, "bug4_xray_mystery")],
    "05c_search_why":          [(1.00, "bug4_xray_reveal")],
    "05d_search_fix":          [(1.00, "bug4_normalizer_code")],
    "05e_bonus_digits":        [(1.00, "bug4_digits_problem")],
    "05f_bonus_digits_fix":    [(1.00, "bug4_digits_code")],

    # Chapter 6 — Checklist & Outro (4 distinct scenes!)
    "06a_checklist_12":        [(1.00, "outro_checklist_12")],
    "06b_checklist_34":        [(1.00, "outro_checklist")],
    "06c_cta_engage":          [(1.00, "outro_like_share")],
    "06d_cta_next":            [(1.00, "outro_cta")],
}


def expand_segments_to_beats(segments: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Expand the 36 VO segments into 39 fast-paced visual beats synced to exact speech windows."""
    beats: List[Dict[str, object]] = []
    for seg in segments:
        sid = str(seg["id"])
        s0 = float(seg["scene_start"])
        s1 = float(seg["scene_end"])
        span = max(0.5, s1 - s0)
        plan = DYNAMIC_BEAT_MAP.get(sid, [(1.0, str(seg["visual"]))])
        prev_f = 0.0
        for frac, vkey in plan:
            b0 = s0 + span * prev_f
            b1 = s0 + span * frac
            beats.append({
                "id": f"{sid}__{vkey}",
                "visual": vkey,
                "scene_start": round(b0, 3),
                "scene_end": round(b1, 3),
            })
            prev_f = frac
    return beats

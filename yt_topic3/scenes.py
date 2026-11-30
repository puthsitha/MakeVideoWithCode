"""
YouTube Topic 3 — 35 Dynamic Wording-Synced 1920x1080 Pro Kinetic Scenes
Topic: App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច!

Follows all studio visual standards:
- Google Font `Battambang` (Regular / Bold / Black) + full-color Apple Emojis via macOS CoreText/AppKit
- Official transparent brand logos (Flutter, Dart, React, Swift, Android, Kotlin, TypeScript) with spin/sway
- Exact rounded-corner neon outer glow + curved perimeter racing comet + active focus zoom (1.045x)
- Typewriter text-typing effect on headlines & live line-by-line IDE code typing with exact cursor
- Curved-path animated vector pointer with click ripples
- Strict invisible YouTube Title-Safe Area: X=[160..1760], Y=[96..984]
- Clean canvas: NO top chapter bar, NO bottom-left audio bar, NO bottom subtitle bar!
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw


def draw_fps_graph(d: ImageDraw.ImageDraw, box: Tuple[int, int, int, int], smooth: bool, col: Tuple[int, int, int]) -> None:
    """Draw a crisp FPS telemetry sparkline inside a card (flat 60fps green vs jagged 14fps red)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rounded_rectangle(box, radius=14, fill=(10, 16, 30, 255), outline=(51, 65, 85, 220), width=2)
    # 60 FPS reference dashed line
    ref_y = y0 + int(h * 0.22)
    for gx in range(x0 + 12, x1 - 12, 18):
        d.line((gx, ref_y, min(x1 - 12, gx + 10), ref_y), fill=(71, 85, 105, 190), width=2)
    pts: List[Tuple[int, int]] = []
    steps = 28
    for i in range(steps + 1):
        px = x0 + 14 + int((w - 28) * (i / steps))
        if smooth:
            py = ref_y + int(math.sin(i * 0.7) * 4)
        else:
            # Choppy lag drops between 10 and 24 FPS!
            drop = 0.62 + 0.26 * math.sin(i * 1.9) + (0.18 if i % 4 == 0 else -0.06)
            py = y0 + int(h * max(0.32, min(0.90, drop)))
        pts.append((px, py))
    d.line(pts, fill=col + (255,), width=5, joint="curve")


def build_topic3_scene(visual_key: str, m):
    """Build any Topic 3 MotionScene using primitives from render_yt_topic2_1080p module `m`."""
    SX, SY = m.SAFE_X0, 272
    W = m.W
    SAFE_X1, SAFE_Y0, SAFE_W = m.SAFE_X1, m.SAFE_Y0, m.SAFE_W
    CYAN, EMERALD, ROSE, AMBER, VIOLET, PINK = m.CYAN, m.EMERALD, m.ROSE, m.AMBER, m.VIOLET, m.PINK
    TEXT_WHITE, TEXT_MUTED = m.TEXT_WHITE, m.TEXT_MUTED

    # ───────────────────────── CHAPTER 0: COLD OPEN HOOK (5 FAST BEATS!) ─────────────────────────
    if visual_key == "hook_60fps_vs_14fps":
        sc = m.MotionScene(ROSE, fx_mode="fps_compare", focus_step_sec=2.6)
        sc.layers.extend(
            m.make_header_layers(
                "🔥 REAL CAMBODIA DEV PAIN",
                ROSE,
                "😱 App លើទូរស័ព្ទខ្លួនឯង 60 FPS... តែលើ Android $100 គាំង Lag!",
                "Smooth on your flagship phone — choppy 14 FPS stutter on your customer's phone!",
            )
        )
        # Left: Dev's Flagship Phone (60 FPS Smooth)
        p1, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(690, 616, EMERALD, "DEV PHONE")
        m.draw_box(d, (sx0 + 22, sy0 + 20, sx1 - 22, sy0 + 96), 18, (16, 185, 129, 255))
        t1 = m.render_khmer_png("✅ ទូរស័ព្ទ Dev (Flagship) — 60 FPS", 30, 580, "042F24", "center")
        p1.alpha_composite(t1, ((690 - t1.width) // 2, sy0 + 20 + (76 - t1.height) // 2))
        d.text((sx0 + 30, sy0 + 124), "12 GB RAM  •  Flagship CPU", font=m.load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        draw_fps_graph(d, (sx0 + 24, sy0 + 168, sx1 - 24, sy0 + 388), True, EMERALD)
        d.text((sx0 + 38, sy0 + 180), "60 FPS  LOCKED", font=m.load_font(26, mono=True, bold=True), fill=EMERALD + (255,))
        p1.alpha_composite(m.render_khmer_png("✨ អូសរលូនឥតទាក់ សប្បាយចិត្តណាស់!", 30, 560, "A7F3D0", "center"), (64, sy0 + 420))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(p1), SX + 20, SY + 16,
                delay=0.14, dur=0.46, anim="slide_left", float_amp=4.0,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.48), border_radius=42,
            )
        )

        # Right: Customer's $100 Android (14 FPS LAG!)
        p2, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(690, 616, ROSE, "$100 ANDROID")
        m.draw_box(d, (sx0 + 22, sy0 + 20, sx1 - 22, sy0 + 96), 18, (225, 29, 72, 255))
        t2 = m.render_khmer_png("🔥 ទូរស័ព្ទភ្ញៀវ ($100) — 14 FPS LAG!", 30, 580, "FFFFFF", "center")
        p2.alpha_composite(t2, ((690 - t2.width) // 2, sy0 + 20 + (76 - t2.height) // 2))
        d.text((sx0 + 30, sy0 + 124), "3 GB RAM  •  Budget CPU  •  4G", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        draw_fps_graph(d, (sx0 + 24, sy0 + 168, sx1 - 24, sy0 + 388), False, ROSE)
        d.text((sx0 + 38, sy0 + 180), "14 FPS  JANK + FREEZE!", font=m.load_font(26, mono=True, bold=True), fill=ROSE + (255,))
        p2.alpha_composite(m.render_khmer_png("😭 ភ្ញៀវថា App ដើរយឺត រួចលុបចោល!", 30, 560, "FDA4AF", "center"), (64, sy0 + 420))
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(p2), SAFE_X1 - 710, SY + 16,
                delay=0.28, dur=0.48, anim="pop_spring", float_amp=5.0,
                focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.56, 0.48), border_radius=42,
            )
        )
        return sc

    if visual_key == "hook_cambodia_market":
        sc = m.MotionScene(AMBER, focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "🇰🇭 CAMBODIA REAL USER HARDWARE",
                AMBER,
                "📱 ការពិតនៅកម្ពុជា: ភ្ញៀវភាគច្រើនប្រើ Android 3GB–4GB RAM!",
                "Never optimize only for your own flagship phone — build for real local devices!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 84, SAFE_Y0 + 14, 72, 0.16, False))
        rows = [
            ("💻", "Developer's Test Device", "iPhone 15/16 Pro or Flagship 12GB RAM + Fast Wi-Fi -> Hides every lag!", CYAN),
            ("📱", "70%+ Real Users in Cambodia", "Budget/Mid Android ($90–$180), 3GB–4GB RAM, older GPU & 4G network", AMBER),
            ("🚨", "What Happens Without Optimization", "Dropped frames, slow scrolling, 48MB image RAM spikes & instant OOM crash!", ROSE),
        ]
        for idx, (emo, title, desc, col) in enumerate(rows):
            im, d = m.make_card(SAFE_W, 180, col)
            m.draw_box(d, (26, 46, 114, 134), 20, (col[0], col[1], col[2], 48), col + (255,), 2)
            m.paste_emoji(im, emo, 70, 90, 46)
            d.text((146, 36), title, font=m.load_font(34, bold=True), fill=col + (255,))
            d.text((146, 98), desc, font=m.load_font(25), fill=TEXT_WHITE + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX, SY + 22 + idx * 208,
                    delay=0.14 + idx * 0.22, dur=0.46, anim="slide_left", slide_dist=58,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.84, 0.52),
                )
            )
        return sc

    if visual_key == "hook_title_slam":
        sc = m.MotionScene(CYAN, focus_step_sec=1.8)
        frame, d = m.make_card(1500, 760, CYAN, fill=(15, 23, 42, 238), radius=34, border_w=3)
        pill_txt = "⚡ CAMBODIA MOBILE PERFORMANCE GUIDE  •  60 FPS"
        p_im = m.render_khmer_png(pill_txt, 22, 960, "38BDF8", "center", 0, "Battambang-Bold")
        pbb = p_im.getbbox()
        if pbb:
            p_im = p_im.crop(pbb)
        pw = p_im.width + 44
        m.draw_box(d, (750 - pw // 2, 46, 750 + pw // 2, 94), 24, (56, 189, 248, 42), CYAN + (255,), 2)
        frame.alpha_composite(p_im, (750 - p_im.width // 2, 46 + (48 - p_im.height) // 2))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(frame), (W - 1500) // 2, 148, delay=0.0, dur=0.45, anim="fade", border_radius=34))

        t1 = m.render_khmer_png("🔥 មូលហេតុ 5 ដែលធ្វើឲ្យ App Lag លើ Android $100", 58, 1420, "F8FAFC", "center", 1, "Battambang-Black")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t1), (W - t1.width) // 2, 276, delay=0.14, dur=0.90, anim="typewriter", caret_color_bgr=(248, 189, 56)))
        t2 = m.render_khmer_png("🚀 វិធីកែឲ្យដើរ Smooth 60 FPS គ្រប់ទូរស័ព្ទ!", 52, 1360, "34D399", "center", 1, "Battambang-Bold")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t2), (W - t2.width) // 2, 434, delay=0.48, dur=0.82, anim="typewriter", caret_color_bgr=(153, 211, 52)))

        stacks = [
            ("flutter", "wobble", "Flutter / Dart", CYAN),
            ("react", "spin", "React Native", (99, 102, 241)),
            ("android", "wobble", "Android Kotlin", EMERALD),
            ("swift", "wobble", "iOS SwiftUI", PINK),
        ]
        sw, gap = 322, 24
        sx = (W - (4 * sw + 3 * gap)) // 2
        for idx, (lname, lmode, name, col) in enumerate(stacks):
            pm, pd = m.make_card(sw, 94, col, fill=(col[0], col[1], col[2], 38), radius=24, border_w=3)
            pd.text((88, 32), name, font=m.load_font(24, bold=True), fill=TEXT_WHITE + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(pm), sx + idx * (sw + gap), 668,
                    delay=0.52 + idx * 0.14, dur=0.48, anim="pop_spring", float_amp=4.0, float_phase=idx * 0.8,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.68, 0.55), border_radius=24,
                    inner_logo=(lname, 48, 46, 47, lmode),
                )
            )
        return sc

    if visual_key == "hook_roadmap_5fixes":
        sc = m.MotionScene(EMERALD, focus_step_sec=1.35)
        sc.layers.extend(
            m.make_header_layers(
                "🗺️ 5 PERFORMANCE KILLERS WE WILL FIX TODAY",
                EMERALD,
                "🎯 5 ចំណុចសំខាន់ធ្វើឲ្យ App លឿន Smooth 60 FPS!",
                "Follow along — every fix takes just a few lines of clean code!",
            )
        )
        items = [
            ("01", "🔁", "Unnecessary Rebuilds", "const + React.memo", CYAN),
            ("02", "📜", "Heavy Lists", "ListView.builder + FlashList", VIOLET),
            ("03", "🖼️", "Giant 5MB Images", "WebP + memCacheWidth", AMBER),
            ("04", "🧵", "Main Thread Freeze", "Isolate + Background", ROSE),
            ("05", "💧", "Leaks & Debug Myth", "dispose() + Profile Mode", EMERALD),
        ]
        cw, gap = 304, 20
        for idx, (num, emo, title, sub, col) in enumerate(items):
            im, d = m.make_card(cw, 510, col, radius=22, border_w=3)
            m.draw_box(d, (20, 22, 90, 72), 14, (col[0], col[1], col[2], 50), col + (255,), 2)
            d.text((34, 34), num, font=m.load_font(24, mono=True, bold=True), fill=col + (255,))
            m.paste_emoji(im, emo, cw // 2, 166, 70)
            ft = m.load_font(24, bold=True)
            tw = int(d.textlength(title, font=ft))
            d.text(((cw - tw) // 2, 250), title, font=ft, fill=TEXT_WHITE + (255,))
            m.draw_box(d, (18, 358, cw - 18, 444), 14, (11, 17, 32, 255), col + (160,), 2)
            fs = m.load_font(17, mono=True, bold=True)
            tw2 = int(d.textlength(sub, font=fs))
            d.text(((cw - tw2) // 2, 390), sub, font=fs, fill=col + (255,))
            sc.layers.append(
                m.MotionLayer(
                    m.pil_to_bgra(im), SX + idx * (cw + gap), SY + 42,
                    delay=0.10 + idx * 0.12, dur=0.42, anim="pop_spring", float_amp=4.0, float_phase=idx * 0.7,
                    focus_slot=idx, glow_rgb=col, pointer_anchor=(0.52, 0.54), border_radius=22,
                )
            )
        return sc

    # ───────────────────────── CHAPTER 1: THE 16.6ms RULE ─────────────────────────
    if visual_key == "rule_16ms_budget":
        sc = m.MotionScene(CYAN, focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "⏱️ CHAPTER 01  •  THE 60 FPS GOLDEN RULE",
                CYAN,
                "⚡ ក្បួន 16.6ms — ហេតុអ្វី App ដើរ Smooth ឬ Lag?",
                "1000ms ÷ 60 frames = only 16.6 milliseconds to build, layout & paint EVERY frame!",
            )
        )
        big, d = m.make_card(SAFE_W, 560, CYAN, radius=28, border_w=3)
        d.text((62, 48), "THE 60 FPS FRAME BUDGET EQUATION", font=m.load_font(24, mono=True, bold=True), fill=CYAN + (255,))
        m.draw_box(d, (56, 114, 1544, 294), 24, (11, 17, 32, 255), CYAN + (220,), 3)
        d.text((196, 162), "1,000 ms   /   60 FPS   =   16.6 ms per frame!", font=m.load_font(54, mono=True, bold=True), fill=AMBER + (255,))
        stages = [
            ("1. Build UI", "4 ms", CYAN),
            ("2. Layout", "4 ms", VIOLET),
            ("3. Paint GPU", "5 ms", EMERALD),
            ("Buffer Left", "3.6 ms", AMBER),
        ]
        bx = 56
        for st_lbl, st_ms, col in stages:
            m.draw_box(d, (bx, 344, bx + 350, 496), 20, (col[0], col[1], col[2], 40), col + (240,), 2)
            d.text((bx + 28, 372), st_lbl, font=m.load_font(28, bold=True), fill=TEXT_WHITE + (255,))
            d.text((bx + 28, 424), st_ms, font=m.load_font(34, mono=True, bold=True), fill=col + (255,))
            bx += 378
        sc.layers.append(
            m.MotionLayer(
                m.pil_to_bgra(big), SX, SY + 36,
                delay=0.14, dur=0.50, anim="pop_spring",
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.68, 0.36), border_radius=28,
            )
        )
        return sc

    if visual_key == "rule_16ms_jank":
        sc = m.MotionScene(ROSE, fx_mode="fps_compare", focus_step_sec=3.4)
        sc.layers.extend(
            m.make_header_layers(
                "📊 FLAGSHIP CPU vs $100 ANDROID CPU",
                ROSE,
                "💥 ការងារដូចគ្នា: Flagship អស់ 5ms — Android $100 អស់ 45ms!",
                "Crossing 16.6ms drops frames immediately -> 60 FPS collapses down to 14 FPS!",
            )
        )
        c1, d = m.make_card(SAFE_W, 270, EMERALD, fill=(14, 38, 36, 244))
        m.paste_emoji(c1, "🏎️", 58, 52, 40)
        d.text((100, 34), "FLAGSHIP PHONE (5ms / 16.6ms)  ->  60 FPS SMOOTH!", font=m.load_font(28, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (46, 110, 1554, 198), 16, (11, 17, 32, 255), (51, 65, 85, 220), 2)
        m.draw_box(d, (52, 116, 460, 192), 14, (16, 185, 129, 255))
        d.text((178, 138), "5 ms  OK!", font=m.load_font(28, mono=True, bold=True), fill=(4, 47, 36, 255))
        # 16.6ms limit marker
        d.line((760, 96, 760, 220), fill=AMBER + (255,), width=4)
        d.text((776, 206), "16.6ms DEADLINE", font=m.load_font(20, mono=True, bold=True), fill=AMBER + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(c1), SX, SY + 24, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.30, 0.56)))

        c2, d = m.make_card(SAFE_W, 290, ROSE, fill=(38, 16, 28, 245))
        m.paste_emoji(c2, "🐢", 58, 52, 40)
        d.text((100, 34), "$100 ANDROID (45ms / 16.6ms)  ->  3 FRAMES DROPPED (14 FPS!)", font=m.load_font(28, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (46, 110, 1554, 198), 16, (11, 17, 32, 255), ROSE + (220,), 2)
        m.draw_box(d, (52, 116, 1480, 192), 14, (225, 29, 72, 255))
        d.text((540, 138), "45 ms  ->  JANK & STUTTER!!", font=m.load_font(30, mono=True, bold=True), fill=TEXT_WHITE + (255,))
        d.line((760, 96, 760, 220), fill=AMBER + (255,), width=4)
        d.text((776, 212), "MISSED DEADLINE BY 2.7x!", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(c2), SX, SY + 332, delay=0.40, dur=0.48, anim="pop_spring", focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.68, 0.56)))
        return sc

    # ───────────────────────── CHAPTER 2: BOTTLENECK #1 REBUILDS ─────────────────────────
    if visual_key == "bug1_rebuild_storm":
        sc = m.MotionScene(ROSE, focus_step_sec=2.6)
        sc.layers.extend(
            m.make_header_layers(
                "🔁 BOTTLENECK #1  •  UNNECESSARY REBUILDS",
                ROSE,
                "🤯 មូលហេតុទី 1: ចុច Like 1 គ្រាប់ តែ Rebuild ពេញអេក្រង់!",
                "Calling root setState() forces the CPU to repaint 50+ widgets that never changed",
            )
        )
        left, d = m.make_card(778, 610, ROSE, fill=(36, 16, 28, 245))
        m.paste_emoji(left, "❌", 52, 46, 36)
        d.text((88, 32), "BAD: ROOT setState() STORM", font=m.load_font(23, mono=True, bold=True), fill=ROSE + (255,))
        for ri, lbl in enumerate(["Header Bar (Rebuilt!)", "Search Bar (Rebuilt!)", "Banner Carousel (Rebuilt!)", "Like Button (Changed!)", "50 Product Cards (ALL Rebuilt!)"]):
            ry = 114 + ri * 94
            m.draw_box(d, (32, ry, 746, ry + 76), 14, (64, 20, 38, 255), ROSE + (255,), 2)
            d.text((54, ry + 24), f"REBUILD ->  {lbl}", font=m.load_font(23, mono=True, bold=True), fill=(253, 164, 175, 255))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(left), SX, SY + 16, delay=0.14, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.66, 0.65)))

        right, d = m.make_card(778, 610, EMERALD, fill=(14, 38, 36, 245))
        m.paste_emoji(right, "✅", 52, 46, 36)
        d.text((88, 32), "GOOD: SCOPED LEAF REBUILD", font=m.load_font(23, mono=True, bold=True), fill=EMERALD + (255,))
        for ri, (lbl, changed) in enumerate([("Header Bar (Skipped)", False), ("Search Bar (Skipped)", False), ("Banner Carousel (Skipped)", False), ("Like Button ONLY (Rebuilt!)", True), ("50 Product Cards (Skipped)", False)]):
            ry = 114 + ri * 94
            col = EMERALD if changed else (71, 85, 105)
            fill = (16, 68, 56, 255) if changed else (19, 28, 49, 255)
            m.draw_box(d, (32, ry, 746, ry + 76), 14, fill, col + (255,), 3 if changed else 1)
            d.text((54, ry + 24), lbl, font=m.load_font(23, mono=True, bold=changed), fill=(EMERALD if changed else TEXT_MUTED) + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(right), SAFE_X1 - 778, SY + 16, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.66, 0.65)))
        return sc

    if visual_key == "bug1_rebuild_tree":
        sc = m.MotionScene(AMBER, focus_step_sec=3.0)
        sc.layers.extend(
            m.make_header_layers(
                "🌳 WIDGET / COMPONENT TREE BLAST RADIUS",
                AMBER,
                "⚠️ ដាក់ State នៅកំពូល Tree = បំផ្លាញ FPS ទាំងអស់!",
                "Push mutable state down to the smallest leaf widget that actually needs to update",
            )
        )
        card, d = m.make_card(SAFE_W, 600, AMBER)
        # Visual Tree Diagram: Left Bad (All Red) vs Right Good (Only 1 Green Leaf)
        d.text((130, 32), "BAD: State at Root (100% Redrawn)", font=m.load_font(27, bold=True), fill=ROSE + (255,))
        d.text((920, 32), "GOOD: State at Leaf (Only 1 Widget!)", font=m.load_font(27, bold=True), fill=EMERALD + (255,))
        d.line((800, 30, 800, 560), fill=(51, 65, 85, 220), width=2)

        def draw_tree(ox: int, bad: bool):
            root_c = ROSE if bad else (71, 85, 105)
            mid_c = ROSE if bad else (71, 85, 105)
            leaf_c = ROSE if bad else EMERALD
            m.draw_box(d, (ox + 230, 100, ox + 490, 174), 16, (56, 18, 32, 255) if bad else (20, 30, 52, 255), root_c + (255,), 3)
            d.text((ox + 264, 124), "HomeScreen", font=m.load_font(24, mono=True, bold=True), fill=TEXT_WHITE + (255,))
            # Lines to children
            for cx in [ox + 160, ox + 560]:
                d.line((ox + 360, 174, cx, 260), fill=root_c + (220,), width=3)
            m.draw_box(d, (ox + 50, 260, ox + 270, 332), 16, (56, 18, 32, 255) if bad else (20, 30, 52, 255), mid_c + (255,), 2)
            d.text((ox + 96, 284), "Header", font=m.load_font(23, mono=True, bold=True), fill=TEXT_WHITE + (255,))
            m.draw_box(d, (ox + 440, 260, ox + 680, 332), 16, (56, 18, 32, 255) if bad else (20, 30, 52, 255), mid_c + (255,), 2)
            d.text((ox + 480, 284), "FeedList", font=m.load_font(23, mono=True, bold=True), fill=TEXT_WHITE + (255,))
            # Lines to 3 leaves
            for lx, lbl, is_like in [(ox + 320, "Image", False), (ox + 500, "Price", False), (ox + 640, "Like", True)]:
                d.line((ox + 560, 332, lx, 424), fill=(leaf_c if is_like else mid_c) + (220,), width=3)
                lc = leaf_c if is_like else mid_c
                lf = (16, 68, 56, 255) if (not bad and is_like) else ((56, 18, 32, 255) if bad else (20, 30, 52, 255))
                m.draw_box(d, (lx - 72, 424, lx + 72, 496), 14, lf, lc + (255,), 3 if is_like else 2)
                d.text((lx - 42, 448), lbl, font=m.load_font(22, mono=True, bold=True), fill=TEXT_WHITE + (255,))

        draw_tree(20, True)
        draw_tree(820, False)
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SX, SY + 22, delay=0.14, dur=0.50, anim="pop_spring", focus_slot=0, glow_rgb=AMBER, pointer_anchor=(0.91, 0.78)))
        return sc

    if visual_key == "bug1_flutter_const":
        sc = m.MotionScene(CYAN, focus_step_sec=4.0)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #1 FIX  •  FLUTTER",
                CYAN,
                "✅ វិធីកែ Rebuild ក្នុង Flutter: const + ValueListenableBuilder!",
                "Mark static widgets const & scope state updates only to the changing widget",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 14, 72, 0.16, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("dart", SAFE_X1 - 78, SAFE_Y0 + 18, 66, 0.28, False, 1.2))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1080, 620, "like_button.dart",
                [
                    ("// BAD: Rebuilds entire screen on every tap!", "comment"),
                    ("onPressed: () => setState(() => liked = !liked);", "bad"),
                    ("", "normal"),
                    ("// GOOD: Only LikeIcon rebuilds (0.2ms!)", "comment"),
                    ("final isLiked = ValueNotifier<bool>(false);", "keyword"),
                    ("", "normal"),
                    ("Column(children: [", "normal"),
                    ("  const ProductBanner(), // Never rebuilds!", "good"),
                    ("  ValueListenableBuilder<bool>(", "highlight"),
                    ("    valueListenable: isLiked,", "highlight"),
                    ("    builder: (_, liked, __) => IconButton(", "highlight"),
                    ("      icon: Icon(liked ? Icons.favorite : Icons.favorite_border),", "normal"),
                    ("      onPressed: () => isLiked.value = !liked,", "good"),
                    ("    ),", "normal"),
                    ("  ),", "highlight"),
                    ("]);", "normal"),
                    ("// Or Riverpod: ref.watch(postProvider.select((p) => p.liked))", "comment"),
                ],
                font_size=19, badge=("FLUTTER 60 FPS", EMERALD), delay=0.14, line_stagger=0.15,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.48, 0.56),
            )
        )
        card, d = m.make_card(480, 620, EMERALD)
        d.text((30, 32), "PERFORMANCE GAIN", font=m.load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (28, 96, 452, 236), 18, (46, 18, 30, 255), ROSE + (240,), 2)
        d.text((48, 120), "Before (Root setState):", font=m.load_font(20, bold=True), fill=ROSE + (255,))
        d.text((48, 162), "52 widgets rebuilt / tap", font=m.load_font(25, mono=True, bold=True), fill=TEXT_WHITE + (255,))
        m.draw_box(d, (28, 272, 452, 422), 18, (14, 42, 38, 255), EMERALD + (255,), 3)
        d.text((48, 296), "After (const + Scoped):", font=m.load_font(20, bold=True), fill=EMERALD + (255,))
        d.text((48, 338), "1 widget rebuilt (0.2ms!)", font=m.load_font(24, mono=True, bold=True), fill=EMERALD + (255,))
        m.paste_emoji(card, "⚡", 56, 514, 38)
        card.alpha_composite(m.render_khmer_png("កាត់បន្ថយការងារ CPU 95%!", 30, 380, "FDE047", "left"), (84, 482))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SAFE_X1 - 480, SY + 16, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.54)))
        return sc

    if visual_key == "bug1_rn_memo":
        sc = m.MotionScene(VIOLET, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #1 FIX  •  REACT NATIVE",
                VIOLET,
                "⚛️ វិធីកែ Re-Render ក្នុង React Native: React.memo & useCallback!",
                "Stop recreating inline functions & style objects on every render inside lists",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 92, SAFE_Y0 + 10, 82, 0.16, True))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 1080, 620, "ProductRow.tsx",
                [
                    ("// BAD: New style object & closure on EVERY render!", "comment"),
                    ("<ProductRow style={{ padding: 12 }} onLike={() => toggle(id)} />", "bad"),
                    ("", "normal"),
                    ("// GOOD: React.memo + StyleSheet + useCallback", "comment"),
                    ("const ProductRow = React.memo(({ item, onLike }: Props) => (", "highlight"),
                    ("  <View style={styles.card}>", "good"),
                    ("    <Text style={styles.title}>{item.name}</Text>", "normal"),
                    ("    <LikeBtn liked={item.liked} onPress={() => onLike(item.id)} />", "normal"),
                    ("  </View>", "normal"),
                    ("));", "highlight"),
                    ("", "normal"),
                    ("// In Parent:", "comment"),
                    ("const handleLike = useCallback((id: string) => {", "good"),
                    ("  dispatch(toggleLike(id));", "normal"),
                    ("}, [dispatch]);", "good"),
                ],
                font_size=19, badge=("REACT NATIVE FIX", VIOLET), delay=0.14, line_stagger=0.16,
                focus_slot=0, glow_rgb=VIOLET, pointer_anchor=(0.52, 0.36),
            )
        )
        card, d = m.make_card(480, 620, VIOLET)
        d.text((30, 32), "3 GOLDEN RN RULES", font=m.load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        tips = [
            ("1. React.memo()", "Skips unchanged list rows"),
            ("2. useCallback()", "Keeps stable function ref"),
            ("3. StyleSheet.create", "Zero inline {{}} allocations"),
        ]
        for ti, (t_h, t_b) in enumerate(tips):
            ty = 104 + ti * 154
            m.draw_box(d, (26, ty, 454, ty + 126), 16, (15, 23, 42, 255), VIOLET + (180,), 2)
            d.text((46, ty + 24), t_h, font=m.load_font(24, mono=True, bold=True), fill=EMERALD + (255,))
            d.text((46, ty + 72), t_b, font=m.load_font(21), fill=TEXT_MUTED + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SAFE_X1 - 480, SY + 16, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=VIOLET, pointer_anchor=(0.55, 0.50)))
        return sc

    if visual_key == "bug1_native_recomp":
        sc = m.MotionScene(EMERALD, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #1 FIX  •  NATIVE ANDROID & iOS",
                EMERALD,
                "🚀 កែ Recomposition ក្នុង Compose & SwiftUI!",
                "Keep state models @Immutable in Kotlin Compose & scoped @Observable in SwiftUI",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 244, SAFE_Y0 + 16, 68, 0.14, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("kotlin", SAFE_X1 - 160, SAFE_Y0 + 18, 64, 0.24, False, 1.0))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, 68, 0.34, False, 2.0))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 18, 778, 616, "ProductRow.kt (Compose)",
                [
                    ("// Mark data class Immutable so Compose skips!", "comment"),
                    ("@Immutable", "highlight"),
                    ("data class ProductUi(val id: String, val liked: Boolean)", "good"),
                    ("", "normal"),
                    ("@Composable", "keyword"),
                    ("fun ProductRow(item: ProductUi, onLike: (String) -> Unit) {", "normal"),
                    ("  val click = remember(item.id) { { onLike(item.id) } }", "highlight"),
                    ("  LikeButton(liked = item.liked, onClick = click)", "good"),
                    ("}", "normal"),
                ],
                font_size=19, badge=("JETPACK COMPOSE", EMERALD), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=EMERALD, pointer_anchor=(0.52, 0.56),
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SAFE_X1 - 778, SY + 18, 778, 616, "ProductRow.swift (SwiftUI)",
                [
                    ("// Scoped @Observable tracks ONLY read properties!", "comment"),
                    ("@Observable final class PostState {", "highlight"),
                    ("  var isLiked: Bool = false", "good"),
                    ("}", "normal"),
                    ("", "normal"),
                    ("struct LikeButtonView: View {", "keyword"),
                    ("  var state: PostState", "normal"),
                    ("  var body: some View {", "normal"),
                    ("    Button { state.isLiked.toggle() } label: { ... }", "good"),
                    ("  }", "normal"),
                    ("}", "keyword"),
                ],
                font_size=19, badge=("iOS SWIFTUI", PINK), delay=0.34, line_stagger=0.18,
                focus_slot=1, glow_rgb=PINK, pointer_anchor=(0.52, 0.56),
            )
        )
        return sc

    # ───────────────────────── CHAPTER 3: BOTTLENECK #2 HEAVY LISTS ─────────────────────────
    if visual_key == "bug2_scrollview_boom":
        sc = m.MotionScene(ROSE, fx_mode="ram_meter", focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "📜 BOTTLENECK #2  •  UNVIRTUALIZED LISTS",
                ROSE,
                "💥 មូលហេតុទី 2: ដាក់ផលិតផល 500 មុខចូល ScrollView តែម្តង!",
                "Mounting 500 widgets simultaneously freezes the screen for 2–3 seconds on budget Android!",
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 980, 616, "laggy_feed.dart / Feed.tsx",
                [
                    ("// BAD (Flutter): Builds ALL 500 cards at once!", "comment"),
                    ("SingleChildScrollView(", "bad"),
                    ("  child: Column(", "bad"),
                    ("    children: products.map((p) => ProductCard(p)).toList(),", "bad"),
                    ("  ),", "bad"),
                    (");", "bad"),
                    ("", "normal"),
                    ("// BAD (React Native): Mounts ALL 500 views in RAM!", "comment"),
                    ("<ScrollView>", "bad"),
                    ("  {products.map(p => <ProductCard key={p.id} item={p} />)}", "bad"),
                    ("</ScrollView>", "bad"),
                ],
                font_size=20, badge=("FREEZES 2-3 SEC!", ROSE), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.56, 0.45),
            )
        )
        card, d = m.make_card(578, 616, ROSE, fill=(36, 16, 28, 246))
        m.paste_emoji(card, "💣", 54, 48, 38)
        d.text((92, 34), "RAM & STARTUP EXPLOSION", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        stats = [
            ("Visible on Screen", "6 items", EMERALD),
            ("Mounted in RAM", "500 items!!", ROSE),
            ("Wasted Work", "98.8% WASTED!", AMBER),
        ]
        for si, (k, v, col) in enumerate(stats):
            sy = 122 + si * 144
            m.draw_box(d, (28, sy, 550, sy + 116), 16, (15, 23, 42, 255), col + (230,), 2)
            d.text((48, sy + 18), k, font=m.load_font(21), fill=TEXT_MUTED + (255,))
            d.text((48, sy + 56), v, font=m.load_font(34, mono=True, bold=True), fill=col + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SAFE_X1 - 578, SY + 16, delay=0.28, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.56, 0.56)))
        return sc

    if visual_key == "bug2_virtualization":
        sc = m.MotionScene(CYAN, focus_step_sec=3.0)
        sc.layers.extend(
            m.make_header_layers(
                "⚡ HOW VIRTUALIZATION SAVES RAM",
                CYAN,
                "✨ គូរតែ 6–8 ធាតុដែលភ្នែកមើលឃើញ — លុបចោលពេលអូសផុត!",
                "Recycling off-screen items keeps memory flat even for 10,000 products!",
            )
        )
        # Left Bad column (long red stack) vs Right Good Viewport (only 6 green active slots!)
        left, d = m.make_card(778, 610, ROSE, fill=(32, 16, 28, 245))
        d.text((34, 28), "ScrollView: 500 Active Nodes in RAM", font=m.load_font(24, bold=True), fill=ROSE + (255,))
        for i in range(9):
            ry = 86 + i * 54
            m.draw_box(d, (40, ry, 738, ry + 44), 10, (70, 22, 38, 255), ROSE + (220,), 1)
            d.text((62, ry + 11), f"Product Card #{i+1:03d}   [MOUNTED IN RAM]", font=m.load_font(19, mono=True), fill=(253, 164, 175, 255))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(left), SX, SY + 16, delay=0.14, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.56, 0.52)))

        right, d = m.make_card(778, 610, EMERALD, fill=(14, 36, 36, 245))
        d.text((34, 28), "Virtual List: Only ~6 Visible Nodes!", font=m.load_font(24, bold=True), fill=EMERALD + (255,))
        # Phone viewport box around middle 5 cards
        m.draw_box(d, (32, 180, 746, 486), 20, (12, 24, 34, 255), CYAN + (255,), 3)
        d.text((50, 146), "SCREEN VIEWPORT (Active Only Here!)", font=m.load_font(18, mono=True, bold=True), fill=CYAN + (255,))
        for i in range(9):
            ry = 86 + i * 54
            vis = 2 <= i <= 6
            col = EMERALD if vis else (51, 65, 85)
            fill = (16, 68, 56, 255) if vis else (15, 23, 42, 200)
            m.draw_box(d, (50, ry, 728, ry + 44), 10, fill, col + (240,), 2 if vis else 1)
            lbl = f"Product Card #{i+1:03d}  [ACTIVE]" if vis else f"Product Card #{i+1:03d}  (Recycled / 0 KB)"
            d.text((70, ry + 11), lbl, font=m.load_font(19, mono=True, bold=vis), fill=(EMERALD if vis else TEXT_MUTED) + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(right), SAFE_X1 - 778, SY + 16, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.52)))
        return sc

    if visual_key == "bug2_flutter_builder":
        sc = m.MotionScene(CYAN, focus_step_sec=4.0)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #2 FIX  •  FLUTTER LISTVIEW.BUILDER",
                CYAN,
                "✅ Flutter: ListView.builder + itemExtent = លឿនទ្វេដង!",
                "Giving Flutter a fixed itemExtent skips measuring every off-screen item!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 92, SAFE_Y0 + 14, 76, 0.16, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, SAFE_W, 616, "fast_product_list.dart",
                [
                    ("// GOOD: Virtualized ListView.builder with fixed itemExtent!", "comment"),
                    ("ListView.builder(", "keyword"),
                    ("  itemCount: products.length,", "normal"),
                    ("  itemExtent: 112.0,  // Skips layout math -> 2x faster scroll!", "highlight"),
                    ("  cacheExtent: 300.0, // Pre-builds just 2-3 cards ahead", "good"),
                    ("  itemBuilder: (context, index) {", "normal"),
                    ("    final product = products[index];", "normal"),
                    ("    return ProductCard(", "normal"),
                    ("      key: ValueKey(product.id), // Preserves state cleanly!", "good"),
                    ("      product: product,", "normal"),
                    ("    );", "normal"),
                    ("  },", "normal"),
                    (");", "keyword"),
                ],
                font_size=22, badge=("60 FPS SCROLLING", EMERALD), delay=0.14, line_stagger=0.16,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.52, 0.34),
            )
        )
        return sc

    if visual_key == "bug2_rn_flashlist":
        sc = m.MotionScene(VIOLET, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #2 FIX  •  RN FLASHLIST, ANDROID & iOS",
                VIOLET,
                "⚡ React Native FlashList • Android LazyColumn • iOS LazyVStack",
                "Shopify FlashList recycles native views just like RecyclerView -> locked 60 FPS!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 246, SAFE_Y0 + 12, 68, 0.14, True))
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 160, SAFE_Y0 + 16, 64, 0.24, False))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, 64, 0.34, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 860, 616, "FastFeed.tsx (Shopify FlashList)",
                [
                    ("import { FlashList } from '@shopify/flash-list';", "keyword"),
                    ("", "normal"),
                    ("<FlashList", "highlight"),
                    ("  data={products}", "normal"),
                    ("  estimatedItemSize={112}", "highlight"),
                    ("  keyExtractor={(item) => item.id}", "good"),
                    ("  renderItem={renderProduct}", "good"),
                    ("/>", "highlight"),
                    ("", "normal"),
                    ("// Or tuned FlatList:", "comment"),
                    ("// getItemLayout + removeClippedSubviews={true}", "good"),
                ],
                font_size=20, badge=("REACT NATIVE", VIOLET), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=VIOLET, pointer_anchor=(0.50, 0.38),
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SAFE_X1 - 700, SY + 16, 700, 616, "NativeLazyList.kt / .swift",
                [
                    ("// Android Jetpack Compose", "comment"),
                    ("LazyColumn {", "keyword"),
                    ("  items(products, key = { it.id }) { p ->", "highlight"),
                    ("    ProductRow(p)", "good"),
                    ("  }", "normal"),
                    ("}", "keyword"),
                    ("", "normal"),
                    ("// iOS SwiftUI", "comment"),
                    ("ScrollView {", "keyword"),
                    ("  LazyVStack(spacing: 12) {", "highlight"),
                    ("    ForEach(products) { p in", "good"),
                    ("      ProductRow(item: p)", "normal"),
                    ("    }", "normal"),
                    ("  }", "highlight"),
                    ("}", "keyword"),
                ],
                font_size=19, badge=("ANDROID / iOS", EMERALD), delay=0.34, line_stagger=0.15,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.50, 0.56),
            )
        )
        return sc

    # ───────────────────────── CHAPTER 4: BOTTLENECK #3 GIANT IMAGES ─────────────────────────
    if visual_key == "bug3_image_ram_bomb":
        sc = m.MotionScene(ROSE, fx_mode="ram_meter", focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "🖼️ BOTTLENECK #3  •  UNCOMPRESSED IMAGES",
                ROSE,
                "💣 មូលហេតុទី 3: Load រូបភាព 12MP ដាក់ក្នុង Card តូច 150px!",
                "The #1 cause of sudden Out-Of-Memory (OOM) crashes in Cambodian e-commerce apps!",
            )
        )
        left, d = m.make_card(778, 608, AMBER)
        m.paste_emoji(left, "📸", 54, 48, 38)
        d.text((92, 34), "WHAT SELLERS UPLOAD TO SERVER", font=m.load_font(22, mono=True, bold=True), fill=AMBER + (255,))
        m.draw_box(d, (36, 114, 742, 410), 20, (15, 23, 42, 255), AMBER + (220,), 2)
        m.paste_emoji(left, "🍜", 389, 234, 118)
        d.text((146, 336), "4000 x 3000 px  (12 MP RAW JPEG)", font=m.load_font(26, mono=True, bold=True), fill=AMBER + (255,))
        left.alpha_composite(m.render_khmer_png("ម្ចាស់ហាងថតផ្ទាល់ពីទូរស័ព្ទ Upload ភ្លាម!", 30, 700, "F8FAFC", "center"), (38, 466))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(left), SX, SY + 18, delay=0.14, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=AMBER, pointer_anchor=(0.52, 0.56)))

        right, d = m.make_card(778, 608, ROSE, fill=(38, 16, 28, 246))
        m.paste_emoji(right, "💥", 54, 48, 38)
        d.text((92, 34), "DISPLAYED IN A TINY 150px CARD!", font=m.load_font(22, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (290, 146, 488, 344), 20, (56, 18, 34, 255), ROSE + (255,), 3)
        m.paste_emoji(right, "🍜", 389, 245, 72)
        d.text((196, 376), "150 x 150 px on screen", font=m.load_font(26, mono=True, bold=True), fill=CYAN + (255,))
        d.text((148, 434), "BUT DECODED AT 48 MB IN RAM!!", font=m.load_font(28, mono=True, bold=True), fill=ROSE + (255,))
        right.alpha_composite(m.render_khmer_png("🔥 ខ្ជះខ្ជាយ RAM លើស 100 ដង -> OOM CRASH!", 30, 700, "FDA4AF", "center"), (38, 502))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(right), SAFE_X1 - 778, SY + 18, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.52, 0.45)))
        return sc

    if visual_key == "bug3_ram_math":
        sc = m.MotionScene(AMBER, fx_mode="ram_meter", focus_step_sec=3.2)
        sc.layers.extend(
            m.make_header_layers(
                "🧮 BITMAP MEMORY MATH",
                AMBER,
                "🤯 រូប 1 សន្លឹក = 48 MB RAM  →  10 សន្លឹក = 480 MB CRASH!",
                "File size on disk (2MB JPEG) != Decoded RGBA bitmap size in mobile RAM!",
            )
        )
        card, d = m.make_card(SAFE_W, 598, AMBER, radius=26, border_w=3)
        m.draw_box(d, (46, 44, 1554, 184), 20, (11, 17, 32, 255), ROSE + (240,), 3)
        d.text((112, 88), "4,000 px  x  3,000 px  x  4 bytes (RGBA)  =   48 MB RAM!", font=m.load_font(40, mono=True, bold=True), fill=ROSE + (255,))

        m.draw_box(d, (46, 224, 774, 544), 22, (46, 18, 30, 255), ROSE + (240,), 2)
        d.text((80, 256), "WITHOUT RESIZE (10 Products):", font=m.load_font(24, bold=True), fill=ROSE + (255,))
        d.text((80, 316), "10 x 48 MB  =  480 MB RAM!", font=m.load_font(36, mono=True, bold=True), fill=TEXT_WHITE + (255,))
        d.text((80, 396), "Android OS kills your app instantly\nwith OutOfMemoryError (OOM)!", font=m.load_font(24), fill=(253, 164, 175, 255))

        m.draw_box(d, (826, 224, 1554, 544), 22, (14, 42, 38, 255), EMERALD + (255,), 3)
        d.text((860, 256), "WITH 400px WEBP + memCacheWidth:", font=m.load_font(24, bold=True), fill=EMERALD + (255,))
        d.text((860, 316), "10 x 0.48 MB  =  4.8 MB RAM!", font=m.load_font(36, mono=True, bold=True), fill=EMERALD + (255,))
        d.text((860, 396), "99% LESS RAM USED! Instant scroll\non every $100 Android phone!", font=m.load_font(24), fill=(110, 231, 183, 255))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SX, SY + 22, delay=0.14, dur=0.50, anim="pop_spring", focus_slot=0, glow_rgb=AMBER, pointer_anchor=(0.74, 0.62), border_radius=26))
        return sc

    if visual_key == "bug3_img_code_fix":
        sc = m.MotionScene(CYAN, focus_step_sec=4.0)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #3 FIX  •  CDN WEBP + FLUTTER CACHE",
                CYAN,
                "✅ Flutter Fix: WebP Thumbnail + memCacheWidth: 400!",
                "Decode images at the exact display width so RAM usage drops by >95%!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 92, SAFE_Y0 + 14, 76, 0.16, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, SAFE_W, 616, "fast_product_image.dart",
                [
                    ("// 1. Request resized WebP thumbnail from CDN/Backend!", "comment"),
                    ("final thumbUrl = '${product.imageUrl}?w=400&format=webp';", "good"),
                    ("", "normal"),
                    ("// 2. Downsample in RAM with memCacheWidth!", "comment"),
                    ("CachedNetworkImage(", "keyword"),
                    ("  imageUrl: thumbUrl,", "normal"),
                    ("  width: 150,", "normal"),
                    ("  height: 150,", "normal"),
                    ("  fit: BoxFit.cover,", "normal"),
                    ("  memCacheWidth: 400,  // 48 MB -> 0.48 MB RAM!!", "highlight"),
                    ("  fadeInDuration: const Duration(milliseconds: 150),", "good"),
                    ("  placeholder: (_, __) => const ShimmerBox(),", "normal"),
                    (");", "keyword"),
                ],
                font_size=22, badge=("95% LESS RAM", EMERALD), delay=0.14, line_stagger=0.16,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.52, 0.66),
            )
        )
        return sc

    if visual_key == "bug3_img_rn_native":
        sc = m.MotionScene(EMERALD, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #3 FIX  •  REACT NATIVE, ANDROID & iOS",
                EMERALD,
                "⚡ expo-image (RN) • Coil (Android) • Kingfisher / Nuke (iOS)",
                "Use native disk-cached image libraries that downsample bitmaps automatically!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 246, SAFE_Y0 + 12, 68, 0.14, True))
        sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 160, SAFE_Y0 + 16, 64, 0.24, False))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, 64, 0.34, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 820, 616, "FastImage.tsx (React Native)",
                [
                    ("import { Image } from 'expo-image';", "keyword"),
                    ("", "normal"),
                    ("<Image", "highlight"),
                    ("  source={{ uri: `${url}?w=400&format=webp` }}", "good"),
                    ("  style={styles.thumb}", "normal"),
                    ("  contentFit=\"cover\"", "normal"),
                    ("  cachePolicy=\"memory-disk\"", "highlight"),
                    ("  transition={150}", "good"),
                    ("/>", "highlight"),
                ],
                font_size=21, badge=("EXPO-IMAGE", VIOLET), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=VIOLET, pointer_anchor=(0.50, 0.56),
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SAFE_X1 - 740, SY + 16, 740, 616, "NativeImageCache.kt / .swift",
                [
                    ("// Android Compose (Coil 3)", "comment"),
                    ("AsyncImage(", "keyword"),
                    ("  model = ImageRequest.Builder(ctx)", "normal"),
                    ("    .data(thumbUrl)", "good"),
                    ("    .size(400) // Downsample!", "highlight"),
                    ("    .crossfade(true).build(),", "good"),
                    ("  contentDescription = null", "normal"),
                    (")", "keyword"),
                    ("", "normal"),
                    ("// iOS SwiftUI (Kingfisher / Nuke)", "comment"),
                    ("KFImage(URL(string: thumbUrl))", "highlight"),
                    ("  .downsampling(size: CGSize(width: 400, height: 400))", "good"),
                ],
                font_size=19, badge=("COIL / KINGFISHER", EMERALD), delay=0.34, line_stagger=0.15,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.50, 0.45),
            )
        )
        return sc

    # ───────────────────────── CHAPTER 5: BOTTLENECK #4 MAIN THREAD ─────────────────────────
    if visual_key == "bug4_ui_freeze":
        sc = m.MotionScene(ROSE, fx_mode="thread_jam", focus_step_sec=2.8)
        sc.layers.extend(
            m.make_header_layers(
                "🧵 BOTTLENECK #4  •  BLOCKING THE MAIN THREAD",
                ROSE,
                "🥶 មូលហេតុទី 4: Loading Spinner គាំងឈប់វិល & ចុចអីក៏អត់ដើរ!",
                "Running heavy JSON parsing, sorting, or image compression directly on the UI thread",
            )
        )
        ph, d, (sx0, sy0, sx1, sy1) = m.make_phone_mockup(620, 600, ROSE, "APP FROZEN")
        m.paste_emoji(ph, "⏳", (sx0 + sx1) // 2, sy0 + 188, 108)
        ph.alpha_composite(m.render_khmer_png("អេក្រង់គាំង 2.5 វិនាទី!", 40, 540, "FDA4AF", "center", 1), (40, sy0 + 286))
        m.draw_box(d, (sx0 + 36, sy0 + 394, sx1 - 36, sy0 + 486), 16, (56, 18, 32, 255), ROSE + (255,), 2)
        d.text((sx0 + 68, sy0 + 424), "ANR: App Not Responding!", font=m.load_font(26, mono=True, bold=True), fill=ROSE + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(ph), SX + 20, SY + 20, delay=0.14, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.55, 0.38), border_radius=42))

        culprits = [
            ("📦", "Parsing 5MB+ JSON Response", "jsonDecode(hugeString) freezes UI thread"),
            ("🖼️", "Compressing Camera Photos", "Resizing JPEG synchronously blocks touch"),
            ("🔐", "Heavy Loops / Crypto / Sort", "Filtering 10,000 items inside build()"),
        ]
        for idx, (emo, title, desc) in enumerate(culprits):
            cm, cd = m.make_card(890, 178, ROSE, fill=(32, 18, 32, 245))
            m.paste_emoji(cm, emo, 62, 89, 44)
            cd.text((118, 36), title, font=m.load_font(31, bold=True), fill=AMBER + (255,))
            cd.text((118, 96), desc, font=m.load_font(24), fill=TEXT_WHITE + (255,))
            sc.layers.append(m.MotionLayer(m.pil_to_bgra(cm), SAFE_X1 - 890, SY + 20 + idx * 208, delay=0.22 + idx * 0.22, dur=0.46, anim="slide_right", focus_slot=idx + 1, glow_rgb=ROSE, pointer_anchor=(0.82, 0.52)))
        return sc

    if visual_key == "bug4_lane_diagram":
        sc = m.MotionScene(AMBER, fx_mode="thread_jam", focus_step_sec=3.0)
        sc.layers.extend(
            m.make_header_layers(
                "🛣️ TRAFFIC JAM ANALOGY  •  MAIN vs WORKER THREAD",
                AMBER,
                "🚛 កុំដាក់ឡានធ្ងន់ (JSON / Image) លើផ្លូវគូរ UI តែមួយ!",
                "Move heavy CPU work to a Background Worker Thread so UI animations stay at 60 FPS!",
            )
        )
        c1, d = m.make_card(SAFE_W, 270, ROSE, fill=(38, 16, 28, 245))
        d.text((38, 26), "BAD: 1 LANE ONLY (MAIN UI THREAD JAMMED!)", font=m.load_font(25, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (38, 92, 1562, 224), 18, (15, 18, 32, 255), ROSE + (220,), 2)
        m.draw_box(d, (64, 114, 410, 202), 14, (56, 189, 248, 50), CYAN + (255,), 2)
        d.text((92, 144), "Tap / Scroll Waiting...", font=m.load_font(23, bold=True), fill=CYAN + (255,))
        m.draw_box(d, (450, 108, 1160, 208), 16, (225, 29, 72, 255))
        d.text((545, 142), "STUCK: jsonDecode(5MB) — 420ms!", font=m.load_font(28, mono=True, bold=True), fill=TEXT_WHITE + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(c1), SX, SY + 20, delay=0.14, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.52, 0.58)))

        c2, d = m.make_card(SAFE_W, 294, EMERALD, fill=(14, 38, 36, 245))
        d.text((38, 24), "GOOD: 2 SEPARATE LANES (UI THREAD + WORKER THREAD)", font=m.load_font(25, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (38, 80, 1562, 166), 14, (14, 48, 44, 255), EMERALD + (240,), 2)
        d.text((64, 108), "MAIN UI THREAD:   60 FPS Spinner + Smooth Touch & Scroll  ->  ZERO FREEZE!", font=m.load_font(24, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (38, 186, 1562, 268), 14, (22, 32, 56, 255), CYAN + (220,), 2)
        d.text((64, 214), "WORKER ISOLATE:   jsonDecode(5MB) / Image Compress runs silently in background!", font=m.load_font(24, mono=True, bold=True), fill=CYAN + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(c2), SX, SY + 324, delay=0.34, dur=0.48, anim="pop_spring", focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.52, 0.60)))
        return sc

    if visual_key == "bug4_flutter_isolate":
        sc = m.MotionScene(CYAN, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #4 FIX  •  FLUTTER ISOLATE.RUN()",
                CYAN,
                "✅ Flutter Fix: រុញការងារធ្ងន់ទៅ Isolate.run() តែ 1 បន្ទាត់!",
                "Offload heavy JSON decoding or image processing to a separate Dart Isolate",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 14, 72, 0.14, False, 0.0))
        sc.layers.append(m.make_floating_logo_layer("dart", SAFE_X1 - 78, SAFE_Y0 + 18, 66, 0.24, False, 1.2))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, SAFE_W, 616, "background_parse.dart",
                [
                    ("import 'dart:convert';", "keyword"),
                    ("import 'dart:isolate';", "highlight"),
                    ("", "normal"),
                    ("// BAD: Blocks UI thread -> Spinner freezes!", "comment"),
                    ("final products = parseProducts(response.body);", "bad"),
                    ("", "normal"),
                    ("// GOOD: Runs on a true background Isolate (Dart 2.19+)!", "comment"),
                    ("final products = await Isolate.run(", "highlight"),
                    ("  () => parseProducts(response.body),", "highlight"),
                    (");", "highlight"),
                    ("", "normal"),
                    ("List<Product> parseProducts(String rawJson) {", "keyword"),
                    ("  final list = jsonDecode(rawJson) as List;", "good"),
                    ("  return list.map((e) => Product.fromJson(e)).toList();", "good"),
                    ("}", "keyword"),
                ],
                font_size=22, badge=("ZERO UI FREEZE", EMERALD), delay=0.14, line_stagger=0.15,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.48, 0.56),
            )
        )
        return sc

    if visual_key == "bug4_rn_native_bg":
        sc = m.MotionScene(VIOLET, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "BOTTLENECK #4 FIX  •  RN WORKLETS, KOTLIN & SWIFT",
                VIOLET,
                "⚡ Reanimated Worklets • Dispatchers.Default • Swift Task",
                "Keep animations & heavy CPU tasks cleanly separated from the main UI thread!",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 246, SAFE_Y0 + 12, 68, 0.14, True))
        sc.layers.append(m.make_floating_logo_layer("kotlin", SAFE_X1 - 160, SAFE_Y0 + 18, 62, 0.24, False))
        sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 78, SAFE_Y0 + 16, 64, 0.34, False))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 820, 616, "SmoothAnim.tsx (Reanimated)",
                [
                    ("// React Native Reanimated: Runs on UI thread!", "comment"),
                    ("const animStyle = useAnimatedStyle(() => {", "highlight"),
                    ("  'worklet';", "highlight"),
                    ("  return {", "normal"),
                    ("    transform: [{ translateY: offset.value }],", "good"),
                    ("  };", "normal"),
                    ("});", "highlight"),
                    ("", "normal"),
                    ("// Defer heavy work until transition finishes:", "comment"),
                    ("InteractionManager.runAfterInteractions(() => {", "good"),
                    ("  syncOfflineCache();", "normal"),
                    ("});", "good"),
                ],
                font_size=20, badge=("REANIMATED", VIOLET), delay=0.14, line_stagger=0.17,
                focus_slot=0, glow_rgb=VIOLET, pointer_anchor=(0.48, 0.34),
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SAFE_X1 - 740, SY + 16, 740, 616, "Background.kt / .swift",
                [
                    ("// Android Kotlin Coroutines", "comment"),
                    ("val items = withContext(Dispatchers.Default) {", "highlight"),
                    ("  parseHeavyJson(rawBody)", "good"),
                    ("}", "highlight"),
                    ("", "normal"),
                    ("// iOS Swift Concurrency", "comment"),
                    ("let items = await Task.detached(priority: .userInitiated) {", "highlight"),
                    ("  try JSONDecoder().decode([Product].self, from: data)", "good"),
                    ("}.value", "highlight"),
                ],
                font_size=19, badge=("KOTLIN / SWIFT", EMERALD), delay=0.34, line_stagger=0.18,
                focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.48, 0.45),
            )
        )
        return sc

    # ───────────────────────── CHAPTER 6: BOTTLENECK #5 LEAKS & DEBUG MYTH ─────────────────────────
    if visual_key == "bug5_memory_leak":
        sc = m.MotionScene(ROSE, fx_mode="ram_meter", focus_step_sec=3.0)
        sc.layers.extend(
            m.make_header_layers(
                "💧 BOTTLENECK #5  •  MEMORY LEAKS",
                ROSE,
                "🕳️ មូលហេតុទី 5: បើកដំបូងដើរលឿន — ប្រើ 10 នាទី Lag ហើយ Crash!",
                "Unclosed listeners, controllers & timers quietly pile up in RAM every time you navigate!",
            )
        )
        card, d = m.make_card(SAFE_W, 598, ROSE, fill=(32, 16, 28, 245))
        d.text((44, 34), "HOW A MEMORY LEAK KILLS A $100 ANDROID OVER 10 MINUTES", font=m.load_font(24, mono=True, bold=True), fill=AMBER + (255,))
        steps = [
            ("Min 01", "120 MB", "App opens clean & fast", EMERALD, 160),
            ("Min 04", "340 MB", "5 leaked Streams + Timers still firing", AMBER, 310),
            ("Min 08", "680 MB", "GC pauses -> heavy stutter & lag", ROSE, 450),
            ("Min 10", "CRASH!", "OS kills app (OutOfMemory)", (225, 29, 72), 540),
        ]
        bx = 46
        for tm, mem, desc, col, bar_h in steps:
            m.draw_box(d, (bx, 110, bx + 356, 548), 20, (15, 23, 42, 255), col + (220,), 2)
            # Rising bar visualization
            top_y = 430 - int(bar_h * 0.42)
            m.draw_box(d, (bx + 42, top_y, bx + 314, 430), 14, col + (235,))
            d.text((bx + 26, 130), tm, font=m.load_font(24, mono=True, bold=True), fill=TEXT_MUTED + (255,))
            d.text((bx + 150, 130), mem, font=m.load_font(26, mono=True, bold=True), fill=col + (255,))
            d.text((bx + 26, 454), desc, font=m.load_font(20), fill=TEXT_WHITE + (255,))
            bx += 384
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(card), SX, SY + 20, delay=0.14, dur=0.50, anim="pop_spring", focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.86, 0.56)))
        return sc

    if visual_key == "bug5_dispose_code":
        sc = m.MotionScene(EMERALD, focus_step_sec=3.8)
        sc.layers.extend(
            m.make_header_layers(
                "🧹 BOTTLENECK #5 FIX  •  ALWAYS CLEAN UP!",
                EMERALD,
                "✅ កុំភ្លេច dispose() ក្នុង Flutter & cleanup ក្នុង useEffect!",
                "Every controller, stream, timer, or listener you create MUST be destroyed on unmount",
            )
        )
        sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 164, SAFE_Y0 + 16, 68, 0.14, False))
        sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 80, SAFE_Y0 + 14, 72, 0.24, True))
        sc.ides.append(
            m.make_animated_ide(
                SX, SY + 16, 778, 616, "clean_screen.dart (Flutter)",
                [
                    ("@override", "keyword"),
                    ("void dispose() {", "highlight"),
                    ("  _searchController.dispose();", "good"),
                    ("  _scrollController.dispose();", "good"),
                    ("  _priceStreamSub?.cancel();", "highlight"),
                    ("  _refreshTimer?.cancel();", "good"),
                    ("  super.dispose();", "normal"),
                    ("}", "highlight"),
                ],
                font_size=21, badge=("FLUTTER DISPOSE", CYAN), delay=0.14, line_stagger=0.18,
                focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.54, 0.44),
            )
        )
        sc.ides.append(
            m.make_animated_ide(
                SAFE_X1 - 778, SY + 16, 778, 616, "useLivePrices.ts (React Native)",
                [
                    ("useEffect(() => {", "keyword"),
                    ("  const id = setInterval(fetchPrices, 5000);", "normal"),
                    ("  const sub = AppState.addEventListener('change', onApp);", "normal"),
                    ("", "normal"),
                    ("  // ALWAYS return cleanup function!", "comment"),
                    ("  return () => {", "highlight"),
                    ("    clearInterval(id);", "good"),
                    ("    sub.remove();", "good"),
                    ("  };", "highlight"),
                    ("}, []);", "keyword"),
                ],
                font_size=20, badge=("RN CLEANUP", VIOLET), delay=0.34, line_stagger=0.18,
                focus_slot=1, glow_rgb=VIOLET, pointer_anchor=(0.54, 0.62),
            )
        )
        return sc

    if visual_key == "bug5_debug_vs_release":
        sc = m.MotionScene(AMBER, focus_step_sec=3.6)
        sc.layers.extend(
            m.make_header_layers(
                "🔬 PRO SECRET  •  DEBUG MODE MYTH",
                AMBER,
                "⚡ កុំវាស់ FPS លើ Debug Mode — Test លើ Profile / Release Mode!",
                "Debug mode disables AOT compilation & runs 3–5x slower than your real production app!",
            )
        )
        left, d = m.make_card(778, 616, ROSE, fill=(36, 16, 28, 245))
        m.paste_emoji(left, "❌", 54, 48, 36)
        d.text((90, 34), "DEBUG MODE (FAKE LAG!)", font=m.load_font(25, mono=True, bold=True), fill=ROSE + (255,))
        m.draw_box(d, (32, 114, 746, 210), 14, (15, 23, 42, 255), ROSE + (220,), 2)
        d.text((54, 146), "flutter run   /   npx react-native run-android", font=m.load_font(21, mono=True, bold=True), fill=(253, 164, 175, 255))
        d.text((34, 256), "• Runs JIT + Assertions + Hot Reload\n• 3x to 5x SLOWER than real APK!\n• Never judge FPS in Debug Mode!", font=m.load_font(25), fill=TEXT_WHITE + (255,))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(left), SX, SY + 16, delay=0.14, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=ROSE, pointer_anchor=(0.56, 0.34)))

        right, d = m.make_card(778, 616, EMERALD, fill=(14, 38, 36, 245))
        m.paste_emoji(right, "✅", 54, 48, 36)
        d.text((90, 34), "PROFILE / RELEASE MODE (REAL FPS!)", font=m.load_font(25, mono=True, bold=True), fill=EMERALD + (255,))
        m.draw_box(d, (32, 114, 746, 288), 14, (11, 17, 32, 255), EMERALD + (240,), 2)
        d.text((52, 140), "# Flutter real performance profiling:", font=m.load_font(19, mono=True), fill=TEXT_MUTED + (255,))
        d.text((52, 172), "flutter run --profile", font=m.load_font(26, mono=True, bold=True), fill=EMERALD + (255,))
        d.text((52, 224), "# React Native real release APK:", font=m.load_font(19, mono=True), fill=TEXT_MUTED + (255,))
        d.text((52, 254), "npx react-native run-android --mode=release", font=m.load_font(20, mono=True, bold=True), fill=AMBER + (255,))
        d.text((34, 336), "• True AOT machine code speed!\n• Open Flutter DevTools / Android Profiler\n• Test on a REAL $100 Android phone!", font=m.load_font(25), fill=(110, 231, 183, 255))
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(right), SAFE_X1 - 778, SY + 16, delay=0.30, dur=0.48, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=EMERALD, pointer_anchor=(0.56, 0.36)))
        return sc

    # ───────────────────────── CHAPTER 7: CHECKLIST & DUAL-HOST OUTRO ─────────────────────────
    if visual_key == "outro_checklist_13":
        sc = m.MotionScene(CYAN, focus_step_sec=3.4)
        sc.layers.extend(
            m.make_header_layers(
                "📋 RECAP PART 1  •  RULES 01 – 03",
                CYAN,
                "✅ សង្ខេបចំណុចទី 1, 2 & 3 សម្រាប់ 60 FPS!",
                "Pause & save these core mobile performance habits for every project",
            )
        )
        items = [
            ("🔁", "01", "ប្រើ const, React.memo & Scoped State កាត់បន្ថយ Rebuild", "Only rebuild the leaf widget that changed — never root setState()", CYAN),
            ("📜", "02", "ប្រើ ListView.builder (+ itemExtent) / FlashList / LazyColumn", "Never dump 500 items into SingleChildScrollView or ScrollView.map()", VIOLET),
            ("🖼️", "03", "បង្រួមរូប WebP (?w=400) + memCacheWidth / expo-image / Coil", "Drop image RAM from 48 MB down to 0.48 MB per product card!", AMBER),
        ]
        for idx, (emo, num, km, en, col) in enumerate(items):
            im, d = m.make_card(SAFE_W, 182, col, radius=24, border_w=3)
            m.draw_box(d, (24, 44, 146, 138), 20, (col[0], col[1], col[2], 48), col + (255,), 2)
            m.paste_emoji(im, emo, 62, 91, 38)
            d.text((92, 70), num, font=m.load_font(32, mono=True, bold=True), fill=col + (255,))
            im.alpha_composite(m.render_khmer_png(km, 35, 1380, "F8FAFC", "left", 1), (164, 18))
            d.text((184, 120), en, font=m.load_font(23), fill=TEXT_MUTED + (255,))
            sc.layers.append(m.MotionLayer(m.pil_to_bgra(im), SX, SY + 16 + idx * 210, delay=0.14 + idx * 0.24, dur=0.46, anim="slide_left", slide_dist=60, focus_slot=idx, glow_rgb=col, pointer_anchor=(0.86, 0.52), border_radius=24))
        return sc

    if visual_key == "outro_checklist_all5":
        sc = m.MotionScene(EMERALD, focus_step_sec=2.6)
        sc.layers.extend(
            m.make_header_layers(
                "📋 PAUSE & SCREENSHOT  •  FULL 5-POINT CHECKLIST",
                EMERALD,
                "🎯 Checklist ទាំង 5 ធ្វើឲ្យ App ដើរ Smooth 60 FPS!",
                "Screenshot this cheat sheet before your next production release!",
            )
        )
        items = [
            ("🔁", "01", "const / React.memo / @Immutable", "Stop full-screen rebuild storms", CYAN),
            ("📜", "02", "ListView.builder / FlashList / LazyColumn", "Virtualize long lists cleanly", VIOLET),
            ("🖼️", "03", "WebP (?w=400) + memCacheWidth / expo-image", "Cut image RAM by 95%+", AMBER),
            ("🧵", "04", "Isolate.run() / Worklets / Dispatchers.Default", "Never block the Main UI thread", ROSE),
            ("🧹", "05", "dispose() Leaks + Test Profile/Release Mode", "Verify real FPS on $100 Android", EMERALD),
        ]
        for idx, (emo, num, title, sub, col) in enumerate(items):
            im, d = m.make_card(SAFE_W, 112, col, radius=18, border_w=2)
            m.draw_box(d, (18, 22, 120, 90), 14, (col[0], col[1], col[2], 45), col + (255,), 2)
            m.paste_emoji(im, emo, 48, 56, 28)
            d.text((76, 40), num, font=m.load_font(24, mono=True, bold=True), fill=col + (255,))
            d.text((146, 20), title, font=m.load_font(27, mono=True, bold=True), fill=TEXT_WHITE + (255,))
            d.text((146, 64), sub, font=m.load_font(21), fill=TEXT_MUTED + (255,))
            sc.layers.append(m.MotionLayer(m.pil_to_bgra(im), SX, SY + 8 + idx * 128, delay=0.12 + idx * 0.16, dur=0.44, anim="slide_left", slide_dist=56, focus_slot=idx, glow_rgb=col, pointer_anchor=(0.86, 0.50), border_radius=18))
        return sc

    if visual_key == "outro_like_share":
        sc = m.MotionScene(EMERALD, focus_step_sec=1.9)
        frame, _ = m.make_card(1480, 680, EMERALD, fill=(14, 34, 38, 240), radius=34, border_w=3)
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(frame), (W - 1480) // 2, 180, delay=0.0, dur=0.40, anim="fade", border_radius=34))
        t1 = m.render_khmer_png("⚡ ជួយឲ្យ App អ្នកដើរ Smooth 60 FPS មែនទេ?", 54, 1360, "F8FAFC", "center", 1, "Battambang-Black")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t1), (W - t1.width) // 2, 248, delay=0.10, dur=0.72, anim="typewriter", caret_color_bgr=(153, 211, 52)))
        t2 = m.render_khmer_png("កុំភ្លេចចុច Like & Share ទៅមិត្តភក្តិ Dev យើងផង!", 42, 1340, "FDE047", "center", 1, "Battambang-Bold")
        sc.layers.append(m.MotionLayer(m.pil_to_bgra(t2), (W - t2.width) // 2, 388, delay=0.42, dur=0.68, anim="typewriter", caret_color_bgr=(36, 191, 251)))
        btns = [("👍", "LIKE", CYAN), ("🔄", "SHARE TO DEV", EMERALD), ("🔔", "SUBSCRIBE", ROSE)]
        bw, gap = 370, 34
        bx0 = (W - (3 * bw + 2 * gap)) // 2
        for idx, (emo, lbl, col) in enumerate(btns):
            bm, bd = m.make_card(bw, 118, col, fill=(col[0], col[1], col[2], 45), radius=26, border_w=3)
            m.paste_emoji(bm, emo, 68, 59, 46)
            bd.text((112, 40), lbl, font=m.load_font(32, bold=True), fill=TEXT_WHITE + (255,))
            sc.layers.append(m.MotionLayer(m.pil_to_bgra(bm), bx0 + idx * (bw + gap), 584, delay=0.35 + idx * 0.16, dur=0.46, anim="pop_spring", float_amp=5.0, float_phase=idx * 0.9, focus_slot=idx, glow_rgb=col, pointer_anchor=(0.62, 0.54), border_radius=26))
        return sc

    # Default: outro_cta
    sc = m.MotionScene(CYAN, focus_step_sec=3.4)
    sc.layers.extend(
        m.make_header_layers(
            "💬 THANKS FOR WATCHING  •  HAPPY 60 FPS CODING!",
            CYAN,
            "🚀 Comment ប្រាប់ពួកយើងខាងក្រោម!",
            "Which performance bug hit your app hardest? Vote for the next video!",
        )
    )
    sc.layers.append(m.make_floating_logo_layer("flutter", SAFE_X1 - 310, SAFE_Y0 + 16, 64, 0.14, False, 0.0))
    sc.layers.append(m.make_floating_logo_layer("react", SAFE_X1 - 232, SAFE_Y0 + 14, 68, 0.22, True, 0.8))
    sc.layers.append(m.make_floating_logo_layer("android", SAFE_X1 - 152, SAFE_Y0 + 16, 64, 0.30, False, 1.6))
    sc.layers.append(m.make_floating_logo_layer("swift", SAFE_X1 - 74, SAFE_Y0 + 16, 64, 0.38, False, 2.4))

    cta, d = m.make_card(940, 624, CYAN)
    cta.alpha_composite(m.render_khmer_png("🔥 ធ្លាប់ជួប Bug មួយណាខ្លាំងជាងគេ?", 38, 860, "FBBF24", "left"), (18, 22))
    d.text((40, 124), "Rebuilds  •  Heavy Lists  •  5MB Images  •  Memory Leak", font=m.load_font(25, bold=True), fill=CYAN + (255,))
    cta.alpha_composite(m.render_khmer_png("🎯 វីដេអូក្រោយចង់មើលប្រធានបទមួយណា?", 34, 860, "F8FAFC", "left"), (18, 204))
    m.draw_box(d, (32, 314, 906, 422), 18, (16, 40, 42, 255), EMERALD + (235,), 2)
    cta.alpha_composite(m.render_khmer_png("💳 1. តភ្ជាប់ KHQR Payment Deep Link ក្នុង Mobile App", 29, 840, "A7F3D0", "left"), (42, 322))
    m.draw_box(d, (32, 448, 906, 556), 18, (36, 22, 44, 255), VIOLET + (235,), 2)
    cta.alpha_composite(m.render_khmer_png("💼 2. កំហុស 5 យ៉ាងធ្វើឲ្យ Junior Dev ធ្លាក់ Interview", 29, 840, "DDD6FE", "left"), (42, 456))
    sc.layers.append(m.MotionLayer(m.pil_to_bgra(cta), SX, SY + 16, delay=0.16, dur=0.50, anim="slide_left", slide_dist=54, focus_slot=0, glow_rgb=CYAN, pointer_anchor=(0.68, 0.58)))

    end_r, d = m.make_card(610, 624, (100, 116, 139), fill=(15, 23, 42, 225))
    m.draw_box(d, (34, 34, 576, 366), 22, (19, 28, 49, 255), (148, 163, 184, 170), 2)
    d.text((166, 174), "NEXT VIDEO CARD", font=m.load_font(28, mono=True, bold=True), fill=TEXT_MUTED + (255,))
    d.text((178, 218), "(YouTube End-Screen)", font=m.load_font(20), fill=(100, 116, 139, 255))
    d.ellipse((215, 402, 395, 582), fill=(56, 16, 34, 255), outline=ROSE + (255,), width=4)
    m.paste_emoji(end_r, "🔔", 305, 464, 36)
    d.text((232, 502), "SUBSCRIBE", font=m.load_font(25, bold=True), fill=TEXT_WHITE + (255,))
    sc.layers.append(m.MotionLayer(m.pil_to_bgra(end_r), SAFE_X1 - 610, SY + 16, delay=0.34, dur=0.50, anim="pop_spring", float_amp=4.0, focus_slot=1, glow_rgb=ROSE, pointer_anchor=(0.52, 0.78)))
    return sc

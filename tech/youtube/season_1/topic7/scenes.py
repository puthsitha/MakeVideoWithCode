"""
YouTube Topic 7 — 12 Authentic Dry-Erase Whiteboard Scenes (100% Voice-Synced!)
Skill: https://github.com/Matteoikarieth96/whiteboard-video-skill
Topic: Stop Building Todo Apps — Build This 1 Portfolio App ("LuyKnhom") to Get Hired!
"""

from __future__ import annotations

import math
from typing import List, Tuple

from PIL import Image, ImageDraw

from engine_whiteboard import (
    CARD_WHITE,
    MARKER_BLACK,
    MARKER_BLUE,
    MARKER_BLUE_HL,
    MARKER_GRAY,
    MARKER_GREEN,
    MARKER_GREEN_HL,
    MARKER_ORANGE,
    MARKER_ORANGE_HL,
    MARKER_PURPLE,
    MARKER_PURPLE_HL,
    MARKER_RED,
    MARKER_RED_HL,
    MARKER_YELLOW_HL,
    MotionLayer,
    SketchArrow,
    WhiteboardScene,
    draw_sketch_card,
    load_font,
    make_floating_logo,
    make_sketch_phone,
    make_wb_header,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _marker_pill(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg_rgb: Tuple[int, int, int],
    txt_rgb: Tuple[int, int, int] = (255, 255, 255),
    font_size: int = 18,
    h: int = 36,
) -> int:
    f = load_font(font_size, bold=True)
    tw = int(d.textlength(text, font=f)) + 26
    d.rounded_rectangle((x, y, x + tw, y + h), radius=10, fill=bg_rgb + (255,))
    d.text((x + 13, y + (h - font_size) // 2 - 2), text, font=f, fill=txt_rgb + (255,))
    return tw


def _make_wb_row(
    idx_str: str,
    tag_en: str,
    khmer_text: str,
    y: int,
    marker_col: Tuple[int, int, int],
    hl_col: Tuple[int, int, int],
    focus_slot: int,
    delay: float = 0.12,
) -> MotionLayer:
    row, dr = draw_sketch_card(1560, 112, marker_col=marker_col, fill=hl_col, radius=18, seed=100 + focus_slot * 7, shadow_offset=6)
    dr.rounded_rectangle((18, 18, 94, 94), radius=14, fill=marker_col + (255,))
    dr.text((35, 37), idx_str, font=load_font(30, bold=True), fill=(255, 255, 255, 255))
    _marker_pill(dr, 114, 38, tag_en, marker_col, (255, 255, 255), 18, 36)
    km = render_khmer_png(khmer_text, font_size=26, max_width=1070, hex_color="18181B", align="left")
    row.alpha_composite(km, (434, max(8, (112 - km.height) // 2)))
    return MotionLayer(
        pil_to_bgra(row), 180, y, delay=delay, dur=0.40,
        anim="sketch_reveal", focus_slot=focus_slot, glow_rgb=marker_col,
        border_radius=18, content_pad_br=6, pointer_anchor=(0.86, 0.56),
    )


def build_topic7_scene(visual_key: str) -> WhiteboardScene:
    # =========================================================================
    # 01. hook_todo_graveyard — Slot 0: 50 Identical Todo Apps | Slot 1: 1 Real App Wins!
    # =========================================================================
    if visual_key == "hook_todo_graveyard":
        layers = make_wb_header(
            "✏️ WHITEBOARD REALITY • JUNIOR CV AUDIT",
            MARKER_RED,
            "Todo App, Weather App, Calculator — និស្សិត 50 នាក់ដាក់ដូចគ្នា!",
            "Why copy-paste tutorial projects get ignored by Phnom Penh recruiters",
        )
        # Slot 0: Sketched Todo App Graveyard Card with bold red marker cross-outs!
        c0, d0 = draw_sketch_card(740, 560, marker_col=MARKER_RED, fill=MARKER_RED_HL, radius=24, seed=11)
        _marker_pill(d0, 28, 24, "GENERIC JUNIOR GITHUB", MARKER_RED)
        paste_emoji(c0, "🥱", 674, 46, size=44)
        clones = [
            ("1. Todo List App", "Followed 20-min YouTube tutorial"),
            ("2. Weather API App", "1 screen, hardcoded city name"),
            ("3. Simple Calculator", "Zero state, zero offline DB"),
        ]
        cy = 96
        for title, sub in clones:
            d0.rounded_rectangle((28, cy, 712, cy + 92), radius=16, fill=CARD_WHITE + (255,), outline=MARKER_RED + (255,), width=3)
            d0.text((48, cy + 14), title, font=load_font(23, bold=True), fill=MARKER_BLACK + (255,))
            d0.text((48, cy + 50), sub, font=load_font(18, mono=True), fill=MARKER_GRAY + (255,))
            # Hand-drawn red strikethrough across each clone!
            d0.line((40, cy + 28, 360, cy + 24), fill=MARKER_RED + (220,), width=5)
            cy += 110
        km0 = render_khmer_png("HR ឃើញ 50 CV មានតែ 3 App នេះដូចគ្នាបេះបិទ!", font_size=26, max_width=680, hex_color="DC2626", align="center")
        c0.alpha_composite(km0, ((740 - km0.width) // 2, 444))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.45, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_RED, border_radius=24, content_pad_br=6))

        # Slot 1: 1 Real Production Local App Wins!
        c1, d1 = draw_sketch_card(740, 560, marker_col=MARKER_GREEN, fill=MARKER_GREEN_HL, radius=24, seed=12)
        _marker_pill(d1, 28, 24, "THE 1-PROJECT FORMULA", MARKER_GREEN)
        paste_emoji(c1, "🎯", 674, 46, size=44)
        d1.rounded_rectangle((28, 96, 712, 344), radius=18, fill=CARD_WHITE + (255,), outline=MARKER_GREEN + (255,), width=3)
        d1.text((126, 128), "1 REAL LOCAL APP", font=load_font(44, bold=True), fill=MARKER_GREEN + (255,))
        d1.text((294, 192), "BEATS", font=load_font(28, bold=True), fill=MARKER_ORANGE + (255,))
        d1.text((130, 240), "10 TODO APPS!", font=load_font(44, bold=True), fill=MARKER_BLACK + (255,))
        km1 = render_khmer_png(
            "សង់ App ពេញលេញតែ ១ ដែលដោះស្រាយបញ្ហាពិតនៅខ្មែរ\nមាន Offline Sync + Tests + APK Link → HR ហៅភ្លាម!",
            font_size=26, max_width=680, hex_color="18181B", align="center",
        )
        c1.alpha_composite(km1, ((740 - km1.width) // 2, 386))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.45, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_GREEN, border_radius=24, content_pad_br=6))

        arrows = [SketchArrow((926, 560), (994, 560), -30, "UPGRADE", MARKER_GREEN, trigger_slot=1)]
        return WhiteboardScene(accent_rgb=MARKER_RED, layers=layers, arrows=arrows)

    # =========================================================================
    # 02. hook_title_whiteboard — Whiteboard Blueprint Cover + 4 Mobile Stacks!
    # =========================================================================
    if visual_key == "hook_title_whiteboard":
        layers: List[MotionLayer] = []
        # Slot 0: Big Whiteboard Sketch Title Card
        cov, dc = draw_sketch_card(1560, 500, marker_col=MARKER_BLUE, fill=CARD_WHITE, radius=28, seed=21, shadow_offset=7)
        _marker_pill(dc, 535, 28, "WHITEBOARD BLUEPRINT  •  CAREER GUIDE", MARKER_BLUE, (255, 255, 255), 19, 40)
        km1 = render_khmer_png("ឈប់ធ្វើ Todo App ទៀត!", font_size=64, max_width=1440, hex_color="DC2626", align="center", font_name="Battambang-Bold")
        cov.alpha_composite(km1, ((1560 - km1.width) // 2, 102))
        km2 = render_khmer_png("ធ្វើ Portfolio Project ១ នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!", font_size=42, max_width=1460, hex_color="18181B", align="center", font_name="Battambang-Bold")
        cov.alpha_composite(km2, ((1560 - km2.width) // 2, 224))
        # Hand-sketched yellow highlighter stripe under key features
        dc.rounded_rectangle((240, 338, 1320, 412), radius=16, fill=MARKER_YELLOW_HL + (255,), outline=MARKER_ORANGE + (255,), width=3)
        dc.text((284, 362), "Offline-First  •  USD/KHR  •  Biometrics  •  OCR  •  Unit Tests  •  APK", font=load_font(26, bold=True), fill=MARKER_BLACK + (255,))
        layers.append(MotionLayer(pil_to_bgra(cov), 180, 128, delay=0.06, dur=0.48, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_BLUE, border_radius=28, content_pad_br=7, pointer_anchor=(0.82, 0.72)))

        # Slot 1: 4 Mobile Stacks Banner + Animated Official Transparent Logos
        st, ds = draw_sketch_card(1560, 230, marker_col=MARKER_GREEN, fill=MARKER_GREEN_HL, radius=24, seed=22, shadow_offset=7)
        km_st = render_khmer_png("យកប្លង់នេះទៅសរសេរបានគ្រប់ Stack — ជ្រើសរើសភាសាដែលអ្នកកំពុងរៀន!", font_size=29, max_width=1460, hex_color="18181B", align="center")
        st.alpha_composite(km_st, ((1560 - km_st.width) // 2, 20))
        stacks = [("Flutter / Dart", 110, MARKER_BLUE), ("React Native", 480, MARKER_PURPLE), ("iOS SwiftUI", 850, MARKER_ORANGE), ("Android Kotlin", 1220, MARKER_GREEN)]
        for lbl, sx, col in stacks:
            ds.rounded_rectangle((sx, 106, sx + 310, 190), radius=16, fill=CARD_WHITE + (255,), outline=col + (255,), width=3)
            ds.text((sx + 84, 135), lbl, font=load_font(22, bold=True), fill=col + (255,))
        layers.append(MotionLayer(pil_to_bgra(st), 180, 686, delay=0.22, dur=0.45, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_GREEN, border_radius=24, content_pad_br=7, pointer_anchor=(0.50, 0.64)))

        layers.append(make_floating_logo("flutter", 296, 804, size=46, delay=0.35, phase=0.0))
        layers.append(make_floating_logo("react", 674, 804, size=46, delay=0.42, spin=True, phase=0.8))
        layers.append(make_floating_logo("swift", 1054, 804, size=46, delay=0.49, phase=1.6))
        layers.append(make_floating_logo("android", 1428, 804, size=46, delay=0.56, phase=2.4))
        return WhiteboardScene(accent_rgb=MARKER_BLUE, layers=layers)

    # =========================================================================
    # 03. idea_khmer_receipt_app — The 1 Killer App ("LuyKnhom") + 3 Reasons!
    # =========================================================================
    if visual_key == "idea_khmer_receipt_app":
        layers = make_wb_header(
            "💡 THE 1 KILLER PORTFOLIO APP • CAMBODIA",
            MARKER_BLUE,
            "គំរូ App កំពូល៖ «លុយខ្ញុំ» — Offline Khmer Expense & Receipt Tracker!",
            "A local-flavored fintech-grade portfolio app that hiring managers instantly understand",
        )
        # Left Sketched App Phone Wireframe (Static reference anchor on board)
        ph, dp, (ix0, iy0, ix1, iy1) = make_sketch_phone(390, 586, accent=MARKER_BLUE, status_label="LuyKnhom")
        dp.rounded_rectangle((ix0 + 14, iy0 + 16, ix1 - 14, iy0 + 150), radius=16, fill=MARKER_BLUE_HL + (255,), outline=MARKER_BLUE + (255,), width=3)
        dp.text((34, iy0 + 30), "This Month Spent:", font=load_font(18, bold=True), fill=MARKER_GRAY + (255,))
        dp.text((34, iy0 + 60), "$184.50 USD", font=load_font(32, bold=True), fill=MARKER_BLUE + (255,))
        dp.text((34, iy0 + 104), "~ 756,450 KHR (4,100)", font=load_font(18, mono=True), fill=MARKER_GREEN + (255,))
        # Sample Khmer expense items sketched inside phone
        txns = [("Brown Coffee", "-$3.25", "Synced"), ("Grab TukTuk", "-6,000r", "Pending"), ("Lucky Mart OCR", "-$14.80", "Synced")]
        ty = iy0 + 174
        for name, amt, st in txns:
            dp.rounded_rectangle((ix0 + 14, ty, ix1 - 14, ty + 70), radius=12, fill=CARD_WHITE + (255,), outline=MARKER_BLACK + (255,), width=2)
            dp.text((32, ty + 12), name, font=load_font(19, bold=True), fill=MARKER_BLACK + (255,))
            dp.text((32, ty + 40), st, font=load_font(15, mono=True), fill=(MARKER_GREEN if st == "Synced" else MARKER_ORANGE) + (255,))
            dp.text((246, ty + 20), amt, font=load_font(20, bold=True), fill=MARKER_RED + (255,))
            ty += 84
        dp.rounded_rectangle((ix0 + 42, iy1 - 68, ix1 - 42, iy1 - 14), radius=24, fill=MARKER_BLUE + (255,))
        dp.text((92, iy1 - 52), "+ Scan Receipt", font=load_font(20, bold=True), fill=(255, 255, 255, 255))
        layers.append(MotionLayer(pil_to_bgra(ph), 190, 314, delay=0.10, dur=0.45, anim="sketch_reveal", content_pad_br=7))

        # Right 3 Voice-Synced Reason Cards (Slot 0 -> 1 -> 2!)
        reasons = [
            ("01 • LOCAL CAMBODIA FLAVOR", "មនុស្សនៅខ្មែរប្រើលុយដុល្លារ ($) លាយរៀល (៛) និងស្កេន KHQR រាល់ថ្ងៃ — HR ឃើញភ្លាមយល់ភ្លាម!", MARKER_BLUE, MARKER_BLUE_HL, 318, 0),
            ("02 • LOOKS LIKE REAL FINTECH", "មើលទៅដូចកម្មវិធី Fintech ពិតៗលើ App Store — មិនមែនដូច Tutorial កិច្ចការសាលាឡើយ!", MARKER_ORANGE, MARKER_ORANGE_HL, 520, 1),
            ("03 • PROVES 5 SENIOR SKILLS", "Repo តែ ១ បង្ហាញទាំង Offline Sync, Biometrics, Camera OCR, Clean Arch & Unit Tests!", MARKER_GREEN, MARKER_GREEN_HL, 722, 2),
        ]
        for tag, km_txt, col, hl, cy, slot in reasons:
            c, dc = draw_sketch_card(1080, 178, marker_col=col, fill=hl, radius=20, seed=30 + slot)
            _marker_pill(dc, 24, 20, tag, col)
            km = render_khmer_png(km_txt, font_size=25, max_width=1020, hex_color="18181B", align="left")
            c.alpha_composite(km, (22, 72))
            layers.append(MotionLayer(pil_to_bgra(c), 650, cy, delay=0.18 + slot * 0.12, dur=0.42, anim="sketch_reveal", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=6))
        return WhiteboardScene(accent_rgb=MARKER_BLUE, layers=layers)

    # =========================================================================
    # 04. pillar1_auth_biometric — Feature #1: Biometrics + Dual Currency USD/KHR
    # =========================================================================
    if visual_key == "pillar1_auth_biometric":
        layers = make_wb_header(
            "🔐 FEATURE #1 • SECURITY & LOCAL UX",
            MARKER_PURPLE,
            "Biometric App Lock + គណនាលុយ USD ⇄ KHR & អក្សរខ្មែរស្អាត!",
            "Banking-grade polish that immediately signals production readiness",
        )
        # Slot 0: Biometric & Secure Storage Card
        c0, d0 = draw_sketch_card(740, 560, marker_col=MARKER_PURPLE, fill=MARKER_PURPLE_HL, radius=24, seed=41)
        _marker_pill(d0, 28, 24, "1A • AUTH & BIOMETRICS", MARKER_PURPLE)
        paste_emoji(c0, "🛡️", 674, 46, size=44)
        d0.rounded_rectangle((28, 96, 712, 316), radius=16, fill=CARD_WHITE + (255,), outline=MARKER_PURPLE + (255,), width=3)
        f_m = load_font(20, mono=True, bold=True)
        for i, ln in enumerate([
            "• FaceID / Fingerprint App Lock",
            "• Flutter: local_auth + flutter_secure_storage",
            "• RN: expo-local-authentication + SecureStore",
            "• Native: Keychain (iOS) / Keystore (Android)",
        ]):
            d0.text((46, 120 + i * 44), ln, font=f_m, fill=MARKER_BLACK + (255,))
        km0 = render_khmer_png(
            "ទុក Token ក្នុង Secure Storage + ចាក់សោ App ដោយម្រាមដៃ\nនេះជាចំណុចដែលធនាគារ និង Fintech ស្រឡាញ់ខ្លាំងណាស់!",
            font_size=26, max_width=680, hex_color="18181B", align="left",
        )
        c0.alpha_composite(km0, (28, 354))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.44, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_PURPLE, border_radius=24, content_pad_br=6))

        # Slot 1: Dual Currency + Khmer Digits Card
        c1, d1 = draw_sketch_card(740, 560, marker_col=MARKER_GREEN, fill=MARKER_GREEN_HL, radius=24, seed=42)
        _marker_pill(d1, 28, 24, "1B • DUAL CURRENCY (USD <-> KHR)", MARKER_GREEN)
        paste_emoji(c1, "💱", 674, 46, size=44)
        d1.rounded_rectangle((28, 96, 712, 316), radius=16, fill=CARD_WHITE + (255,), outline=MARKER_GREEN + (255,), width=3)
        d1.text((54, 122), "Input:   $5.00  <==>  20,500 KHR", font=load_font(24, mono=True, bold=True), fill=MARKER_GREEN + (255,))
        d1.text((54, 176), "Rate:    1 USD = 4,100 KHR (Editable)", font=load_font(20, mono=True), fill=MARKER_GRAY + (255,))
        d1.text((54, 224), "Digits:  Auto-convert Khmer 0-9 -> ASCII!", font=load_font(20, mono=True, bold=True), fill=MARKER_BLUE + (255,))
        km1 = render_khmer_png(
            "គាំទ្រលុយពីររូបិយប័ណ្ណ USD ⇄ KHR + អក្សរខ្មែរស្អាត\nបង្ហាញថាអ្នកយល់ច្បាស់ពីអ្នកប្រើប្រាស់ពិតនៅកម្ពុជា!",
            font_size=26, max_width=680, hex_color="18181B", align="left",
        )
        c1.alpha_composite(km1, (28, 354))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.44, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_GREEN, border_radius=24, content_pad_br=6))
        return WhiteboardScene(accent_rgb=MARKER_PURPLE, layers=layers)

    # =========================================================================
    # 05. pillar2_offline_sync — Feature #2: Offline-First + Sketched Whiteboard Arrows!
    # =========================================================================
    if visual_key == "pillar2_offline_sync":
        layers = make_wb_header(
            "📡 FEATURE #2 • OFFLINE-FIRST & AUTO SYNC",
            MARKER_BLUE,
            "ដាច់ 4G ក៏នៅប្រើបាន — Save Local DB ភ្លាម មានសេវា Auto-Sync!",
            "The #1 technical differentiator that proves Senior-level mobile engineering",
        )
        nodes = [
            (180, "💾", "1. Local DB (0ms)", "OFFLINE READY", MARKER_BLUE, MARKER_BLUE_HL,
             "រក្សាទុកភ្លាមៗក្នុង Local DB\nទោះគ្មានអ៊ីនធឺណិតក៏ប្រើបាន!",
             ["SQLite / Drift / Hive", "Room (Android)", "SwiftData (iOS)"], 0),
            (740, "⚡", "2. Optimistic UI", "PENDING TAG", MARKER_ORANGE, MARKER_ORANGE_HL,
             "ដាក់ syncStatus = PENDING\nបង្ហាញលើអេក្រង់ភ្លាមៗ!",
             ["Zero loading freeze!", "Queue failed retries", "Clean badge indicator"], 1),
            (1300, "☁️", "3. Auto Cloud Sync", "SUPABASE / API", MARKER_GREEN, MARKER_GREEN_HL,
             "ពេលមាន 4G វិញភ្លាម\nបញ្ជូនទៅ Cloud ស្វ័យប្រវត្តិ!",
             ["Connectivity listener", "Batch upsert + UUID", "Mark status = SYNCED"], 2),
        ]
        for cx, em, title, tag, col, hl, km_txt, bullets, slot in nodes:
            c, dc = draw_sketch_card(440, 526, marker_col=col, fill=hl, radius=22, seed=50 + slot)
            paste_emoji(c, em, 46, 44, size=36)
            dc.text((78, 28), title, font=load_font(23, bold=True), fill=col + (255,))
            _marker_pill(dc, 24, 78, tag, col, (255, 255, 255), 16, 32)
            km = render_khmer_png(km_txt, font_size=24, max_width=396, hex_color="18181B", align="left")
            c.alpha_composite(km, (20, 124))
            by = 294
            fm = load_font(19, mono=True, bold=True)
            for b in bullets:
                dc.rounded_rectangle((22, by, 418, by + 54), radius=12, fill=CARD_WHITE + (255,), outline=col + (255,), width=2)
                dc.text((38, by + 15), b, font=fm, fill=MARKER_BLACK + (255,))
                by += 70
            layers.append(MotionLayer(pil_to_bgra(c), cx, 336, delay=0.14 + slot * 0.12, dur=0.42, anim="sketch_reveal", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=6))

        arrows = [
            SketchArrow((626, 560), (734, 560), -42, "0ms Save", MARKER_BLUE, trigger_slot=1),
            SketchArrow((1186, 560), (1294, 560), -42, "4G Back!", MARKER_GREEN, trigger_slot=2),
        ]
        return WhiteboardScene(accent_rgb=MARKER_BLUE, layers=layers, arrows=arrows)

    # =========================================================================
    # 06. pillar3_camera_ocr — Feature #3: Camera Receipt OCR + Analytics Charts
    # =========================================================================
    if visual_key == "pillar3_camera_ocr":
        layers = make_wb_header(
            "📸 FEATURE #3 • RECEIPT OCR & CHARTS",
            MARKER_ORANGE,
            "ថតរូបវិក្កយបត្រ + ML Kit OCR អានលេខ & ក្រាហ្វិកសង្ខេបចំណាយ!",
            "Hands-on native device APIs + rich visual UI that looks stunning in a demo GIF",
        )
        # Slot 0: Camera Receipt OCR Pipeline
        c0, d0 = draw_sketch_card(740, 560, marker_col=MARKER_ORANGE, fill=MARKER_ORANGE_HL, radius=24, seed=61)
        _marker_pill(d0, 28, 24, "3A • ON-DEVICE RECEIPT OCR", MARKER_ORANGE)
        paste_emoji(c0, "🧾", 674, 46, size=44)
        # Sketched mini receipt + extracted regex total box
        d0.rounded_rectangle((28, 96, 340, 344), radius=14, fill=CARD_WHITE + (255,), outline=MARKER_BLACK + (255,), width=3)
        fm = load_font(18, mono=True)
        for i, ln in enumerate(["BROWN COFFEE", "Iced Latte   $3.25", "Croissant    $2.50", "------------------", "TOTAL:       $5.75"]):
            d0.text((48, 120 + i * 38), ln, font=fm, fill=(MARKER_ORANGE if i == 4 else MARKER_BLACK) + (255,))
        d0.rounded_rectangle((380, 146, 712, 294), radius=16, fill=MARKER_YELLOW_HL + (255,), outline=MARKER_ORANGE + (255,), width=3)
        d0.text((402, 168), "ML Kit Text Recog", font=load_font(20, bold=True), fill=MARKER_ORANGE + (255,))
        d0.text((402, 206), "-> Auto-filled: $5.75", font=load_font(20, mono=True, bold=True), fill=MARKER_GREEN + (255,))
        d0.text((402, 244), "-> Image < 200KB", font=load_font(19, mono=True), fill=MARKER_GRAY + (255,))
        km0 = render_khmer_png(
            "ថតរូបវិក្កយបត្រ → Compress រូប → ML Kit OCR ទាញលេខសរុប!\nធ្វើលើទូរស័ព្ទផ្ទាល់ ហ្វ្រី 100% មិនអស់ថ្លៃ AI API!",
            font_size=24, max_width=680, hex_color="18181B", align="left",
        )
        c0.alpha_composite(km0, (28, 376))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.44, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_ORANGE, border_radius=24, content_pad_br=6))

        # Slot 1: Sketched Monthly Analytics Bar Chart + Dark Mode!
        c1, d1 = draw_sketch_card(740, 560, marker_col=MARKER_BLUE, fill=MARKER_BLUE_HL, radius=24, seed=62)
        _marker_pill(d1, 28, 24, "3B • ANALYTICS CHART & DARK MODE", MARKER_BLUE)
        paste_emoji(c1, "📊", 674, 46, size=44)
        # Hand-sketched Bar Chart on Whiteboard!
        d1.rounded_rectangle((28, 96, 712, 344), radius=16, fill=CARD_WHITE + (255,), outline=MARKER_BLUE + (255,), width=3)
        bars = [("Food", 160, MARKER_ORANGE), ("Coffee", 110, MARKER_PURPLE), ("Grab", 82, MARKER_GREEN), ("Bills", 132, MARKER_BLUE)]
        bx = 96
        for lbl, bh, col in bars:
            d1.rounded_rectangle((bx, 300 - bh, bx + 92, 300), radius=10, fill=col + (255,), outline=MARKER_BLACK + (255,), width=3)
            d1.text((bx + 14, 308), lbl, font=load_font(19, bold=True), fill=MARKER_BLACK + (255,))
            bx += 146
        km1 = render_khmer_png(
            "ក្រាហ្វិកសង្ខេបចំណាយតាមប្រភេទ + ប្តូរ Dark / Light Mode\nធ្វើឲ្យ Screenshot លើ GitHub មើលទៅឡូយខ្លាំង!",
            font_size=25, max_width=680, hex_color="18181B", align="left",
        )
        c1.alpha_composite(km1, (28, 376))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.44, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_BLUE, border_radius=24, content_pad_br=6))
        return WhiteboardScene(accent_rgb=MARKER_ORANGE, layers=layers)

    # =========================================================================
    # 07. pillar4_clean_arch — Feature #4: Clean 3-Layer Whiteboard Architecture!
    # =========================================================================
    if visual_key == "pillar4_clean_arch":
        layers = make_wb_header(
            "🧱 FEATURE #4 • CLEAN 3-LAYER ARCHITECTURE",
            MARKER_PURPLE,
            "រចនាសម្ព័ន្ធកូដ 3 ស្រទាប់ស្អាតៗ + Unit Tests 5 ករណី!",
            "Simple, pragmatic, testable architecture every Senior Reviewer loves to see",
        )
        # 3 Horizontal Stacked Whiteboard Architecture Layers (Slot 0 -> 1 -> 2!)
        arch = [
            ("LAYER 1 • UI / PRESENTATION", "Widgets / Screens តូចៗ + Loading, Empty, Error Retry + Dark/Light Theme (Zero API Calls!)", MARKER_BLUE, MARKER_BLUE_HL, 316, 0),
            ("LAYER 2 • STATE / VIEWMODEL + 5 UNIT TESTS", "Riverpod / Bloc / Zustand / ViewModel — តេស្តគណនាលុយ USD⇄KHR & Offline Sync Queue!", MARKER_PURPLE, MARKER_PURPLE_HL, 524, 1),
            ("LAYER 3 • DATA REPOSITORY (LOCAL + CLOUD)", "Repository រួមបញ្ចូល Local SQLite/Drift + Remote API + Typed Models (ងាយ Mock 100%!)", MARKER_GREEN, MARKER_GREEN_HL, 732, 2),
        ]
        for tag, desc, col, hl, cy, slot in arch:
            c, dc = draw_sketch_card(1560, 174, marker_col=col, fill=hl, radius=22, seed=70 + slot)
            _marker_pill(dc, 28, 22, tag, col, (255, 255, 255), 19, 38)
            km = render_khmer_png(desc, font_size=26, max_width=1480, hex_color="18181B", align="left")
            c.alpha_composite(km, (26, 76))
            layers.append(MotionLayer(pil_to_bgra(c), 180, cy, delay=0.14 + slot * 0.12, dur=0.42, anim="sketch_reveal", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=6))

        arrows = [
            SketchArrow((960, 492), (960, 522), 0, "", MARKER_PURPLE, trigger_slot=1),
            SketchArrow((960, 700), (960, 730), 0, "", MARKER_GREEN, trigger_slot=2),
        ]
        return WhiteboardScene(accent_rgb=MARKER_PURPLE, layers=layers, arrows=arrows)

    # =========================================================================
    # 08. pillar5_github_showcase — Feature #5: Make HR Love Your Repo in 30s!
    # =========================================================================
    if visual_key == "pillar5_github_showcase":
        layers = make_wb_header(
            "⭐ FEATURE #5 • 30-SECOND GITHUB SHOWCASE",
            MARKER_GREEN,
            "របៀបរៀប GitHub ឲ្យ HR & Senior ពេញចិត្តក្នុង 30 វិនាទី!",
            "Great code nobody sees won't get you interviews — package your work like a pro",
        )
        cards = [
            (180, "🎬", "1. Demo GIF + Shots", "TOP OF README", MARKER_BLUE, MARKER_BLUE_HL,
             "ដាក់ Demo GIF 30 វិនាទី\nនិងរូប Screenshots នៅលើគេបង្អស់\nបើក Repo ភ្លាមឃើញភ្លាម!",
             ["Light + Dark Mode shots", "Offline Sync GIF demo", "Zero walls of text"], 0),
            (740, "📲", "2. Direct APK Link", "10-SEC INSTALL", MARKER_GREEN, MARKER_GREEN_HL,
             "ភ្ជាប់ Link ទាញយក Release APK\nឬ TestFlight លើ GitHub\nHR ដំឡើង Test បានភ្លាម!",
             ["GitHub Releases v1.0", "No clone/build needed", "Beats 90% of juniors!"], 1),
            (1300, "📐", "3. Arch & Decisions", "SENIOR SIGNAL", MARKER_PURPLE, MARKER_PURPLE_HL,
             "គូររូប Architecture ខ្លីមួយ\nនិងសរសេរពីបញ្ហាដែលអ្នកជួប\nព្រមទាំងវិធីដោះស្រាយ!",
             ["Mermaid / Whiteboard img", "Why Drift / Riverpod?", "Known trade-offs list"], 2),
        ]
        for cx, em, title, tag, col, hl, km_txt, bullets, slot in cards:
            c, dc = draw_sketch_card(440, 534, marker_col=col, fill=hl, radius=22, seed=80 + slot)
            paste_emoji(c, em, 46, 44, size=36)
            dc.text((78, 28), title, font=load_font(22, bold=True), fill=col + (255,))
            _marker_pill(dc, 24, 78, tag, col, (255, 255, 255), 16, 32)
            km = render_khmer_png(km_txt, font_size=23, max_width=396, hex_color="18181B", align="left")
            c.alpha_composite(km, (20, 122))
            by = 304
            fm = load_font(19, mono=True, bold=True)
            for b in bullets:
                dc.rounded_rectangle((22, by, 418, by + 52), radius=12, fill=CARD_WHITE + (255,), outline=col + (255,), width=2)
                dc.text((38, by + 14), b, font=fm, fill=MARKER_BLACK + (255,))
                by += 68
            layers.append(MotionLayer(pil_to_bgra(c), cx, 330, delay=0.14 + slot * 0.12, dur=0.42, anim="sketch_reveal", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=6))
        return WhiteboardScene(accent_rgb=MARKER_GREEN, layers=layers)

    # =========================================================================
    # 09. compare_rejected_vs_hired — Rejected Todo CV vs Hired Portfolio!
    # =========================================================================
    if visual_key == "compare_rejected_vs_hired":
        layers = make_wb_header(
            "⚖️ SIDE-BY-SIDE • REJECTED CV VS HIRED PORTFOLIO",
            MARKER_GREEN,
            "CV មាន 5 Todo Apps (ស្ងាត់ឈឹង) vs 1 Killer App (ហៅ Interview ភ្លាម!)",
            "What actually happens when a Tech Lead opens two junior GitHub links",
        )
        # Slot 0: Rejected CV
        c0, d0 = draw_sketch_card(740, 560, marker_col=MARKER_RED, fill=MARKER_RED_HL, radius=24, seed=91)
        _marker_pill(d0, 28, 24, "REJECTED JUNIOR CV", MARKER_RED)
        paste_emoji(c0, "❌", 674, 46, size=44)
        bullets_rej = [
            "• 5 GitHub Repos: Todo, Weather, Calculator, Quiz, Clock",
            "• គ្មាន Screenshots, គ្មាន Demo GIF, គ្មាន APK Link",
            "• Commit តែ 1 ដងឈ្មោះ «final project»",
            "• បិទ 4G ភ្លាម Crash + គ្មាន Unit Test សោះ!",
        ]
        by0 = 88
        for btxt in bullets_rej:
            kb = render_khmer_png(btxt, font_size=24, max_width=680, hex_color="18181B", align="left")
            c0.alpha_composite(kb, (28, by0))
            by0 += kb.height - 6
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.44, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_RED, border_radius=24, content_pad_br=6))

        # Slot 1: Hired Portfolio!
        c1, d1 = draw_sketch_card(740, 560, marker_col=MARKER_GREEN, fill=MARKER_GREEN_HL, radius=24, seed=92)
        _marker_pill(d1, 28, 24, "HIRED JUNIOR PORTFOLIO", MARKER_GREEN)
        paste_emoji(c1, "✅", 674, 46, size=44)
        bullets_hired = [
            "• 1 Complete App: «លុយខ្ញុំ» Offline Khmer Receipt Tracker",
            "• USD ⇄ KHR + Biometric Lock + ML Kit OCR + Charts",
            "• Clean 3-Layer Architecture + 5 Passing Unit Tests",
            "• Demo GIF + Direct APK Link → ហៅ Interview ភ្លាម!",
        ]
        by1 = 88
        for btxt in bullets_hired:
            kb = render_khmer_png(btxt, font_size=24, max_width=680, hex_color="18181B", align="left")
            c1.alpha_composite(kb, (28, by1))
            by1 += kb.height - 6
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.44, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_GREEN, border_radius=24, content_pad_br=6))
        return WhiteboardScene(accent_rgb=MARKER_GREEN, layers=layers)

    # =========================================================================
    # 10. roadmap_4_weeks — 4-Week Realistic Build Plan (Slot 0 -> 1 -> 2 -> 3!)
    # =========================================================================
    if visual_key == "roadmap_4_weeks":
        layers = make_wb_header(
            "🗓️ 4-WEEK ACTION PLAN • ZERO OVERWHELM",
            MARKER_BLUE,
            "ផែនការ 4 សប្តាហ៍ — សង់ Portfolio Project នេះឲ្យចប់ 100%!",
            "Just 1–2 focused hours per evening turns you into a top junior candidate in 30 days",
        )
        weeks = [
            (180, "WEEK 1", "Foundation", MARKER_BLUE, MARKER_BLUE_HL,
             "• UI Screens + Dark Mode\n• USD ⇄ KHR Currency\n• Local DB CRUD\n• Khmer Font Setup", 0),
            (576, "WEEK 2", "Offline & Auth", MARKER_PURPLE, MARKER_PURPLE_HL,
             "• Sync Queue (PENDING)\n• Supabase / Firebase\n• Biometric App Lock\n• Spending Charts", 1),
            (972, "WEEK 3", "OCR & Quality", MARKER_ORANGE, MARKER_ORANGE_HL,
             "• Camera Receipt Scan\n• ML Kit OCR Total\n• Loading/Empty/Error\n• 5 Unit Tests", 2),
            (1368, "WEEK 4", "Ship & Apply!", MARKER_GREEN, MARKER_GREEN_HL,
             "• Record 30s Demo GIF\n• Killer README.md\n• Build Release APK\n• Update CV & Apply!", 3),
        ]
        for wx, wk, title, col, hl, km_txt, slot in weeks:
            c, dc = draw_sketch_card(372, 536, marker_col=col, fill=hl, radius=22, seed=105 + slot)
            _marker_pill(dc, 22, 22, wk, col, (255, 255, 255), 18, 36)
            dc.text((24, 76), title, font=load_font(26, bold=True), fill=col + (255,))
            dc.line((22, 114, 348, 114), fill=col + (180,), width=3)
            km = render_khmer_png(km_txt, font_size=24, max_width=336, hex_color="18181B", align="left")
            c.alpha_composite(km, (18, 134))
            layers.append(MotionLayer(pil_to_bgra(c), wx, 330, delay=0.12 + slot * 0.10, dur=0.40, anim="sketch_reveal", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=6))

        arrows = [
            SketchArrow((554, 590), (574, 590), -20, "", MARKER_PURPLE, trigger_slot=1),
            SketchArrow((950, 590), (970, 590), -20, "", MARKER_ORANGE, trigger_slot=2),
            SketchArrow((1346, 590), (1366, 590), -20, "", MARKER_GREEN, trigger_slot=3),
        ]
        return WhiteboardScene(accent_rgb=MARKER_BLUE, layers=layers, arrows=arrows)

    # =========================================================================
    # 11. outro_5_portfolio_rules — 5-Point Whiteboard Checklist (1-to-1 Synced!)
    # =========================================================================
    if visual_key == "outro_5_portfolio_rules":
        layers = make_wb_header(
            "📸 PAUSE & SCREENSHOT • 5 PORTFOLIO RULES",
            MARKER_GREEN,
            "Checklist ទាំង ៥ មុនដាក់ Portfolio Project ចូល CV!",
            "Every single item syncs with narration — save this blueprint for your next build",
        )
        rows = [
            ("01", "Local Real Problem", "ឈប់ធ្វើ Todo App — សង់ App ដោះស្រាយបញ្ហាពិតនៅខ្មែរ (USD ⇄ KHR)", MARKER_BLUE, MARKER_BLUE_HL),
            ("02", "Offline-First Sync", "ប្រើ Local DB (SQLite/Drift/Room) + Background Auto Cloud Sync", MARKER_PURPLE, MARKER_PURPLE_HL),
            ("03", "Real Device UX", "ដាក់ Biometric Lock, Camera Receipt OCR, Charts & Dark Mode", MARKER_ORANGE, MARKER_ORANGE_HL),
            ("04", "Clean 3 Layers", "បំបែក UI → State → Repository + ភ្ជាប់ Unit Tests យ៉ាងតិច 5 ករណី", MARKER_RED, MARKER_RED_HL),
            ("05", "30-Sec README", "ដាក់ Demo GIF, Architecture Diagram & Direct APK / TestFlight Link", MARKER_GREEN, MARKER_GREEN_HL),
        ]
        for idx, (num, tag, desc, col, hl) in enumerate(rows):
            layers.append(_make_wb_row(num, tag, desc, 304 + idx * 130, col, hl, focus_slot=idx, delay=0.10 + idx * 0.08))
        return WhiteboardScene(accent_rgb=MARKER_GREEN, layers=layers)

    # =========================================================================
    # 12. outro_cta_vote — Whiteboard Outro & Next-Video Vote!
    # =========================================================================
    if visual_key == "outro_cta_vote":
        layers: List[MotionLayer] = []
        hero, dh = draw_sketch_card(1560, 294, marker_col=MARKER_BLUE, fill=MARKER_BLUE_HL, radius=26, seed=120, shadow_offset=7)
        _marker_pill(dh, 540, 24, "START BUILDING TODAY!  •  GOOD LUCK", MARKER_BLUE, (255, 255, 255), 19, 40)
        km_h = render_khmer_png("🙏 អរគុណសម្រាប់ការទស្សនា! កុំភ្លេច Like, Share & Subscribe!", font_size=42, max_width=1460, hex_color="18181B", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_h, ((1560 - km_h.width) // 2, 92))
        km_s = render_khmer_png("Comment បោះឆ្នោតខាងក្រោម — វីដេអូក្រោយចង់មើលប្រធានបទមួយណា?", font_size=28, max_width=1460, hex_color="DC2626", align="center")
        hero.alpha_composite(km_s, ((1560 - km_s.width) // 2, 188))
        layers.append(MotionLayer(pil_to_bgra(hero), 180, 124, delay=0.06, dur=0.44, anim="sketch_reveal", content_pad_br=7))

        # Slot 0: Vote 1 (Topic 8)
        v1, dv1 = draw_sketch_card(740, 326, marker_col=MARKER_ORANGE, fill=MARKER_ORANGE_HL, radius=24, seed=121)
        _marker_pill(dv1, 28, 24, "COMMENT: 1", MARKER_ORANGE, (255, 255, 255), 20, 42)
        paste_emoji(v1, "📲", 674, 48, size=46)
        km_v1 = render_khmer_png(
            "7 មូលហេតុដែល Google Play & App Store\nReject កម្មវិធីដំបូងរបស់អ្នក (វិធី Pass!)",
            font_size=30, max_width=680, hex_color="18181B", align="left",
        )
        v1.alpha_composite(km_v1, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v1), 180, 466, delay=0.20, dur=0.42, anim="sketch_reveal", focus_slot=0, glow_rgb=MARKER_ORANGE, border_radius=24, content_pad_br=6))

        # Slot 1: Vote 2 (Topic 9)
        v2, dv2 = draw_sketch_card(740, 326, marker_col=MARKER_PURPLE, fill=MARKER_PURPLE_HL, radius=24, seed=122)
        _marker_pill(dv2, 28, 24, "COMMENT: 2", MARKER_PURPLE, (255, 255, 255), 20, 42)
        paste_emoji(v2, "🧠", 674, 48, size=46)
        km_v2 = render_khmer_png(
            "ឈប់វង្វេង State Management!\nBloc vs Riverpod vs Zustand vs ViewModel",
            font_size=30, max_width=680, hex_color="18181B", align="left",
        )
        v2.alpha_composite(km_v2, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v2), 1000, 466, delay=0.32, dur=0.42, anim="sketch_reveal", focus_slot=1, glow_rgb=MARKER_PURPLE, border_radius=24, content_pad_br=6))

        for idx, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False), ("typescript", False)]):
            layers.append(make_floating_logo(nm, 340 + idx * 230, 862, size=58, delay=0.44 + idx * 0.06, spin=sp, phase=idx * 0.8))
        return WhiteboardScene(accent_rgb=MARKER_BLUE, layers=layers)

    raise ValueError(f"Unknown Topic 7 visual key: {visual_key}")

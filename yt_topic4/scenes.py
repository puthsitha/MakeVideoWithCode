"""
YouTube Topic 4 — 23 Hand-Inked `under-the-hood` Scenes for KHQR / Bank Payment Architecture.
Skill applied: Rajesh-Royal/under-the-hood
- Cream dot-grid paper (#FAF6EE), crisp ink cards with offset shadows
- Color-coded semantics: BLUE (Requests), ORANGE (KHQR/Responses), GREEN (HMAC/PAID), RED (Edge Cases), VIOLET (Deep Links)
- Live flying data packets traveling along curved Bezier arcs
- Official animated transparent logos, Battambang Khmer + Apple Emojis, live code typing, rounded active glow + pointer
- Strict invisible Safe Area X=[160..1760], Y=[96..984]
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from PIL import Image, ImageDraw

from engine_uth import (
    BLUE,
    BLUE_TINT,
    CARD_WHITE,
    GREEN,
    GREEN_TINT,
    INK,
    INK_MUTED,
    ORANGE,
    ORANGE_TINT,
    RED,
    RED_TINT,
    SAFE_W,
    SAFE_X0,
    SAFE_X1,
    SAFE_Y0,
    SAFE_Y1,
    VIOLET,
    VIOLET_TINT,
    AnimatedIDE,
    FlyingPacket,
    MotionLayer,
    UTHScene,
    draw_ink_card,
    draw_qr_pattern,
    load_font,
    make_code_card,
    make_floating_logo,
    make_header_layers,
    make_ink_phone,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _hex(rgb: Tuple[int, int, int]) -> str:
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def _draw_pill(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg_rgb: Tuple[int, int, int],
    txt_rgb: Tuple[int, int, int] = (255, 255, 255),
    font_size: int = 18,
    h: int = 34,
) -> int:
    f = load_font(font_size, bold=True)
    tw = int(d.textlength(text, font=f)) + 26
    d.rounded_rectangle((x, y, x + tw, y + h), radius=h // 2, fill=bg_rgb + (255,))
    d.text((x + 13, y + (h - font_size) // 2 - 2), text, font=f, fill=txt_rgb + (255,))
    return tw


def _make_arch_node(
    x: int,
    y: int,
    w: int,
    h: int,
    emoji: str,
    title_en: str,
    tag_text: str,
    khmer_desc: str,
    bullets_en: List[str],
    accent: Tuple[int, int, int],
    fill: Tuple[int, int, int] = CARD_WHITE,
    delay: float = 0.20,
    anim: str = "slide_up",
    focus_slot: int = 0,
    inner_logo: Optional[Tuple[str, int, int, int, str]] = None,
    phase: float = 0.0,
) -> MotionLayer:
    im, d = draw_ink_card(w, h, border_col=accent, fill=fill, radius=24, border_w=4, shadow_offset=7)
    # Top accent header ribbon
    d.rounded_rectangle((0, 0, w - 1, 56), radius=24, fill=accent + (255,))
    d.rectangle((0, 30, w - 1, 56), fill=accent + (255,))
    d.line((0, 56, w - 1, 56), fill=INK + (255,), width=2)
    paste_emoji(im, emoji, 34, 29, size=28)
    d.text((58, 15), title_en, font=load_font(22, bold=True), fill=(255, 255, 255, 255))

    # Tag pill right-aligned in ribbon
    if tag_text:
        ft = load_font(15, bold=True)
        tw = int(d.textlength(tag_text, font=ft)) + 20
        d.rounded_rectangle((w - tw - 14, 14, w - 14, 42), radius=14, fill=(255, 255, 255, 235))
        d.text((w - tw - 4, 19), tag_text, font=ft, fill=accent + (255,))

    # Khmer description inside card
    km_im = render_khmer_png(khmer_desc, font_size=23, max_width=w - 34, hex_color="1E2430", align="left", shadow=0, font_name="Battambang-Bold")
    im.alpha_composite(km_im, (14, 66))

    # Crisp monospace / sans bullets below
    by = 66 + km_im.height + 10
    f_b = load_font(18, mono=True, bold=False)
    for b in bullets_en:
        if by + 26 > h - 12:
            break
        d.rounded_rectangle((22, by + 7, 30, by + 15), radius=4, fill=accent + (255,))
        d.text((40, by + 1), b, font=f_b, fill=INK_MUTED + (255,))
        by += 30

    return MotionLayer(
        img_bgra=pil_to_bgra(im),
        x=x,
        y=y,
        delay=delay,
        dur=0.45,
        anim=anim,
        focus_slot=focus_slot,
        glow_rgb=accent,
        border_radius=24,
        content_pad_br=7,
        inner_logo=inner_logo,
        float_phase=phase,
    )


def _make_callout_strip(
    x: int,
    y: int,
    w: int,
    h: int,
    emoji: str,
    khmer_text: str,
    accent: Tuple[int, int, int],
    fill: Tuple[int, int, int],
    delay: float = 0.55,
    focus_slot: int = -1,
) -> MotionLayer:
    im, d = draw_ink_card(w, h, border_col=accent, fill=fill, radius=20, border_w=3, shadow_offset=6)
    d.rounded_rectangle((0, 0, 12, h - 1), radius=6, fill=accent + (255,))
    paste_emoji(im, emoji, 48, h // 2, size=36)
    km = render_khmer_png(khmer_text, font_size=27, max_width=w - 104, hex_color=_hex(INK), align="left", shadow=0, font_name="Battambang-Bold")
    im.alpha_composite(km, (82, max(6, (h - km.height) // 2)))
    return MotionLayer(
        img_bgra=pil_to_bgra(im),
        x=x,
        y=y,
        delay=delay,
        dur=0.44,
        anim="slide_up",
        focus_slot=focus_slot,
        glow_rgb=accent,
        border_radius=20,
        content_pad_br=6,
    )


def _make_badge_pill_layer(
    x: int,
    y: int,
    w: int,
    h: int,
    label: str,
    accent: Tuple[int, int, int],
    fill: Tuple[int, int, int] = CARD_WHITE,
    logo_name: Optional[str] = None,
    logo_mode: str = "wobble",
    delay: float = 0.35,
    focus_slot: int = -1,
    phase: float = 0.0,
) -> MotionLayer:
    im, d = draw_ink_card(w, h, border_col=accent, fill=fill, radius=22, border_w=3, shadow_offset=6)
    f = load_font(23, bold=True)
    tx = 78 if logo_name else 26
    d.text((tx, (h - 26) // 2 - 1), label, font=f, fill=INK + (255,))
    inner = (logo_name, 42, 42, h // 2, logo_mode) if logo_name else None
    return MotionLayer(
        img_bgra=pil_to_bgra(im),
        x=x,
        y=y,
        delay=delay,
        dur=0.42,
        anim="pop_spring",
        focus_slot=focus_slot,
        glow_rgb=accent,
        border_radius=22,
        content_pad_br=6,
        inner_logo=inner,
        float_phase=phase,
    )


# ───────────────────────── SCENE BUILDER (ALL 23 SCENES) ─────────────────────────
def build_topic4_scene(visual_key: str) -> UTHScene:
    # =========================================================================
    # 01. hook_payment_disaster — Bank Deducted $25, App Stuck Pending / Double!
    # =========================================================================
    if visual_key == "hook_payment_disaster":
        layers = make_header_layers(
            "😱 NIGHTMARE BUG • PRODUCTION",
            RED,
            "ធនាគារកាត់លុយ $25.00 បាត់ — តែ App យើងនៅ Pending?!",
            "Why junior KHQR payment flows break on real Cambodian phones",
        )
        # Left Phone: Bank App Receipt (Success!)
        p1, d1, (ix0, iy0, ix1, iy1) = make_ink_phone(340, 520, accent=GREEN, status_label="Bank App")
        d1.rounded_rectangle((ix0 + 10, iy0 + 14, ix1 - 10, iy0 + 178), radius=18, fill=GREEN_TINT + (255,), outline=GREEN + (255,), width=3)
        paste_emoji(p1, "✅", 170, iy0 + 54, size=46)
        d1.text((62, iy0 + 92), "PAID -$25.00", font=load_font(30, bold=True), fill=GREEN + (255,))
        d1.text((54, iy0 + 136), "KHQR • Bakong Transfer", font=load_font(18, bold=False), fill=INK_MUTED + (255,))
        km_bank = render_khmer_png("ធនាគារកាត់លុយជោគជ័យ!\nRef: TXN-984210", font_size=24, max_width=290, hex_color="1E2430", align="center")
        p1.alpha_composite(km_bank, (25, iy0 + 196))
        d1.rounded_rectangle((ix0 + 18, iy1 - 92, ix1 - 18, iy1 - 24), radius=16, fill=GREEN + (255,))
        d1.text((78, iy1 - 71), "Done / Return App", font=load_font(20, bold=True), fill=(255, 255, 255, 255))
        layers.append(MotionLayer(pil_to_bgra(p1), 210, 305, delay=0.18, dur=0.50, anim="slide_left", focus_slot=0, glow_rgb=GREEN, border_radius=42, content_pad_br=8))

        # Center Crisis Card
        mid, dm = draw_ink_card(500, 444, border_col=RED, fill=RED_TINT, radius=24, border_w=4, shadow_offset=7)
        paste_emoji(mid, "🔥", 250, 54, size=54)
        km_mid = render_khmer_png("កំហុសធំ ២ ដែល Junior\nតែងតែជួបពេល Launch!", font_size=31, max_width=460, hex_color="DC2626", align="center", font_name="Battambang-Bold")
        mid.alpha_composite(km_mid, (20, 92))
        # Two crisp single-line red alert pills
        dm.rounded_rectangle((24, 232, 476, 314), radius=16, fill=CARD_WHITE + (255,), outline=RED + (255,), width=3)
        km_b1 = render_khmer_png("1. App ជាប់ Pending រហូត (បាត់ Order)", font_size=20, max_width=430, hex_color="1E2430", align="left")
        mid.alpha_composite(km_b1, (36, 250))
        dm.rounded_rectangle((24, 334, 476, 416), radius=16, fill=CARD_WHITE + (255,), outline=RED + (255,), width=3)
        km_b2 = render_khmer_png("2. កាត់លុយជាន់គ្នា 2 ដង (Double Charge)", font_size=20, max_width=430, hex_color="1E2430", align="left")
        mid.alpha_composite(km_b2, (36, 352))
        layers.append(MotionLayer(pil_to_bgra(mid), 705, 338, delay=0.35, dur=0.50, anim="pop_spring", focus_slot=1, glow_rgb=RED, border_radius=24, content_pad_br=7))

        # Right Phone: Your App Stuck Pending!
        p2, d2, (ix0, iy0, ix1, iy1) = make_ink_phone(340, 520, accent=RED, status_label="Your App")
        d2.rounded_rectangle((ix0 + 10, iy0 + 14, ix1 - 10, iy0 + 178), radius=18, fill=RED_TINT + (255,), outline=RED + (255,), width=3)
        paste_emoji(p2, "⏳", 170, iy0 + 54, size=46)
        d2.text((48, iy0 + 92), "PENDING... ???", font=load_font(28, bold=True), fill=RED + (255,))
        d2.text((66, iy0 + 136), "Order #8421 Unknown", font=load_font(18, bold=False), fill=INK_MUTED + (255,))
        km_app = render_khmer_png("ភ្ញៀវឆាតមក Support!\n«បង់លុយហើយ អត់ឃើញបាន!»", font_size=23, max_width=292, hex_color="DC2626", align="center")
        p2.alpha_composite(km_app, (24, iy0 + 196))
        d2.rounded_rectangle((ix0 + 18, iy1 - 92, ix1 - 18, iy1 - 24), radius=16, fill=RED + (255,))
        d2.text((78, iy1 - 71), "Pay Again? (-$50!)", font=load_font(19, bold=True), fill=(255, 255, 255, 255))
        layers.append(MotionLayer(pil_to_bgra(p2), 1360, 305, delay=0.50, dur=0.50, anim="slide_right", focus_slot=2, glow_rgb=RED, border_radius=42, content_pad_br=8))

        packets = [
            FlyingPacket((556, 440), (710, 440), -58, "-$25.00 PAID", GREEN, delay=0.65, travel_dur=1.4, loop_period=2.8),
            FlyingPacket((1205, 440), (1360, 440), -58, "STATE LOST!", RED, delay=0.95, travel_dur=1.4, loop_period=2.8),
        ]
        return UTHScene(accent_rgb=RED, layers=layers, packets=packets, focus_step_sec=3.0, pan_dir=1)

    # =========================================================================
    # 02. hook_3worlds_overview — Three Worlds Talking Under the Hood!
    # =========================================================================
    if visual_key == "hook_3worlds_overview":
        layers = make_header_layers(
            "🧭 UNDER THE HOOD • 3 WORLDS",
            BLUE,
            "មិនមែនគ្រាន់តែរូប QR — មានពិភព 3 កំពុងនិយាយគ្នា!",
            "Every real KHQR checkout orchestrates 3 independent systems at once",
        )
        layers.append(_make_arch_node(
            180, 340, 440, 410, "📱", "1. Mobile App", "CLIENT",
            "កម្មវិធីយើង (Flutter / RN / Native)\nបង្ហាញ UI & បើក Deep Link",
            ["POST /orders (No price!)", "Save pendingOrderId", "Launch Bank Deep Link", "Poll / WebSocket Status"],
            BLUE, BLUE_TINT, delay=0.18, anim="slide_left", focus_slot=0,
        ))
        layers.append(_make_arch_node(
            740, 340, 440, 410, "🏦", "2. Bank / Bakong", "KHQR",
            "កម្មវិធីធនាគារ & ប្រព័ន្ធ Bakong\nកាត់លុយពិត & បាញ់ Webhook",
            ["Parse EMVCo KHQR String", "Verify PIN / FaceID", "Debit Customer Account", "POST Signed Webhook"],
            ORANGE, ORANGE_TINT, delay=0.32, anim="pop_spring", focus_slot=1,
        ))
        layers.append(_make_arch_node(
            1300, 340, 440, 410, "🖥️", "3. Backend Server", "TRUTH",
            "Server របស់យើង (Source of Truth)\nគណនាតម្លៃ & ផ្ទៀងផ្ទាត់ HMAC",
            ["Compute Real DB Price", "Generate KHQR + tran_id", "Verify HMAC-SHA256", "Atomic DB -> PAID"],
            GREEN, GREEN_TINT, delay=0.46, anim="slide_right", focus_slot=2,
        ))
        layers.append(_make_callout_strip(
            180, 815, 1560, 118, "💡",
            "ពណ៌ក្នុងវីដេអូនេះ៖  ខៀវ = Request / Deep Link  •  ទឹកក្រូច = KHQR / Response  •  បៃតង = Verified PAID",
            INK, CARD_WHITE, delay=0.65,
        ))
        packets = [
            FlyingPacket((400, 336), (1520, 336), -78, "1. POST /orders", BLUE, delay=0.55, travel_dur=1.7, loop_period=3.4),
            FlyingPacket((624, 520), (736, 520), -46, "2. DeepLink", VIOLET, delay=0.95, travel_dur=1.2, loop_period=3.4),
            FlyingPacket((1184, 560), (1296, 560), 48, "3. HMAC Webhook", GREEN, delay=1.35, travel_dur=1.2, loop_period=3.4),
        ]
        return UTHScene(accent_rgb=BLUE, layers=layers, packets=packets, focus_step_sec=2.9, pan_dir=1)

    # =========================================================================
    # 03. hook_title_blueprint — Title Blueprint + Animated Official Logos!
    # =========================================================================
    if visual_key == "hook_title_blueprint":
        layers: List[MotionLayer] = []
        # Giant editorial hero blueprint card inside Safe Area
        card, d = draw_ink_card(1560, 560, border_col=INK, fill=CARD_WHITE, radius=30, border_w=4, shadow_offset=9)
        _draw_pill(d, 560, 34, "UNDER THE HOOD • CAMBODIA MOBILE DEV SERIES", BLUE, (255, 255, 255), 18, 40)
        km_h1 = render_khmer_png(
            "តភ្ជាប់ KHQR / Bank Payment ក្នុង Mobile App",
            font_size=56, max_width=1440, hex_color="1E2430", align="center", shadow=0, font_name="Battambang-Bold",
        )
        card.alpha_composite(km_h1, (60, 102))
        km_h2 = render_khmer_png(
            "ដំណើរការពិត Architecture + ដោះស្រាយ Edge Cases ទាំង 3!",
            font_size=36, max_width=1440, hex_color="EA580C", align="center", shadow=0, font_name="Battambang-Bold",
        )
        card.alpha_composite(km_h2, (60, 208))

        # Mini KHQR icon on left + Shield on right inside hero card
        draw_qr_pattern(d, 86, 306, 194, accent=INK)
        # 3 workflow milestone chips in center
        chips = [
            ("1. Server-First KHQR", BLUE, BLUE_TINT, 336),
            ("2. Deep Links & OS Kill", VIOLET, VIOLET_TINT, 686),
            ("3. Webhook + Idempotency", GREEN, GREEN_TINT, 1036),
        ]
        for label, col, tint, cx in chips:
            d.rounded_rectangle((cx, 338, cx + 324, 412), radius=18, fill=tint + (255,), outline=col + (255,), width=3)
            d.text((cx + 24, 362), label, font=load_font(22, bold=True), fill=col + (255,))
        d.text((340, 444), "Zero Lost Orders  •  Zero Fake Callbacks  •  Zero Double Charges", font=load_font(23, bold=True), fill=INK_MUTED + (255,))

        layers.append(MotionLayer(pil_to_bgra(card), 180, 130, delay=0.05, dur=0.50, anim="pop_spring", content_pad_br=9))

        # 4 Interactive Official Logo Pills along the bottom (Flutter, React Native, iOS Swift, Android)
        pills = [
            ("Flutter / Dart", "flutter", "wobble", BLUE, BLUE_TINT, 180, 0),
            ("React Native", "react", "spin", VIOLET, VIOLET_TINT, 580, 1),
            ("iOS SwiftUI", "swift", "wobble", ORANGE, ORANGE_TINT, 980, 2),
            ("Android Kotlin", "android", "wobble", GREEN, GREEN_TINT, 1380, 3),
        ]
        for idx, (lbl, logo, mode, col, tint, px, slot) in enumerate(pills):
            layers.append(_make_badge_pill_layer(
                px, 758, 360, 118, lbl, col, tint, logo_name=logo, logo_mode=mode,
                delay=0.35 + idx * 0.12, focus_slot=slot, phase=idx * 0.9,
            ))
        return UTHScene(accent_rgb=ORANGE, layers=layers, focus_step_sec=2.3, pan_dir=1)

    # =========================================================================
    # 04. flow_never_client_qr — Rule #1: Never Generate KHQR on Mobile Client!
    # =========================================================================
    if visual_key == "flow_never_client_qr":
        layers = make_header_layers(
            "🚫 GOLDEN RULE #1 • SECURITY",
            RED,
            "ហាមបង្កើត KHQR ឬទុក Secret Key ក្នុង Mobile App!",
            "Never trust client-calculated prices or store merchant secrets inside APK / IPA",
        )
        # Left RED card: Hackable Client-Side KHQR
        bad, db = draw_ink_card(740, 620, border_col=RED, fill=RED_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(db, 28, 24, "BAD — CLIENT-SIDE KHQR", RED, (255, 255, 255), 18, 38)
        paste_emoji(bad, "☠️", 686, 44, size=38)
        km_b = render_khmer_png("កែតម្លៃ $25.00 → $0.01 តាម Proxy / Frida!", font_size=28, max_width=680, hex_color="DC2626", align="left")
        bad.alpha_composite(km_b, (24, 78))
        # Mini fake price tamper diagram
        db.rounded_rectangle((30, 152, 710, 368), radius=18, fill=(24, 30, 44, 255), outline=RED + (255,), width=3)
        f_m = load_font(20, mono=True)
        bad_lines = [
            ("// inside Flutter / RN app (UNSAFE!)", (148, 163, 184)),
            ("const MERCHANT_SECRET = 'sk_live_9821...';", (254, 202, 202)),
            ("const qr = KhqrSdk.generate({", (241, 245, 249)),
            ("  amount: cart.total, // Tampered -> 0.01!", (254, 202, 202)),
            ("});", (241, 245, 249)),
        ]
        for i, (txt, col) in enumerate(bad_lines):
            db.text((52, 174 + i * 36), txt, font=f_m, fill=col + (255,))
        km_b2 = render_khmer_png("• អ្នកវាយប្រហារ Decompile APK យក Secret Key\n• ផ្ញើ amount: 0.01 ទៅធនាគារ យកទំនិញ $25 ហ្វ្រី!\n• គ្មាន Order Log លើ Server ដើម្បីផ្ទៀងផ្ទាត់", font_size=24, max_width=680, hex_color="1E2430", align="left")
        bad.alpha_composite(km_b2, (24, 392))
        layers.append(MotionLayer(pil_to_bgra(bad), 180, 306, delay=0.18, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=RED, border_radius=24, content_pad_br=7))

        # Right GREEN card: Server-First Architecture
        good, dg = draw_ink_card(740, 620, border_col=GREEN, fill=GREEN_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dg, 28, 24, "PRO — SERVER-FIRST KHQR", GREEN, (255, 255, 255), 18, 38)
        paste_emoji(good, "🛡️", 686, 44, size=38)
        km_g = render_khmer_png("Mobile ផ្ញើតែ itemId — Server គណនាតម្លៃពិត!", font_size=28, max_width=680, hex_color="16A34A", align="left")
        good.alpha_composite(km_g, (24, 78))
        dg.rounded_rectangle((30, 152, 710, 368), radius=18, fill=(24, 30, 44, 255), outline=GREEN + (255,), width=3)
        good_lines = [
            ("// Mobile App sends ONLY item IDs:", (148, 163, 184)),
            ("POST /api/v1/orders", (147, 197, 253)),
            ("{", (241, 245, 249)),
            ("  \"itemId\": \"sku_coffee_pro\", \"qty\": 1", (167, 243, 208)),
            ("} // Backend reads $25.00 from Database!", (167, 243, 208)),
        ]
        for i, (txt, col) in enumerate(good_lines):
            dg.text((52, 174 + i * 36), txt, font=f_m, fill=col + (255,))
        km_g2 = render_khmer_png("• Merchant Secret & Private Key នៅលើ Server 100%\n• Server ទាញតម្លៃទំនិញពិតពី Database ដោយផ្ទាល់\n• បង្កើត tran_id តែមួយ + ម៉ោងផុតកំណត់ (TTL)", font_size=24, max_width=680, hex_color="1E2430", align="left")
        good.alpha_composite(km_g2, (24, 392))
        layers.append(MotionLayer(pil_to_bgra(good), 1000, 306, delay=0.35, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=GREEN, border_radius=24, content_pad_br=7))
        return UTHScene(accent_rgb=RED, layers=layers, focus_step_sec=3.6, pan_dir=1)

    # =========================================================================
    # 05. flow_req_create_order — Step 1: Mobile -> POST /orders -> Backend
    # =========================================================================
    if visual_key == "flow_req_create_order":
        layers = make_header_layers(
            "📡 STEP 1 • REQUEST PACKET",
            BLUE,
            "Mobile App ផ្ញើតែ Item ID + Idempotency Key ទៅ Server",
            "Clean request payload — zero price fields, zero merchant credentials on device",
        )
        # Left Mobile Phone
        ph, dp, (ix0, iy0, ix1, iy1) = make_ink_phone(360, 560, accent=BLUE, status_label="Checkout")
        km_p = render_khmer_png("កន្ត្រកទំនិញ (Checkout)", font_size=26, max_width=300, hex_color="1E2430", align="center")
        ph.alpha_composite(km_p, (30, iy0 + 16))
        dp.rounded_rectangle((ix0 + 14, iy0 + 76, ix1 - 14, iy0 + 216), radius=16, fill=BLUE_TINT + (255,), outline=BLUE + (255,), width=2)
        paste_emoji(ph, "☕", 70, iy0 + 144, size=42)
        dp.text((110, iy0 + 106), "Pro Dev Course", font=load_font(21, bold=True), fill=INK + (255,))
        dp.text((110, iy0 + 140), "SKU: dev_pro_01", font=load_font(17, mono=True), fill=INK_MUTED + (255,))
        dp.text((110, iy0 + 170), "Display: $25.00", font=load_font(19, bold=True), fill=BLUE + (255,))
        dp.rounded_rectangle((ix0 + 16, iy0 + 252, ix1 - 16, iy0 + 324), radius=18, fill=BLUE + (255,))
        dp.text((76, iy0 + 274), "Pay with KHQR", font=load_font(24, bold=True), fill=(255, 255, 255, 255))
        km_p2 = render_khmer_png("បិទប៊ូតុងភ្លាមពេល Loading\nការពារការចុច 2 ដង!", font_size=21, max_width=300, hex_color="606A7C", align="center")
        ph.alpha_composite(km_p2, (28, iy0 + 354))
        layers.append(MotionLayer(pil_to_bgra(ph), 180, 310, delay=0.15, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=BLUE, border_radius=42, content_pad_br=8))

        # Right Live Code Request Card
        ide = make_code_card(
            770, 316, 970, 560, "checkout_request.http",
            [
                ("POST /api/v1/orders HTTP/1.1", "keyword"),
                ("Host: api.yourshop.com.kh", "normal"),
                ("Authorization: Bearer eyJhbGciOi...", "normal"),
                ("Idempotency-Key: 9b1deb4d-3b7d-4bad-9bdd", "highlight"),
                ("Content-Type: application/json", "normal"),
                ("", "normal"),
                ("{", "normal"),
                ("  \"items\": [{ \"sku\": \"dev_pro_01\", \"qty\": 1 }],", "good"),
                ("  \"currency\": \"USD\",", "good"),
                ("  \"paymentMethod\": \"KHQR\"", "good"),
                ("  // NO amount field! Server computes real price.", "comment"),
                ("}", "normal"),
            ],
            font_size=21, badge=("BLUE • REQUEST", BLUE), delay=0.28, focus_slot=1, glow_rgb=BLUE,
        )
        packets = [
            FlyingPacket((548, 560), (766, 560), -64, "POST /orders", BLUE, delay=0.50, travel_dur=1.45, loop_period=2.8),
        ]
        return UTHScene(accent_rgb=BLUE, layers=layers, ides=[ide], packets=packets, focus_step_sec=3.2, pan_dir=1)

    # =========================================================================
    # 06. flow_backend_bakong — Step 2: Backend DB + EMVCo KHQR + tran_id + TTL
    # =========================================================================
    if visual_key == "flow_backend_bakong":
        layers = make_header_layers(
            "⚙️ STEP 2 • BACKEND & BAKONG",
            ORANGE,
            "Backend គណនាតម្លៃពិត → Save PENDING → បង្កើត KHQR",
            "Every KHQR is bound to a unique tran_id, exact database amount, and short TTL",
        )
        layers.append(_make_arch_node(
            180, 330, 460, 430, "🗄️", "1. Pricing & DB", "POSTGRES",
            "ទាញតម្លៃពិតពី Database\nរក្សាទុក Order = PENDING",
            ["SELECT price FROM products", "amount = 25.00 USD (Server)", "tran_id = 'ORD_2026_8421'", "INSERT status = 'PENDING'"],
            BLUE, BLUE_TINT, delay=0.16, anim="slide_left", focus_slot=0,
        ))
        layers.append(_make_arch_node(
            730, 330, 460, 430, "🔐", "2. KHQR Generator", "EMVCo",
            "បង្កើត KHQR String & Sign\nភ្ជាប់ tran_id + 5-min TTL",
            ["Tag 54: 25.00 (Locked!)", "Tag 62: BillNo = tran_id", "expiresAt = now + 5 min", "CRC16 Checksum Signed"],
            ORANGE, ORANGE_TINT, delay=0.30, anim="pop_spring", focus_slot=1,
        ))
        layers.append(_make_arch_node(
            1280, 330, 460, 430, "🏛️", "3. Bank Gateway", "ABA / BAKONG",
            "ចុះឈ្មោះ Transaction លើ Gateway\nទទួល Deep Link ត្រឡប់មកវិញ",
            ["POST /purchase (HMAC)", "Register tran_id + callback", "Return qrString + md5", "Return bank deeplink URL"],
            GREEN, GREEN_TINT, delay=0.44, anim="slide_right", focus_slot=2,
        ))
        layers.append(_make_callout_strip(
            180, 820, 1560, 114, "⏱️",
            "Pro Tip: កំណត់ KHQR ផុតកំណត់ 5–10 នាទី (TTL) ជានិច្ច ការពារភ្ញៀវស្កេន QR ចាស់ក្រោយ Order Cancel!",
            ORANGE, ORANGE_TINT, delay=0.60,
        ))
        packets = [
            FlyingPacket((644, 520), (726, 520), -42, "Price $25", BLUE, delay=0.55, travel_dur=1.1, loop_period=2.8),
            FlyingPacket((1194, 520), (1276, 520), -42, "Sign KHQR", ORANGE, delay=0.95, travel_dur=1.1, loop_period=2.8),
        ]
        return UTHScene(accent_rgb=ORANGE, layers=layers, packets=packets, focus_step_sec=3.0, pan_dir=1)

    # =========================================================================
    # 07. flow_resp_qr_deeplink — Step 3: Backend -> 200 OK { khqr, deeplink }
    # =========================================================================
    if visual_key == "flow_resp_qr_deeplink":
        layers = make_header_layers(
            "📦 STEP 3 • RESPONSE PACKET",
            ORANGE,
            "Server ផ្ញើ KHQR String + Deep Link ត្រឡប់មក Mobile App",
            "One clean JSON payload drives both automatic Bank App launch and QR fallback",
        )
        ide = make_code_card(
            180, 314, 930, 560, "create_order_response.json",
            [
                ("HTTP/1.1 200 OK", "good"),
                ("{", "normal"),
                ("  \"orderId\": \"ord_8421\",", "highlight"),
                ("  \"tranId\": \"TXN_2026_8421\",", "normal"),
                ("  \"status\": \"PENDING\",", "normal"),
                ("  \"amount\": 25.00, \"currency\": \"USD\",", "normal"),
                ("  \"khqrString\": \"00020101021229450016...\",", "good"),
                ("  \"deeplink\": \"abamobilebank://ababank.com?type=payway&...\",", "highlight"),
                ("  \"expiresAt\": \"2026-11-30T15:35:00Z\"", "keyword"),
                ("}", "normal"),
            ],
            font_size=20, badge=("ORANGE • RESPONSE", ORANGE), delay=0.18, focus_slot=0, glow_rgb=ORANGE,
        )
        # Right Phone rendering the KHQR + Open Bank App button!
        ph, dp, (ix0, iy0, ix1, iy1) = make_ink_phone(380, 576, accent=ORANGE, status_label="KHQR Pay")
        d_qr_x = (380 - 208) // 2
        draw_qr_pattern(dp, d_qr_x, iy0 + 22, 208, accent=INK)
        dp.text((112, iy0 + 244), "$25.00 USD", font=load_font(28, bold=True), fill=INK + (255,))
        dp.text((104, iy0 + 282), "Expires in 04:58", font=load_font(19, bold=True), fill=ORANGE + (255,))
        dp.rounded_rectangle((ix0 + 16, iy0 + 324, ix1 - 16, iy0 + 392), radius=18, fill=BLUE + (255,))
        dp.text((66, iy0 + 345), "Open Bank App ->", font=load_font(22, bold=True), fill=(255, 255, 255, 255))
        dp.rounded_rectangle((ix0 + 16, iy0 + 408, ix1 - 16, iy0 + 468), radius=16, fill=CARD_WHITE + (255,), outline=INK + (255,), width=2)
        dp.text((88, iy0 + 426), "Save KHQR Image", font=load_font(20, bold=True), fill=INK + (255,))
        layers.append(MotionLayer(pil_to_bgra(ph), 1340, 306, delay=0.35, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=ORANGE, border_radius=42, content_pad_br=8))

        packets = [
            FlyingPacket((1116, 560), (1334, 560), -64, "200 OK KHQR", ORANGE, delay=0.55, travel_dur=1.4, loop_period=2.8),
        ]
        return UTHScene(accent_rgb=ORANGE, layers=layers, ides=[ide], packets=packets, focus_step_sec=3.2, pan_dir=1)

    # =========================================================================
    # 08. deeplink_app_switch — Step 4: Seamless App-to-Bank Deep Link Handoff
    # =========================================================================
    if visual_key == "deeplink_app_switch":
        layers = make_header_layers(
            "🔗 STEP 4 • DEEP LINK HANDOFF",
            VIOLET,
            "បើក App ធនាគារស្វ័យប្រវត្តិ — មិនបាច់ Screenshot ស្កេន!",
            "Seamless UX: Tap Pay -> Bank App opens pre-filled with exact amount -> Confirm PIN",
        )
        # Left Phone: Your App
        p1, d1, (ix0, iy0, ix1, iy1) = make_ink_phone(370, 540, accent=BLUE, status_label="Your App")
        paste_emoji(p1, "🛒", 185, iy0 + 54, size=50)
        km_1 = render_khmer_png("ភ្ញៀវចុចប៊ូតុង\n«បង់តាម Bank App»", font_size=26, max_width=310, hex_color="1E2430", align="center")
        p1.alpha_composite(km_1, (30, iy0 + 96))
        d1.rounded_rectangle((ix0 + 18, iy0 + 216, ix1 - 18, iy0 + 292), radius=20, fill=VIOLET + (255,))
        d1.text((58, iy0 + 240), "launchUrl(deeplink)", font=load_font(21, mono=True, bold=True), fill=(255, 255, 255, 255))
        km_1b = render_khmer_png("1. Save orderId ទៅ Disk\n2. ហៅ External App Mode", font_size=22, max_width=310, hex_color="606A7C", align="left")
        p1.alpha_composite(km_1b, (28, iy0 + 324))
        layers.append(MotionLayer(pil_to_bgra(p1), 220, 314, delay=0.15, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=BLUE, border_radius=42, content_pad_br=8))

        # Right Phone: Bank App Pre-filled
        p2, d2, (ix0, iy0, ix1, iy1) = make_ink_phone(370, 540, accent=ORANGE, status_label="Bank App")
        paste_emoji(p2, "🏦", 185, iy0 + 54, size=50)
        d2.rounded_rectangle((ix0 + 14, iy0 + 100, ix1 - 14, iy0 + 252), radius=18, fill=ORANGE_TINT + (255,), outline=ORANGE + (255,), width=3)
        d2.text((76, iy0 + 120), "Pay to: DevShop KH", font=load_font(20, bold=True), fill=INK + (255,))
        d2.text((88, iy0 + 158), "$25.00 USD", font=load_font(32, bold=True), fill=ORANGE + (255,))
        d2.text((74, iy0 + 206), "Locked by KHQR Payload", font=load_font(17, bold=False), fill=INK_MUTED + (255,))
        d2.rounded_rectangle((ix0 + 18, iy0 + 286, ix1 - 18, iy0 + 358), radius=20, fill=GREEN + (255,))
        d2.text((64, iy0 + 308), "Confirm FaceID / PIN", font=load_font(21, bold=True), fill=(255, 255, 255, 255))
        km_2b = render_khmer_png("ភ្ញៀវចុច Confirm តែ 1 ដង\nរហ័ស & មិនច្រឡំលេខលុយ!", font_size=22, max_width=310, hex_color="16A34A", align="center")
        p2.alpha_composite(km_2b, (28, iy0 + 380))
        layers.append(MotionLayer(pil_to_bgra(p2), 1330, 314, delay=0.35, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=ORANGE, border_radius=42, content_pad_br=8))

        # Center OS Router Pill
        mid, dm = draw_ink_card(440, 220, border_col=VIOLET, fill=VIOLET_TINT, radius=24, border_w=4, shadow_offset=7)
        paste_emoji(mid, "⚡", 220, 48, size=44)
        km_m = render_khmer_png("iOS / Android OS Router\nបញ្ជូន KHQR ទៅ Bank App ផ្ទាល់!", font_size=24, max_width=400, hex_color="7C3AED", align="center")
        mid.alpha_composite(km_m, (20, 86))
        layers.append(MotionLayer(pil_to_bgra(mid), 740, 470, delay=0.25, dur=0.45, anim="pop_spring", focus_slot=2, glow_rgb=VIOLET, border_radius=24, content_pad_br=7))

        packets = [
            FlyingPacket((596, 490), (736, 530), -46, "abamobilebank://", VIOLET, delay=0.50, travel_dur=1.2, loop_period=2.8),
            FlyingPacket((1186, 530), (1326, 490), -46, "Open Pay Screen", ORANGE, delay=0.95, travel_dur=1.2, loop_period=2.8),
            FlyingPacket((1326, 710), (596, 710), 68, "Return -> https://yourshop.kh/pay", GREEN, delay=1.40, travel_dur=1.6, loop_period=3.4),
        ]
        return UTHScene(accent_rgb=VIOLET, layers=layers, packets=packets, focus_step_sec=2.4, pan_dir=1)

    # =========================================================================
    # 09. deeplink_schemes_universal — Custom Scheme vs Universal / App Links
    # =========================================================================
    if visual_key == "deeplink_schemes_universal":
        layers = make_header_layers(
            "🔐 DEEP LINK SECURITY • RETURN URL",
            VIOLET,
            "Custom Scheme ធម្មតា vs Universal Links & App Links",
            "How to return safely to your app without URL scheme hijacking",
        )
        # Left Card: Custom Scheme (Risky)
        c1, d1 = draw_ink_card(740, 610, border_col=RED, fill=RED_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d1, 28, 24, "RISKY — CUSTOM URL SCHEME", RED, (255, 255, 255), 18, 38)
        d1.rounded_rectangle((28, 86, 712, 148), radius=14, fill=(24, 30, 44, 255))
        d1.text((48, 105), "myshop://payment-return?order=8421", font=load_font(21, mono=True), fill=(254, 202, 202, 255))
        km_1 = render_khmer_png(
            "❌ App ផ្សេងអាចចុះឈ្មោះ myshop:// ជាន់គ្នាបាន!\n\n"
            "❌ គ្មានការផ្ទៀងផ្ទាត់ Domain ពី Apple ឬ Google\n\n"
            "❌ បើភ្ញៀវមិនទាន់ដំឡើង App វាបង្ហាញ Error ទទេ",
            font_size=26, max_width=680, hex_color="1E2430", align="left",
        )
        c1.alpha_composite(km_1, (26, 178))
        layers.append(MotionLayer(pil_to_bgra(c1), 180, 314, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=RED, border_radius=24, content_pad_br=7))

        # Right Card: Universal Links & App Links (Verified!)
        c2, d2 = draw_ink_card(740, 610, border_col=GREEN, fill=GREEN_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d2, 28, 24, "RECOMMENDED — HTTPS VERIFIED", GREEN, (255, 255, 255), 18, 38)
        d2.rounded_rectangle((28, 86, 712, 148), radius=14, fill=(24, 30, 44, 255))
        d2.text((48, 105), "https://pay.yourshop.kh/return/8421", font=load_font(21, mono=True), fill=(167, 243, 208, 255))
        km_2 = render_khmer_png(
            "✅ iOS Universal Links (.well-known/apple-app-site-association)\n\n"
            "✅ Android App Links (.well-known/assetlinks.json)\n\n"
            "✅ OS ផ្ទៀងផ្ទាត់ Certificate + Fallback ទៅ Web បាន!",
            font_size=25, max_width=680, hex_color="1E2430", align="left",
        )
        c2.alpha_composite(km_2, (26, 178))
        layers.append(MotionLayer(pil_to_bgra(c2), 1000, 314, delay=0.32, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=GREEN, border_radius=24, content_pad_br=7))
        # Floating Swift & Android logos in bottom right of card 2
        layers.append(make_floating_logo("swift", 1560, 816, size=62, delay=0.48, phase=0.4))
        layers.append(make_floating_logo("android", 1644, 816, size=62, delay=0.56, phase=1.2))
        return UTHScene(accent_rgb=VIOLET, layers=layers, focus_step_sec=3.6, pan_dir=1)

    # =========================================================================
    # 10. deeplink_manifest_code — Android 11+ <queries> & iOS Info.plist Gotcha!
    # =========================================================================
    if visual_key == "deeplink_manifest_code":
        layers = make_header_layers(
            "⚠️ PLATFORM GOTCHA • ANDROID 11+ & iOS",
            ORANGE,
            "ភ្លេចប្រកាស Schemes = canLaunchUrl() ចេញ false រហូត!",
            "Why Bank Deep Links silently fail on Android 11+ (API 30) and iOS 9+",
        )
        ide_and = make_code_card(
            180, 316, 750, 550, "AndroidManifest.xml",
            [
                ("<!-- Required for Android 11+ (API 30+) -->", "comment"),
                ("<manifest ...>", "normal"),
                ("  <queries>", "highlight"),
                ("    <intent>", "good"),
                ("      <action android:name=\"android.intent.action.VIEW\"/>", "normal"),
                ("      <data android:scheme=\"abamobilebank\" />", "good"),
                ("    </intent>", "good"),
                ("    <intent>", "good"),
                ("      <data android:scheme=\"acledamobile\" />", "good"),
                ("    </intent>", "good"),
                ("  </queries>", "highlight"),
                ("</manifest>", "normal"),
            ],
            font_size=18, badge=("ANDROID", GREEN), delay=0.16, focus_slot=0, glow_rgb=GREEN,
        )
        ide_ios = make_code_card(
            990, 316, 750, 550, "ios/Runner/Info.plist",
            [
                ("<!-- Required for iOS canLaunchUrl() -->", "comment"),
                ("<key>LSApplicationQueriesSchemes</key>", "highlight"),
                ("<array>", "normal"),
                ("  <string>abamobilebank</string>", "good"),
                ("  <string>acledamobile</string>", "good"),
                ("  <string>wingbank</string>", "good"),
                ("  <string>bakong</string>", "good"),
                ("</array>", "normal"),
                ("", "normal"),
                ("<!-- Without this -> iOS blocks check! -->", "bad"),
            ],
            font_size=19, badge=("iOS", ORANGE), delay=0.32, focus_slot=1, glow_rgb=ORANGE,
        )
        layers.append(make_floating_logo("android", 856, 804, size=58, delay=0.50, phase=0.2))
        layers.append(make_floating_logo("swift", 1666, 804, size=58, delay=0.58, phase=1.1))
        return UTHScene(accent_rgb=ORANGE, layers=layers, ides=[ide_and, ide_ios], focus_step_sec=3.8, pan_dir=1)

    # =========================================================================
    # 11. deeplink_fallback_qr — Graceful Fallback: High-Res KHQR + Save Image
    # =========================================================================
    if visual_key == "deeplink_fallback_qr":
        layers = make_header_layers(
            "✨ PRO UX FALLBACK • 100% CONVERSION",
            GREEN,
            "អត់មាន App ធនាគារ? បង្ហាញ KHQR + ប៊ូតុង Save Image!",
            "Always support cross-device scanning & Save-to-Gallery for any Cambodian bank",
        )
        # Left Phone showing polished KHQR Fallback screen
        ph, dp, (ix0, iy0, ix1, iy1) = make_ink_phone(400, 610, accent=RED, status_label="KHQR")
        dp.rounded_rectangle((ix0 + 14, iy0 + 12, ix1 - 14, iy0 + 74), radius=16, fill=RED + (255,))
        dp.text((134, iy0 + 28), "KHQR", font=load_font(30, bold=True), fill=(255, 255, 255, 255))
        draw_qr_pattern(dp, 88, iy0 + 92, 224, accent=INK)
        dp.text((120, iy0 + 330), "$25.00 USD", font=load_font(30, bold=True), fill=INK + (255,))
        dp.text((104, iy0 + 370), "DevShop Cambodia", font=load_font(19, bold=False), fill=INK_MUTED + (255,))
        dp.rounded_rectangle((ix0 + 18, iy0 + 412, ix1 - 18, iy0 + 474), radius=16, fill=GREEN + (255,))
        dp.text((76, iy0 + 432), "Save KHQR to Gallery", font=load_font(20, bold=True), fill=(255, 255, 255, 255))
        layers.append(MotionLayer(pil_to_bgra(ph), 200, 304, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=GREEN, border_radius=42, content_pad_br=8))

        # Right 3 Fallback UX Cards
        steps = [
            ("1. Try Deep Link First", "បើមាន Bank App លើទូរស័ព្ទ → បើកផ្ទាល់ភ្លាមៗ (1-Tap UX)", BLUE, BLUE_TINT, 314, 1),
            ("2. Render Crisp EMVCo KHQR", "បើអត់មាន App នោះ → បង្ហាញ KHQR ធំច្បាស់ + បង្កើនពន្លឺអេក្រង់", ORANGE, ORANGE_TINT, 514, 2),
            ("3. Save QR + Countdown Timer", "ប៊ូតុង Save Image ឲ្យភ្ញៀវ Upload ក្នុង App ធនាគារណាក៏បាន (ABA, ACLEDA, Wing, Bakong)", GREEN, GREEN_TINT, 714, 3),
        ]
        for idx, (t_en, km_txt, col, tint, cy, slot) in enumerate(steps):
            c, dc = draw_ink_card(1060, 174, border_col=col, fill=tint, radius=22, border_w=4, shadow_offset=7)
            _draw_pill(dc, 26, 20, t_en, col, (255, 255, 255), 19, 38)
            km = render_khmer_png(km_txt, font_size=26, max_width=1000, hex_color="1E2430", align="left")
            c.alpha_composite(km, (24, 72))
            layers.append(MotionLayer(pil_to_bgra(c), 680, cy, delay=0.25 + idx * 0.14, dur=0.45, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=7))
        return UTHScene(accent_rgb=GREEN, layers=layers, focus_step_sec=2.6, pan_dir=1)

    # =========================================================================
    # 12. edge1_os_kill_scene — Edge Case #1: Android 3GB RAM Kills Your App!
    # =========================================================================
    if visual_key == "edge1_os_kill_scene":
        layers = make_header_layers(
            "💀 EDGE CASE #1 • ANDROID OS PROCESS KILL",
            RED,
            "ពេលបើក Bank App — Android RAM 3GB សម្លាប់ App យើងចោល!",
            "Low-memory killer (LMKD) terminates backgrounded apps the moment heavy Bank Apps open",
        )
        # Left Card: RAM Pressure Meter on Budget Android
        ram, dr = draw_ink_card(490, 560, border_col=RED, fill=CARD_WHITE, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dr, 26, 24, "3GB BUDGET ANDROID • RAM", RED, (255, 255, 255), 18, 38)
        # Stacked RAM bar blocks
        blocks = [
            ("Android OS + SystemUI", 1.3, INK_MUTED, 94, 108),
            ("Bank App (Foreground!)", 1.2, ORANGE, 214, 118),
            ("Your App (Background) -> KILLED!", 0.5, RED, 344, 96),
        ]
        for lbl, gb, col, by, bh in blocks:
            dr.rounded_rectangle((30, by, 460, by + bh), radius=14, fill=col + (255,), outline=INK + (255,), width=2)
            dr.text((48, by + 22), lbl, font=load_font(20, bold=True), fill=(255, 255, 255, 255))
            dr.text((48, by + 56), f"~{gb:.1f} GB RAM", font=load_font(18, mono=True), fill=(255, 255, 255, 225))
        km_r = render_khmer_png("RAM ពេញ 98% → OS បញ្ជា SIGKILL\nសម្លាប់ Process App យើងភ្លាម!", font_size=24, max_width=440, hex_color="DC2626", align="center")
        ram.alpha_composite(km_r, (24, 460))
        layers.append(MotionLayer(pil_to_bgra(ram), 180, 316, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=RED, border_radius=24, content_pad_br=7))

        # Right Sequence Flow: Switch -> SIGKILL -> Cold Restart
        layers.append(_make_arch_node(
            770, 316, 440, 260, "🏦", "Bank App Opens", "FOREGROUND",
            "ភ្ញៀវចូលស្កេនមុខ / វាយ PIN\nធនាគារប្រើ RAM ខ្ពស់",
            ["Camera + Biometric active", "Memory spike +450MB"],
            ORANGE, ORANGE_TINT, delay=0.30, anim="pop_spring", focus_slot=1,
        ))
        layers.append(_make_arch_node(
            1300, 316, 440, 260, "💀", "OS LMKD Kills App", "SIGKILL",
            "Android សម្លាប់ App យើង\nរាល់ State ក្នុង RAM រលាយ!",
            ["currentOrderId = null", "PaymentBloc / Context GONE"],
            RED, RED_TINT, delay=0.45, anim="slide_right", focus_slot=2,
        ))
        layers.append(_make_callout_strip(
            770, 626, 970, 240, "⚠️",
            "អ្នកសរសេរ Code លើ iPhone 16 Pro ឬ Android 12GB មិនដែលឃើញ Bug នេះទេ!\n\nតែភ្ញៀវពិតនៅខ្មែរប្រើទូរស័ព្ទ $100–$150 ជួបរាល់ថ្ងៃ!",
            RED, RED_TINT, delay=0.60, focus_slot=3,
        ))
        packets = [
            FlyingPacket((1214, 446), (1296, 446), -38, "SIGKILL!", RED, delay=0.65, travel_dur=1.1, loop_period=2.4),
        ]
        return UTHScene(accent_rgb=RED, layers=layers, packets=packets, focus_step_sec=2.8, pan_dir=1)

    # =========================================================================
    # 13. edge1_lost_order_state — Returning to App: Cold-Start Lost Order State
    # =========================================================================
    if visual_key == "edge1_lost_order_state":
        layers = make_header_layers(
            "🫥 RAM WIPED • COLD RESTART",
            RED,
            "ត្រឡប់មក App វិញ → បើកពីទំព័រដើម → រលាយ Order ID!",
            "Volatile in-memory variables (setState / Bloc / Redux RAM) vanish on OS process death",
        )
        # Left Phone: Cold Restarted Home Screen
        ph, dp, (ix0, iy0, ix1, iy1) = make_ink_phone(370, 560, accent=RED, status_label="Cold Start")
        paste_emoji(ph, "🏠", 185, iy0 + 58, size=50)
        dp.text((86, iy0 + 104), "Splash -> Home", font=load_font(26, bold=True), fill=INK + (255,))
        dp.rounded_rectangle((ix0 + 16, iy0 + 158, ix1 - 16, iy0 + 304), radius=16, fill=RED_TINT + (255,), outline=RED + (255,), width=3)
        dp.text((40, iy0 + 180), "currentOrderId == null", font=load_font(21, mono=True, bold=True), fill=RED + (255,))
        dp.text((40, iy0 + 216), "pollingTimer == null", font=load_font(21, mono=True, bold=True), fill=RED + (255,))
        dp.text((40, iy0 + 252), "cartItems == []", font=load_font(21, mono=True, bold=True), fill=RED + (255,))
        km_ph = render_khmer_png("ភ្ញៀវឃើញតែទំព័រដើមទទេ!\n«អូហ៍! លុយ $25 បាត់ទៅណា?»", font_size=23, max_width=310, hex_color="DC2626", align="center")
        ph.alpha_composite(km_ph, (28, iy0 + 336))
        layers.append(MotionLayer(pil_to_bgra(ph), 200, 310, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=RED, border_radius=42, content_pad_br=8))

        # Right Comparison: RAM (Volatile) vs Persistent Disk (Safe)
        c1, d1 = draw_ink_card(1060, 260, border_col=RED, fill=RED_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d1, 28, 22, "VOLATILE RAM — LOST ON OS KILL", RED, (255, 255, 255), 18, 38)
        paste_emoji(c1, "💨", 1004, 44, size=38)
        km_1 = render_khmer_png(
            "• Flutter: StatefulWidget / Riverpod / Bloc (RAM only)\n"
            "• React Native: useState() / Redux store (unpersisted)\n"
            "→ OS សម្លាប់ App ភ្លាម ទិន្នន័យរលាយ 100%!",
            font_size=25, max_width=1000, hex_color="1E2430", align="left",
        )
        c1.alpha_composite(km_1, (26, 76))
        layers.append(MotionLayer(pil_to_bgra(c1), 660, 316, delay=0.28, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=RED, border_radius=24, content_pad_br=7))

        c2, d2 = draw_ink_card(1060, 260, border_col=GREEN, fill=GREEN_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d2, 28, 22, "PERSISTENT DISK — SURVIVES OS KILL", GREEN, (255, 255, 255), 18, 38)
        paste_emoji(c2, "💾", 1004, 44, size=38)
        km_2 = render_khmer_png(
            "• Save { pendingOrderId, expiresAt } ទៅ Disk មុនបើក Bank App!\n"
            "• Flutter: SharedPreferences / Hive  •  RN: MMKV / AsyncStorage\n"
            "→ App បើកឡើងវិញភ្លាម → Auto-Resume Checking Order!",
            font_size=25, max_width=1000, hex_color="1E2430", align="left",
        )
        c2.alpha_composite(km_2, (26, 76))
        layers.append(MotionLayer(pil_to_bgra(c2), 660, 610, delay=0.44, dur=0.48, anim="slide_right", focus_slot=2, glow_rgb=GREEN, border_radius=24, content_pad_br=7))
        return UTHScene(accent_rgb=RED, layers=layers, focus_step_sec=3.2, pan_dir=1)

    # =========================================================================
    # 14. edge1_persist_resume_code — Senior Fix: Persist + AppLifecycleState.resumed
    # =========================================================================
    if visual_key == "edge1_persist_resume_code":
        layers = make_header_layers(
            "💾 SENIOR FIX • PERSIST & AUTO-RESUME",
            GREEN,
            "Save pendingOrderId ទៅ Disk → Check Status ពេល App Resumed!",
            "Works on both warm resume (AppLifecycleState) AND full cold-start after OS kill",
        )
        ide = make_code_card(
            180, 312, 1020, 610, "khqr_checkout_controller.dart",
            [
                ("// 1. Persist BEFORE opening external Bank App!", "comment"),
                ("Future<void> launchBankApp(Order order) async {", "keyword"),
                ("  await prefs.setString('pending_order_id', order.id);", "highlight"),
                ("  await launchUrl(Uri.parse(order.deeplink),", "normal"),
                ("      mode: LaunchMode.externalApplication);", "normal"),
                ("}", "normal"),
                ("", "normal"),
                ("// 2. Re-check on Cold Start OR AppLifecycleState.resumed", "comment"),
                ("@override", "keyword"),
                ("void didChangeAppLifecycleState(AppLifecycleState s) {", "normal"),
                ("  if (s == AppLifecycleState.resumed) {", "highlight"),
                ("    final id = prefs.getString('pending_order_id');", "good"),
                ("    if (id != null) verifyOrderFromServer(id);", "good"),
                ("  }", "normal"),
                ("}", "normal"),
            ],
            font_size=19, badge=("FLUTTER / RN PATTERN", GREEN), delay=0.16, focus_slot=0, glow_rgb=GREEN,
        )
        # Right 2-step summary card + Flutter & React logos
        c, dc = draw_ink_card(490, 610, border_col=BLUE, fill=BLUE_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dc, 26, 24, "SURVIVES 100% CRASHES", BLUE, (255, 255, 255), 18, 38)
        km_c = render_khmer_png(
            "1. មុន launchUrl()\n   Write orderId ទៅ Disk\n\n"
            "2. ពេល App បើកវិញ\n   Cold Start / Resumed\n   សួរ GET /orders/:id\n\n"
            "3. ពេល Server ឆ្លើយ PAID\n   លុប pending_order_id\n   បង្ហាញវិក្កយបត្រភ្លាម! 🎉",
            font_size=24, max_width=440, hex_color="1E2430", align="left",
        )
        c.alpha_composite(km_c, (24, 82))
        layers.append(MotionLayer(pil_to_bgra(c), 1250, 312, delay=0.34, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=BLUE, border_radius=24, content_pad_br=7))
        layers.append(make_floating_logo("flutter", 1544, 834, size=60, delay=0.52, phase=0.0))
        layers.append(make_floating_logo("react", 1640, 834, size=60, delay=0.60, spin=True, phase=1.0))
        return UTHScene(accent_rgb=GREEN, layers=layers, ides=[ide], focus_step_sec=4.0, pan_dir=1)

    # =========================================================================
    # 15. edge2_fake_callback_danger — Edge Case #2: Never Trust ?status=success!
    # =========================================================================
    if visual_key == "edge2_fake_callback_danger":
        layers = make_header_layers(
            "🚨 EDGE CASE #2 • FAKE CALLBACK TRAP",
            RED,
            "ហាមជឿ Deep Link ?status=success ពីទូរស័ព្ទផ្ទាល់!",
            "Two fatal flaws when apps mark an order PAID from client redirect parameters",
        )
        # Flaw 1: Hacker spoofs Deep Link
        c1, d1 = draw_ink_card(740, 440, border_col=RED, fill=RED_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d1, 28, 24, "FLAW #1 — SPOOFABLE BY ANYONE", RED, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🕵️", 686, 44, size=40)
        d1.rounded_rectangle((28, 86, 712, 160), radius=14, fill=(24, 30, 44, 255))
        d1.text((46, 102), "$ adb shell am start -d \\", font=load_font(18, mono=True), fill=(148, 163, 184, 255))
        d1.text((46, 128), "  'myshop://pay?order=8421&status=success'", font=load_font(18, mono=True), fill=(254, 202, 202, 255))
        km_1 = render_khmer_png(
            "Hacker គ្រាន់តែបើក Link ក្លែងក្លាយនេះ\nApp យើងស្មានថាបង់លុយរួច → ដោះសោទំនិញហ្វ្រី!",
            font_size=26, max_width=680, hex_color="1E2430", align="left",
        )
        c1.alpha_composite(km_1, (26, 188))
        layers.append(MotionLayer(pil_to_bgra(c1), 180, 316, delay=0.16, dur=0.48, anim="slide_left", focus_slot=0, glow_rgb=RED, border_radius=24, content_pad_br=7))

        # Flaw 2: User closes Bank App before Redirect!
        c2, d2 = draw_ink_card(740, 440, border_col=ORANGE, fill=ORANGE_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(d2, 28, 24, "FLAW #2 — USER CLOSES BANK APP", ORANGE, (255, 255, 255), 18, 38)
        paste_emoji(c2, "📴", 686, 44, size=40)
        d2.rounded_rectangle((28, 86, 712, 160), radius=14, fill=CARD_WHITE + (255,), outline=ORANGE + (255,), width=2)
        d2.text((46, 112), "Bank Paid OK -> User swipes away Bank App!", font=load_font(20, bold=True), fill=ORANGE + (255,))
        km_2 = render_khmer_png(
            "ភ្ញៀវបង់លុយចប់ហើយ តែបិទ Bank App ឬដាច់ 4G\nDeep Link Redirect មិនដែលត្រឡប់មកវិញទេ!",
            font_size=26, max_width=680, hex_color="1E2430", align="left",
        )
        c2.alpha_composite(km_2, (26, 188))
        layers.append(MotionLayer(pil_to_bgra(c2), 1000, 316, delay=0.32, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=ORANGE, border_radius=24, content_pad_br=7))

        layers.append(_make_callout_strip(
            180, 804, 1560, 126, "🎯",
            "ច្បាប់ដែក៖ Deep Link Return គ្រាន់តែជាសញ្ញាដាស់ App ឲ្យសួរ Server ឡើងវិញប៉ុណ្ណោះ — មិនមែនជាភស្តុតាងបង់ប្រាក់ទេ!",
            INK, CARD_WHITE, delay=0.52, focus_slot=2,
        ))
        return UTHScene(accent_rgb=RED, layers=layers, focus_step_sec=3.2, pan_dir=1)

    # =========================================================================
    # 16. edge2_webhook_hmac_flow — Server-to-Server Webhook + HMAC-SHA256!
    # =========================================================================
    if visual_key == "edge2_webhook_hmac_flow":
        layers = make_header_layers(
            "🔐 SOURCE OF TRUTH • HMAC WEBHOOK",
            GREEN,
            "Server-to-Server Webhook + ផ្ទៀងផ្ទាត់ HMAC-SHA256!",
            "Only a cryptographically signed webhook from the Bank can transition an order to PAID",
        )
        layers.append(_make_arch_node(
            180, 330, 440, 420, "🏦", "Bank / Bakong", "SIGNED PUSH",
            "ធនាគារបាញ់ Webhook ផ្ទាល់\nមក Backend (មិនឆ្លងទូរស័ព្ទ!)",
            ["POST /webhooks/khqr", "tran_id: TXN_8421", "amount: 25.00 USD", "X-Signature: hmac_sha256"],
            ORANGE, ORANGE_TINT, delay=0.16, anim="slide_left", focus_slot=0,
        ))
        layers.append(_make_arch_node(
            740, 330, 440, 420, "🛡️", "Backend Verify", "HMAC-SHA256",
            "ផ្ទៀងផ្ទាត់ហត្ថលេខា & តម្លៃ\nប្រើ timingSafeEqual()",
            ["Compute HMAC(rawBody, key)", "Compare signature safely", "Verify amount == 25.00", "Update DB -> PAID [OK]"],
            GREEN, GREEN_TINT, delay=0.30, anim="pop_spring", focus_slot=1,
        ))
        layers.append(_make_arch_node(
            1300, 330, 440, 420, "📱", "Mobile App", "UI UPDATE",
            "App ទទួលដំណឹង PAID\nបង្ហាញវិក្កយបត្រភ្លាមៗ!",
            ["WebSocket push / Poll", "GET /orders/8421 -> PAID", "Clear pending_order_id", "Show Success Receipt!"],
            BLUE, BLUE_TINT, delay=0.44, anim="slide_right", focus_slot=2,
        ))
        layers.append(_make_callout_strip(
            180, 810, 1560, 118, "✅",
            "ទោះភ្ញៀវបិទ App ឬអស់ថ្មទូរស័ព្ទក៏ដោយ ក៏ Bank Webhook នៅតែបាញ់មក Backend ហើយបញ្ជាក់ Order = PAID ដដែល!",
            GREEN, GREEN_TINT, delay=0.60,
        ))
        packets = [
            FlyingPacket((624, 510), (736, 510), -48, "HMAC Webhook", GREEN, delay=0.55, travel_dur=1.25, loop_period=2.8),
            FlyingPacket((1184, 510), (1296, 510), -48, "Status: PAID", BLUE, delay=1.05, travel_dur=1.25, loop_period=2.8),
        ]
        return UTHScene(accent_rgb=GREEN, layers=layers, packets=packets, focus_step_sec=3.0, pan_dir=1)

    # =========================================================================
    # 17. edge2_polling_backoff_code — Bounded Polling with Backoff & Timeout
    # =========================================================================
    if visual_key == "edge2_polling_backoff_code":
        layers = make_header_layers(
            "⏱️ MOBILE UX • WEBSOCKET & BOUNDED POLLING",
            BLUE,
            "សួរ Status ដោយ Bounded Polling (2s → 3s → 5s) + Timeout!",
            "Fast UI feedback without draining battery or DDoS-ing your own backend",
        )
        ide = make_code_card(
            180, 312, 1020, 610, "poll_order_status.ts",
            [
                ("async function waitForPaid(orderId: string) {", "keyword"),
                ("  const delays = [2000, 2000, 3000, 3000, 5000, 5000];", "highlight"),
                ("  for (const ms of delays) {", "normal"),
                ("    const res = await api.get(`/orders/${orderId}`);", "normal"),
                ("    if (res.status === 'PAID') {", "good"),
                ("      await storage.remove('pending_order_id');", "good"),
                ("      return 'PAID'; // Show Receipt!", "good"),
                ("    }", "normal"),
                ("    if (res.status === 'EXPIRED') return 'EXPIRED';", "bad"),
                ("    await sleep(ms); // Respect battery & server!", "comment"),
                ("  }", "normal"),
                ("  return 'STILL_PENDING'; // Show Check Again button", "highlight"),
                ("}", "normal"),
            ],
            font_size=19, badge=("TYPESCRIPT / DART", BLUE), delay=0.16, focus_slot=0, glow_rgb=BLUE,
        )
        # Right Polling Timeline Card
        c, dc = draw_ink_card(490, 610, border_col=ORANGE, fill=CARD_WHITE, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dc, 26, 24, "SMART BACKOFF SCHEDULE", ORANGE, (255, 255, 255), 18, 38)
        ticks = [
            ("t = 0s", "WS Push or Instant Check", BLUE),
            ("t = 2s", "Fast Poll #1 (90% paid here!)", GREEN),
            ("t = 4s", "Fast Poll #2", GREEN),
            ("t = 7s", "Medium Poll #3", ORANGE),
            ("t = 12s+", "Slow Poll -> Stop at Timeout", RED),
        ]
        ty = 96
        for ts, desc, col in ticks:
            dc.rounded_rectangle((28, ty, 130, ty + 40), radius=12, fill=col + (255,))
            dc.text((42, ty + 10), ts, font=load_font(18, mono=True, bold=True), fill=(255, 255, 255, 255))
            dc.text((146, ty + 10), desc, font=load_font(18, bold=True), fill=INK + (255,))
            ty += 66
        km_note = render_khmer_png("កុំប្រើ while(true) អត់ Timeout!\nបើភ្ញៀវចេញពីអេក្រង់ ត្រូវ Cancel Timer!", font_size=23, max_width=440, hex_color="DC2626", align="left")
        c.alpha_composite(km_note, (24, 444))
        layers.append(MotionLayer(pil_to_bgra(c), 1250, 312, delay=0.34, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=ORANGE, border_radius=24, content_pad_br=7))
        layers.append(make_floating_logo("typescript", 1648, 834, size=56, delay=0.52, phase=0.5))
        return UTHScene(accent_rgb=BLUE, layers=layers, ides=[ide], focus_step_sec=3.8, pan_dir=1)

    # =========================================================================
    # 18. edge3_double_charge_race — Edge Case #3: Double-Tap & Duplicate Webhook!
    # =========================================================================
    if visual_key == "edge3_double_charge_race":
        layers = make_header_layers(
            "💥 EDGE CASE #3 • RACE CONDITION",
            RED,
            "ចុចប៊ូតុង 2 ដង ឬ Webhook មកស្ទួន → កាត់លុយជាន់គ្នា!",
            "On flaky 4G networks, retries are guaranteed — duplicate requests WILL hit your server",
        )
        # Left Card: User Double-Taps on Slow 4G
        layers.append(_make_arch_node(
            180, 326, 460, 440, "👆", "1. Flaky 4G Double-Tap", "CLIENT RACE",
            "ភ្ញៀវចុច Pay 2 ដងជាប់គ្នា\nព្រោះអត់ទាន់ឃើញ Loading!",
            ["Tap #1 -> POST /orders ($25)", "Tap #2 -> POST /orders ($25)", "2 KHQR orders created!", "Customer billed $50!"],
            RED, RED_TINT, delay=0.16, anim="slide_left", focus_slot=0,
        ))
        # Center Card: Bank Retries Webhook!
        layers.append(_make_arch_node(
            730, 326, 460, 440, "🔁", "2. Webhook Retry Storm", "NETWORK RETRY",
            "ធនាគារអត់ឃើញ 200 OK ទាន់\nក៏ផ្ញើ Webhook ដដែលមកម្តងទៀត!",
            ["Webhook #1 -> +$25 Wallet", "Response timed out (5s)", "Webhook #2 (Same tran_id)", "Naive code -> +$25 AGAIN!"],
            ORANGE, ORANGE_TINT, delay=0.30, anim="pop_spring", focus_slot=1,
        ))
        # Right Card: Financial Damage
        layers.append(_make_arch_node(
            1280, 326, 460, 440, "💸", "3. Ledger Mismatch", "INCIDENT",
            "លុយក្នុង Wallet អតិថិជនលើស\nឬកាត់លុយ 2 ដង!",
            ["Manual Bank Refund = 7 days", "Angry 1-star App Review", "Accounting Reconciliation Hell"],
            RED, CARD_WHITE, delay=0.44, anim="slide_right", focus_slot=2,
        ))
        layers.append(_make_callout_strip(
            180, 816, 1560, 114, "🔑",
            "ដំណោះស្រាយស្តង់ដារធនាគារ = Idempotency Key (Client) + Atomic Database Guard (Server)!",
            GREEN, GREEN_TINT, delay=0.60,
        ))
        packets = [
            FlyingPacket((644, 470), (726, 470), -46, "POST x2!", RED, delay=0.55, travel_dur=1.1, loop_period=2.4),
            FlyingPacket((1194, 470), (1276, 470), -46, "Webhook x2!", ORANGE, delay=0.90, travel_dur=1.1, loop_period=2.4),
        ]
        return UTHScene(accent_rgb=RED, layers=layers, packets=packets, focus_step_sec=2.9, pan_dir=1)

    # =========================================================================
    # 19. edge3_idempotency_code — Client Fix: Disable Button + UUID Idempotency-Key
    # =========================================================================
    if visual_key == "edge3_idempotency_code":
        layers = make_header_layers(
            "🔑 CLIENT DEFENSE • IDEMPOTENCY KEY",
            BLUE,
            "Disable ប៊ូតុងភ្លាម + ផ្ញើ UUID Idempotency-Key តែ 1!",
            "Retry safely on poor 4G without ever creating a duplicate checkout order",
        )
        ide = make_code_card(
            180, 314, 1020, 596, "idempotent_pay_button.dart",
            [
                ("// Generate ONCE when Checkout screen opens:", "comment"),
                ("final String idempotencyKey = const Uuid().v4();", "highlight"),
                ("bool isSubmitting = false;", "normal"),
                ("", "normal"),
                ("Future<void> onTapPay() async {", "keyword"),
                ("  if (isSubmitting) return; // Block double-tap!", "good"),
                ("  setState(() => isSubmitting = true);", "good"),
                ("  try {", "normal"),
                ("    final order = await api.post('/orders',", "normal"),
                ("      headers: {'Idempotency-Key': idempotencyKey},", "highlight"),
                ("      body: {'sku': 'dev_pro_01', 'qty': 1},", "normal"),
                ("    );", "normal"),
                ("    await launchBankApp(order);", "normal"),
                ("  } finally { setState(() => isSubmitting = false); }", "normal"),
                ("}", "normal"),
            ],
            font_size=19, badge=("UUID V4 GUARD", BLUE), delay=0.16, focus_slot=0, glow_rgb=BLUE,
        )
        # Right Diagram: Same Key -> Same Order
        c, dc = draw_ink_card(490, 596, border_col=GREEN, fill=GREEN_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dc, 26, 24, "SAME KEY = SAME ORDER", GREEN, (255, 255, 255), 18, 38)
        dc.rounded_rectangle((28, 90, 462, 166), radius=14, fill=CARD_WHITE + (255,), outline=BLUE + (255,), width=2)
        dc.text((44, 106), "Retry #1: Key = 9b1deb4d", font=load_font(18, mono=True, bold=True), fill=BLUE + (255,))
        dc.text((44, 134), "-> Creates Order #8421", font=load_font(18, bold=True), fill=GREEN + (255,))
        dc.rounded_rectangle((28, 188, 462, 264), radius=14, fill=CARD_WHITE + (255,), outline=BLUE + (255,), width=2)
        dc.text((44, 204), "Retry #2: Key = 9b1deb4d", font=load_font(18, mono=True, bold=True), fill=BLUE + (255,))
        dc.text((44, 232), "-> Returns SAME #8421!", font=load_font(18, bold=True), fill=GREEN + (255,))
        km_c = render_khmer_png(
            "ទោះសេវា 4G ដាច់ ហើយ App Retry 3 ដង\nServer ឃើញ Key ដដែល → ផ្ញើ KHQR ចាស់មកវិញ\nគ្មានការបង្កើត Order ថ្មីស្ទួនឡើយ! ✅",
            font_size=24, max_width=440, hex_color="1E2430", align="left",
        )
        c.alpha_composite(km_c, (24, 294))
        layers.append(MotionLayer(pil_to_bgra(c), 1250, 314, delay=0.34, dur=0.48, anim="slide_right", focus_slot=1, glow_rgb=GREEN, border_radius=24, content_pad_br=7))
        layers.append(make_floating_logo("dart", 1648, 822, size=56, delay=0.52, phase=0.7))
        return UTHScene(accent_rgb=BLUE, layers=layers, ides=[ide], focus_step_sec=3.8, pan_dir=1)

    # =========================================================================
    # 20. edge3_atomic_state_machine — Server DB Fix: UNIQUE(tran_id) + Atomic SQL
    # =========================================================================
    if visual_key == "edge3_atomic_state_machine":
        layers = make_header_layers(
            "🏛️ DATABASE DEFENSE • ATOMIC STATE MACHINE",
            GREEN,
            "UNIQUE(tran_id) + UPDATE ... WHERE status = 'PENDING'!",
            "Database-level atomicity makes duplicate webhooks 100% harmless",
        )
        # Top State Machine Diagram Card
        sm, dsm = draw_ink_card(1560, 200, border_col=INK, fill=CARD_WHITE, radius=24, border_w=4, shadow_offset=7)
        states = [
            ("CREATED", INK_MUTED, CARD_WHITE, 70),
            ("PENDING", ORANGE, ORANGE_TINT, 450),
            ("PAID (OK)", GREEN, GREEN_TINT, 850),
            ("EXPIRED / FAILED", RED, RED_TINT, 1210),
        ]
        for lbl, col, tint, sx in states:
            bw = 280 if lbl != "EXPIRED / FAILED" else 290
            dsm.rounded_rectangle((sx, 54, sx + bw, 134), radius=20, fill=tint + (255,), outline=col + (255,), width=4)
            dsm.text((sx + 34, 80), lbl, font=load_font(24, bold=True), fill=col + (255,))
        # Arrows between states
        dsm.line((356, 94, 442, 94), fill=INK + (255,), width=4)
        dsm.line((736, 94, 842, 94), fill=GREEN + (255,), width=4)
        dsm.text((66, 152), "One-way transitions only! Once PAID, duplicate webhooks are safely ignored with HTTP 200 OK.", font=load_font(20, bold=True), fill=INK_MUTED + (255,))
        layers.append(MotionLayer(pil_to_bgra(sm), 180, 306, delay=0.14, dur=0.45, anim="slide_up", focus_slot=0, glow_rgb=ORANGE, border_radius=24, content_pad_br=7))

        # Bottom Atomic SQL Code Card
        ide = make_code_card(
            180, 546, 1560, 386, "webhook_atomic_update.sql",
            [
                ("-- 1. Enforce unique transaction reference at DB level:", "comment"),
                ("ALTER TABLE orders ADD CONSTRAINT uq_tran_id UNIQUE (tran_id);", "keyword"),
                ("", "normal"),
                ("-- 2. Atomic conditional update (prevents race condition!):", "comment"),
                ("UPDATE orders", "normal"),
                ("   SET status = 'PAID', paid_at = NOW()", "good"),
                (" WHERE tran_id = $1 AND status = 'PENDING'", "highlight"),
                (" RETURNING id, user_id, amount;", "good"),
                ("-- If 0 rows updated -> Duplicate Webhook! Skip credit & return HTTP 200 OK!", "comment"),
            ],
            font_size=21, badge=("ATOMIC POSTGRES / MYSQL", GREEN), delay=0.30, focus_slot=1, glow_rgb=GREEN,
        )
        return UTHScene(accent_rgb=GREEN, layers=layers, ides=[ide], focus_step_sec=3.6, pan_dir=1)

    # =========================================================================
    # 21. summary_full_sequence — Full End-to-End Under-the-Hood Sequence!
    # =========================================================================
    if visual_key == "summary_full_sequence":
        layers = make_header_layers(
            "🗺️ COMPLETE BLUEPRINT • END-TO-END FLOW",
            BLUE,
            "រូបភាពធំទាំងមូល — ពីចុច Pay រហូតដល់ PAID 100%!",
            "The complete production KHQR payment architecture in 6 synchronized hops",
        )
        # 3 Columns: Mobile App | Backend Server | Bank / Bakong
        cols = [
            (180, "📱", "Mobile App", BLUE, BLUE_TINT, 0),
            (740, "🖥️", "Backend + DB", GREEN, GREEN_TINT, 1),
            (1300, "🏦", "Bank / Bakong", ORANGE, ORANGE_TINT, 2),
        ]
        for cx, em, title, col, tint, slot in cols:
            box, db = draw_ink_card(440, 560, border_col=col, fill=tint, radius=24, border_w=4, shadow_offset=7)
            db.rounded_rectangle((0, 0, 439, 58), radius=24, fill=col + (255,))
            db.rectangle((0, 30, 439, 58), fill=col + (255,))
            paste_emoji(box, em, 38, 30, size=28)
            db.text((64, 15), title, font=load_font(24, bold=True), fill=(255, 255, 255, 255))
            if slot == 0:
                km = render_khmer_png(
                    "1. ផ្ញើ POST /orders\n   (+ UUID Idempotency)\n\n"
                    "3. Save orderId -> Disk\n   បើក Bank Deep Link\n\n"
                    "6. Resumed / Poll / WS\n   បង្ហាញ PAID Receipt 🎉",
                    font_size=23, max_width=396, hex_color="1E2430", align="left",
                )
            elif slot == 1:
                km = render_khmer_png(
                    "2. គណនាតម្លៃពី DB\n   Save PENDING + KHQR\n\n"
                    "5. ទទួល Bank Webhook\n   ផ្ទៀងផ្ទាត់ HMAC-SHA256\n\n"
                    "   Atomic DB -> PAID ✅\n   (Ignore duplicates!)",
                    font_size=23, max_width=396, hex_color="1E2430", align="left",
                )
            else:
                km = render_khmer_png(
                    "4. ភ្ញៀវបញ្ជាក់ PIN/FaceID\n   កាត់លុយពិតតាម KHQR\n\n"
                    "5. បាញ់ Signed Webhook\n   ផ្ទាល់មក Backend Server\n\n"
                    "   Retry រហូតបាន 200 OK",
                    font_size=23, max_width=396, hex_color="1E2430", align="left",
                )
            box.alpha_composite(km, (22, 82))
            layers.append(MotionLayer(pil_to_bgra(box), cx, 326, delay=0.14 + slot * 0.14, dur=0.45, anim="slide_up", focus_slot=slot, glow_rgb=col, border_radius=24, content_pad_br=7))

        packets = [
            FlyingPacket((624, 420), (736, 420), -44, "1. POST /orders", BLUE, delay=0.45, travel_dur=1.1, loop_period=3.2),
            FlyingPacket((736, 510), (624, 510), 42, "2. KHQR + Link", ORANGE, delay=0.90, travel_dur=1.1, loop_period=3.2),
            FlyingPacket((1296, 630), (1184, 630), -48, "5. HMAC Webhook", GREEN, delay=1.40, travel_dur=1.1, loop_period=3.2),
            FlyingPacket((736, 760), (624, 760), 44, "6. PAID [OK]", GREEN, delay=1.85, travel_dur=1.1, loop_period=3.2),
        ]
        return UTHScene(accent_rgb=BLUE, layers=layers, packets=packets, focus_step_sec=3.0, pan_dir=1)

    # =========================================================================
    # 22. outro_khqr_checklist — 5-Point Screenshot-Worthy Production Checklist!
    # =========================================================================
    if visual_key == "outro_khqr_checklist":
        layers = make_header_layers(
            "📸 PAUSE & SCREENSHOT • 5-POINT CHECKLIST",
            GREEN,
            "Checklist ទាំង 5 មុន Release KHQR Payment ទៅ Production!",
            "Save this cheat sheet for Flutter, React Native, iOS, and Android payment integrations",
        )
        items = [
            ("01", "Server-First KHQR", "គណនាតម្លៃ & បង្កើត KHQR លើ Server ជានិច្ច + កំណត់ TTL 5–10 នាទី", BLUE, BLUE_TINT),
            ("02", "Deep Link + Fallback", "ប្រកាស <queries> / Info.plist + មាន Fallback KHQR & Save Image", VIOLET, VIOLET_TINT),
            ("03", "Survive OS Kill", "Save pendingOrderId ទៅ Disk មុនបើក Bank App → Check វិញពេល Resumed", ORANGE, ORANGE_TINT),
            ("04", "HMAC Webhook Truth", "ហាមជឿ ?status=success ពី Client — ផ្ទៀងផ្ទាត់ HMAC-SHA256 លើ Server", GREEN, GREEN_TINT),
            ("05", "Idempotent & Atomic", "Disable ប៊ូតុង + UUID Idempotency-Key + SQL WHERE status = 'PENDING'", RED, RED_TINT),
        ]
        for idx, (num, tag, desc, col, tint) in enumerate(items):
            cy = 304 + idx * 128
            row, dr = draw_ink_card(1560, 110, border_col=col, fill=tint, radius=20, border_w=3, shadow_offset=6)
            dr.rounded_rectangle((16, 18, 92, 92), radius=16, fill=col + (255,))
            dr.text((34, 37), num, font=load_font(30, bold=True), fill=(255, 255, 255, 255))
            _draw_pill(dr, 114, 36, tag, col, (255, 255, 255), 18, 38)
            km = render_khmer_png(desc, font_size=26, max_width=1090, hex_color="1E2430", align="left")
            row.alpha_composite(km, (424, max(8, (110 - km.height) // 2)))
            layers.append(MotionLayer(
                pil_to_bgra(row), 180, cy, delay=0.14 + idx * 0.12, dur=0.42,
                anim="slide_left", focus_slot=idx, glow_rgb=col, border_radius=20, content_pad_br=6,
            ))
        return UTHScene(accent_rgb=GREEN, layers=layers, focus_step_sec=2.4, pan_dir=1)

    # =========================================================================
    # 23. outro_cta_vote — Like, Share, Subscribe + Next Episode Vote!
    # =========================================================================
    if visual_key == "outro_cta_vote":
        layers: List[MotionLayer] = []
        hero, dh = draw_ink_card(1560, 320, border_col=INK, fill=CARD_WHITE, radius=28, border_w=4, shadow_offset=8)
        _draw_pill(dh, 560, 26, "THANKS FOR WATCHING • UNDER THE HOOD", ORANGE, (255, 255, 255), 18, 38)
        km_h = render_khmer_png(
            "🙏 អរគុណសម្រាប់ការទស្សនា! កុំភ្លេច Like, Share & Subscribe!",
            font_size=44, max_width=1460, hex_color="1E2430", align="center", font_name="Battambang-Bold",
        )
        hero.alpha_composite(km_h, (50, 96))
        km_sub = render_khmer_png(
            "Comment បោះឆ្នោតខាងក្រោម៖ តើវីដេអូក្រោយចង់មើលប្រធានបទមួយណា?",
            font_size=30, max_width=1460, hex_color="EA580C", align="center", font_name="Battambang-Bold",
        )
        hero.alpha_composite(km_sub, (50, 198))
        layers.append(MotionLayer(pil_to_bgra(hero), 180, 128, delay=0.06, dur=0.48, anim="pop_spring", content_pad_br=8))

        # Two Vote Cards for Next Episode
        v1, dv1 = draw_ink_card(740, 310, border_col=BLUE, fill=BLUE_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dv1, 28, 24, "COMMENT: 1", BLUE, (255, 255, 255), 20, 42)
        paste_emoji(v1, "🎯", 680, 46, size=44)
        km_v1 = render_khmer_png(
            "5 កំហុសដែលធ្វើឲ្យ Junior Mobile Dev\nធ្លាក់ Technical Interview នៅភ្នំពេញ!",
            font_size=30, max_width=680, hex_color="1E2430", align="left",
        )
        v1.alpha_composite(km_v1, (26, 98))
        layers.append(MotionLayer(pil_to_bgra(v1), 180, 496, delay=0.28, dur=0.46, anim="slide_left", focus_slot=0, glow_rgb=BLUE, border_radius=24, content_pad_br=7))

        v2, dv2 = draw_ink_card(740, 310, border_col=ORANGE, fill=ORANGE_TINT, radius=24, border_w=4, shadow_offset=7)
        _draw_pill(dv2, 28, 24, "COMMENT: 2", ORANGE, (255, 255, 255), 20, 42)
        paste_emoji(v2, "🚀", 680, 46, size=44)
        km_v2 = render_khmer_png(
            "7 មូលហេតុដែល Google Play & App Store\nReject កម្មវិធីដំបូងរបស់អ្នក (វិធី Pass!)",
            font_size=30, max_width=680, hex_color="1E2430", align="left",
        )
        v2.alpha_composite(km_v2, (26, 98))
        layers.append(MotionLayer(pil_to_bgra(v2), 1000, 496, delay=0.42, dur=0.46, anim="slide_right", focus_slot=1, glow_rgb=ORANGE, border_radius=24, content_pad_br=7))

        # Floating Animated Official Brand Logos along bottom
        for idx, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False), ("typescript", False)]):
            layers.append(make_floating_logo(nm, 340 + idx * 230, 868, size=62, delay=0.55 + idx * 0.06, spin=sp, phase=idx * 0.8))
        return UTHScene(accent_rgb=ORANGE, layers=layers, focus_step_sec=2.8, pan_dir=1)

    raise ValueError(f"Unknown Topic 4 visual key: {visual_key}")

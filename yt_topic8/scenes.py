"""
YouTube Topic 8 — All 12 Animated Stickman Explainer Scenes (100% Voice-Synced!)
Topic: Google Play & App Store បដិសេធ App?! មូលហេតុទាំង ៧ ដែល Junior ជាប់គាំង (វិធី Pass ភ្លាម!)
Skill: https://github.com/azeemgujjar/stickman-animation-video-generator-prompt
"""

from __future__ import annotations

from typing import List, Tuple

from PIL import Image, ImageDraw

from engine_stickman import (
    CARD_CREAM,
    INK_AMBER,
    INK_AMBER_FILL,
    INK_BLACK,
    INK_BLUE,
    INK_BLUE_FILL,
    INK_GREEN,
    INK_GREEN_FILL,
    INK_MUTED,
    INK_PURPLE,
    INK_PURPLE_FILL,
    INK_RED,
    INK_RED_FILL,
    INK_TEAL,
    INK_TEAL_FILL,
    InkArrow,
    MotionLayer,
    StickmanActor,
    StickmanScene,
    draw_ink_pill,
    draw_kraft_card,
    draw_rubber_stamp,
    load_font,
    make_floating_logo,
    make_stickman_header,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _stacked_reason_card(
    w: int,
    h: int,
    pill_text: str,
    emoji: str,
    khmer_body: str,
    code_hint: str,
    col: Tuple[int, int, int],
    fill: Tuple[int, int, int],
) -> Image.Image:
    c, d = draw_kraft_card(w, h, ink_col=col, fill=fill, radius=20, shadow_offset=7)
    pw = draw_ink_pill(d, 24, 18, pill_text, col, (255, 255, 255), font_size=17, height=34)
    if code_hint:
        f_hint = load_font(17, mono=True, bold=True)
        d.text((24 + pw + 18, 25), code_hint, font=f_hint, fill=INK_MUTED + (255,))
    paste_emoji(c, emoji, w - 46, 36, size=38)
    km = render_khmer_png(khmer_body, font_size=26, max_width=w - 56, hex_color="1C1917", align="left")
    # Center body vertically in lower portion of card with clean margins
    body_y = max(62, 62 + (h - 74 - km.height) // 2)
    c.alpha_composite(km, (24, body_y))
    return c


def _checklist_row(
    num: str,
    tag: str,
    desc_km: str,
    y: int,
    col: Tuple[int, int, int],
    fill: Tuple[int, int, int],
    focus_slot: int,
    delay: float,
) -> MotionLayer:
    w, h = 1350, 104
    c, d = draw_kraft_card(w, h, ink_col=col, fill=fill, radius=18, shadow_offset=6)
    d.rounded_rectangle((16, 16, 86, 86), radius=14, fill=col + (255,), outline=INK_BLACK + (255,), width=2)
    fn = load_font(30, bold=True)
    bb = d.textbbox((0, 0), num, font=fn)
    d.text((51 - (bb[2] - bb[0]) // 2, 51 - (bb[3] - bb[1]) // 2 - 3), num, font=fn, fill=(255, 255, 255, 255))
    draw_ink_pill(d, 104, 34, tag, col, (255, 255, 255), font_size=16, height=34)
    km = render_khmer_png(desc_km, font_size=24, max_width=940, hex_color="1C1917", align="left")
    c.alpha_composite(km, (382, (h - km.height) // 2))
    return MotionLayer(
        pil_to_bgra(c), 390, y, delay=delay, dur=0.36, anim="slide_left",
        focus_slot=focus_slot, glow_rgb=col, border_radius=18, content_pad_br=6,
    )


def build_topic8_scene(visual_key: str) -> StickmanScene:
    # =========================================================================
    # 01. hook_rejection_email — Dramatic Dual-Stickman Rejection Email Shock!
    # =========================================================================
    if visual_key == "hook_rejection_email":
        layers = make_stickman_header(
            "STICKMAN REALITY  •  FIRST APP SUBMISSION",
            INK_RED,
            "ខំសរសេរកូដ 3 ខែ... ស្អែកឡើងលោត Email ក្រហម៖ REJECTED!",
            "The painful moment almost every junior mobile dev experiences on their first launch",
        )
        # Slot 0: Giant Store Rejection Email Card in Center Stage!
        c0, d0 = draw_kraft_card(1060, 290, ink_col=INK_RED, fill=CARD_CREAM, radius=22, shadow_offset=8, accent_bar_h=52, accent_col=INK_RED)
        d0.text((24, 15), "INBOX  •  App Store Connect / Google Play Console", font=load_font(19, bold=True), fill=(255, 255, 255, 255))
        d0.text((28, 72), "Subject: Action Required — Your App Submission Was Rejected", font=load_font(22, bold=True), fill=INK_RED + (255,))
        d0.line((26, 108, 1030, 108), fill=(215, 200, 182, 255), width=2)
        km0 = render_khmer_png(
            "• Guideline 2.1 — Performance / Login Required\n"
            "• Guideline 5.1.1 — Data Privacy & Account Deletion\n"
            "• Play Console — Production Access Denied (12 Testers)",
            font_size=25, max_width=700, hex_color="1C1917", align="left",
        )
        c0.alpha_composite(km0, (28, 122))
        stamp = draw_rubber_stamp("REJECTED!", INK_RED, 250, 74, angle_deg=-13.0)
        c0.alpha_composite(stamp, (740, 124))
        layers.append(MotionLayer(pil_to_bgra(c0), 430, 304, delay=0.14, dur=0.42, anim="pop", focus_slot=0, glow_rgb=INK_RED, border_radius=22, content_pad_br=8))

        # Slot 1: 80% Junior Reality Banner right underneath!
        c1, d1 = draw_kraft_card(1060, 226, ink_col=INK_AMBER, fill=INK_AMBER_FILL, radius=22, shadow_offset=8)
        draw_ink_pill(d1, 28, 22, "THE 80% JUNIOR TRUTH", INK_AMBER, (255, 255, 255), font_size=18, height=36)
        paste_emoji(c1, "💡", 1004, 42, size=42)
        km1 = render_khmer_png(
            "ជាង 80% នៃ Junior Mobile Dev នៅកម្ពុជា ត្រូវ Store បដិសេធលើកដំបូង!\n"
            "មិនមែនមកពីកូដអ្នកមិនល្អទេ — តែមកពីអត់ដឹងច្បាប់ Store ទាំង ៧ នេះ!",
            font_size=28, max_width=1000, hex_color="1C1917", align="left",
        )
        c1.alpha_composite(km1, (28, 76))
        layers.append(MotionLayer(pil_to_bgra(c1), 430, 622, delay=0.26, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=INK_AMBER, border_radius=22, content_pad_br=8))

        actors = [
            StickmanActor(
                x=275, floor_y=892, scale=1.08, facing=1,
                slot_poses={0: "shocked", 1: "pointing"},
                slot_targets={0: (700, 440), 1: (700, 720)},
                slot_badges={0: ("3 MONTHS?!", INK_RED), 1: ("7 RULES!", INK_AMBER)},
                shirt_accent=INK_BLUE,
            ),
            StickmanActor(
                x=1645, floor_y=892, scale=1.06, facing=-1, is_reviewer=True,
                slot_poses={0: "reviewer_reject", 1: "thinking"},
                slot_targets={0: (1100, 440), 1: (1100, 720)},
                slot_badges={0: ("DENIED!", INK_RED), 1: ("READ POLICY", INK_BLACK)},
                shirt_accent=INK_RED,
            ),
        ]
        return StickmanScene(accent_rgb=INK_RED, layers=layers, actors=actors)

    # =========================================================================
    # 02. hook_title_stickman — Main Stickman Explainer Title Poster
    # =========================================================================
    if visual_key == "hook_title_stickman":
        layers: List[MotionLayer] = []
        # Slot 0: Big Kraft Poster Hero Title Card
        hero, dh = draw_kraft_card(1160, 420, ink_col=INK_BLACK, fill=CARD_CREAM, radius=26, shadow_offset=10, accent_bar_h=58, accent_col=INK_RED)
        dh.text((310, 17), "STICKMAN EXPLAINER  •  APP LAUNCH SURVIVAL GUIDE", font=load_font(20, bold=True), fill=(255, 255, 255, 255))
        km_t1 = render_khmer_png("Google Play & App Store បដិសេធ App?!", font_size=52, max_width=1080, hex_color="D62828", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_t1, ((1160 - km_t1.width) // 2, 96))
        km_t2 = render_khmer_png("មូលហេតុទាំង ៧ ដែល Junior ជាប់គាំង & វិធី Pass ភ្លាម!", font_size=36, max_width=1080, hex_color="1C1917", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_t2, ((1160 - km_t2.width) // 2, 206))
        dh.rounded_rectangle((110, 314, 1050, 380), radius=16, fill=INK_AMBER_FILL + (255,), outline=INK_AMBER + (255,), width=3)
        dh.text((150, 336), "Demo Login  •  Privacy  •  12 Testers  •  KHQR vs IAP  •  WebView  •  Assets", font=load_font(22, bold=True), fill=INK_BLACK + (255,))
        layers.append(MotionLayer(pil_to_bgra(hero), 380, 128, delay=0.06, dur=0.45, anim="pop", focus_slot=0, glow_rgb=INK_RED, border_radius=26, content_pad_br=10))

        # Slot 1: Works for Every Stack Strip!
        bar, db = draw_kraft_card(1160, 214, ink_col=INK_GREEN, fill=INK_GREEN_FILL, radius=24, shadow_offset=8)
        km_b = render_khmer_png("អនុវត្តបានគ្រប់ Stack — ដឹងមុន Upload ធានាសន្សំពេលរាប់សប្តាហ៍!", font_size=28, max_width=1100, hex_color="1C1917", align="center")
        bar.alpha_composite(km_b, ((1160 - km_b.width) // 2, 20))
        pills = [("Flutter / Dart", INK_BLUE), ("React Native", INK_PURPLE), ("iOS SwiftUI", INK_AMBER), ("Android Kotlin", INK_GREEN)]
        for i, (lbl, col) in enumerate(pills):
            px = 42 + i * 276
            db.rounded_rectangle((px, 102, px + 252, 178), radius=16, fill=CARD_CREAM + (255,), outline=col + (255,), width=3)
            db.text((px + 72, 128), lbl, font=load_font(21, bold=True), fill=col + (255,))
        layers.append(MotionLayer(pil_to_bgra(bar), 380, 594, delay=0.22, dur=0.42, anim="slide_up", focus_slot=1, glow_rgb=INK_GREEN, border_radius=24, content_pad_br=8))

        # Floating official transparent logos inside stack pills!
        for i, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False)]):
            layers.append(make_floating_logo(nm, 422 + i * 276 + 34, 734, size=46, delay=0.34 + i * 0.06, spin=sp, phase=i * 0.9))

        actors = [
            StickmanActor(
                x=250, floor_y=892, scale=1.10, facing=1,
                slot_poses={0: "waving", 1: "celebrate"},
                slot_badges={0: ("LET'S GO!", INK_BLUE), 1: ("SAVE WEEKS!", INK_GREEN)},
                shirt_accent=INK_BLUE,
            ),
            StickmanActor(
                x=1670, floor_y=892, scale=1.06, facing=-1, is_reviewer=True,
                slot_poses={0: "detective", 1: "reviewer_approve"},
                slot_badges={0: ("APP REVIEW", INK_RED), 1: ("APPROVED!", INK_GREEN)},
                shirt_accent=INK_GREEN,
            ),
        ]
        return StickmanScene(accent_rgb=INK_AMBER, layers=layers, actors=actors)

    # =========================================================================
    # 03. reason1_no_demo_login — Reason #1: Login / +855 SMS OTP Trap!
    # =========================================================================
    if visual_key == "reason1_no_demo_login":
        layers = make_stickman_header(
            "REASON #1  •  GUIDELINE 2.1 / PLAY APP ACCESS",
            INK_RED,
            "មូលហេតុ #1៖ ទាមទារ Login / SMS OTP (+855) គ្មាន Demo Account!",
            "The #1 fastest instant rejection for Cambodian apps using local phone numbers",
        )
        cards = [
            (0, "1A • THE TRAP", "🔐", "App បង្ខំឲ្យ Login ឬបញ្ចូលលេខទូរស័ព្ទខ្មែរ (+855) ទទួល SMS OTP\nតែ Junior Upload ទៅទទេៗ ភ្លេចផ្តល់គណនីតេស្តឲ្យ Reviewer!", "login_required = true", INK_RED, INK_RED_FILL),
            (1, "1B • REVIEWER IN USA", "🇺🇸", "អ្នកត្រួតពិនិត្យ Apple / Google នៅអាមេរិក គ្មានស៊ីម Smart ឬ Cellcard ទេ!\nចូល App មិនបាន ត្រឹម 30 វិនាទី គេចុច Reject Guideline 2.1 ភ្លាម!", "Error: Guideline 2.1", INK_AMBER, INK_AMBER_FILL),
            (2, "1C • HOW TO PASS FIRST TRY", "✅", "បង្កើតគណនី Reviewer ពិសេស (reviewer@demo.com) + Fixed OTP (123456)\nហើយសរសេរប្រាប់លម្អិតក្នុងប្រអប់ App Review Notes / App Access!", "Review Notes -> PASS!", INK_GREEN, INK_GREEN_FILL),
        ]
        for slot, pill, em, body, hint, col, fill in cards:
            y = 304 + slot * 198
            im = _stacked_reason_card(1320, 178, pill, em, body, hint, col, fill)
            layers.append(MotionLayer(pil_to_bgra(im), 420, y, delay=0.12 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=270, floor_y=892, scale=1.10, facing=1,
                slot_poses={0: "facepalm", 1: "shocked", 2: "celebrate"},
                slot_targets={0: (480, 390), 1: (480, 590), 2: (480, 790)},
                slot_badges={0: ("NO SIM!", INK_RED), 1: ("30s REJECT!", INK_AMBER), 2: ("OTP: 123456", INK_GREEN)},
                shirt_accent=INK_BLUE,
            )
        ]
        return StickmanScene(accent_rgb=INK_RED, layers=layers, actors=actors)

    # =========================================================================
    # 04. reason2_privacy_account_delete — Reason #2: Privacy & Delete Account!
    # =========================================================================
    if visual_key == "reason2_privacy_account_delete":
        layers = make_stickman_header(
            "REASON #2  •  PRIVACY POLICY & GUIDELINE 5.1.1(v)",
            INK_PURPLE,
            "មូលហេតុ #2៖ ខ្វះ Privacy Policy ឬអត់មានប៊ូតុង Delete Account!",
            "Both Apple and Google strictly enforce honest Data Safety and in-app account deletion",
        )
        cards = [
            (0, "2A • DATA SAFETY MISMATCH", "🕵️", "App ប្រើ Firebase Analytics, Google Sign-In ឬ Crashlytics\nតែពេលបំពេញទម្រង់ Store ចុចថា 'No Data Collected' → ស្កេនដឹងភ្លាម!", "SDK Scan Mismatch!", INK_PURPLE, INK_PURPLE_FILL),
            (1, "2B • NO DELETE ACCOUNT BUTTON", "🗑️", "បើ App អនុញ្ញាតឲ្យ Sign Up បង្កើតគណនីបាន ទាំង Apple & Google\nតម្រូវដាច់ខាតឲ្យមានប៊ូតុង Delete Account ផ្ទាល់ក្នុង App (មិនមែនឲ្យផ្ញើ Email ទេ!)", "Guideline 5.1.1(v)", INK_RED, INK_RED_FILL),
            (2, "2C • HOW TO PASS FIRST TRY", "🛡️", "Host ទំព័រ Privacy Policy ជា HTTPS លើ GitHub Pages ឬ Website ផ្ទាល់ខ្លួន\nហើយដាក់ប៊ូតុង Delete Account ក្នុង Settings ឲ្យលុបទិន្នន័យបានពិតប្រាកដ!", "HTTPS + Real Delete", INK_GREEN, INK_GREEN_FILL),
        ]
        for slot, pill, em, body, hint, col, fill in cards:
            y = 304 + slot * 198
            im = _stacked_reason_card(1310, 178, pill, em, body, hint, col, fill)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.12 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=1635, floor_y=892, scale=1.10, facing=-1,
                slot_poses={0: "detective", 1: "shocked", 2: "celebrate"},
                slot_targets={0: (1400, 390), 1: (1400, 590), 2: (1400, 790)},
                slot_badges={0: ("DATA AUDIT", INK_PURPLE), 1: ("5.1.1 REJECT", INK_RED), 2: ("COMPLIANT!", INK_GREEN)},
                shirt_accent=INK_PURPLE,
            )
        ]
        return StickmanScene(accent_rgb=INK_PURPLE, layers=layers, actors=actors)

    # =========================================================================
    # 05. reason3_permissions_crash — Reason #3: Vague Permissions & Crashes!
    # =========================================================================
    if visual_key == "reason3_permissions_crash":
        layers = make_stickman_header(
            "REASON #3  •  PERMISSIONS & LAUNCH STABILITY",
            INK_AMBER,
            "មូលហេតុ #3៖ សុំសិទ្ធិពន្យល់ខ្លីពេក & Crash លើ iPad / Android ថ្មី!",
            "Why 'App needs camera' and untested release builds cause instant rejections",
        )
        # Slot 0 (top-left of right stage): Vague Permission
        c0, d0 = draw_kraft_card(640, 330, ink_col=INK_AMBER, fill=INK_AMBER_FILL, radius=22, shadow_offset=7)
        draw_ink_pill(d0, 22, 20, "3A • VAGUE PERMISSION TEXT", INK_AMBER, (255, 255, 255), font_size=17, height=34)
        paste_emoji(c0, "📷", 590, 38, size=38)
        d0.rounded_rectangle((22, 74, 616, 152), radius=12, fill=CARD_CREAM + (255,), outline=INK_RED + (255,), width=2)
        d0.text((38, 92), 'NSCameraUsageDescription:', font=load_font(17, mono=True, bold=True), fill=INK_MUTED + (255,))
        d0.text((38, 118), '"App needs camera"   <-- REJECTED!', font=load_font(18, mono=True, bold=True), fill=INK_RED + (255,))
        km0 = render_khmer_png("សុំសិទ្ធិ Camera / Location / Contacts\nតែមិនប្រាប់មូលហេតុច្បាស់លាស់ឲ្យអ្នកប្រើ!", font_size=24, max_width=590, hex_color="1C1917", align="left")
        c0.alpha_composite(km0, (24, 174))
        layers.append(MotionLayer(pil_to_bgra(c0), 420, 304, delay=0.12, dur=0.40, anim="pop", focus_slot=0, glow_rgb=INK_AMBER, border_radius=22, content_pad_br=7))

        # Slot 1 (top-right): iPad & Release Crash
        c1, d1 = draw_kraft_card(640, 330, ink_col=INK_RED, fill=INK_RED_FILL, radius=22, shadow_offset=7)
        draw_ink_pill(d1, 22, 20, "3B • IPAD & RELEASE CRASH", INK_RED, (255, 255, 255), font_size=17, height=34)
        paste_emoji(c1, "💥", 590, 38, size=38)
        d1.rounded_rectangle((22, 74, 616, 152), radius=12, fill=CARD_CREAM + (255,), outline=INK_RED + (255,), width=2)
        d1.text((38, 90), 'Tested on: iPad Air + IPv6 + Android 14+', font=load_font(17, mono=True, bold=True), fill=INK_BLACK + (255,))
        d1.text((38, 118), 'Result: Null crash / Broken layout!', font=load_font(18, mono=True, bold=True), fill=INK_RED + (255,))
        km1 = render_khmer_png("Debug ដើរស្រួល តែ Release Build Crash!\nឬបែក Layout ពេល Reviewer បើកលើ iPad!", font_size=24, max_width=590, hex_color="1C1917", align="left")
        c1.alpha_composite(km1, (24, 174))
        layers.append(MotionLayer(pil_to_bgra(c1), 1094, 304, delay=0.22, dur=0.40, anim="pop", focus_slot=1, glow_rgb=INK_RED, border_radius=22, content_pad_br=7))

        # Slot 2 (bottom wide): The Pro Fix!
        c2 = _stacked_reason_card(
            1314, 198,
            "3C • PRO FIX BEFORE SUBMIT", "🛠️",
            "សរសេរប្រាប់មូលហេតុច្បាស់ (ឧ. 'Used to scan KHQR & receipts') • លុបសិទ្ធិណាមិនប្រើចេញ\nហើយតេស្ត Release APK / TestFlight លើទូរស័ព្ទពិត & iPad Simulator មុន Upload!",
            "Clear Purpose + Release Test", INK_GREEN, INK_GREEN_FILL,
        )
        layers.append(MotionLayer(pil_to_bgra(c2), 420, 668, delay=0.32, dur=0.40, anim="slide_up", focus_slot=2, glow_rgb=INK_GREEN, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=270, floor_y=892, scale=1.10, facing=1,
                slot_poses={0: "thinking", 1: "shocked", 2: "typing"},
                slot_targets={0: (560, 420), 1: (1200, 420), 2: (700, 760)},
                slot_badges={0: ("WHY CAMERA?", INK_AMBER), 1: ("CRASHED!", INK_RED), 2: ("TEST RELEASE", INK_GREEN)},
                shirt_accent=INK_AMBER,
            )
        ]
        return StickmanScene(accent_rgb=INK_AMBER, layers=layers, actors=actors)

    # =========================================================================
    # 06. reason4_google_12_testers — Reason #4: Google Play 12 Testers / 14 Days!
    # =========================================================================
    if visual_key == "reason4_google_12_testers":
        layers = make_stickman_header(
            "REASON #4  •  GOOGLE PLAY CLOSED TESTING POLICY",
            INK_BLUE,
            "មូលហេតុ #4៖ ច្បាប់ Google Play 12 Testers ជាប់គ្នា 14 ថ្ងៃពេញ!",
            "The biggest surprise blocking personal Google Play developer accounts in Cambodia",
        )
        cols = [
            (180, "STEP 1 • SHOCK", "🚫", "Personal Account", INK_RED, INK_RED_FILL,
             "គណនី Personal ថ្មី\nមិនអាច Publish ឡើង\nProduction ភ្លាមបានទេ!\nត្រូវឆ្លង Closed Test សិន!", 0),
            (726, "STEP 2 • THE RULE", "⏳", "12 Testers × 14 Days", INK_BLUE, INK_BLUE_FILL,
             "ត្រូវមាន 12 Testers ពិត\nOpt-in ជាប់គ្នា 14 ថ្ងៃពេញ!\nដំឡើងចោលអត់បើកប្រើ\n= Reject រាប់ 14 ថ្ងៃថ្មី!", 1),
            (1272, "STEP 3 • PRO FIX", "🚀", "15–20 Real Testers", INK_GREEN, INK_GREEN_FILL,
             "រកមិត្តភក្តិ 15–20 នាក់\nឲ្យបើកតេស្ត & ផ្តល់ Feedback\nPush 1 Update កំឡុង 14 ថ្ងៃ\nធានា Pass 100%!", 2),
        ]
        for cx, pill, em, sub, col, fill, body, slot in cols:
            c, d = draw_kraft_card(468, 314, ink_col=col, fill=fill, radius=22, shadow_offset=7)
            draw_ink_pill(d, 22, 16, pill, col, (255, 255, 255), font_size=16, height=32)
            paste_emoji(c, em, 422, 34, size=36)
            d.text((24, 62), sub, font=load_font(24, bold=True), fill=col + (255,))
            d.line((22, 96, 444, 96), fill=col + (180,), width=3)
            km = render_khmer_png(body, font_size=22, max_width=422, hex_color="1C1917", align="left")
            c.alpha_composite(km, (22, 108))
            layers.append(MotionLayer(pil_to_bgra(c), cx, 286, delay=0.12 + slot * 0.12, dur=0.40, anim="pop", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=7))

        arrows = [
            InkArrow((656, 444), (718, 444), -22, "WAIT", INK_BLUE, trigger_slot=1),
            InkArrow((1202, 444), (1264, 444), -22, "PASS", INK_GREEN, trigger_slot=2),
        ]
        actors = [
            StickmanActor(
                x=460, floor_y=892, scale=0.80, facing=1,
                slot_poses={0: "shocked", 1: "thinking", 2: "celebrate"},
                slot_targets={0: (410, 440), 1: (960, 440), 2: (1500, 440)},
                slot_badges={0: ("LOCKED?!", INK_RED), 1: ("14 DAYS...", INK_BLUE), 2: ("APPROVED!", INK_GREEN)},
                shirt_accent=INK_BLUE,
            ),
            StickmanActor(
                x=1460, floor_y=892, scale=0.80, facing=-1, is_reviewer=True,
                slot_poses={0: "reviewer_reject", 1: "detective", 2: "reviewer_approve"},
                slot_badges={0: ("NEED 12!", INK_RED), 1: ("CHECKING...", INK_BLUE), 2: ("PRODUCTION OK", INK_GREEN)},
                shirt_accent=INK_GREEN,
            ),
        ]
        return StickmanScene(accent_rgb=INK_BLUE, layers=layers, actors=actors, arrows=arrows)

    # =========================================================================
    # 07. reason5_iap_payment_trap — Reason #5: KHQR vs Apple IAP / Play Billing!
    # =========================================================================
    if visual_key == "reason5_iap_payment_trap":
        layers = make_stickman_header(
            "REASON #5  •  CAMBODIA KHQR VS APPLE 3.1.1 / PLAY BILLING",
            INK_TEAL,
            "មូលហេតុ #5៖ អន្ទាក់ការទូទាត់ KHQR — ទំនិញពិត vs Digital VIP!",
            "The #1 Cambodia-specific rule: when KHQR / ABA PayWay is allowed vs strictly banned",
        )
        # Slot 0: Physical Goods = KHQR OK!
        c0, d0 = draw_kraft_card(640, 336, ink_col=INK_GREEN, fill=INK_GREEN_FILL, radius=22, shadow_offset=7)
        draw_ink_pill(d0, 22, 20, "5A • PHYSICAL GOODS = KHQR OK!", INK_GREEN, (255, 255, 255), font_size=17, height=34)
        paste_emoji(c0, "☕", 590, 38, size=38)
        d0.rounded_rectangle((22, 74, 616, 146), radius=12, fill=CARD_CREAM + (255,), outline=INK_GREEN + (255,), width=2)
        d0.text((38, 98), "Coffee • Food Delivery • Clothes • Taxi", font=load_font(20, bold=True), fill=INK_GREEN + (255,))
        km0 = render_khmer_png("លក់ទំនិញពិត & សេវាកម្មខាងក្រៅ App\nប្រើ KHQR / ABA PayWay បានសេរី 100%!", font_size=25, max_width=590, hex_color="1C1917", align="left")
        c0.alpha_composite(km0, (24, 168))
        layers.append(MotionLayer(pil_to_bgra(c0), 420, 302, delay=0.12, dur=0.40, anim="pop", focus_slot=0, glow_rgb=INK_GREEN, border_radius=22, content_pad_br=7))

        # Slot 1: Digital Goods + KHQR = INSTANT REJECT!
        c1, d1 = draw_kraft_card(640, 336, ink_col=INK_RED, fill=INK_RED_FILL, radius=22, shadow_offset=7)
        draw_ink_pill(d1, 22, 20, "5B • DIGITAL GOODS + KHQR = BANNED!", INK_RED, (255, 255, 255), font_size=17, height=34)
        paste_emoji(c1, "💎", 590, 38, size=38)
        d1.rounded_rectangle((22, 74, 616, 146), radius=12, fill=CARD_CREAM + (255,), outline=INK_RED + (255,), width=2)
        d1.text((38, 98), "VIP Unlock • Coins • Courses • Remove Ads", font=load_font(20, bold=True), fill=INK_RED + (255,))
        km1 = render_khmer_png("លក់របស់ Digital ក្នុង App ហើយដាក់ KHQR\nApple 3.1.1 & Google Reject ភ្លាមគ្មានលើកលែង!", font_size=25, max_width=590, hex_color="1C1917", align="left")
        c1.alpha_composite(km1, (24, 168))
        layers.append(MotionLayer(pil_to_bgra(c1), 1094, 302, delay=0.22, dur=0.40, anim="pop", focus_slot=1, glow_rgb=INK_RED, border_radius=22, content_pad_br=7))

        # Slot 2: RevenueCat / Native IAP Fix!
        c2 = _stacked_reason_card(
            1314, 196,
            "5C • CLEAN PAYMENT FIX", "💳",
            "សម្រាប់ Digital Subscription / VIP ក្នុង App → ភ្ជាប់ Apple In-App Purchase & Google Play Billing\nប្រើ SDK ដូច RevenueCat សរសេរកូដតែម្តង ប្រើបានទាំង iOS & Android អនុលោមតាមច្បាប់ 100%!",
            "RevenueCat / Native IAP", INK_TEAL, INK_TEAL_FILL,
        )
        layers.append(MotionLayer(pil_to_bgra(c2), 420, 668, delay=0.32, dur=0.40, anim="slide_up", focus_slot=2, glow_rgb=INK_TEAL, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=270, floor_y=892, scale=1.10, facing=1,
                slot_poses={0: "pointing", 1: "shocked", 2: "celebrate"},
                slot_targets={0: (560, 420), 1: (1200, 420), 2: (700, 760)},
                slot_badges={0: ("KHQR OK!", INK_GREEN), 1: ("3.1.1 BAN!", INK_RED), 2: ("USE IAP!", INK_TEAL)},
                shirt_accent=INK_TEAL,
            )
        ]
        return StickmanScene(accent_rgb=INK_TEAL, layers=layers, actors=actors)

    # =========================================================================
    # 08. reason6_webview_minimum_func — Reason #6: WebView Wrapper & Placeholders
    # =========================================================================
    if visual_key == "reason6_webview_minimum_func":
        layers = make_stickman_header(
            "REASON #6  •  GUIDELINE 4.2 MINIMUM FUNCTIONALITY",
            INK_PURPLE,
            "មូលហេតុ #6៖ យក Website រុំ WebView ទទេ & សល់ 'Coming Soon'!",
            "Apple rejects repackaged websites and half-finished screens immediately",
        )
        cards = [
            (0, "6A • THIN WEBVIEW WRAPPER", "🌐", "បង្កើត App តែ 1 Screen ដាក់ WebView ផ្ទុក Website ទទេៗ គ្មានមុខងារ Mobile\nApple ស្អប់បំផុត → Reject ក្រោមច្បាប់ 4.2 Minimum Functionality ភ្លាម!", "Guideline 4.2 Reject", INK_RED, INK_RED_FILL),
            (1, "6B • PLACEHOLDER & COMING SOON", "🚧", "នៅសល់អក្សរ 'Lorem Ipsum', ប៊ូតុងចុចទៅលោត 'Coming Soon'\nឬទំព័រទទេអត់ទាន់ធ្វើហើយ → Store ចាត់ទុកថា App មិនទាន់ពេញលេញ!", "Incomplete UI = Reject", INK_AMBER, INK_AMBER_FILL),
            (2, "6C • ADD REAL NATIVE VALUE", "✨", "បន្ថែម Native UX ពិតៗ៖ Bottom Tabs, Offline Cache, Push Notifications, Biometrics\nហើយលាក់ប៊ូតុងណាដែលមិនទាន់រួចរាល់ចេញសិន មុន Upload ឡើង Store!", "Real Native UX -> PASS!", INK_GREEN, INK_GREEN_FILL),
        ]
        for slot, pill, em, body, hint, col, fill in cards:
            y = 304 + slot * 198
            im = _stacked_reason_card(1310, 178, pill, em, body, hint, col, fill)
            layers.append(MotionLayer(pil_to_bgra(im), 180, y, delay=0.12 + slot * 0.10, dur=0.40, anim="slide_right", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=1635, floor_y=892, scale=1.10, facing=-1,
                slot_poses={0: "facepalm", 1: "thinking", 2: "celebrate"},
                slot_targets={0: (1400, 390), 1: (1400, 590), 2: (1400, 790)},
                slot_badges={0: ("JUST WEB?!", INK_RED), 1: ("COMING SOON?", INK_AMBER), 2: ("NATIVE UX!", INK_GREEN)},
                shirt_accent=INK_PURPLE,
            )
        ]
        return StickmanScene(accent_rgb=INK_PURPLE, layers=layers, actors=actors)

    # =========================================================================
    # 09. reason7_screenshots_metadata — Reason #7: Screenshots & Trademark Spam!
    # =========================================================================
    if visual_key == "reason7_screenshots_metadata":
        layers = make_stickman_header(
            "REASON #7  •  SCREENSHOTS, METADATA & TRADEMARKS",
            INK_BLUE,
            "មូលហេតុ #7៖ Screenshots ខុស OS & ដាក់ Trademark គេក្នុងឈ្មោះ App!",
            "Tiny listing mistakes that silently block clean code from going live",
        )
        cards = [
            (0, "7A • WRONG OS SCREENSHOTS", "📱", "យក Screenshot ដែលជាប់របារ Android Navigation ទៅដាក់លើ Apple App Store\nឬដាក់រូប Mockup ក្លែងក្លាយមិនដូចអេក្រង់ App ពិត → Reject Metadata 2.3!", "Guideline 2.3.3", INK_BLUE, INK_BLUE_FILL),
            (1, "7B • TRADEMARK & KEYWORD SPAM", "⚠️", "ដាក់ឈ្មោះម៉ាកល្បីៗដូច 'ABA', 'Facebook', 'TikTok' ក្នុងចំណងជើង App\nឬញាត់ Keyword រាប់សិបពាក្យក្នុង Description → ខុសច្បាប់ Trademark ភ្លាម!", "IP / Spam Violation", INK_RED, INK_RED_FILL),
            (2, "7C • CLEAN STORE PACKAGING", "🎨", "ថត Screenshot ផ្ទាល់ពី iOS Simulator និង Android Device ដាច់ដោយឡែកពីគ្នា\nប្រើឈ្មោះ Brand & Logo ផ្ទាល់ខ្លួន 100% ស្អាតច្បាស់ គ្មានស្លាកសញ្ញាគេ!", "Clean Listing -> PASS!", INK_GREEN, INK_GREEN_FILL),
        ]
        for slot, pill, em, body, hint, col, fill in cards:
            y = 304 + slot * 198
            im = _stacked_reason_card(1320, 178, pill, em, body, hint, col, fill)
            layers.append(MotionLayer(pil_to_bgra(im), 420, y, delay=0.12 + slot * 0.10, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=20, content_pad_br=7))

        actors = [
            StickmanActor(
                x=270, floor_y=892, scale=1.10, facing=1,
                slot_poses={0: "detective", 1: "facepalm", 2: "celebrate"},
                slot_targets={0: (480, 390), 1: (480, 590), 2: (480, 790)},
                slot_badges={0: ("WRONG OS!", INK_BLUE), 1: ("TRADEMARK!", INK_RED), 2: ("CLEAN UI!", INK_GREEN)},
                shirt_accent=INK_BLUE,
            )
        ]
        return StickmanScene(accent_rgb=INK_BLUE, layers=layers, actors=actors)

    # =========================================================================
    # 10. compare_panic_vs_pro — Junior Panic Submit vs Pro Pre-Flight Submit!
    # =========================================================================
    if visual_key == "compare_panic_vs_pro":
        layers = make_stickman_header(
            "SIDE-BY-SIDE  •  PANIC SUBMIT VS PRO PRE-FLIGHT",
            INK_GREEN,
            "ប្រញាប់ Upload ទាំងមិនពិនិត្យ vs ត្រៀមតាម 7 ច្បាប់ (Pass ក្នុង 24h!)",
            "A 30-minute pre-flight audit saves 3 weeks of back-and-forth rejection emails",
        )
        # Slot 0: Panic Submit
        c0, d0 = draw_kraft_card(584, 540, ink_col=INK_RED, fill=INK_RED_FILL, radius=24, shadow_offset=8)
        draw_ink_pill(d0, 24, 22, "JUNIOR PANIC SUBMIT", INK_RED, (255, 255, 255), font_size=18, height=36)
        paste_emoji(c0, "❌", 530, 42, size=40)
        rej_bullets = [
            "• អត់ដាក់ Demo Login / OTP",
            "• ភ្លេចប៊ូតុង Delete Account",
            "• អត់បានតេស្ត 12 Testers មុន",
            "• Reject 5 ដង • ខាត 3 សប្តាហ៍!",
        ]
        by0 = 82
        for bt in rej_bullets:
            kb = render_khmer_png(bt, font_size=24, max_width=532, hex_color="1C1917", align="left")
            c0.alpha_composite(kb, (24, by0))
            by0 += kb.height - 6
        st0 = draw_rubber_stamp("REJECTED x5", INK_RED, 238, 66, angle_deg=-6.0)
        c0.alpha_composite(st0, (170, 430))
        layers.append(MotionLayer(pil_to_bgra(c0), 362, 316, delay=0.14, dur=0.42, anim="pop", focus_slot=0, glow_rgb=INK_RED, border_radius=24, content_pad_br=8))

        # Slot 1: Pro Pre-Flight Submit!
        c1, d1 = draw_kraft_card(584, 540, ink_col=INK_GREEN, fill=INK_GREEN_FILL, radius=24, shadow_offset=8)
        draw_ink_pill(d1, 24, 22, "PRO PRE-FLIGHT SUBMIT", INK_GREEN, (255, 255, 255), font_size=18, height=36)
        paste_emoji(c1, "✅", 530, 42, size=40)
        pro_bullets = [
            "• Demo Login + Review Notes ច្បាស់",
            "• HTTPS Privacy + Delete Account",
            "• Clean Permissions + Native UX",
            "• Approved លើកទី 1 ក្នុង 24–48h!",
        ]
        by1 = 82
        for bt in pro_bullets:
            kb = render_khmer_png(bt, font_size=24, max_width=532, hex_color="1C1917", align="left")
            c1.alpha_composite(kb, (24, by1))
            by1 += kb.height - 6
        st1 = draw_rubber_stamp("APPROVED!", INK_GREEN, 238, 66, angle_deg=6.0)
        c1.alpha_composite(st1, (170, 430))
        layers.append(MotionLayer(pil_to_bgra(c1), 978, 316, delay=0.26, dur=0.42, anim="pop", focus_slot=1, glow_rgb=INK_GREEN, border_radius=24, content_pad_br=8))

        actors = [
            StickmanActor(
                x=250, floor_y=892, scale=1.06, facing=1,
                slot_poses={0: "facepalm", 1: "thinking"},
                slot_badges={0: ("3 WEEKS LOST", INK_RED), 1: ("NEVER AGAIN", INK_MUTED)},
                shirt_accent=INK_RED,
            ),
            StickmanActor(
                x=1670, floor_y=892, scale=1.06, facing=-1,
                slot_poses={0: "pointing", 1: "celebrate"},
                slot_badges={0: ("CHECK FIRST", INK_BLUE), 1: ("LIVE IN 24H!", INK_GREEN)},
                shirt_accent=INK_GREEN,
            ),
        ]
        return StickmanScene(accent_rgb=INK_GREEN, layers=layers, actors=actors)

    # =========================================================================
    # 11. outro_7_checklist — Pause & Screenshot 5-Point Golden Checklist!
    # =========================================================================
    if visual_key == "outro_7_checklist":
        layers = make_stickman_header(
            "PAUSE & SCREENSHOT  •  PRE-SUBMIT SURVIVAL CHECKLIST",
            INK_GREEN,
            "បញ្ជីមាសទាំង ៥ មុនចុច Upload ឡើង Google Play & App Store!",
            "Verify every single check below and pass store review on your very first try",
        )
        rows = [
            ("01", "Demo Login", "ដាក់ Demo Account + Fixed OTP (123456) ក្នុង App Review Notes", INK_RED, INK_RED_FILL),
            ("02", "Privacy & Delete", "HTTPS Privacy Policy + Data Safety ត្រង់ + ប៊ូតុង Delete Account ពិត", INK_PURPLE, INK_PURPLE_FILL),
            ("03", "Build & Testers", "ពន្យល់សិទ្ធិច្បាស់ • តេស្ត Release Build • 12 Testers × 14 ថ្ងៃ (Play)", INK_AMBER, INK_AMBER_FILL),
            ("04", "KHQR vs IAP", "KHQR = ទំនិញពិត • Digital VIP = Apple IAP / Play Billing • No WebView", INK_TEAL, INK_TEAL_FILL),
            ("05", "Store Listing", "Screenshots ផ្ទាល់តាម iOS/Android + គ្មាន Trademark / Keyword Spam", INK_GREEN, INK_GREEN_FILL),
        ]
        for idx, (num, tag, desc, col, fill) in enumerate(rows):
            layers.append(_checklist_row(num, tag, desc, 294 + idx * 120, col, fill, focus_slot=idx, delay=0.08 + idx * 0.08))

        actors = [
            StickmanActor(
                x=265, floor_y=892, scale=1.08, facing=1,
                slot_poses={0: "pointing", 1: "pointing", 2: "detective", 3: "pointing", 4: "celebrate"},
                slot_targets={0: (420, 346), 1: (420, 466), 2: (420, 586), 3: (420, 706), 4: (420, 826)},
                slot_badges={
                    0: ("CHECK #1", INK_RED),
                    1: ("CHECK #2", INK_PURPLE),
                    2: ("CHECK #3", INK_AMBER),
                    3: ("CHECK #4", INK_TEAL),
                    4: ("READY TO SHIP!", INK_GREEN),
                },
                shirt_accent=INK_GREEN,
            )
        ]
        return StickmanScene(accent_rgb=INK_GREEN, layers=layers, actors=actors)

    # =========================================================================
    # 12. outro_cta_vote — Celebrating Stickman Outro & Next-Video Vote!
    # =========================================================================
    if visual_key == "outro_cta_vote":
        layers: List[MotionLayer] = []
        hero, dh = draw_kraft_card(1180, 276, ink_col=INK_BLUE, fill=CARD_CREAM, radius=26, shadow_offset=8)
        draw_ink_pill(dh, 385, 22, "HAPPY LAUNCHING!  •  SUBSCRIBE & SHARE", INK_BLUE, (255, 255, 255), font_size=18, height=36)
        km_h = render_khmer_png("🙏 អរគុណសម្រាប់ការទស្សនា! កុំភ្លេច Like & Subscribe!", font_size=40, max_width=1120, hex_color="1C1917", align="center", font_name="Battambang-Bold")
        hero.alpha_composite(km_h, ((1180 - km_h.width) // 2, 86))
        km_s = render_khmer_png("Comment បោះឆ្នោតខាងក្រោម — វីដេអូក្រោយចង់មើលប្រធានបទមួយណា?", font_size=26, max_width=1120, hex_color="D62828", align="center")
        hero.alpha_composite(km_s, ((1180 - km_s.width) // 2, 178))
        layers.append(MotionLayer(pil_to_bgra(hero), 370, 118, delay=0.06, dur=0.42, anim="pop", content_pad_br=8))

        # Slot 0: Comment 1 (Topic 9: State Management)
        v1, dv1 = draw_kraft_card(570, 316, ink_col=INK_PURPLE, fill=INK_PURPLE_FILL, radius=24, shadow_offset=8)
        draw_ink_pill(dv1, 24, 22, "COMMENT: 1", INK_PURPLE, (255, 255, 255), font_size=19, height=38)
        paste_emoji(v1, "🧠", 516, 44, size=44)
        km_v1 = render_khmer_png("ឈប់វង្វេង State Management!\nBloc vs Riverpod vs Zustand vs ViewModel", font_size=27, max_width=520, hex_color="1C1917", align="left")
        v1.alpha_composite(km_v1, (24, 96))
        layers.append(MotionLayer(pil_to_bgra(v1), 370, 442, delay=0.18, dur=0.40, anim="pop", focus_slot=0, glow_rgb=INK_PURPLE, border_radius=24, content_pad_br=8))

        # Slot 1: Comment 2 (Topic 10: AI Coding)
        v2, dv2 = draw_kraft_card(570, 316, ink_col=INK_AMBER, fill=INK_AMBER_FILL, radius=24, shadow_offset=8)
        draw_ink_pill(dv2, 24, 22, "COMMENT: 2", INK_AMBER, (255, 255, 255), font_size=19, height=38)
        paste_emoji(v2, "🤖", 516, 44, size=44)
        km_v2 = render_khmer_png("AI Coding (Cursor / Copilot / Gemini)\nធ្វើឲ្យ Junior Dev ថយចុះមែនទេ?!", font_size=27, max_width=520, hex_color="1C1917", align="left")
        v2.alpha_composite(km_v2, (24, 96))
        layers.append(MotionLayer(pil_to_bgra(v2), 980, 442, delay=0.28, dur=0.40, anim="pop", focus_slot=1, glow_rgb=INK_AMBER, border_radius=24, content_pad_br=8))

        # Floating transparent tech logos along lower center!
        for idx, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False), ("typescript", False)]):
            layers.append(make_floating_logo(nm, 460 + idx * 200, 826, size=54, delay=0.38 + idx * 0.05, spin=sp, phase=idx * 0.7))

        actors = [
            StickmanActor(
                x=245, floor_y=892, scale=1.08, facing=1,
                slot_poses={0: "pointing", 1: "celebrate"},
                slot_targets={0: (560, 580), 1: (1160, 580)},
                slot_badges={0: ("VOTE 1!", INK_PURPLE), 1: ("SEE YOU!", INK_GREEN)},
                shirt_accent=INK_BLUE,
            ),
            StickmanActor(
                x=1675, floor_y=892, scale=1.08, facing=-1,
                slot_poses={0: "waving", 1: "pointing"},
                slot_targets={0: (560, 580), 1: (1260, 580)},
                slot_badges={0: ("LIKE & SUB!", INK_RED), 1: ("VOTE 2!", INK_AMBER)},
                shirt_accent=INK_AMBER,
            ),
        ]
        return StickmanScene(accent_rgb=INK_BLUE, layers=layers, actors=actors)

    raise ValueError(f"Unknown Topic 8 visual key: {visual_key}")

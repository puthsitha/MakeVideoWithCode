"""
YouTube Topic 6 — 12 Pop-Art Meme & Expressive Cartoon Comedy Scenes (100% Voice-Synced!)
Skills: templates.memes.com/skills/memes-video-director + Matteoikarieth96/cartoon-shorts-skill
Every card, expanding-brain tier, comic starburst, receipt tier, and checklist row has an explicit
`focus_slot` locked 1:1 to `yt_topic6/output/timings.json`.
"""

from __future__ import annotations

from typing import List, Tuple

from PIL import Image, ImageDraw

from engine_meme import (
    CARD_WHITE,
    INK,
    MUTED,
    POP_BLUE,
    POP_BLUE_TINT,
    POP_CYAN,
    POP_CYAN_TINT,
    POP_GREEN,
    POP_GREEN_TINT,
    POP_ORANGE,
    POP_ORANGE_TINT,
    POP_PINK,
    POP_PINK_TINT,
    POP_PURPLE,
    POP_PURPLE_TINT,
    POP_RED,
    POP_RED_TINT,
    POP_YELLOW,
    POP_YELLOW_TINT,
    MemeScene,
    MotionLayer,
    draw_comic_burst,
    draw_comic_card,
    get_kid_avatar_bgra,
    load_font,
    make_floating_logo,
    make_meme_header,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _tag(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg_rgb: Tuple[int, int, int],
    txt_rgb: Tuple[int, int, int] = (255, 255, 255),
    font_size: int = 18,
    h: int = 38,
) -> int:
    f = load_font(font_size, bold=True)
    tw = int(d.textlength(text, font=f)) + 28
    d.rounded_rectangle((x, y, x + tw, y + h), radius=12, fill=bg_rgb + (255,), outline=INK + (255,), width=3)
    d.text((x + 14, y + (h - font_size) // 2 - 2), text, font=f, fill=txt_rgb + (255,))
    return tw


def _make_comic_row(
    idx_str: str,
    tag_en: str,
    khmer_text: str,
    y: int,
    accent: Tuple[int, int, int],
    tint: Tuple[int, int, int],
    focus_slot: int,
    delay: float = 0.12,
) -> MotionLayer:
    row, dr = draw_comic_card(1560, 112, border_col=INK, fill=tint, shadow_col=accent, radius=20, border_w=4, shadow_offset=8)
    dr.rounded_rectangle((16, 18, 92, 94), radius=14, fill=accent + (255,), outline=INK + (255,), width=3)
    dr.text((33, 37), idx_str, font=load_font(30, bold=True), fill=(255, 255, 255, 255))
    _tag(dr, 112, 37, tag_en, accent, (255, 255, 255), 18, 38)
    km = render_khmer_png(khmer_text, font_size=26, max_width=1080, hex_color="111827", align="left")
    row.alpha_composite(km, (430, max(8, (112 - km.height) // 2)))
    return MotionLayer(
        pil_to_bgra(row), 180, y, delay=delay, dur=0.38,
        anim="slide_left", focus_slot=focus_slot, glow_rgb=accent,
        border_radius=20, content_pad_br=8, pointer_anchor=(0.86, 0.56),
    )


def build_topic6_scene(visual_key: str) -> MemeScene:
    # =========================================================================
    # 01. hook_wallet_shock — Slot 0: $2,000 Mac vs $12.50 Wallet | Slot 1: STOP! MYTH!
    # =========================================================================
    if visual_key == "hook_wallet_shock":
        layers = make_meme_header(
            "😂 MEME REALITY CHECK • CAMBODIA DEV",
            POP_RED,
            "MacBook Pro $2,000 vs កាបូបលុយសល់ $12.50 + មីកញ្ចប់!",
            "Every Cambodian junior's reaction when checking Apple prices for iOS dev",
        )
        # Slot 0: Crying Wallet Meme Card
        c0, d0 = draw_comic_card(740, 560, border_col=INK, fill=POP_RED_TINT, shadow_col=POP_RED, radius=26, border_w=4, shadow_offset=9)
        _tag(d0, 28, 26, "EXPECTATION • BANKRUPT", POP_RED, (255, 255, 255), 18, 38)
        paste_emoji(c0, "😭", 674, 48, size=48)
        # Split inner meme box: MacBook $2,000 vs Empty Wallet $12.50
        d0.rounded_rectangle((28, 92, 354, 316), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
        paste_emoji(c0, "💻", 191, 152, size=62)
        d0.text((88, 204), "MacBook Pro M4", font=load_font(22, bold=True), fill=INK + (255,))
        d0.text((104, 242), "$2,000 USD", font=load_font(30, bold=True), fill=POP_RED + (255,))

        d0.rounded_rectangle((386, 92, 712, 316), radius=18, fill=POP_YELLOW_TINT + (255,), outline=INK + (255,), width=3)
        paste_emoji(c0, "🍜", 549, 152, size=62)
        d0.text((466, 204), "My Wallet Today", font=load_font(22, bold=True), fill=INK + (255,))
        d0.text((476, 242), "$12.50 + MAMA", font=load_font(24, bold=True), fill=POP_ORANGE + (255,))

        km0 = render_khmer_png(
            "«ចង់រៀន iOS តែឃើញតម្លៃ MacBook ហើយ\nស្ទើរតែលក់តម្រងនោម! ចប់ហើយ!»",
            font_size=28, max_width=680, hex_color="111827", align="center",
        )
        c0.alpha_composite(km0, ((740 - km0.width) // 2, 356))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 324, delay=0.14, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_RED, border_radius=26, content_pad_br=9))

        # Slot 1: Kid Girl Record-Scratch "WAIT A SECOND!" Card
        c1, d1 = draw_comic_card(740, 560, border_col=INK, fill=POP_YELLOW_TINT, shadow_col=POP_PINK, radius=26, border_w=4, shadow_offset=9)
        _tag(d1, 28, 26, "HOLD UP! • BIG MYTH", POP_PINK, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🛑", 674, 48, size=48)
        d1.rounded_rectangle((28, 92, 712, 316), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
        paste_emoji(c1, "🧠", 120, 204, size=76)
        km1_top = render_khmer_png(
            "ឈប់ៗៗ! កុំទាន់លក់តម្រងនោម!\nមិនបាច់ទិញ Mac $2,000 ទេ!",
            font_size=30, max_width=480, hex_color="EC4899", align="left",
        )
        c1.alpha_composite(km1_top, (200, 134))
        km1_bot = render_khmer_png(
            "មានវិធីចាប់ផ្តើមពី $0 (Windows) ឬ ~$500 (Used M1/Mac Mini)\nដែល Senior Dev នៅខ្មែរប្រើពិតៗ!",
            font_size=25, max_width=680, hex_color="111827", align="center",
        )
        c1.alpha_composite(km1_bot, ((740 - km1_bot.width) // 2, 356))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 324, delay=0.26, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_PINK, border_radius=26, content_pad_br=9))

        # Voice-synced comic burst on Slot 1!
        b_stop = draw_comic_burst("MYTH\nBUSTED!", POP_YELLOW, INK, size=146, font_size=21, angle_deg=10.0)
        layers.append(MotionLayer(pil_to_bgra(b_stop), 1568, 468, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=1, reveal_on_focus=True, content_pad_br=0))
        return MemeScene(accent_rgb=POP_RED, layers=layers, boy_mood="shocked", girl_mood="smart")

    # =========================================================================
    # 02. hook_title_meme — Pop-Art Comic Title Cover (Both Kid Avatars!)
    # =========================================================================
    if visual_key == "hook_title_meme":
        layers: List[MotionLayer] = []
        # Slot 0: Giant Comic Cover Card
        cov, dc = draw_comic_card(1560, 500, border_col=INK, fill=CARD_WHITE, shadow_col=POP_ORANGE, radius=30, border_w=5, shadow_offset=10)
        _tag(dc, 530, 28, "MEME DEV SHOW  •  EPISODE 06", POP_YELLOW, INK, 20, 44)
        km1 = render_khmer_png("អត់មាន MacBook $2,000", font_size=62, max_width=1440, hex_color="111827", align="center", font_name="Battambang-Bold")
        cov.alpha_composite(km1, ((1560 - km1.width) // 2, 102))
        km2 = render_khmer_png("ធ្វើ iOS / Android Native នៅខ្មែរបានទេ?!", font_size=46, max_width=1440, hex_color="F97316", align="center", font_name="Battambang-Bold")
        cov.alpha_composite(km2, ((1560 - km2.width) // 2, 224))
        # Cute Kid Boy & Kid Girl avatars right inside the cover corners!
        av_b = get_kid_avatar_bgra("boy", "shocked", True)
        av_g = get_kid_avatar_bgra("girl", "rich", True)
        # Convert BGRA back to PIL RGBA for compositing inside cover
        import cv2
        cov.alpha_composite(Image.fromarray(cv2.cvtColor(av_b, cv2.COLOR_BGRA2RGBA)), (72, 278))
        cov.alpha_composite(Image.fromarray(cv2.cvtColor(av_g, cv2.COLOR_BGRA2RGBA)), (1312, 278))
        km_mid = render_khmer_png("Budget Hacks • Xcode 42GB Meme • ប្រាក់ខែ Native នៅខ្មែរ!", font_size=28, max_width=960, hex_color="2563EB", align="center")
        cov.alpha_composite(km_mid, ((1560 - km_mid.width) // 2, 356))
        layers.append(MotionLayer(pil_to_bgra(cov), 180, 128, delay=0.06, dur=0.45, anim="pop_spring", focus_slot=0, glow_rgb=POP_ORANGE, border_radius=30, content_pad_br=10, pointer_anchor=(0.82, 0.72)))

        # Slot 1: Native vs Cross-Platform Battle Strip
        st, ds = draw_comic_card(1560, 232, border_col=INK, fill=POP_YELLOW_TINT, shadow_col=POP_BLUE, radius=26, border_w=4, shadow_offset=9)
        km_vs = render_khmer_png("តើ Native (SwiftUI & Kotlin) នៅមានតម្លៃទេ ឬ Flutter / RN ស៊ីដាច់អស់ហើយ?", font_size=30, max_width=1460, hex_color="111827", align="center")
        st.alpha_composite(km_vs, ((1560 - km_vs.width) // 2, 22))
        pills = [("iOS SwiftUI", 110, POP_ORANGE), ("Android Kotlin", 480, POP_GREEN), ("Flutter", 850, POP_BLUE), ("React Native", 1220, POP_PURPLE)]
        for lbl, sx, col in pills:
            ds.rounded_rectangle((sx, 108, sx + 310, 192), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=4)
            ds.text((sx + 88, 136), lbl, font=load_font(23, bold=True), fill=col + (255,))
        layers.append(MotionLayer(pil_to_bgra(st), 180, 684, delay=0.22, dur=0.45, anim="slide_up", focus_slot=1, glow_rgb=POP_BLUE, border_radius=26, content_pad_br=9, pointer_anchor=(0.50, 0.64)))

        layers.append(make_floating_logo("swift", 296, 804, size=48, delay=0.35, phase=0.0))
        layers.append(make_floating_logo("kotlin", 674, 804, size=44, delay=0.42, phase=0.8))
        layers.append(make_floating_logo("flutter", 1054, 804, size=46, delay=0.49, phase=1.6))
        layers.append(make_floating_logo("react", 1426, 804, size=48, delay=0.56, spin=True, phase=2.4))
        return MemeScene(accent_rgb=POP_ORANGE, layers=layers, show_avatars=False)

    # =========================================================================
    # 03. myth_vs_reality_mac — EXPANDING BRAIN MEME (3 Voice-Synced Tiers!)
    # =========================================================================
    if visual_key == "myth_vs_reality_mac":
        layers = make_meme_header(
            "🧠 EXPANDING BRAIN MEME • MAC BUDGET",
            POP_PURPLE,
            "វិធីទិញ Mac រៀន iOS — ពី Small Brain ដល់ Galaxy Brain!",
            "Stop overpaying $2,000 when a $450-$600 Apple Silicon Mac runs Xcode like butter",
        )
        tiers = [
            ("TIER 1 • SMALL BRAIN", "🥴", "$2,000", "ទិញ MacBook Pro M4 Max ទាំងអត់ទាន់ចេះបើក Xcode!\nចុងខែដេកហូបតែមីកញ្ចប់ & ជំពាក់បំណុលគេ!", POP_RED, POP_RED_TINT, 316, 0),
            ("TIER 2 • BIG BRAIN", "😎", "$520–$650", "Used MacBook Air M1 / M2 (RAM 16GB!) នៅភ្នំពេញ\nរត់ Xcode + Simulator រលូនខ្លាំង ស្រាលងាយយកទៅកាហ្វេ!", POP_BLUE, POP_BLUE_TINT, 526, 1),
            ("TIER 3 • GALAXY BRAIN", "🤯", "$450–$550", "Mac Mini M2 / M4 + Monitor ចាស់នៅផ្ទះ!\nតម្លៃថោកបំផុត តែកម្លាំងខ្លាំង & មិនឡើងកម្តៅ!", POP_PURPLE, POP_PURPLE_TINT, 736, 2),
        ]
        for idx, (tag, em, price, km_txt, col, tint, cy, slot) in enumerate(tiers):
            c, dc = draw_comic_card(1560, 186, border_col=INK, fill=tint, shadow_col=col, radius=24, border_w=4, shadow_offset=8)
            # Left meme reaction square
            dc.rounded_rectangle((18, 18, 174, 168), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
            paste_emoji(c, em, 96, 93, size=74)
            _tag(dc, 200, 20, tag, col, (255, 255, 255), 18, 36)
            km = render_khmer_png(km_txt, font_size=25, max_width=980, hex_color="111827", align="left")
            c.alpha_composite(km, (198, 68))
            # Right bold price tag box
            dc.rounded_rectangle((1244, 42, 1532, 144), radius=18, fill=col + (255,), outline=INK + (255,), width=4)
            f_pr = load_font(34, bold=True)
            pw = int(dc.textlength(price, font=f_pr))
            dc.text((1244 + (288 - pw) // 2, 72), price, font=f_pr, fill=(255, 255, 255, 255))
            layers.append(MotionLayer(pil_to_bgra(c), 180, cy, delay=0.12 + idx * 0.12, dur=0.40, anim="slide_left", focus_slot=slot, glow_rgb=col, border_radius=24, content_pad_br=8))

        b_gal = draw_comic_burst("SAVE\n$1,500!", POP_YELLOW, INK, size=144, font_size=22, angle_deg=-9.0)
        layers.append(MotionLayer(pil_to_bgra(b_gal), 1244, 744, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=2, reveal_on_focus=True, content_pad_br=0))
        return MemeScene(accent_rgb=POP_PURPLE, layers=layers, boy_mood="rich", girl_mood="smart")

    # =========================================================================
    # 04. hack_cloud_windows — Code iOS on Windows? (3 Voice-Synced Options!)
    # =========================================================================
    if visual_key == "hack_cloud_windows":
        layers = make_meme_header(
            "🪟 WINDOWS PC USER? • 3 REAL OPTIONS",
            POP_CYAN,
            "មានតែ Windows PC តើអាចសរសេរ iOS App បានតាមវិធីណា?",
            "Honest breakdown: Skip the Hackintosh pain — choose the smartest path for your wallet",
        )
        cards = [
            (180, "💀", "1. Hackintosh / VM", "PAIN LEVEL 99", POP_RED, POP_RED_TINT,
             "អង្គុយ Fix Driver អស់ 3 ថ្ងៃ!\nApple Update មួយភ្លែត គាំងចោល!\nហត់ជាងរៀនសរសេរកូដទៀត!", ["Broken Wi-Fi / Audio", "SlowLag Simulator", "DON'T DO IT!"], 0),
            (740, "☁️", "2. Cloud Mac / CI", "RENT / BUILD", POP_CYAN, POP_CYAN_TINT,
             "MacinCloud ឬ GitHub Actions\nល្អសម្រាប់ Build IPA ពេលចាំបាច់\nតែអាចយឺតបន្តិចតាមអ៊ីនធឺណិត!", ["~$1/hr or Free CI mins", "No hardware needed", "Good for testing"], 1),
            (1300, "🏆", "3. Android First!", "SMARTEST $0", POP_GREEN, POP_GREEN_TINT,
             "រៀន Android Kotlin Compose\nលើ Windows ហ្វ្រី 100% សិន!\nបានការងារចាំសន្សំទិញ Mac!", ["Android Studio FREE", "High demand in KH", "Upgrade to Mac later!"], 2),
        ]
        for cx, em, title, tag, col, tint, km_txt, bullets, slot in cards:
            c, dc = draw_comic_card(440, 540, border_col=INK, fill=tint, shadow_col=col, radius=24, border_w=4, shadow_offset=9)
            dc.rounded_rectangle((0, 0, 439, 64), radius=24, fill=col + (255,))
            dc.rectangle((0, 34, 439, 64), fill=col + (255,))
            dc.line((0, 64, 439, 64), fill=INK + (255,), width=4)
            paste_emoji(c, em, 38, 32, size=32)
            dc.text((66, 18), title, font=load_font(22, bold=True), fill=(255, 255, 255, 255))
            _tag(dc, 24, 80, tag, CARD_WHITE, col, 16, 32)
            km = render_khmer_png(km_txt, font_size=23, max_width=396, hex_color="111827", align="left")
            c.alpha_composite(km, (20, 124))
            by = 324
            f_b = load_font(19, mono=True, bold=True)
            for b in bullets:
                dc.rounded_rectangle((22, by, 418, by + 50), radius=12, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
                dc.text((38, by + 13), b, font=f_b, fill=col + (255,))
                by += 66
            layers.append(MotionLayer(pil_to_bgra(c), cx, 326, delay=0.14 + slot * 0.12, dur=0.42, anim="pop_spring", focus_slot=slot, glow_rgb=col, border_radius=24, content_pad_br=9))
        layers.append(make_floating_logo("android", 1646, 336, size=56, delay=0.46, phase=0.5))
        return MemeScene(accent_rgb=POP_CYAN, layers=layers, boy_mood="shocked", girl_mood="smart")

    # =========================================================================
    # 05. meme_xcode_storage — Xcode 42GB Disk Full Meme vs 16GB + External SSD!
    # =========================================================================
    if visual_key == "meme_xcode_storage":
        layers = make_meme_header(
            "💾 STORAGE HORROR MEME • XCODE 42GB!",
            POP_ORANGE,
            "ដំឡើង Xcode តែមួយភ្លែត — SSD 256GB ឡើង 99% FULL ភ្លាម!",
            "The #1 hidden hardware trap every junior iOS developer hits on week 1",
        )
        # Slot 0: Disk 99% Full Panic Bar Card
        c0, d0 = draw_comic_card(740, 560, border_col=INK, fill=POP_RED_TINT, shadow_col=POP_RED, radius=26, border_w=4, shadow_offset=9)
        _tag(d0, 28, 26, "MAC 256GB SSD • PANIC!", POP_RED, (255, 255, 255), 18, 38)
        paste_emoji(c0, "😱", 674, 48, size=48)
        # Giant Comic Storage Meter Bar!
        d0.text((30, 96), "Macintosh HD — 253.8 GB of 256 GB Used (99%!)", font=load_font(22, bold=True), fill=POP_RED + (255,))
        d0.rounded_rectangle((28, 134, 712, 198), radius=16, fill=CARD_WHITE + (255,), outline=INK + (255,), width=4)
        # Colored stacked segments
        d0.rounded_rectangle((32, 138, 190, 194), radius=12, fill=MUTED + (255,))
        d0.rectangle((184, 138, 490, 194), fill=POP_RED + (255,))
        d0.rectangle((490, 138, 696, 194), fill=POP_ORANGE + (255,))
        d0.text((52, 155), "macOS", font=load_font(18, bold=True), fill=(255, 255, 255, 255))
        d0.text((226, 155), "Xcode + Simulators (42GB+)", font=load_font(18, bold=True), fill=(255, 255, 255, 255))
        d0.text((516, 155), "DerivedData!", font=load_font(18, bold=True), fill=(255, 255, 255, 255))
        km0 = render_khmer_png(
            "«សុំទោស! ត្រូវការទំហំទំនេរ 30GB ទៀត\nដើម្បី Update Xcode!» 😭\nទិញ 8GB RAM + 256GB ដឹងតែយំ!",
            font_size=27, max_width=680, hex_color="111827", align="left",
        )
        c0.alpha_composite(km0, (28, 240))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_RED, border_radius=26, content_pad_br=9))

        # Slot 1: Survival Hack Card
        c1, d1 = draw_comic_card(740, 560, border_col=INK, fill=POP_GREEN_TINT, shadow_col=POP_GREEN, radius=26, border_w=4, shadow_offset=9)
        _tag(d1, 28, 26, "PRO SURVIVAL HACK", POP_GREEN, (255, 255, 255), 18, 38)
        paste_emoji(c1, "⚡", 674, 48, size=48)
        hacks = [
            ("1. MUST BUY: 16GB RAM!", "RAM មិនអាចដំឡើងថែមក្រោយបានទេ! (8GB = Lag!)", POP_BLUE, 96),
            ("2. External NVMe SSD 1TB ($60)", "ទុក Xcode Projects, DerivedData & Docker លើ SSD ក្រៅ!", POP_GREEN, 244),
            ("3. Delete Old Simulators", "រក្សាទុកតែ iOS ជំនាន់ចុងក្រោយ 1 -> ចំណេញ 20GB ភ្លាម!", POP_ORANGE, 392),
        ]
        for h_en, h_km, col, hy in hacks:
            d1.rounded_rectangle((28, hy, 712, hy + 128), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
            d1.text((48, hy + 14), h_en, font=load_font(23, bold=True), fill=col + (255,))
            km = render_khmer_png(h_km, font_size=22, max_width=640, hex_color="111827", align="left")
            c1.alpha_composite(km, (44, hy + 52))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_GREEN, border_radius=26, content_pad_br=9))
        return MemeScene(accent_rgb=POP_ORANGE, layers=layers, boy_mood="shocked", girl_mood="smart")

    # =========================================================================
    # 06. meme_apple_99_fee — Apple $99/yr vs Google Play $25 + FREE $0 Secret!
    # =========================================================================
    if visual_key == "meme_apple_99_fee":
        layers = make_meme_header(
            "💸 DEVELOPER FEES • $99/YR VS $25 ONCE",
            POP_PINK,
            "Apple $99 រាល់ឆ្នាំ vs Google $25 មួយជីវិត — តែមានវិធីហ្វ្រី $0!",
            "You do NOT need to pay Apple $99 just to learn SwiftUI and build your portfolio",
        )
        # Slot 0: Fee Shock Comparison
        c0, d0 = draw_comic_card(740, 560, border_col=INK, fill=POP_PINK_TINT, shadow_col=POP_PINK, radius=26, border_w=4, shadow_offset=9)
        _tag(d0, 28, 26, "STORE PUBLISHING FEES", POP_PINK, (255, 255, 255), 18, 38)
        d0.rounded_rectangle((28, 96, 712, 270), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
        d0.text((120, 122), "Apple Developer Program", font=load_font(24, bold=True), fill=INK + (255,))
        d0.text((120, 162), "$99 / EVERY YEAR!", font=load_font(34, bold=True), fill=POP_RED + (255,))
        d0.text((120, 212), "(~400,000 KHR per year to publish)", font=load_font(19, bold=False), fill=MUTED + (255,))

        d0.rounded_rectangle((28, 298, 712, 472), radius=18, fill=POP_GREEN_TINT + (255,), outline=INK + (255,), width=3)
        d0.text((120, 324), "Google Play Console", font=load_font(24, bold=True), fill=INK + (255,))
        d0.text((120, 364), "$25 / ONE TIME FOREVER!", font=load_font(32, bold=True), fill=POP_GREEN + (255,))
        d0.text((120, 414), "(Pay once -> Publish unlimited apps)", font=load_font(19, bold=False), fill=MUTED + (255,))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_PINK, border_radius=26, content_pad_br=9))
        layers.append(make_floating_logo("swift", 226, 478, size=60, delay=0.30, phase=0.0))
        layers.append(make_floating_logo("android", 226, 680, size=60, delay=0.38, phase=1.0))

        # Slot 1: Secret $0 Hack!
        c1, d1 = draw_comic_card(740, 560, border_col=INK, fill=POP_YELLOW_TINT, shadow_col=POP_GREEN, radius=26, border_w=4, shadow_offset=9)
        _tag(d1, 28, 26, "SECRET HACK • $0 TO LEARN!", POP_GREEN, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🤑", 674, 48, size=48)
        km1 = render_khmer_png(
            "1. Xcode + iOS Simulator = ហ្វ្រី $0!\n\n"
            "2. ប្រើ Apple ID ធម្មតា ដោតខ្សែ Run App\n   លើ iPhone ពិតរបស់អ្នកផ្ទាល់ = ហ្វ្រី $0!\n\n"
            "3. ពេលចូលធ្វើការក្រុមហ៊ុន / ធនាគារ\n   ក្រុមហ៊ុនជាអ្នកបង់ថ្លៃ $99 ឲ្យយើង! 🎉",
            font_size=26, max_width=680, hex_color="111827", align="left",
        )
        c1.alpha_composite(km1, (28, 102))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_GREEN, border_radius=26, content_pad_br=9))
        b_free = draw_comic_burst("$0 FREE\nTO LEARN!", POP_GREEN, (255, 255, 255), size=154, font_size=22, angle_deg=8.0)
        layers.append(MotionLayer(pil_to_bgra(b_free), 1560, 725, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=1, reveal_on_focus=True, content_pad_br=0))
        return MemeScene(accent_rgb=POP_PINK, layers=layers, boy_mood="shocked", girl_mood="rich")

    # =========================================================================
    # 07. cost_receipt_breakdown — Real Cambodia Starter Receipt (3 Voice-Synced Tiers!)
    # =========================================================================
    if visual_key == "cost_receipt_breakdown":
        layers = make_meme_header(
            "🧾 REAL CAMBODIA RECEIPT • 3 STARTER TIERS",
            POP_GREEN,
            "វិក្កយបត្រចំណាយពិតនៅខ្មែរ — ចាប់ផ្តើមពី $0 រហូតដល់ Pro!",
            "Pay step by step as your skills & salary grow — zero debt required",
        )
        receipts = [
            (180, "TIER 1", "Android Starter", "$0", POP_GREEN, POP_GREEN_TINT,
             ["Existing Windows PC: $0", "Android Studio: $0", "Kotlin + Compose: $0", "USB Test on Phone: $0"],
             "ចាប់ផ្តើមថ្ងៃនេះភ្លាម\nអត់អស់លុយមួយសេន!", 0),
            (740, "TIER 2", "Budget iOS Dev", "~$500", POP_BLUE, POP_BLUE_TINT,
             ["Used M1 / Mac Mini: ~$500", "Xcode + SwiftUI: $0", "Free Apple ID Test: $0", "Saved vs $2,000: +$1,500!"],
             "សន្សំបាន $1,500 ភ្លាម!\nគ្រប់គ្រាន់រកការងារបាន!", 1),
            (1300, "TIER 3", "Indie Launch", "+$25 / $99", POP_ORANGE, POP_ORANGE_TINT,
             ["Google Play: $25 once", "App Store: $99 / year", "Only pay when ready!", "Or let employer pay!"],
             "ចាំ App រួចរាល់ 100%\nសិនចាំបង់ថ្លៃ Publish!", 2),
        ]
        for cx, tier, title, price, col, tint, items, km_bot, slot in receipts:
            c, dc = draw_comic_card(440, 550, border_col=INK, fill=CARD_WHITE, shadow_col=col, radius=24, border_w=4, shadow_offset=9)
            dc.rounded_rectangle((0, 0, 439, 118), radius=24, fill=col + (255,))
            dc.rectangle((0, 74, 439, 118), fill=col + (255,))
            dc.line((0, 118, 439, 118), fill=INK + (255,), width=4)
            _tag(dc, 22, 16, tier, POP_YELLOW, INK, 16, 30)
            dc.text((24, 56), title, font=load_font(22, bold=True), fill=(255, 255, 255, 255))
            # Right big price inside header
            fp = load_font(30, bold=True)
            pw = int(dc.textlength(price, font=fp))
            dc.text((418 - pw, 52), price, font=fp, fill=POP_YELLOW + (255,))

            # Dashed receipt line items
            iy = 142
            fm = load_font(19, mono=True, bold=True)
            for it in items:
                dc.rounded_rectangle((22, iy, 418, iy + 48), radius=10, fill=tint + (255,), outline=INK + (255,), width=2)
                dc.text((36, iy + 13), it, font=fm, fill=INK + (255,))
                iy += 62
            km = render_khmer_png(km_bot, font_size=24, max_width=396, hex_color="111827", align="center")
            c.alpha_composite(km, ((440 - km.width) // 2, 416))
            layers.append(MotionLayer(pil_to_bgra(c), cx, 322, delay=0.14 + slot * 0.12, dur=0.42, anim="slide_up", focus_slot=slot, glow_rgb=col, border_radius=24, content_pad_br=9))
        return MemeScene(accent_rgb=POP_GREEN, layers=layers, boy_mood="happy", girl_mood="rich")

    # =========================================================================
    # 08. native_worth_it_banks — "Is Native Dead?" Clown Rumor vs Banks Truth!
    # =========================================================================
    if visual_key == "native_worth_it_banks":
        layers = make_meme_header(
            "🤡 RUMOR VS PHNOM PENH REALITY",
            POP_BLUE,
            "Flutter សម្លាប់ Native អស់ហើយ?! ការពិតនៅធនាគារខ្មែរ!",
            "Why Cambodia's biggest banks and fintech super-apps still aggressively hire Native devs",
        )
        # Slot 0: Facebook Clown Rumor
        c0, d0 = draw_comic_card(740, 560, border_col=INK, fill=POP_RED_TINT, shadow_col=POP_RED, radius=26, border_w=4, shadow_offset=9)
        _tag(d0, 28, 26, "FACEBOOK RUMOR", POP_RED, (255, 255, 255), 18, 38)
        paste_emoji(c0, "🤡", 370, 168, size=92)
        km0 = render_khmer_png(
            "«ឆ្នាំ ២០២៦ គេប្រើតែ Flutter & React Native ទេ!\nរៀន Swift ឬ Kotlin អត់មានការងារធ្វើទេ!»",
            font_size=28, max_width=660, hex_color="EF4444", align="center",
        )
        c0.alpha_composite(km0, ((740 - km0.width) // 2, 260))
        d0.rounded_rectangle((110, 444, 630, 514), radius=16, fill=CARD_WHITE + (255,), outline=POP_RED + (255,), width=4)
        d0.text((168, 466), "VERDICT: 100% FAKE NEWS!", font=load_font(24, bold=True), fill=POP_RED + (255,))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_RED, border_radius=26, content_pad_br=9))

        # Slot 1: Banks & Super-Apps Reality!
        c1, d1 = draw_comic_card(740, 560, border_col=INK, fill=POP_BLUE_TINT, shadow_col=POP_BLUE, radius=26, border_w=4, shadow_offset=9)
        _tag(d1, 28, 26, "PHNOM PENH TECH REALITY", POP_BLUE, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🏦", 674, 48, size=48)
        reasons = [
            ("Banking Security & Biometrics", "FaceID, Keychain, Anti-Jailbreak & eKYC Liveness"),
            ("KHQR Camera & Hardware SDKs", "Zero-lag QR scanner, NFC tap-to-pay, Bluetooth POS"),
            ("120Hz Butter-Smooth Super-Apps", "ABA, ACLEDA, Wing, Bakong & Telecom giants!"),
        ]
        ry = 98
        for en_t, sub in reasons:
            d1.rounded_rectangle((28, ry, 712, ry + 114), radius=18, fill=CARD_WHITE + (255,), outline=INK + (255,), width=3)
            d1.text((48, ry + 16), en_t, font=load_font(23, bold=True), fill=POP_BLUE + (255,))
            d1.text((48, ry + 56), sub, font=load_font(19, mono=True), fill=MUTED + (255,))
            ry += 134
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_BLUE, border_radius=26, content_pad_br=9))
        b_hot = draw_comic_burst("HIRING\nHOT!", POP_YELLOW, INK, size=144, font_size=24, angle_deg=11.0)
        layers.append(MotionLayer(pil_to_bgra(b_hot), 1580, 740, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=1, reveal_on_focus=True, content_pad_br=0))
        return MemeScene(accent_rgb=POP_BLUE, layers=layers, boy_mood="shocked", girl_mood="rich")

    # =========================================================================
    # 09. supply_demand_salary — Crowded Junior Pool vs Rare Native Ceiling!
    # =========================================================================
    if visual_key == "supply_demand_salary":
        layers = make_meme_header(
            "📊 SUPPLY & DEMAND MEME • SALARY CEILING",
            POP_GREEN,
            "100 នាក់ប្រជែង 1 កៅអី vs Native កម្រមានអ្នកចេះ → ប្រាក់ខែខ្ពស់!",
            "Simple economics: Fewer strong Swift & Kotlin devs means faster interviews & higher senior pay",
        )
        # Slot 0: Crowded Cross-Platform Junior Pool
        c0, d0 = draw_comic_card(740, 560, border_col=INK, fill=POP_ORANGE_TINT, shadow_col=POP_ORANGE, radius=26, border_w=4, shadow_offset=9)
        _tag(d0, 28, 26, "CROSS-PLATFORM JUNIOR POOL", POP_ORANGE, (255, 255, 255), 18, 38)
        # Big crowded bar visual
        d0.text((30, 96), "Applicants per Junior Opening:", font=load_font(22, bold=True), fill=INK + (255,))
        d0.rounded_rectangle((28, 136, 712, 206), radius=16, fill=POP_ORANGE + (255,), outline=INK + (255,), width=4)
        d0.text((220, 156), "100+ APPLICANTS!", font=load_font(28, bold=True), fill=(255, 255, 255, 255))
        paste_emoji(c0, "😅", 370, 276, size=66)
        km0 = render_khmer_png(
            "និស្សិតទើបចប់ភាគច្រើនរៀនដូចគ្នាទាំងអស់\nបើ Portfolio អត់ខ្លាំង ពិបាកលេចធ្លោជាងគេ!",
            font_size=26, max_width=660, hex_color="111827", align="center",
        )
        c0.alpha_composite(km0, ((740 - km0.width) // 2, 342))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_ORANGE, border_radius=26, content_pad_br=9))

        # Slot 1: Rare Native Dev Advantage!
        c1, d1 = draw_comic_card(740, 560, border_col=INK, fill=POP_GREEN_TINT, shadow_col=POP_GREEN, radius=26, border_w=4, shadow_offset=9)
        _tag(d1, 28, 26, "NATIVE SWIFT / KOTLIN POOL", POP_GREEN, (255, 255, 255), 18, 38)
        d1.text((30, 96), "Qualified Applicants per Opening:", font=load_font(22, bold=True), fill=INK + (255,))
        d1.rounded_rectangle((28, 136, 290, 206), radius=16, fill=POP_GREEN + (255,), outline=INK + (255,), width=4)
        d1.text((54, 156), "ONLY 5–10!", font=load_font(28, bold=True), fill=(255, 255, 255, 255))
        paste_emoji(c1, "💰", 370, 276, size=66)
        km1 = render_khmer_png(
            "គូប្រជែងតិច → ងាយជាប់សម្ភាសន៍លឿន!\nហើយប្រាក់ខែ Senior នៅធនាគារ & Fintech ឡើងខ្ពស់កប់!",
            font_size=26, max_width=660, hex_color="16A34A", align="center",
        )
        c1.alpha_composite(km1, ((740 - km1.width) // 2, 342))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_GREEN, border_radius=26, content_pad_br=9))
        layers.append(make_floating_logo("swift", 1560, 464, size=56, delay=0.45, phase=0.2))
        layers.append(make_floating_logo("kotlin", 1646, 464, size=52, delay=0.52, phase=1.0))
        return MemeScene(accent_rgb=POP_GREEN, layers=layers, boy_mood="shocked", girl_mood="rich")

    # =========================================================================
    # 10. decision_tree_3paths — Pick Your Path (3 Voice-Synced Career Cards!)
    # =========================================================================
    if visual_key == "decision_tree_3paths":
        layers = make_meme_header(
            "🗺️ CAREER DECISION MAP • PICK YOUR PATH",
            POP_PURPLE,
            "ផ្លូវទាំង ៣ សម្រាប់ជ្រើសរើសតាមកាបូបលុយរបស់អ្នកថ្ងៃនេះ!",
            "Every path leads to a real Mobile Dev job in Cambodia — pick the one that fits you now",
        )
        paths = [
            (180, "PATH 1", "Windows + $0 Budget", "android", "wobble", POP_GREEN, POP_GREEN_TINT,
             "ចាប់ផ្តើម Android Kotlin\nឬ Flutter លើ Windows ភ្លាម!\nកុំចាំទិញ Mac ទើបរៀន!", 0),
            (740, "PATH 2", "Used Mac (~$500)", "swift", "wobble", POP_ORANGE, POP_ORANGE_TINT,
             "ដាក់ចិត្តរៀន iOS SwiftUI\nគូប្រជែងតិច & តម្លៃខ្លួនខ្ពស់\nនៅធនាគារ & Enterprise!", 1),
            (1300, "PATH 3", "Super-Power Combo!", "flutter", "wobble", POP_PURPLE, POP_PURPLE_TINT,
             "ចេះ Flutter/RN ផង\n+ Native Swift/Kotlin Bridge!\nក្រុមហ៊ុនណាក៏ដណ្តើមជួល!", 2),
        ]
        for cx, tag, title, logo, lmode, col, tint, km_txt, slot in paths:
            c, dc = draw_comic_card(440, 540, border_col=INK, fill=tint, shadow_col=col, radius=24, border_w=4, shadow_offset=9)
            dc.rounded_rectangle((0, 0, 439, 68), radius=24, fill=col + (255,))
            dc.rectangle((0, 38, 439, 68), fill=col + (255,))
            dc.line((0, 68, 439, 68), fill=INK + (255,), width=4)
            _tag(dc, 22, 16, tag, POP_YELLOW, INK, 17, 34)
            dc.text((132, 22), title, font=load_font(20, bold=True), fill=(255, 255, 255, 255))
            # Circle backing for animated inner_logo!
            dc.ellipse((158, 96, 282, 220), fill=CARD_WHITE + (255,), outline=INK + (255,), width=4)
            km = render_khmer_png(km_txt, font_size=26, max_width=396, hex_color="111827", align="center")
            c.alpha_composite(km, ((440 - km.width) // 2, 252))
            layers.append(MotionLayer(
                pil_to_bgra(c), cx, 326, delay=0.14 + slot * 0.12, dur=0.42, anim="pop_spring",
                focus_slot=slot, glow_rgb=col, border_radius=24, content_pad_br=9,
                inner_logo=(logo, 76, 220, 158, lmode), float_phase=slot * 0.9,
            ))
        return MemeScene(accent_rgb=POP_PURPLE, layers=layers, boy_mood="happy", girl_mood="rich")

    # =========================================================================
    # 11. outro_meme_checklist — 5-Point Voice-Synced Meme Survival Cheat Sheet!
    # =========================================================================
    if visual_key == "outro_meme_checklist":
        layers = make_meme_header(
            "📸 PAUSE & SCREENSHOT • 5-POINT CHEAT SHEET",
            POP_BLUE,
            "សង្ខេប ៥ ចំណុចទុកចងចាំ មុនចំណាយលុយទិញកុំព្យូទ័រ!",
            "Screenshot this survival guide — every row activates in exact sync with voice",
        )
        rows = [
            ("01", "Skip $2,000 Mac", "Used MacBook M1 16GB ឬ Mac Mini (~$500) រត់ Xcode រលូន 100%!", POP_PURPLE, POP_PURPLE_TINT),
            ("02", "16GB RAM First", "RAM 16GB ជាចាំបាច់! បើ SSD 256GB តូច ប្រើ External SSD ($60) ជំនួយ", POP_ORANGE, POP_ORANGE_TINT),
            ("03", "$0 Free iOS Test", "រៀន & ដោតខ្សែ Test លើ iPhone ពិត = ហ្វ្រី $0 (កុំទាន់បង់ $99!)", POP_GREEN, POP_GREEN_TINT),
            ("04", "Native Is Alive!", "ធនាគារ & Fintech នៅខ្មែរនៅតែជួល Native Swift & Kotlin ប្រាក់ខែខ្ពស់", POP_BLUE, POP_BLUE_TINT),
            ("05", "Start Today!", "មាន Windows ប្រើ Windows រៀនថ្ងៃនេះភ្លាម កុំចាំទិញ Mac ថ្លៃ!", POP_PINK, POP_PINK_TINT),
        ]
        for idx, (num, tag, desc, col, tint) in enumerate(rows):
            layers.append(_make_comic_row(num, tag, desc, 304 + idx * 130, col, tint, focus_slot=idx, delay=0.10 + idx * 0.08))
        return MemeScene(accent_rgb=POP_BLUE, layers=layers, boy_mood="happy", girl_mood="smart")

    # =========================================================================
    # 12. outro_cta_vote — Playful Kid Boy + Kid Girl Next-Video Vote!
    # =========================================================================
    if visual_key == "outro_cta_vote":
        layers: List[MotionLayer] = []
        hero, dh = draw_comic_card(1560, 294, border_col=INK, fill=POP_YELLOW_TINT, shadow_col=POP_PINK, radius=28, border_w=5, shadow_offset=9)
        _tag(dh, 560, 24, "THANKS FOR WATCHING!  •  GG!", POP_PINK, (255, 255, 255), 20, 42)
        km_h = render_khmer_png(
            "🎉 សើចផង យល់ច្បាស់ផង? កុំភ្លេច Like, Share & Subscribe!",
            font_size=42, max_width=1460, hex_color="111827", align="center", font_name="Battambang-Bold",
        )
        hero.alpha_composite(km_h, ((1560 - km_h.width) // 2, 92))
        km_s = render_khmer_png(
            "Comment បោះឆ្នោតខាងក្រោម — វីដេអូក្រោយចង់មើលប្រធានបទមួយណា?",
            font_size=28, max_width=1460, hex_color="2563EB", align="center",
        )
        hero.alpha_composite(km_s, ((1560 - km_s.width) // 2, 188))
        layers.append(MotionLayer(pil_to_bgra(hero), 180, 124, delay=0.06, dur=0.42, anim="pop_spring", content_pad_br=9))

        # Slot 0: Vote 1 (Topic 7)
        v1, dv1 = draw_comic_card(740, 326, border_col=INK, fill=POP_BLUE_TINT, shadow_col=POP_BLUE, radius=24, border_w=4, shadow_offset=9)
        _tag(dv1, 28, 24, "COMMENT: 1", POP_BLUE, (255, 255, 255), 20, 42)
        paste_emoji(v1, "🚀", 674, 48, size=48)
        km_v1 = render_khmer_png(
            "ឈប់ធ្វើ Todo App ទៀត!\nធ្វើ Project 1 នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!",
            font_size=30, max_width=680, hex_color="111827", align="left",
        )
        v1.alpha_composite(km_v1, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v1), 180, 466, delay=0.20, dur=0.42, anim="slide_left", focus_slot=0, glow_rgb=POP_BLUE, border_radius=24, content_pad_br=9))

        # Slot 1: Vote 2 (Topic 8)
        v2, dv2 = draw_comic_card(740, 326, border_col=INK, fill=POP_ORANGE_TINT, shadow_col=POP_ORANGE, radius=24, border_w=4, shadow_offset=9)
        _tag(dv2, 28, 24, "COMMENT: 2", POP_ORANGE, (255, 255, 255), 20, 42)
        paste_emoji(v2, "📲", 674, 48, size=48)
        km_v2 = render_khmer_png(
            "7 មូលហេតុដែល Google Play & App Store\nReject កម្មវិធីដំបូងរបស់អ្នក (វិធី Pass!)",
            font_size=30, max_width=680, hex_color="111827", align="left",
        )
        v2.alpha_composite(km_v2, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v2), 1000, 466, delay=0.32, dur=0.42, anim="slide_right", focus_slot=1, glow_rgb=POP_ORANGE, border_radius=24, content_pad_br=9))

        for idx, (nm, sp) in enumerate([("swift", False), ("kotlin", False), ("android", False), ("flutter", False), ("react", True), ("typescript", False)]):
            layers.append(make_floating_logo(nm, 340 + idx * 230, 862, size=60, delay=0.44 + idx * 0.06, spin=sp, phase=idx * 0.8))
        return MemeScene(accent_rgb=POP_PINK, layers=layers, boy_mood="happy", girl_mood="rich", show_avatars=False)

    raise ValueError(f"Unknown Topic 6 visual key: {visual_key}")

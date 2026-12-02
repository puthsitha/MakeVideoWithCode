"""
YouTube Topic 5 — 14 Vox Editorial Cut-Paper Scenes (100% Voice-Synced Active Focus!)
Skill applied: jaredcassoutt/vox-editorial
Every card, IDE diff, phone mockup, stamp, and checklist row has an explicit `focus_slot`
matched 1:1 to the synthesized audio cues in `yt_topic5/output/timings.json`.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from PIL import Image, ImageDraw

from engine_vox import (
    AMBER,
    AMBER_TINT,
    CARD_WHITE,
    CHARCOAL,
    COBALT,
    COBALT_TINT,
    CRIMSON,
    CRIMSON_TINT,
    EMERALD,
    EMERALD_TINT,
    SAFE_W,
    SAFE_X0,
    SAFE_Y0,
    SLATE,
    VOX_YELLOW,
    VOX_YELLOW_SOFT,
    AnimatedIDE,
    MotionLayer,
    VoxScene,
    draw_vox_card,
    draw_vox_stamp,
    load_font,
    make_floating_logo,
    make_vox_code_card,
    make_vox_header,
    make_vox_phone,
    paste_emoji,
    pil_to_bgra,
    render_khmer_png,
)


def _draw_tag(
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
    d.rounded_rectangle((x, y, x + tw, y + h), radius=10, fill=bg_rgb + (255,), outline=CHARCOAL + (255,), width=2)
    d.text((x + 13, y + (h - font_size) // 2 - 2), text, font=f, fill=txt_rgb + (255,))
    return tw


def _make_editorial_row(
    idx_str: str,
    tag_en: str,
    khmer_text: str,
    y: int,
    accent: Tuple[int, int, int],
    tint: Tuple[int, int, int],
    focus_slot: int,
    delay: float = 0.14,
) -> MotionLayer:
    row, dr = draw_vox_card(1560, 112, border_col=accent, fill=tint, radius=18, border_w=3, shadow_offset=7)
    dr.rounded_rectangle((16, 18, 92, 94), radius=14, fill=accent + (255,), outline=CHARCOAL + (255,), width=2)
    dr.text((34, 38), idx_str, font=load_font(30, bold=True), fill=(255, 255, 255, 255))
    _draw_tag(dr, 114, 37, tag_en, accent, (255, 255, 255), 18, 38)
    km = render_khmer_png(khmer_text, font_size=26, max_width=1080, hex_color="141619", align="left")
    row.alpha_composite(km, (434, max(8, (112 - km.height) // 2)))
    return MotionLayer(
        pil_to_bgra(row), 180, y, delay=delay, dur=0.40,
        anim="slide_left", focus_slot=focus_slot, glow_rgb=accent,
        border_radius=18, content_pad_br=7, pointer_anchor=(0.86, 0.56),
    )


def build_topic5_scene(visual_key: str) -> VoxScene:
    # =========================================================================
    # 01. hook_30sec_reject — Slot 0: Confident PR Submitted | Slot 1: Rejected in 30s!
    # =========================================================================
    if visual_key == "hook_30sec_reject":
        layers = make_vox_header(
            "📋 LIVE INTERVIEW AUDIT • CAMBODIA",
            CRIMSON,
            "App ដើរធម្មតា — ហេតុអ្វី Senior បើកមើល 30 វិនាទីក៏ Reject?!",
            "Why running features alone is never enough to pass a Mobile Dev take-home review",
        )
        # Slot 0: Confident Junior Submission
        c0, d0 = draw_vox_card(740, 560, border_col=COBALT, fill=COBALT_TINT, radius=22, border_w=4, shadow_offset=8, tape_rgb=VOX_YELLOW)
        _draw_tag(d0, 28, 28, "JUNIOR CANDIDATE • DAY 7", COBALT, (255, 255, 255), 18, 38)
        paste_emoji(c0, "🧑‍💻", 676, 48, size=44)
        km0 = render_khmer_png(
            "«ធ្វើ Take-Home អស់ ១ សប្តាហ៍\nUI ស្អាត • API ដើរធម្មតា • Push GitHub!»",
            font_size=28, max_width=680, hex_color="141619", align="left",
        )
        c0.alpha_composite(km0, (26, 94))
        d0.rounded_rectangle((28, 232, 712, 420), radius=16, fill=CARD_WHITE + (255,), outline=COBALT + (255,), width=2)
        f_m = load_font(20, mono=True)
        for i, ln in enumerate([
            "git add .",
            "git commit -m 'final project done'",
            "git push origin main",
            "-> Email sent to Tech Lead!",
        ]):
            d0.text((48, 254 + i * 38), ln, font=f_m, fill=(COBALT if i == 3 else CHARCOAL) + (255,))
        km0b = render_khmer_png("រំពឹងថា៖ ដឹងតែបានហៅសម្ភាសន៍ជុំទី ២! 😊", font_size=24, max_width=680, hex_color="1D4ED8", align="left")
        c0.alpha_composite(km0b, (26, 456))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.45, anim="slide_left", focus_slot=0, glow_rgb=COBALT, border_radius=22, content_pad_br=8))

        # Slot 1: Senior 30-Second Code Audit -> REJECTED!
        c1, d1 = draw_vox_card(740, 560, border_col=CRIMSON, fill=CRIMSON_TINT, radius=22, border_w=4, shadow_offset=8, tape_rgb=CRIMSON)
        _draw_tag(d1, 28, 28, "SENIOR REVIEWER • 00:30 SEC", CRIMSON, (255, 255, 255), 18, 38)
        paste_emoji(c1, "⏱️", 676, 48, size=44)
        km1 = render_khmer_png(
            "Senior បើកមើលកូដមិនទាន់បាន ៣០ វិនាទី៖\n«អរគុណ! តែយើងសុំជ្រើសបេក្ខជនផ្សេង...»",
            font_size=28, max_width=680, hex_color="D92B2B", align="left",
        )
        c1.alpha_composite(km1, (26, 94))
        d1.rounded_rectangle((28, 232, 712, 420), radius=16, fill=CARD_WHITE + (255,), outline=CRIMSON + (255,), width=2)
        for i, ln in enumerate([
            "[x] HomeScreen.dart -> 842 lines!",
            "[x] API_KEY hardcoded in repo!",
            "[x] Crash on Airplane Mode!",
            "[x] 0 tests / no dispose()",
        ]):
            d1.text((48, 254 + i * 38), ln, font=f_m, fill=CRIMSON + (255,))
        km1b = render_khmer_png("Senior មិនមើលតែ UI — គេមើលគុណភាពកូដខាងក្នុង!", font_size=24, max_width=680, hex_color="141619", align="left")
        c1.alpha_composite(km1b, (26, 456))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.45, anim="slide_right", focus_slot=1, glow_rgb=CRIMSON, border_radius=22, content_pad_br=8))

        # Voice-synced REJECTED stamp pops in the exact millisecond Slot 1 activates!
        st_rej = draw_vox_stamp("REJECTED", CRIMSON, angle_deg=-10.0, font_size=40)
        layers.append(MotionLayer(pil_to_bgra(st_rej), 1440, 535, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=1, reveal_on_focus=True, content_pad_br=0))
        return VoxScene(accent_rgb=CRIMSON, layers=layers, pan_dir=1)

    # =========================================================================
    # 02. hook_title_vox — Slot 0: Vox Cover | Slot 1: 4 Mobile Stacks Bar
    # =========================================================================
    if visual_key == "hook_title_vox":
        layers: List[MotionLayer] = []
        # Slot 0: Big Editorial Magazine Cover Card
        cov, dc = draw_vox_card(1560, 510, border_col=CHARCOAL, fill=CARD_WHITE, radius=26, border_w=4, shadow_offset=10, tape_rgb=VOX_YELLOW)
        _draw_tag(dc, 530, 30, "VOX EDITORIAL • LIVE CODE REVIEW", CHARCOAL, VOX_YELLOW, 19, 42)
        km_h1 = render_khmer_png(
            "កំហុស ៥ យ៉ាងដែលធ្វើឲ្យ Junior Mobile Dev",
            font_size=52, max_width=1440, hex_color="141619", align="center", font_name="Battambang-Bold",
        )
        cov.alpha_composite(km_h1, ((1560 - km_h1.width) // 2, 102))
        # Signature Vox Yellow highlight strip behind second headline!
        km_h2 = render_khmer_png(
            "ធ្លាក់ Technical Interview នៅកម្ពុជា!",
            font_size=48, max_width=1440, hex_color="141619", align="center", font_name="Battambang-Bold",
        )
        hx = (1560 - km_h2.width) // 2
        dc.rounded_rectangle((hx - 24, 214, hx + km_h2.width + 24, 294), radius=14, fill=VOX_YELLOW + (255,))
        cov.alpha_composite(km_h2, (hx, 198))
        # Junior ❌ vs Senior ✅ editorial pill pair inside cover
        dc.rounded_rectangle((280, 344, 740, 444), radius=18, fill=CRIMSON_TINT + (255,), outline=CRIMSON + (255,), width=4)
        paste_emoji(cov, "❌", 336, 394, size=38)
        dc.text((382, 376), "JUNIOR CODE REVIEW", font=load_font(26, bold=True), fill=CRIMSON + (255,))
        dc.rounded_rectangle((820, 344, 1280, 444), radius=18, fill=EMERALD_TINT + (255,), outline=EMERALD + (255,), width=4)
        paste_emoji(cov, "✅", 876, 394, size=38)
        dc.text((922, 376), "SENIOR REFACTOR", font=load_font(26, bold=True), fill=EMERALD + (255,))
        layers.append(MotionLayer(pil_to_bgra(cov), 180, 132, delay=0.06, dur=0.46, anim="pop_spring", focus_slot=0, glow_rgb=CHARCOAL, border_radius=26, content_pad_br=10, pointer_anchor=(0.82, 0.72)))

        # Slot 1: All 4 Mobile Stacks Banner Card + Official Animated Logos
        st, ds = draw_vox_card(1560, 224, border_col=COBALT, fill=VOX_YELLOW_SOFT, radius=24, border_w=4, shadow_offset=8)
        km_st = render_khmer_png(
            "ប្រើបានគ្រប់ Mobile Stack ទាំង ៤ — កែ ៥ ចំណុចនេះដឹងតែជាប់ Interview!",
            font_size=30, max_width=1460, hex_color="141619", align="center",
        )
        st.alpha_composite(km_st, ((1560 - km_st.width) // 2, 20))
        stack_labels = [("Flutter / Dart", 120), ("React Native", 488), ("iOS SwiftUI", 856), ("Android Kotlin", 1224)]
        for lbl, sx in stack_labels:
            ds.rounded_rectangle((sx, 102, sx + 306, 186), radius=16, fill=CARD_WHITE + (255,), outline=CHARCOAL + (255,), width=3)
            ds.text((sx + 84, 131), lbl, font=load_font(22, bold=True), fill=CHARCOAL + (255,))
        layers.append(MotionLayer(pil_to_bgra(st), 180, 694, delay=0.22, dur=0.46, anim="slide_up", focus_slot=1, glow_rgb=COBALT, border_radius=24, content_pad_br=8, pointer_anchor=(0.50, 0.64)))

        # Floating animated official transparent logos inside each stack pill (tuned for active 1.045x zoom)!
        layers.append(make_floating_logo("flutter", 296, 814, size=46, delay=0.35, phase=0.0))
        layers.append(make_floating_logo("react", 684, 814, size=46, delay=0.42, spin=True, phase=0.8))
        layers.append(make_floating_logo("swift", 1066, 814, size=46, delay=0.49, phase=1.6))
        layers.append(make_floating_logo("android", 1450, 814, size=46, delay=0.56, phase=2.4))
        return VoxScene(accent_rgb=COBALT, layers=layers, pan_dir=1)

    # =========================================================================
    # 03. hook_5_mistakes_map — 5 Voice-Synced Items (Slot 0 -> 1 -> 2 -> 3 -> 4!)
    # =========================================================================
    if visual_key == "hook_5_mistakes_map":
        layers = make_vox_header(
            "🗺️ INTERVIEW RED FLAGS • 5 MISTAKES",
            CHARCOAL,
            "កំហុសធំៗទាំង ៥ ដែល Senior Interviewer ស្អប់បំផុត!",
            "Each item activates in exact sync as we introduce all 5 code review mistakes",
        )
        rows = [
            ("01", "God Screen", "សរសេរ 800+ បន្ទាត់លាយ UI, API និង Logic ញាត់ចូល File តែមួយ", CRIMSON, CRIMSON_TINT),
            ("02", "Hardcoded Keys", "ទុក API Key & Secret ត្រង់ក្នុងកូដ ហើយ Push ឡើង Public GitHub", AMBER, AMBER_TINT),
            ("03", "Missing UI States", "ធ្វើតែ Happy Path — ភ្លេច Loading, Empty & Offline Error Retry", COBALT, COBALT_TINT),
            ("04", "Lifecycle Leaks", "ភ្លេច dispose() / mounted check → App Crash ពេលចុច Back", CRIMSON, CRIMSON_TINT),
            ("05", "Zero Layers", "UI ហៅ http.get() + json['data'] ផ្ទាល់ — សរសេរ Test មិនកើត!", EMERALD, EMERALD_TINT),
        ]
        for idx, (num, tag, desc, col, tint) in enumerate(rows):
            layers.append(_make_editorial_row(num, tag, desc, 304 + idx * 130, col, tint, focus_slot=idx, delay=0.10 + idx * 0.08))
        return VoxScene(accent_rgb=CRIMSON, layers=layers, pan_dir=1)

    # =========================================================================
    # 04. m1_god_screen_code — Slot 0: Junior 800-line God Screen | Slot 1: Senior Split
    # =========================================================================
    if visual_key == "m1_god_screen_code":
        layers = make_vox_header(
            "💥 MISTAKE #1 • THE 800-LINE GOD SCREEN",
            CRIMSON,
            "កំហុសទី 1: ញាត់ UI + API + Logic 800 បន្ទាត់ក្នុង File តែមួយ!",
            "Junior God Widget (Left) vs Senior Single-Responsibility Refactor (Right)",
        )
        ide_bad = make_vox_code_card(
            180, 316, 755, 594, "home_screen.dart (842 lines!)",
            [
                ("class HomeScreen extends StatefulWidget {", "bad"),
                ("  // 35+ state vars mixed together...", "comment"),
                ("  bool loading = false; List items = [];", "bad"),
                ("  Future<void> buyNow() async {", "normal"),
                ("    final r = await http.post(Uri.parse('...'));", "bad"),
                ("    final disc = total > 50 ? total * 0.1 : 0;", "bad"),
                ("    if (email.contains('@')) { ... }", "bad"),
                ("  }", "normal"),
                ("  Widget build(ctx) { // 600 lines of UI!", "bad"),
                ("    return Column(children: [ /* chaos */ ]);", "bad"),
                ("  }", "normal"),
                ("}", "normal"),
            ],
            font_size=18, badge=("JUNIOR - FAIL", CRIMSON), delay=0.12, focus_slot=0, glow_rgb=CRIMSON, type_on_focus=True,
        )
        ide_good = make_vox_code_card(
            985, 316, 755, 594, "order_screen.dart (< 90 lines!)",
            [
                ("class OrderScreen extends ConsumerWidget {", "good"),
                ("  @override", "keyword"),
                ("  Widget build(ctx, ref) {", "normal"),
                ("    final state = ref.watch(orderCtrlProvider);", "highlight"),
                ("    return Scaffold(", "normal"),
                ("      appBar: const OrderHeader(),", "good"),
                ("      body: state.when(", "highlight"),
                ("        loading: () => const OrderShimmer(),", "good"),
                ("        error: (e, _) => ErrorRetryView(e),", "good"),
                ("        data: (list) => OrderListView(list),", "good"),
                ("      ),", "normal"),
                ("    );", "normal"),
            ],
            font_size=18, badge=("SENIOR - PASS", EMERALD), delay=0.24, focus_slot=1, glow_rgb=EMERALD, type_on_focus=True,
        )
        st_pass = draw_vox_stamp("CLEAN SPLIT", EMERALD, angle_deg=-7.0, font_size=30)
        layers.append(MotionLayer(pil_to_bgra(st_pass), 1445, 792, delay=0.0, dur=0.34, anim="pop_spring", focus_slot=1, reveal_on_focus=True, content_pad_br=0))
        layers.append(make_floating_logo("flutter", 864, 836, size=54, delay=0.40, phase=0.2))
        return VoxScene(accent_rgb=CRIMSON, layers=layers, ides=[ide_bad, ide_good], pan_dir=1)

    # =========================================================================
    # 05. m1_junior_vs_senior_tree — Slot 0: Messy Flat Tree | Slot 1: Feature-First
    # =========================================================================
    if visual_key == "m1_junior_vs_senior_tree":
        layers = make_vox_header(
            "📁 PROJECT STRUCTURE • FIRST IMPRESSION",
            COBALT,
            "Folder រាយប៉ាយ vs រចនាសម្ព័ន្ធ Feature-First របស់ Senior!",
            "Interviewers judge maintainability within 10 seconds of opening your lib/ or src/ folder",
        )
        t_bad = make_vox_code_card(
            180, 318, 755, 580, "lib/ (Junior Flat Chaos)",
            [
                ("lib/", "normal"),
                ("├── main.dart", "normal"),
                ("├── screen1.dart          // 842 lines", "bad"),
                ("├── screen2_new_final.dart", "bad"),
                ("├── helper.dart           // random stuff", "bad"),
                ("├── global_vars.dart      // mutable globals!", "bad"),
                ("├── api.dart              // 1,200 lines!", "bad"),
                ("└── utils2.dart", "bad"),
                ("", "normal"),
                ("// Hard to read, impossible for teams!", "comment"),
            ],
            font_size=19, badge=("MESSY TREE", CRIMSON), delay=0.14, focus_slot=0, glow_rgb=CRIMSON, type_on_focus=True,
        )
        t_good = make_vox_code_card(
            985, 318, 755, 580, "lib/ (Senior Feature-First)",
            [
                ("lib/", "normal"),
                ("├── core/                 // network, theme, env", "keyword"),
                ("└── features/", "highlight"),
                ("    ├── auth/", "normal"),
                ("    └── orders/", "highlight"),
                ("        ├── data/         // repo + DTO models", "good"),
                ("        ├── state/        // controller / bloc", "good"),
                ("        └── widgets/      // small UI pieces", "good"),
                ("", "normal"),
                ("// Instant clarity for any Senior reviewer!", "comment"),
            ],
            font_size=19, badge=("FEATURE-FIRST", EMERALD), delay=0.26, focus_slot=1, glow_rgb=EMERALD, type_on_focus=True,
        )
        return VoxScene(accent_rgb=COBALT, layers=layers, ides=[t_bad, t_good], pan_dir=1)

    # =========================================================================
    # 06. m2_hardcoded_keys_code — Slot 0: Hardcoded Secrets | Slot 1: --dart-define / .env
    # =========================================================================
    if visual_key == "m2_hardcoded_keys_code":
        layers = make_vox_header(
            "🔐 MISTAKE #2 • HARDCODED API KEYS",
            AMBER,
            "កំហុសទី 2: កប់ API Key ក្នុងកូដ ហើយ Push ឡើង Public GitHub!",
            "Never commit live tokens, payment secrets, or hardcoded prod URLs into version control",
        )
        ide_bad = make_vox_code_card(
            180, 316, 755, 586, "constants.dart (COMMITTED!)",
            [
                ("// Pushed straight to Public GitHub!", "comment"),
                ("class AppSecrets {", "normal"),
                ("  static const baseUrl = 'http://192.168.1.5:8080';", "bad"),
                ("  static const apiKey = 'sk_live_9821a7f3c99...';", "bad"),
                ("  static const bankSecret = 'KHQR_PROD_SECRET';", "bad"),
                ("  static const adminToken = 'eyJhbGciOiJIUz...';", "bad"),
                ("}", "normal"),
                ("", "normal"),
                ("// GitHub bots scrape leaked keys in < 60s!", "bad"),
            ],
            font_size=18, badge=("LEAKED KEYS", CRIMSON), delay=0.14, focus_slot=0, glow_rgb=CRIMSON, type_on_focus=True,
        )
        ide_good = make_vox_code_card(
            985, 316, 755, 586, "env_config.dart + .gitignore",
            [
                ("// 1. Read from build-time env (zero secrets in Git)", "comment"),
                ("class EnvConfig {", "good"),
                ("  static const baseUrl = String.fromEnvironment(", "highlight"),
                ("    'API_BASE_URL', defaultValue: 'https://dev.api',", "good"),
                ("  );", "highlight"),
                ("}", "normal"),
                ("", "normal"),
                ("// 2. Always add .env to .gitignore!", "comment"),
                ("# .gitignore -> .env  |  commit .env.example", "good"),
                ("flutter run --dart-define-from-file=.env", "keyword"),
            ],
            font_size=18, badge=("SAFE CONFIG", EMERALD), delay=0.26, focus_slot=1, glow_rgb=EMERALD, type_on_focus=True,
        )
        return VoxScene(accent_rgb=AMBER, layers=layers, ides=[ide_bad, ide_good], pan_dir=1)

    # =========================================================================
    # 07. m2_apk_decompile_danger — Slot 0: JADX Decompile | Slot 1: Backend Proxy + JWT
    # =========================================================================
    if visual_key == "m2_apk_decompile_danger":
        layers = make_vox_header(
            "🕵️ MOBILE SECURITY TRUTH • APK / IPA REVERSE",
            CRIMSON,
            "ទោះដាក់ក្នុង .env ក៏ APK អាចត្រូវ Decompile ក្នុង 10 វិនាទី!",
            "Anything bundled inside a mobile binary is public — keep private secrets on your Backend",
        )
        # Slot 0: JADX / Strings Decompile Attack Card
        c0, d0 = draw_vox_card(740, 560, border_col=CRIMSON, fill=CRIMSON_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d0, 28, 26, "REALITY CHECK • 10 SEC HACK", CRIMSON, (255, 255, 255), 18, 38)
        paste_emoji(c0, "🔓", 676, 46, size=42)
        d0.rounded_rectangle((28, 88, 712, 274), radius=16, fill=(20, 24, 34, 255), outline=CRIMSON + (255,), width=3)
        f_m = load_font(19, mono=True)
        for i, (ln, col) in enumerate([
            ("$ unzip app-release.apk -d out/", (148, 163, 184)),
            ("$ jadx -d src/ app-release.apk", (255, 230, 0)),
            ("$ grep -rn 'sk_live_' src/", (254, 202, 202)),
            ("-> FOUND: sk_live_9821a7f3c99...", (239, 68, 68)),
        ]):
            d0.text((48, 110 + i * 38), ln, font=f_m, fill=col + (255,))
        km0 = render_khmer_png(
            "ទោះដាក់ Secret ក្នុង .env ឬ dart-define\nពេល Compile ចេញ APK / IPA វានៅតែជាបំណែកអក្សរ\nដែលអ្នកណាក៏អាចទាញចេញបាន!",
            font_size=26, max_width=680, hex_color="141619", align="left",
        )
        c0.alpha_composite(km0, (26, 314))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.45, anim="slide_left", focus_slot=0, glow_rgb=CRIMSON, border_radius=22, content_pad_br=8))

        # Slot 1: Senior Architecture — Backend Proxy + Short-Lived JWT
        c1, d1 = draw_vox_card(740, 560, border_col=EMERALD, fill=EMERALD_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d1, 28, 26, "SENIOR SECURITY RULE", EMERALD, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🛡️", 676, 46, size=42)
        d1.rounded_rectangle((28, 88, 712, 274), radius=16, fill=CARD_WHITE + (255,), outline=EMERALD + (255,), width=3)
        d1.text((48, 114), "Mobile App  (Short-Lived JWT in Keychain)", font=load_font(20, bold=True), fill=COBALT + (255,))
        d1.text((48, 162), "     |  HTTPS + Bearer Token", font=load_font(19, mono=True), fill=SLATE + (255,))
        d1.text((48, 210), "Backend Proxy  (Holds ALL Private API Keys!)", font=load_font(20, bold=True), fill=EMERALD + (255,))
        km1 = render_khmer_png(
            "• ទុក Private API Keys លើ Backend Server 100%\n"
            "• Mobile រក្សាទុកតែ JWT ក្នុង Keychain / Keystore\n"
            "• ឆ្លើយចំណុចនេះក្នុង Interview → Senior ពេញចិត្តភ្លាម!",
            font_size=25, max_width=680, hex_color="141619", align="left",
        )
        c1.alpha_composite(km1, (26, 314))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.45, anim="slide_right", focus_slot=1, glow_rgb=EMERALD, border_radius=22, content_pad_br=8))
        return VoxScene(accent_rgb=CRIMSON, layers=layers, pan_dir=1)

    # =========================================================================
    # 08. m3_happy_path_trap — Slot 0: Wi-Fi Happy Path | Slot 1: Airplane Mode Crash!
    # =========================================================================
    if visual_key == "m3_happy_path_trap":
        layers = make_vox_header(
            "📶 MISTAKE #3 • THE HAPPY-PATH TRAP",
            COBALT,
            "កំហុសទី 3: ធ្វើតែ Happy Path — បិទអ៊ីនធឺណិតភ្លាម App Crash!",
            "Real interviewers ALWAYS test your app on Airplane Mode & Slow 3G",
        )
        # Slot 0: Happy Path Phone + Card
        c0, d0 = draw_vox_card(740, 560, border_col=COBALT, fill=COBALT_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d0, 28, 26, "JUNIOR TEST • OFFICE WI-FI", COBALT, (255, 255, 255), 18, 38)
        paste_emoji(c0, "🚀", 676, 46, size=42)
        d0.rounded_rectangle((28, 94, 712, 310), radius=18, fill=CARD_WHITE + (255,), outline=COBALT + (255,), width=3)
        d0.text((54, 122), "GET /api/products  ->  200 OK (42ms)", font=load_font(22, mono=True, bold=True), fill=EMERALD + (255,))
        d0.text((54, 174), "items.length = 24  (Always full!)", font=load_font(21, mono=True), fill=CHARCOAL + (255,))
        d0.text((54, 226), "No loading spinner... No try/catch...", font=load_font(21, mono=True), fill=SLATE + (255,))
        km0 = render_khmer_png(
            "«លើម៉ាស៊ីនខ្ញុំ Wi-Fi លឿន ដើររលូនណាស់!»\nJunior មិនដែលសាកល្បងពេលដាច់សេវា ឬ ទិន្នន័យទទេរ!",
            font_size=26, max_width=680, hex_color="141619", align="left",
        )
        c0.alpha_composite(km0, (26, 352))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 326, delay=0.14, dur=0.45, anim="slide_left", focus_slot=0, glow_rgb=COBALT, border_radius=22, content_pad_br=8))

        # Slot 1: Interviewer Airplane Mode -> Red Crash Screen!
        c1, d1 = draw_vox_card(740, 560, border_col=CRIMSON, fill=CRIMSON_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d1, 28, 26, "INTERVIEWER TEST • AIRPLANE MODE", CRIMSON, (255, 255, 255), 18, 38)
        paste_emoji(c1, "✈️", 676, 46, size=42)
        d1.rounded_rectangle((28, 94, 712, 310), radius=18, fill=CRIMSON + (255,), outline=CHARCOAL + (255,), width=3)
        d1.text((54, 124), "Unhandled Exception: SocketException", font=load_font(22, mono=True, bold=True), fill=VOX_YELLOW + (255,))
        d1.text((54, 174), "RangeError (index): Invalid value: 0", font=load_font(21, mono=True), fill=(255, 255, 255, 255))
        d1.text((54, 226), "White frozen screen -> User stuck!", font=load_font(21, mono=True), fill=(254, 202, 202, 255))
        km1 = render_khmer_png(
            "អ្នក Interview បើក Airplane Mode ភ្លាម៖\nអេក្រង់សទទេ ឬ Red Crash Screen → ធ្លាក់ភ្លាម!",
            font_size=26, max_width=680, hex_color="D92B2B", align="left",
        )
        c1.alpha_composite(km1, (26, 352))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 326, delay=0.28, dur=0.45, anim="slide_right", focus_slot=1, glow_rgb=CRIMSON, border_radius=22, content_pad_br=8))
        return VoxScene(accent_rgb=COBALT, layers=layers, pan_dir=1)

    # =========================================================================
    # 09. m3_3_states_phones — 3 Voice-Synced Phone Mockups (Slot 0 -> 1 -> 2!)
    # =========================================================================
    if visual_key == "m3_3_states_phones":
        layers = make_vox_header(
            "📱 SENIOR UI CHECKLIST • 3 MUST-HAVE STATES",
            EMERALD,
            "រាល់អេក្រង់ហៅ API ត្រូវតែមាន Loading, Empty និង Error Retry!",
            "Every single screen becomes bulletproof when you design all 3 non-happy states",
        )
        # Slot 0: Loading Skeleton Phone
        p0, d0, (ix0, iy0, ix1, iy1) = make_vox_phone(420, 568, accent=COBALT, status_label="1. Loading")
        _draw_tag(d0, ix0 + 18, iy0 + 16, "STATE 1 • LOADING", COBALT, (255, 255, 255), 17, 34)
        # Shimmer skeleton placeholders
        for k in range(3):
            sy = iy0 + 74 + k * 96
            d0.rounded_rectangle((ix0 + 18, sy, ix0 + 92, sy + 74), radius=14, fill=(214, 224, 240, 255))
            d0.rounded_rectangle((ix0 + 108, sy + 8, ix1 - 24, sy + 32), radius=8, fill=(214, 224, 240, 255))
            d0.rounded_rectangle((ix0 + 108, sy + 44, ix1 - 92, sy + 64), radius=8, fill=(228, 234, 244, 255))
        km0 = render_khmer_png("បង្ហាញ Shimmer Skeleton\n+ បិទប៊ូតុងកុំឲ្យចុចជាន់គ្នា!", font_size=23, max_width=360, hex_color="1D4ED8", align="center")
        p0.alpha_composite(km0, (30, iy1 - 116))
        layers.append(MotionLayer(pil_to_bgra(p0), 210, 320, delay=0.14, dur=0.45, anim="slide_up", focus_slot=0, glow_rgb=COBALT, border_radius=40, content_pad_br=8))

        # Slot 1: Empty State Phone
        p1, d1, (ix0, iy0, ix1, iy1) = make_vox_phone(420, 568, accent=AMBER, status_label="2. Empty")
        _draw_tag(d1, ix0 + 18, iy0 + 16, "STATE 2 • EMPTY", AMBER, (255, 255, 255), 17, 34)
        d1.rounded_rectangle((ix0 + 24, iy0 + 82, ix1 - 24, iy0 + 280), radius=20, fill=AMBER_TINT + (255,), outline=AMBER + (255,), width=2)
        paste_emoji(p1, "📭", 210, iy0 + 148, size=62)
        d1.text((104, iy0 + 206), "No Orders Yet!", font=load_font(24, bold=True), fill=CHARCOAL + (255,))
        d1.rounded_rectangle((ix0 + 56, iy0 + 306, ix1 - 56, iy0 + 364), radius=16, fill=AMBER + (255,))
        d1.text((126, iy0 + 324), "Explore Menu", font=load_font(21, bold=True), fill=(255, 255, 255, 255))
        km1 = render_khmer_png("មានរូបភាព & ប៊ូតុងណែនាំ\nមិនទុកផ្ទាំងសទទេឡើយ!", font_size=23, max_width=360, hex_color="B45309", align="center")
        p1.alpha_composite(km1, (30, iy1 - 116))
        layers.append(MotionLayer(pil_to_bgra(p1), 750, 320, delay=0.26, dur=0.45, anim="slide_up", focus_slot=1, glow_rgb=AMBER, border_radius=40, content_pad_br=8))

        # Slot 2: Error + Retry State Phone
        p2, d2, (ix0, iy0, ix1, iy1) = make_vox_phone(420, 568, accent=EMERALD, status_label="3. Retry")
        _draw_tag(d2, ix0 + 18, iy0 + 16, "STATE 3 • ERROR + RETRY", EMERALD, (255, 255, 255), 17, 34)
        d2.rounded_rectangle((ix0 + 24, iy0 + 82, ix1 - 24, iy0 + 280), radius=20, fill=CRIMSON_TINT + (255,), outline=CRIMSON + (255,), width=2)
        paste_emoji(p2, "📡", 210, iy0 + 148, size=62)
        d2.text((74, iy0 + 206), "No Internet Connection", font=load_font(22, bold=True), fill=CRIMSON + (255,))
        d2.rounded_rectangle((ix0 + 56, iy0 + 306, ix1 - 56, iy0 + 364), radius=16, fill=EMERALD + (255,))
        d2.text((134, iy0 + 324), "Try Again", font=load_font(22, bold=True), fill=(255, 255, 255, 255))
        km2 = render_khmer_png("សារងាយយល់ + ប៊ូតុង Retry\nភ្ញៀវមិនបាច់បិទបើក App ថ្មី!", font_size=23, max_width=360, hex_color="15803D", align="center")
        p2.alpha_composite(km2, (30, iy1 - 116))
        layers.append(MotionLayer(pil_to_bgra(p2), 1290, 320, delay=0.38, dur=0.45, anim="slide_up", focus_slot=2, glow_rgb=EMERALD, border_radius=40, content_pad_br=8))
        return VoxScene(accent_rgb=EMERALD, layers=layers, pan_dir=1)

    # =========================================================================
    # 10. m4_lifecycle_leak_code — Slot 0: Memory Leak + Crash | Slot 1: Clean dispose()
    # =========================================================================
    if visual_key == "m4_lifecycle_leak_code":
        layers = make_vox_header(
            "🧠 MISTAKE #4 • LIFECYCLE & MEMORY LEAKS",
            CRIMSON,
            "កំហុសទី 4: ភ្លេច dispose() & ឆែក mounted → Crash ក្រោយចុច Back!",
            "Unreleased controllers, active timers, and uncancelled async calls fail every senior review",
        )
        ide_bad = make_vox_code_card(
            180, 316, 755, 594, "search_screen.dart (LEAKING!)",
            [
                ("class _SearchState extends State<Search> {", "normal"),
                ("  final ctrl = TextEditingController();", "bad"),
                ("  Timer? pollTimer;", "bad"),
                ("  Future<void> fetch() async {", "normal"),
                ("    final data = await api.getUsers();", "normal"),
                ("    // User pressed Back before response!", "comment"),
                ("    setState(() => users = data); // CRASH!", "bad"),
                ("  }", "normal"),
                ("  // NO dispose()! Controller & Timer leak!", "bad"),
                ("}", "normal"),
            ],
            font_size=18, badge=("MEMORY LEAK", CRIMSON), delay=0.14, focus_slot=0, glow_rgb=CRIMSON, type_on_focus=True,
        )
        ide_good = make_vox_code_card(
            985, 316, 755, 594, "search_screen.dart (CLEAN!)",
            [
                ("final cancelToken = CancelToken();", "highlight"),
                ("Future<void> fetch() async {", "normal"),
                ("  final data = await api.getUsers(cancelToken);", "good"),
                ("  if (!mounted) return; // Safe guard!", "highlight"),
                ("  setState(() => users = data);", "good"),
                ("}", "normal"),
                ("@override", "keyword"),
                ("void dispose() {", "good"),
                ("  cancelToken.cancel(); // Abort HTTP!", "good"),
                ("  pollTimer?.cancel(); ctrl.dispose();", "good"),
                ("  super.dispose();", "good"),
                ("}", "normal"),
            ],
            font_size=18, badge=("ZERO LEAKS", EMERALD), delay=0.26, focus_slot=1, glow_rgb=EMERALD, type_on_focus=True,
        )
        layers.append(make_floating_logo("react", 1666, 838, size=54, delay=0.45, spin=True, phase=0.5))
        return VoxScene(accent_rgb=CRIMSON, layers=layers, ides=[ide_bad, ide_good], pan_dir=1)

    # =========================================================================
    # 11. m5_spaghetti_vs_clean — Slot 0: UI calling http.get | Slot 1: 3 Clean Layers
    # =========================================================================
    if visual_key == "m5_spaghetti_vs_clean":
        layers = make_vox_header(
            "🧱 MISTAKE #5 • ZERO SEPARATION OF CONCERNS",
            EMERALD,
            "កំហុសទី 5: ហៅ API & Raw JSON ក្នុង UI ផ្ទាល់ → Test មិនកើត!",
            "Keep take-home architecture simple & testable: UI -> ViewModel -> Repository + Typed Models",
        )
        # Slot 0: Spaghetti UI-to-API
        c0, d0 = draw_vox_card(740, 580, border_col=CRIMSON, fill=CRIMSON_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d0, 28, 26, "JUNIOR SPAGHETTI", CRIMSON, (255, 255, 255), 18, 38)
        paste_emoji(c0, "🍝", 676, 46, size=42)
        d0.rounded_rectangle((28, 88, 712, 316), radius=16, fill=(20, 24, 34, 255), outline=CRIMSON + (255,), width=3)
        f_m = load_font(18, mono=True)
        for i, (ln, col) in enumerate([
            ("// Inside Widget / React Component:", (148, 163, 184)),
            ("final res = await http.get(url);", (254, 202, 202)),
            ("final map = jsonDecode(res.body);", (254, 202, 202)),
            ("Text(map['data']['user']['full_name'])", (239, 68, 68)),
            ("// Rename 1 JSON key -> 10 screens break!", (255, 230, 0)),
        ]):
            d0.text((46, 108 + i * 38), ln, font=f_m, fill=col + (255,))
        km0 = render_khmer_png(
            "• Backend ប្តូរឈ្មោះ Field តែ ១ → បាក់ពេញ App!\n"
            "• មិនអាច Mock API ដើម្បីសរសេរ Unit Test បានទេ!",
            font_size=25, max_width=680, hex_color="141619", align="left",
        )
        c0.alpha_composite(km0, (26, 352))
        layers.append(MotionLayer(pil_to_bgra(c0), 180, 318, delay=0.14, dur=0.45, anim="slide_left", focus_slot=0, glow_rgb=CRIMSON, border_radius=22, content_pad_br=8))

        # Slot 1: Clean 3-Layer Stack
        c1, d1 = draw_vox_card(740, 580, border_col=EMERALD, fill=EMERALD_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(d1, 28, 26, "SENIOR 3-LAYER CLEAN STACK", EMERALD, (255, 255, 255), 18, 38)
        paste_emoji(c1, "🏛️", 676, 46, size=42)
        stack_boxes = [
            ("1. UI Layer (Widgets / Views)", "Render state only — zero http imports!", COBALT, 92),
            ("2. State / ViewModel / Bloc", "Business logic + Loading/Error + Unit Tests!", AMBER, 208),
            ("3. Repository + Typed Model", "User.fromJson() in ONE place — easy to mock!", EMERALD, 324),
        ]
        for title, sub, col, sy in stack_boxes:
            d1.rounded_rectangle((30, sy, 710, sy + 94), radius=16, fill=CARD_WHITE + (255,), outline=col + (255,), width=3)
            d1.text((52, sy + 16), title, font=load_font(22, bold=True), fill=col + (255,))
            d1.text((52, sy + 52), sub, font=load_font(18, mono=True), fill=SLATE + (255,))
        km1 = render_khmer_png("បន្ថែម Unit Test តែ 2–3 ករណី → លេចធ្លោដាច់បេក្ខជន 90%!", font_size=24, max_width=680, hex_color="15803D", align="left")
        c1.alpha_composite(km1, (26, 444))
        layers.append(MotionLayer(pil_to_bgra(c1), 1000, 318, delay=0.28, dur=0.45, anim="slide_right", focus_slot=1, glow_rgb=EMERALD, border_radius=22, content_pad_br=8))
        return VoxScene(accent_rgb=EMERALD, layers=layers, pan_dir=1)

    # =========================================================================
    # 12. m5_github_boosters — 3 Voice-Synced Interview Boosters (Slot 0 -> 1 -> 2!)
    # =========================================================================
    if visual_key == "m5_github_boosters":
        layers = make_vox_header(
            "🏆 BONUS SECRETS • STAND OUT INSTANTLY",
            AMBER,
            "អាថ៌កំបាំង ៣ ទៀតដែលធ្វើឲ្យ Senior ចងចាំអ្នកភ្លាម!",
            "Small habits that separate top 5% candidates from everyone else",
        )
        cards = [
            (180, "📄", "1. Clean README.md", "README", COBALT, COBALT_TINT,
             "ដាក់រូប Screenshot អេក្រង់ App\nពន្យល់ Architecture & របៀប Run!",
             ["Screenshots / GIF demo", "2-command setup guide", "Env vars documented"], 0),
            (740, "🌿", "2. Atomic Git Commits", "GIT LOG", AMBER, AMBER_TINT,
             "Commit តាមជំហាន Feature ច្បាស់\nកុំដាក់តែ 1 Commit 'final fix'!",
             ["feat: add order repo", "feat: loading & retry UI", "test: order controller"], 1),
            (1300, "💬", "3. Explain Trade-Offs", "LIVE Q&A", EMERALD, EMERALD_TINT,
             "ហ៊ានប្រាប់ Senior ដោយស្មោះត្រង់\nថាត្រង់ណាចង់កែបើមានពេលថែម!",
             ["Why chose Riverpod/Bloc", "What to optimize next", "Shows Senior Mindset!"], 2),
        ]
        for cx, em, title, tag, col, tint, km_txt, bullets, slot in cards:
            card, dc = draw_vox_card(440, 530, border_col=col, fill=tint, radius=22, border_w=4, shadow_offset=8, tape_rgb=VOX_YELLOW if slot == 2 else None)
            dc.rounded_rectangle((0, 0, 439, 60), radius=22, fill=col + (255,))
            dc.rectangle((0, 32, 439, 60), fill=col + (255,))
            paste_emoji(card, em, 36, 30, size=28)
            dc.text((62, 16), title, font=load_font(21, bold=True), fill=(255, 255, 255, 255))
            km = render_khmer_png(km_txt, font_size=24, max_width=396, hex_color="141619", align="left")
            card.alpha_composite(km, (20, 80))
            by = 250
            f_b = load_font(19, mono=True)
            for b in bullets:
                dc.rounded_rectangle((22, by, 418, by + 54), radius=12, fill=CARD_WHITE + (255,), outline=col + (255,), width=2)
                dc.text((38, by + 16), b, font=f_b, fill=CHARCOAL + (255,))
                by += 72
            layers.append(MotionLayer(pil_to_bgra(card), cx, 330, delay=0.14 + slot * 0.12, dur=0.45, anim="slide_up", focus_slot=slot, glow_rgb=col, border_radius=22, content_pad_br=8))
        return VoxScene(accent_rgb=AMBER, layers=layers, pan_dir=1)

    # =========================================================================
    # 13. outro_5_interview_checklist — 5 Voice-Synced Checklist Rows (Slot 0 -> 4!)
    # =========================================================================
    if visual_key == "outro_5_interview_checklist":
        layers = make_vox_header(
            "📸 PAUSE & SCREENSHOT • PRE-SUBMIT CHECKLIST",
            EMERALD,
            "Checklist ទាំង ៥ មុនផ្ញើ Take-Home ឬចូល Interview!",
            "Check off all 5 boxes before pushing your repo — every row syncs with narration",
        )
        rows = [
            ("01", "Small Components", "បំបែក God Screen (< 150 lines/file) + រៀប Folder តាម Feature", COBALT, COBALT_TINT),
            ("02", "Zero Leaked Keys", "ប្រើ --dart-define / .env + .gitignore + ទុក Secrets លើ Backend", AMBER, AMBER_TINT),
            ("03", "All 4 UI States", "មាន Loading Shimmer, Empty State, Error & Offline Retry គ្រប់អេក្រង់", CRIMSON, CRIMSON_TINT),
            ("04", "Clean Lifecycle", "ហៅ dispose() / cleanup, ឆែក if (!mounted) & Cancel HTTP", COBALT, COBALT_TINT),
            ("05", "3 Clean Layers", "បំបែក UI → ViewModel → Repository + Unit Tests & README.md", EMERALD, EMERALD_TINT),
        ]
        for idx, (num, tag, desc, col, tint) in enumerate(rows):
            layers.append(_make_editorial_row(num, tag, desc, 304 + idx * 130, col, tint, focus_slot=idx, delay=0.10 + idx * 0.08))
        return VoxScene(accent_rgb=EMERALD, layers=layers, pan_dir=1)

    # =========================================================================
    # 14. outro_cta_topic6 — Slot 0: Vote #1 (iOS Native) | Slot 1: Vote #2 (Portfolio App)
    # =========================================================================
    if visual_key == "outro_cta_topic6":
        layers: List[MotionLayer] = []
        hero, dh = draw_vox_card(1560, 300, border_col=CHARCOAL, fill=CARD_WHITE, radius=26, border_w=4, shadow_offset=9, tape_rgb=VOX_YELLOW)
        _draw_tag(dh, 520, 26, "GOOD LUCK ON YOUR INTERVIEW!", CHARCOAL, VOX_YELLOW, 19, 40)
        km_h = render_khmer_png(
            "🙏 ជូនពរជាប់ Interview ទាំងអស់គ្នា! Like, Share & Subscribe!",
            font_size=42, max_width=1460, hex_color="141619", align="center", font_name="Battambang-Bold",
        )
        hero.alpha_composite(km_h, ((1560 - km_h.width) // 2, 94))
        km_sub = render_khmer_png(
            "Comment បោះឆ្នោតខាងក្រោម — វីដេអូក្រោយចង់មើលមួយណា?",
            font_size=29, max_width=1460, hex_color="D92B2B", align="center",
        )
        hero.alpha_composite(km_sub, ((1560 - km_sub.width) // 2, 192))
        layers.append(MotionLayer(pil_to_bgra(hero), 180, 126, delay=0.06, dur=0.45, anim="pop_spring", content_pad_br=9))

        # Slot 0: Vote Option 1 (Topic 6)
        v1, dv1 = draw_vox_card(740, 320, border_col=COBALT, fill=COBALT_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(dv1, 28, 24, "COMMENT: 1", COBALT, (255, 255, 255), 20, 42)
        paste_emoji(v1, "💻", 676, 46, size=44)
        km_v1 = render_khmer_png(
            "អត់មាន MacBook $2,000 អាចធ្វើ\niOS / Android Native Dev នៅខ្មែរបានទេ?",
            font_size=30, max_width=680, hex_color="141619", align="left",
        )
        v1.alpha_composite(km_v1, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v1), 180, 476, delay=0.22, dur=0.44, anim="slide_left", focus_slot=0, glow_rgb=COBALT, border_radius=22, content_pad_br=8))

        # Slot 1: Vote Option 2 (Topic 7)
        v2, dv2 = draw_vox_card(740, 320, border_col=EMERALD, fill=EMERALD_TINT, radius=22, border_w=4, shadow_offset=8)
        _draw_tag(dv2, 28, 24, "COMMENT: 2", EMERALD, (255, 255, 255), 20, 42)
        paste_emoji(v2, "🚀", 676, 46, size=44)
        km_v2 = render_khmer_png(
            "ឈប់ធ្វើ Todo App ទៀត!\nធ្វើ Project 1 នេះដាក់ CV ធានាទាក់ទាញក្រុមហ៊ុន!",
            font_size=30, max_width=680, hex_color="141619", align="left",
        )
        v2.alpha_composite(km_v2, (26, 102))
        layers.append(MotionLayer(pil_to_bgra(v2), 1000, 476, delay=0.34, dur=0.44, anim="slide_right", focus_slot=1, glow_rgb=EMERALD, border_radius=22, content_pad_br=8))

        # Official animated brand logos across the bottom
        for idx, (nm, sp) in enumerate([("flutter", False), ("react", True), ("swift", False), ("android", False), ("kotlin", False), ("typescript", False)]):
            layers.append(make_floating_logo(nm, 340 + idx * 230, 864, size=60, delay=0.48 + idx * 0.06, spin=sp, phase=idx * 0.8))
        return VoxScene(accent_rgb=EMERALD, layers=layers, pan_dir=1)

    raise ValueError(f"Unknown Topic 5 visual key: {visual_key}")

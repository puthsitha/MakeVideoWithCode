# Topic #17 — YouTube Upload Metadata (Season 2 • Editorial Broadcast Telemetry Edition)

## 1. Title Options (A/B Testing)

**Option A (Recommended — Direct Hook + Keyword):**
```text
ឈប់ Build APK ដោយដៃលើ Laptop ទៀត! រៀប Mobile CI/CD ស្វ័យប្រវត្តិ (GitHub Actions + Fastlane) | Mobile Dev 2027 (EP 17)
```

**Option B (EN + KH Search-First):**
```text
Mobile CI/CD for Flutter / React Native / Android & iOS — GitHub Actions, Fastlane & Codemagic (EP 17)
```

---

## 2. YouTube Description (Copy-Paste Ready)

```text
🔥 Season 2 Episode 17 | Mobile CI/CD: Stop Building APKs on Your Laptop (GitHub Actions & Fastlane!) — Editorial Broadcast Telemetry Edition

ម៉ោង ១១ យប់ថ្ងៃសុក្រ Laptop Build APK ជាប់ 45 នាទី កង្ហាររោទ៍ដូចយន្តហោះ ហើយច្រឡំយក Staging API URL បោះឡើង Production ទៀត?! 🚨
ក្នុងភាគទី ១៧ នេះ Tech Time នឹងបង្ហាញពីវិធីរៀបប្រព័ន្ធ Mobile CI/CD ស្វ័យប្រវត្តិកម្រិត Production (GitHub Actions + Fastlane + Codemagic) ដោយចំណាយ $0 សម្រាប់ Startup ដើម្បីឲ្យគ្រាន់តែ `git push` តែម្ដង បានទាំង Lint/Test, Clean Signing, dSYM Upload និង Deploy ចំ TestFlight / Google Play Store!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 ជំពូកមេរៀន (Chapters / Timestamps)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
00:00 — Cold Open: ម៉ោង 11 យប់ Build លើ Laptop 45m & ច្រឡំបាញ់ Staging URL?!
00:25 — Title Card: Mobile CI/CD — GitHub Actions, Fastlane & Codemagic (2027)
00:43 — Chapter 01: ហានិភ័យ 3 យ៉ាងពេល Build ដោយដៃ (Dirty Env, Keystore Loss & Time Drain)
01:15 — Chapter 02: រចនាសម្ព័ន្ធ CI/CD Pipeline ទាំង 3 ដំណាក់កាលស្តង់ដារ (PR Gate -> Sign -> Store)
01:50 — Chapter 03: រៀប `.github/workflows/release.yml` (Linux vs macOS Runners, Cache & `run_number`)
02:29 — Chapter 04: Code Signing លើ Cloud (`fastlane match`, `.jks` Base64 Secret & `.p8` Store Key)
03:03 — Chapter 05: Release Tracks (`develop` QA Beta vs Staged Rollout 10% -> 100% + Auto Symbols)
03:34 — Chapter 06: ជ្រើសរើស Stack (GitHub Actions + Fastlane vs Codemagic / EAS + OTA Shorebird)
04:04 — Chapter 07: Pre-Ship Mobile CI/CD Checklist ទាំង 4 មុនបិទ Laptop ឈប់ Manual Build!
04:38 — សង្ខេប & ភាគបន្ទាប់ EP 18: Real-Time Tracking & Chat (Grab / Foodpanda / WebSockets — 2.5D Map)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🛠️ ចំណុចសំខាន់ៗក្នុងវីដេអូនេះ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Smart Runner Cost: ប្រើ `ubuntu-latest` (1x Min) សម្រាប់ Android `.aab` — ប្រើ `macos-14` តែ iOS Build
✅ Fast Build Caching: Cache `~/.pub-cache`, `~/.gradle/caches`, `node_modules` & CocoaPods (18m → 6m!)
✅ Zero Manual Versioning: ប្រើ `${{ github.run_number }}` លែងជាប់ Error `Version Code Already Exists`
✅ Vault Code Signing: `fastlane match` (Encrypted iOS Certs) + Android `.jks` Base64 GitHub Secret + App Store `.p8` Key
✅ Safe Tracks: `develop` → Firebase App Distribution / TestFlight Internal | `v1.x` Tag → 10% Staged Rollout + Crashlytics dSYM/ProGuard Map + Telegram Ping

⏭️ **ភាគបន្ទាប់ (Episode 18 — 2.5D Phnom Penh Map Parallax):**
*Real-Time Tracking & Chat Under the Hood (Grab / Foodpanda / WebSockets, Live GPS & Battery Drain)*

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#MobileDevCambodia #MobileCICD #GitHubActions #Fastlane #Codemagic #FlutterKhmer #AndroidKhmer #iOSKhmer #TechTimeKH #DevOps2027
```

---

## 3. Pinned Comment

```text
💬 សំណួរសម្រាប់បងប្អូន Mobile Dev! តើបច្ចុប្បន្នក្រុមហ៊ុន ឬ Project អ្នក Build APK / IPA ដោយវិធីណា?
1️⃣ នៅអង្គុយ Build លើ Laptop ម្នាក់ឯង 45 នាទី (និងផ្ញើ `.jks` តាម Telegram 😅)
2️⃣ ប្រើ Codemagic / Expo EAS Build សម្រាប់ Beta
3️⃣ ប្រើ GitHub Actions + Fastlane Staged Rollout ស្វ័យប្រវត្តិពេញលេញ 🚀

Comment លេខខាងក្រោម ហើយកុំភ្លេច Save & Share ឲ្យ Lead ឬមិត្តភក្តិ Dev! 👇
```

---

## 4. Hashtags (3–5 Primary)

```text
#MobileCICD #GitHubActions #Fastlane #MobileDevCambodia #TechTimeKH
```

---

## 5. YouTube Studio Tags (Comma-Separated)

```text
mobile cicd khmer, github actions flutter android ios, fastlane match ios signing, android keystore github secrets base64, codemagic flutter tutorial, expo eas build tutorial, shorebird code push flutter, google play staged rollout fastlane, testflight github actions, auto increment version code github actions, upload dsym crashlytics ci, devops mobile app cambodia, flutter khmer tutorial 2027, tech time cambodia, software engineering khmer
```

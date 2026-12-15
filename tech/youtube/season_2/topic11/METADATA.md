# YouTube Metadata — Season 2 Topic #11 (Case #011: Production Crash Debugging)

## Title Options (Pick 1)
1. **App Crash លើទូរស័ព្ទភ្ញៀវ តែលើម៉ាស៊ីនយើងដើរស្រួល?! វិធីចាប់ & ជួសជុលដោយ Firebase Crashlytics & Sentry (2027)** *(Recommended — High CTR Khmer)*
2. **Production Crash Debugging in 10 Mins: Firebase Crashlytics vs Sentry (Flutter, React Native, iOS, Android)** *(Bilingual Search)*
3. **ដោះស្រាយ Bug App Crash លើទូរស័ព្ទ User 100% — Crashlytics, Sentry, dSYM & Breadcrumbs (Season 2 EP 11)** *(Cambodia Dev Series)*

---

## YouTube Description (Copy & Paste)

```text
លើ Simulator កុំព្យូទ័រយើងដើររលូន 60 FPS គ្មាន Error សូម្បីមួយបន្ទាត់ — តែពេល Upload ឡើង Store ដល់ដៃភ្ញៀវ 10,000 នាក់ ស្រាប់តែលោត App Crash ពេញ?! 😱🔥

ក្នុងវីដេអូ **Season 2 ភាគទី 11 (Case #011 • Crime-Board Forensics Edition)** នេះ យើងនឹងបើកសំណុំរឿងស៊ើបអង្កេតតាមចាប់ឃាតករ Production Crash គ្រប់ករណីក្នុងពេល 10 នាទី ដោយប្រើ **Firebase Crashlytics** និង **Sentry** សម្រាប់ Flutter, React Native, Native iOS (Swift) និង Android (Kotlin)!

📌 អ្វីដែលអ្នកនឹងរៀនក្នុងភាគនេះ៖
• ហេតុអ្វី "Works on My Machine" បរាជ័យលើទូរស័ព្ទភ្ញៀវនៅកម្ពុជា (OEM Oppo/Vivo/Xiaomi, RAM 3GB, 4G ដាច់ៗ)
• ប្រៀបធៀប Firebase Crashlytics vs Sentry — តើ Startup / Fintech / E-Commerce គួរជ្រើសមួយណា?
• វិធីបកលេខកូដសម្ងាត់ `a.b.c(Unknown Source)` ដោយ Auto-Upload R8 mapping.txt, iOS dSYM និង Flutter `--split-debug-info`
• របៀបភ្ជាប់ Breadcrumbs + Custom Keys (ដោយគ្មាន PII/Password) ដើម្បីដឹងដានជើង User មុន Crash
• វិធីចាប់ Silent Killers (`try/catch` លេប Error) ដោយ `recordError()` និង Android ANR / iOS App Hang
• ឧទាហរណ៍ពិត: តាមចាប់ Crash `NullPointerException` ពេលភ្ញៀវស្វិចទៅ App ធនាគារបង់ KHQR ក្នុង 10 នាទី!

⏱️ Chapters / ជំពូក៖
00:00 Cold Open: លើម៉ាស៊ីនយើងដើរស្រួល តែលើទូរស័ព្ទភ្ញៀវ Crash?!
00:24 Case #011: Crime-Board Forensics Intro
00:47 មូលហេតុ 3 ដែល "Works on My Machine" បរាជ័យលើទូរស័ព្ទភ្ញៀវ
01:27 Evidence Board: Firebase Crashlytics vs Sentry
02:12 ភស្តុតាង #1: បកកូដសម្ងាត់ Unknown Source (ProGuard / R8 / dSYM / Flutter Symbols)
02:52 ភស្តុតាង #2: តាមដានដានជើង User (Breadcrumbs & Custom Keys)
03:30 ភស្តុតាង #3: ចាប់ឃាតករលាក់ខ្លួន (Non-Fatal Errors & ANR Freeze)
04:05 Live Forensics: តាមចាប់ Bug បង់លុយ Checkout Crash ក្នុង 10 នាទី!
04:44 Checklist ការពារ Crash ទាំង 4 មុន Push ឡើង Store
05:28 Case Solved & ភាគបន្ទាប់ (EP 12: Mobile System Design)

🔍 Quick Commands Cheat Sheet:
• Flutter Obfuscation + Symbols:
  `flutter build apk --obfuscate --split-debug-info=build/symbols`
  `firebase crashlytics:symbols:upload --app=<APP_ID> build/symbols`
• Avoid Swallowing Payment Errors:
  Always call `FirebaseCrashlytics.instance.recordError(e, stack, fatal: false)` or `Sentry.captureException(e)` inside critical `catch` blocks!

⏭️ ភាគបន្ទាប់ (Season 2 • EP 12):
**Mobile System Design (Junior → Senior):** Caching, Pagination & Offline-First ដូច App ធំៗ!

🔔 Subscribe **Tech Time** ដើម្បីតាមដានស៊េរីមេរៀន Mobile Engineering កម្រិត Production រៀងរាល់សប្តាហ៍!

#FirebaseCrashlytics #Sentry #MobileDevCambodia #KhmerDev #ProductionDebugging #FlutterCambodia #ReactNative #AndroidDev #iOSDev #TechTime
```

---

## Pinned Comment (Copy & Paste)
```text
🔍 តើអ្នកធ្លាប់ជួប Bug Crash នៅលើទូរស័ព្ទភ្ញៀវ តែលើកុំព្យូទ័រខ្លួនឯងបើកអត់ចេញទេ? Share បទពិសោធន៍របស់អ្នកខាងក្រោម! 👇
💾 Save & Follow ដើម្បីត្រៀមមើល EP 12: Mobile System Design (Caching, Pagination & Offline-First)!
```

---

## YouTube Tags (Comma-Separated)
```text
firebase crashlytics tutorial, sentry mobile debugging, production crash debugging, flutter crashlytics obfuscate symbols, react native sentry session replay, android r8 mapping proguard, ios dsym upload xcode, breadcrumbs custom keys crashlytics, android anr freeze debugging, mobile dev cambodia, khmer developer, software engineering cambodia 2027, tech time cambodia, non fatal error recorderror
```

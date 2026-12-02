# YouTube Topic 3 — Why Your App Runs Smooth on Your Phone, But Lags on a $100 Android

- **Folder:** `yt_topic3/`
- **Format:** `1920x1080` (`16:9` Landscape Full HD), `30 fps`, ~`7:00 – 8:00`
- **Voices:** Dual-host Khmer narration cloned via **VoxCPM2 MLX**:
  - **Female (Junior Dev):** `assets/khunneary_female.wav`
  - **Male (Senior Mentor):** `assets/chavchet_male.wav`
- **Typography:** Google Font **Battambang** (`Regular`, `Bold`, `Black`) + full-color Apple Emojis + official transparent brand logos (**Flutter, Dart, React, Swift, Android, Kotlin, TypeScript**)

---

## 1. Best High-CTR & SEO YouTube Titles

### Option A — Bilingual Hybrid ⭐ *(Recommended)*
> **App ខ្លួនឯងដើរលឿន តែលើទូរស័ព្ទភ្ញៀវ Lag ខ្លាំង? មូលហេតុ 5 ដែល Junior តែងភ្លេច! (Flutter, React Native, Android, iOS)**

### Option B — Pain-Point / Click Hook
> **Why Your App Lags on a $100 Android! កំហុស Performance ទាំង 5 & វិធីកែឲ្យដើរ 60 FPS**

### Option C — Short & Punchy
> **App Lag លើ Android តម្លៃ $100? កែ 5 ចំណុចនេះដឹងតែ Smooth 60 FPS!**

---

## 2. Copy-Paste SEO YouTube Description

```text
ធ្លាប់អត់? Run App លើទូរស័ព្ទខ្លួនឯង (iPhone / Flagship) ឡើង Smooth 60 FPS... តែដល់ផ្ញើឲ្យភ្ញៀវ Test លើទូរស័ព្ទ Android តម្លៃ $100 ភ្ញៀវថា Lag អូសមិនចង់ទៅ ឬ Crash បិទ App តែម្តង! 😩🔥

នៅស្រុកខ្មែរ អ្នកប្រើប្រាស់ភាគច្រើនប្រើទូរស័ព្ទ Android កម្រិតថវិកា (RAM 3GB–4GB)។ ក្នុងវីដេអូនេះ យើងនឹងបកស្រាយមូលហេតុ Performance ធំៗទាំង 5 ដែលធ្វើឲ្យ Mobile App Lag ខ្លាំង និងវិធីកែជាក់ស្តែងសម្រាប់ Flutter, React Native, Android (Kotlin/Compose) និង iOS (SwiftUI) ឲ្យរត់ Smooth 60 FPS គ្រប់ទូរស័ព្ទ!

⏱️ Timestamps / Chapters:
0:00 - App រត់ Smooth លើ Flagship តែ Lag ខ្លាំងលើ Android $100! (Hook)
0:45 - ក្បួន 16.6ms (ហេតុអ្វី 60 FPS ធ្លាក់សល់ 14 FPS?)
1:13 - មូលហេតុទី 1: Rebuild ពេញអេក្រង់ឥតប្រយោជន៍ (const / React.memo / @Immutable)
2:05 - មូលហេតុទី 2: ដាក់ List 500 ធាតុចូល ScrollView (ListView.builder / FlashList / LazyColumn)
2:55 - មូលហេតុទី 3: រូបភាព 12MP ស៊ី RAM 48MB មួយសន្លឹក! (WebP + memCacheWidth / expo-image)
3:56 - មូលហេតុទី 4: Block Main UI Thread (Isolate.run / Worklets / Dispatchers.Default)
4:43 - មូលហេតុទី 5: Memory Leak (ភ្លេច dispose) & កំហុស Test លើ Debug Mode!
5:24 - Checklist ទាំង 5 ធ្វើឲ្យ App ដើរ Smooth 60 FPS!

💬 Comment ខាងក្រោម៖ តើអ្នកធ្លាប់ជួប Bug មួយណាខ្លាំងជាងគេ (Image ធំពេក, List Lag ឬ Memory Leak)? ហើយចង់ឲ្យវីដេអូក្រោយយើងធ្វើរឿង KHQR Payment Deep Link ទេ?

🔔 Subscribe ដើម្បីទទួលបានមេរៀន Mobile Development ជាក់ស្តែងសម្រាប់ Developer នៅកម្ពុជា!

#MobileDevelopment #FlutterPerformance #ReactNativePerformance #AndroidDev #iOSDev #CodingKhmer #JuniorDeveloper #CambodiaTech #60FPS #AppOptimization
```

---

## 3. Copy-Paste YouTube Tags *(~465 chars, under 500-char limit)*

```text
mobile app lag android,flutter performance optimization,react native flatlist lag,flashlist react native,app lag 100 dollar android,60 fps mobile app,flutter listview builder,cached network image flutter,isolate compute flutter,memory leak mobile app,រៀនសរសេរកូដ,mobile developer cambodia,flutter tutorial khmer,react native tutorial khmer,android jetpack compose performance,junior developer cambodia,app crash ram low android,coding khmer,khmer tech youtube
```

---

## 4. Pipeline Usage (Run from workspace root `/Users/htb/Documents/VideoCode`)

```bash
# 1. Synthesize dual-voice Khmer VO (khunneary_female + chavchet_male) + BGM/SFX master
.venv/bin/python yt_topic3/generate_vo.py

# 2. Generate 16:9 YouTube thumbnails (1280x720 + 1920x1080)
.venv/bin/python yt_topic3/generate_thumbnail.py

# 3. Render final 1920x1080 30fps Pro Kinetic Full HD MP4
.venv/bin/python yt_topic3/render_1080p.py
```

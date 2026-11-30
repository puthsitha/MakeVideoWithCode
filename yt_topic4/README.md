# YouTube Topic 4 — Building a Real KHQR / Bank Payment Flow in Mobile Apps (Under the Hood)

- **Folder:** `yt_topic4/`
- **Applied Skill from `video-skill-links.txt`:** [`Rajesh-Royal/under-the-hood`](https://github.com/Rajesh-Royal/under-the-hood)
  - Warm cream dot-grid "paper" background (`#FAF6EE`) + hand-drawn organic ink line art (`#1E2430`)
  - Color-coded data flow grammar: **Blue** (Requests / Deep Links), **Orange** (Responses / KHQR Payload), **Green** (Verified / HMAC / Paid), **Crimson** (Edge Cases / OS Kill / Double Charge)
  - Flying packets along curved ink arcs, smooth camera pans across architectural worlds, frame-synced Foley SFX (`whoosh`, `pop`, `thunk`, `chime`, `glitch`), and `-16 LUFS` broadcast loudness normalization
- **Format:** `1920x1080` (`16:9` Landscape Full HD), `30 fps`, `5:14` (`313.9s`)
- **Voice:** Khmer zero-shot narration cloned from `assets/cg_voice_sample.wav` via **VoxCPM2 MLX**
- **Typography & Logos:** Google Font **Battambang** + Apple Color Emojis + official transparent brand logos (**Flutter, React, Android, Swift**)

---

## 1. Best High-CTR & SEO YouTube Titles

### Option A — Bilingual Hybrid ⭐ *(Recommended)*
> **តភ្ជាប់ KHQR / Bank Payment ក្នុង Mobile App — ដំណើរការពិត Under the Hood & កំហុសធំៗដែល Junior ឧស្សាហ៍ជួប!**

### Option B — Pain-Point / Click Hook
> **ភ្ញៀវកាត់លុយហើយ តែ App នៅ Pending?! វិធីឌីហ្សាញ KHQR Payment Flow ឲ្យដាច់ស្រឡះ 100%**

### Option C — Short & Punchy
> **KHQR Payment Architecture ក្នុង Mobile App — 5 ចំណុចដែល Junior Dev ត្រូវដឹង!**

---

## 2. Copy-Paste SEO YouTube Description

```text
ធ្លាប់ជួបបញ្ហានេះទេ? ភ្ញៀវចុចបង់ប្រាក់តាម KHQR — ធនាគារកាត់លុយ $25.00 បាត់ហើយ តែពេលត្រឡប់មក App យើងវិញ បែរជានៅជាប់ពាក្យ Pending ឬកាត់លុយជាន់គ្នាពីរដង?! 😱💳

ក្នុងវីដេអូ Under the Hood នេះ យើងនឹងគូរលំហូរដំណើរការពិតប្រាកដនៃ KHQR / Bank Payment Flow ក្នុង Mobile App (Flutter, React Native, iOS, Android) និងវិធីការពារ Edge Cases ធំៗទាំងអស់៖
- ហេតុអ្វីហាមបង្កើត KHQR ឬគណនាតម្លៃក្នុង Mobile App?
- Deep Linking (iOS Universal Links, Android App Links, <queries> & Fallback QR)
- ពេល Android OS សម្លាប់ App យើងចោលកណ្តាលទីពេលភ្ញៀវបើក App ធនាគារ!
- Webhook (HMAC Verified) vs Polling — ហេតុអ្វីហាមជឿ Callback URL ពីទូរស័ព្ទ?
- Idempotency Key & Atomic State Machine ការពារកុំឲ្យកាត់លុយជាន់គ្នា!

⏱️ Timestamps / Chapters:
00:00 Intro — ធនាគារកាត់លុយ $25 តែ App នៅ Pending?! (Under the Hood)
00:40 Server-First KHQR Flow (ហាមបង្កើត QR ឬទុក Secret ក្នុង Mobile App!)
01:26 Deep Linking, <queries> / Info.plist Gotcha & Fallback KHQR
02:09 Edge Case #1: Android 3GB RAM សម្លាប់ App យើងចោល + Persist & Auto-Resume Fix
02:48 Edge Case #2: ហាមជឿ ?status=success — HMAC Webhook vs Bounded Polling
03:33 Edge Case #3: កាត់លុយ 2 ដង! Idempotency Key & Atomic DB State Machine
04:17 Full Architecture Blueprint & 5-Point Production Checklist (Pause & Screenshot!)

💬 Comment ខាងក្រោម៖ តើអ្នកធ្លាប់តភ្ជាប់ KHQR / Payment Gateway មួយណាហើយ? ហើយវីដេអូក្រោយចង់មើល «5 កំហុសធ្លាក់ Technical Interview» ឬ «7 មូលហេតុ Play Store / App Store Reject App»?

🔔 Subscribe ដើម្បីទទួលបានមេរៀន Mobile Architecture & Coding ជាក់ស្តែងនៅកម្ពុជា!

#KHQR #MobileDevelopment #FintechCambodia #FlutterCambodia #ReactNative #DeepLinking #Webhook #CodingKhmer #JuniorDeveloper #SystemDesign
```

---

## 3. Copy-Paste YouTube Tags *(~460 chars, under 500-char limit)*

```text
khqr payment mobile app,bakong khqr integration,aba payway deep link,mobile payment architecture,webhook vs polling mobile,idempotency key payment,android app links flutter,ios universal links,os kills app background payment,រៀនសរសេរកូដ,mobile developer cambodia,flutter tutorial khmer,react native tutorial khmer,fintech cambodia dev,coding khmer,system design khmer,khqr deep link,junior developer cambodia
```

---

## 4. Pipeline Usage (Run from workspace root `/Users/htb/Documents/VideoCode`)

```bash
# 1. Synthesize Khmer VO cloned from assets/cg_voice_sample.wav + BGM/SFX (-16 LUFS)
.venv/bin/python yt_topic4/generate_vo.py

# 2. Generate 16:9 under-the-hood editorial YouTube thumbnails (1280x720 + 1920x1080)
.venv/bin/python yt_topic4/generate_thumbnail.py

# 3. Render final 1920x1080 30fps hand-inked under-the-hood MP4
.venv/bin/python yt_topic4/render_1080p.py
```

# FB Page Multi-Media & Reel Scheduler (Browser Extension)

A Chrome / Edge / Brave **Manifest V3** browser extension for scheduling Facebook Page **multi-photo posts** and **Reels** on exact dates, managing **daily Reel post limits**, and automating scheduling directly inside **Meta Business Suite** (`business.facebook.com`) with no API token required.

## Features

- **Multi-Photo & Reel Scheduling**: Attach multiple images for a Page photo post or an MP4/MOV video for a Reel, with optional **Topic/Title**, caption, hashtags, exact date (`YYYY-MM-DD`), and exact time (`HH:mm`).
- **Reel Thumbnail & Subtitle Upload**: Attach an optional cover image (`.jpg`, `.png`, `.webp`) and subtitle file (`.srt`, `.vtt`) to Single or Bulk Reels; the automator transfers them to Meta Business Suite alongside the video.
- **Metadata `.md` Auto-Detection**: Drop or upload a `.md` metadata file (supports `# Topic` / `## Description` / `## Tags`, inline `**Topic:**` / `**Description:**` / `**Tags:**`, or YAML frontmatter) to auto-fill Topic, Description, and Hashtags.
- **Daily Reel Post Manager**:
  - Configure a default **maximum Reels per day** (e.g. `1`, `2`, `3`, `5`, `10`).
  - Set **per-date overrides** (for example `0` to block Reels on a specific date, or `6` for a campaign launch day).
  - Configure default daily Reel time slots (`09:00`, `14:00`, `19:00`).
  - **Bulk Reels (Auto-Distribute)**: Drop multiple Reel videos and automatically spread them across consecutive dates respecting each day's Reel cap.
  - **14-Day Capacity Forecast**: Visual progress bars showing scheduled vs. remaining Reel capacity.
- **Meta Business Suite Automation**:
  - Automatically opens `business.facebook.com/latest/composer` (for multi-photo posts) or `business.facebook.com/latest/reels_composer` (for Reels).
  - Transfers large media files safely from IndexedDB to the composer tab in chunks.
  - Floating HUD overlay on `business.facebook.com` with live step status and a **Stop** button.
  - **Review Mode (enabled by default)**: Fills media, caption, and schedule date/time, then pauses so you can inspect everything and click the final **Schedule** button (or disable Review Mode in Settings for hands-free clicking).

## Updating After Code Changes

If you already loaded this extension in Chrome / Edge / Brave:
1. Open `chrome://extensions` (or `edge://extensions` / `brave://extensions`).
2. Click the **Reload** (circular arrow) icon on **FB Page Multi-Media & Reel Scheduler** — you do **not** need to remove or re-upload the folder, and your queued posts/settings are preserved.
3. Refresh any open extension Dashboard tab or `business.facebook.com` tab.

## Installation (Chrome / Edge / Brave)

1. Open `chrome://extensions` (or `edge://extensions` / `brave://extensions`).
2. Enable **Developer mode** (top-right toggle).
3. Click **Load unpacked**.
4. Select the `fb-page-scheduler-extension` folder.
5. Make sure you are signed in to your Facebook Page inside [Meta Business Suite](https://business.facebook.com/).

## Optional: Targeting a Specific Facebook Page

If you manage multiple Pages in Meta Business Suite:
1. Open your target Page in Meta Business Suite.
2. Copy the `asset_id` value from the browser URL (`https://business.facebook.com/latest/home?asset_id=...`).
3. Paste it into **Settings & Logs -> Page Asset ID** inside the extension Dashboard.

## Folder Structure

- `manifest.json` — Manifest V3 configuration
- `background/service-worker.js` — Queue runner & chunked media transfer
- `content/business-suite-automator.js` — Meta Business Suite DOM automator & floating HUD
- `shared/db.js` — IndexedDB media & post storage (`FBPageSchedulerDB`)
- `shared/storage.js` — Settings & activity log storage (`chrome.storage.local`)
- `shared/quota.js` — Daily Reel quota, per-date overrides, and bulk Reel distribution logic
- `dashboard/` — Full-page scheduler & daily Reel manager UI
- `popup/` — Quick-view popup with today's Reel quota stepper
- `icons/` — Extension icons (16x16, 48x48, 128x128)

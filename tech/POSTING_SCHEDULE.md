# Tech Time — Multi-Platform Posting Schedule

**Timezone:** `GMT+7` (Phnom Penh, Cambodia)

---

## 1. Weekly Posting Cadence & Peak Windows

| Platform | Posts / Week | Posting Days | Best Time (GMT+7) | Rationale |
| :--- | :---: | :--- | :--- | :--- |
| **TikTok** _(Tech Reels 9:16)_ | **4× / week** | **Mon, Tue, Thu, Sat** | **8:00 PM** | After-work and after-class prime learning scroll for Cambodian IT students & mobile devs; staggered 30 minutes after the Personal channel (`7:30 PM`). |
| **Facebook Page Reels** _(Tech Reels 9:16)_ | **3× / week** | **Tue, Thu, Sat** | **12:00 PM** *(Tue, Thu)*<br>**8:00 PM** *(Sat)* | Lunch-break dev group sharing on weekdays plus weekend side-project prime time, giving each Reel a 48-hour reach window. |
| **YouTube Long Videos** _(Season 1 & 2, 16:9)_ | **1× / week** | **Saturday** | **8:00 PM** | Peak weekend coding & deep-dive learning window so viewers have Sunday to practice; avoids clashing with the Personal channel's Sunday `7:00 PM` drop. |
| **YouTube Shorts** _(Optional Funnel)_ | **3× / week** | **Mon, Wed, Fri** | **8:00 PM** | Repurpose matching `tech/reels/` episodes with **Related Video** linking directly to Saturday's `tech/youtube/` deep dive. |

---

## 2. Master Weekly Grid (GMT+7)

| Day | Facebook Page Reel | TikTok | YouTube Long Video | YouTube Short _(Optional)_ |
| :--- | :--- | :--- | :--- | :--- |
| **Monday** | — | **8:00 PM** | — | 8:00 PM |
| **Tuesday** | **12:00 PM** | **8:00 PM** | — | — |
| **Wednesday** | — | — | — | 8:00 PM |
| **Thursday** | **12:00 PM** | **8:00 PM** | — | — |
| **Friday** | — | — | — | 8:00 PM |
| **Saturday** | **8:00 PM** | **8:00 PM** | **8:00 PM (Main Launch)** | — |
| **Sunday** | — | — | — | — |

---

## 3. Weekly Batch Workflow

1. **Friday / Saturday Morning Batch:** Schedule the week across TikTok Studio, Meta Business Suite (`fb-page-scheduler-extension/`), and YouTube Studio using metadata from `tech/reels/season_1/REELS_METADATA.md` and episode `README.md`s.
2. **Render Queue Check:** Before Friday, batch-render upcoming vertical clips (`tech/reels/season_1/build_all.py`) and verify the next `tech/youtube/` episode (`generate_vo.py`, `generate_thumbnail.py`, `render_1080p.py`).
3. **2-Week Analytics Review (Wed):** Track saves and shares on Facebook (`12:00 PM` vs `8:00 PM`), TikTok completion rate at `8:00 PM`, and YouTube Saturday retention/CTR, then fine-tune slots.

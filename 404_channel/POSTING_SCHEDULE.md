# 404 Channel (Universe 404) — Multi-Platform Posting Schedule

**Timezone:** `GMT+7` (Phnom Penh, Cambodia)

---

## 1. Weekly Posting Cadence & Peak Windows

| Platform | Posts / Week | Posting Days | Best Time (GMT+7) | Rationale |
| :--- | :---: | :--- | :--- | :--- |
| **TikTok** _(Reaction Highlights & Top 10 Clips)_ | **5× / week** | **Mon, Wed, Fri, Sat, Sun** | **8:30 PM** | Gen-Z and young adult night entertainment peak in Cambodia; 45–60s punchy Reaksa & Sitha reaction hooks drive comments and song requests. |
| **Facebook Page** _(4:5 `1080×1350` Videos / Reels)_ | **3× / week** | **Wed, Fri, Sun** | **8:00 PM** | `4:5` vertical-feed format dominates Cambodian Facebook mobile feeds during mid-week chill and weekend music debates/shares. |
| **YouTube Long Videos** _(Reaction / Singer History / Top 10)_ | **1–2× / week** | **Friday** _(MV Reaction)_<br>**Tuesday** _(Optional: Singer History / Top 10)_ | **8:00 PM** | Friday drop rides newly released Thu/Fri trending MVs; optional Tuesday builds evergreen search traffic while avoiding Tech (Sat) & Personal (Sun) launches. |
| **YouTube Shorts** _(Optional Funnel)_ | **3× / week** | **Mon, Thu, Sat** | **8:30 PM** | Best reaction moments or countdown entries linking **Related Video** to the full `reaction/`, `singer_history/`, or `top10/` episode. |

---

## 2. Master Weekly Grid (GMT+7)

| Day | Facebook Page _(4:5 / Reel)_ | TikTok | YouTube Long Video | YouTube Short _(Optional)_ |
| :--- | :--- | :--- | :--- | :--- |
| **Monday** | — | **8:30 PM** | — | 8:30 PM |
| **Tuesday** | — | — | **8:00 PM** _(Optional: History / Top 10)_ | — |
| **Wednesday** | **8:00 PM** | **8:30 PM** | — | — |
| **Thursday** | — | — | — | 8:30 PM |
| **Friday** | **8:00 PM** | **8:30 PM** | **8:00 PM (Main Reaction)** | — |
| **Saturday** | — | **8:30 PM** | — | 8:30 PM |
| **Sunday** | **8:00 PM** | **8:30 PM** | — | — |

---

## 3. Weekly Batch Workflow

1. **Thursday Night / Friday Morning Trend Check & Batch:** Pick the trending Khmer/international MV for Friday's `reaction/` episode, run `download_mv.py` → `generate_vo.py` → `generate_thumbnail.py` → `render_1080p.py`, and schedule weekly clips using `output/topic_metadata.md` (`fb-page-scheduler-extension/`).
2. **Evergreen Queue Check:** Keep 1–2 `singer_history/` or `top10/` episodes pre-rendered as backup for Tuesday slots or quiet MV weeks.
3. **2-Week Analytics Review (Wed):** Compare Reaction vs. Singer History vs. Top 10 CTR, comment velocity, and `8:00 PM` vs `8:30 PM` retention, then adjust formats and slots.

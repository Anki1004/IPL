# IPL.DECODED 🏏

### An interactive 3D BI dashboard analyzing 17 seasons of the Indian Premier League

> **TL;DR:** Cleaned 283,678 ball-by-ball records from 2008–2026, ran 15 SQL queries, built a single-page application with hash-based routing, season filters, and drill-downs into every team, player, and venue.

![Dashboard Hero](images/floodlights.jpg)

---

## 🎯 The headline finding

**Toss winners win the match only 50.8% of the time.** Across 1,193 matches, the toss tipped the result barely better than chance. The "toss is half the match" narrative is statistically a myth.

---

## ✨ What's inside

### Interactive features
- **Single-page app** with hash-based routing (`#/teams/CSK`, `#/players/v-kohli`)
- **Season filter** — pick any year, the entire dashboard reshapes
- **Click any team** → full team profile (wins per season, top players, head-to-head)
- **Click any player** → year-by-year career arc
- **Click any venue** → ground-level analysis
- **3D card tilt** on hover (perspective transforms)
- **Animated count-ups** on KPI numbers
- **Floating particles** ambient background
- **Rotating SVG cricket ball** in hero
- **Mobile responsive** down to 360px

### Pages
| Page | What it shows |
|---|---|
| Overview | KPIs, hero finding, trend charts, standings, toss truth |
| Teams | Grid of all 14 franchises (clickable) |
| Team detail | Wins per season, top batsmen/bowlers, head-to-head |
| Players | Top 30 batters + Top 30 bowlers (tabbed) |
| Player detail | Year-by-year stats, strike rate / economy progression |
| Venues | All 20+ active grounds |
| Venue detail | Toss preference, win rates by decision, top totals |
| About | Methodology, tech stack, credits |

---

## 🛠 Tech stack

| Layer | Tools |
|---|---|
| **Data cleaning** | Python · pandas |
| **Aggregation** | Python · 15 SQL-style queries |
| **Frontend** | HTML · CSS · Vanilla JavaScript |
| **3D / Animation** | CSS 3D Transforms · SVG · CSS Keyframes |
| **Charts** | Chart.js |
| **Hosting** | GitHub Pages |

**No frameworks. No build step. One self-contained HTML file.**

---

## 🧹 Data cleaning challenges

The raw dataset had two real-world quality issues that, if ignored, silently break every team and venue analysis:

### 1. Team rebrands (4 mappings)
- Delhi Daredevils → Delhi Capitals
- Kings XI Punjab → Punjab Kings
- Royal Challengers Bangalore → Royal Challengers Bengaluru
- Rising Pune Supergiant → Rising Pune Supergiants

### 2. Venue duplicates (22+ mappings)
- `M Chinnaswamy Stadium` had 3 different spellings
- `Punjab Cricket Association IS Bindra Stadium` had 4 variants
- `Feroz Shah Kotla` was renamed to `Arun Jaitley Stadium` in 2019

**After cleaning:** 19 → 14 active teams · 59 → 20+ active venues.

Without this step, MI's win count is split across two team names and Wankhede's matches hosted is split across two spellings.

Full cleaning logic: [`scripts/clean_ipl_data.py`](scripts/clean_ipl_data.py)

---

## 📂 Project structure

```
IPL-Dashboard/
├── index.html              ← the entire dashboard (single file, ~170 KB)
├── images/
│   ├── floodlights.jpg     ← hero background
│   └── cricket-pitch.jpg   ← About page banner
├── data/
│   ├── IPL_cleaned.csv     ← 283,678 rows of cleaned ball-by-ball data
│   └── queries.sql         ← 15 SQL queries used in analysis
└── scripts/
    ├── clean_ipl_data.py   ← raw → cleaned transformation
    └── aggregate_data.py   ← cleaned → dashboard JSON
```

---

## ▶️ Run locally

```bash
# Just open index.html in a browser
# Or use Python's built-in server:
python -m http.server 8000
# Then open http://localhost:8000
```

---

## 🚀 Deploy to GitHub Pages (free)

```bash
# 1. Push this folder to a new GitHub repo
git init
git add .
git commit -m "IPL Analytics Dashboard"
git branch -M main
git remote add origin https://github.com/<your-username>/ipl-dashboard.git
git push -u origin main

# 2. On GitHub:
#    Settings → Pages → Source: main branch → Save
#    Wait 1-2 minutes
#    Live at: https://<your-username>.github.io/ipl-dashboard/
```

---

## 📊 Key insights from the analysis

1. **Toss winners win 50.8% of matches** — barely better than a coin flip
2. **66% of captains choose to field first** — strong consensus on chasing
3. **Avg first-innings score climbed from 161 (2008) to 188.8 (2025)** — +28 runs
4. **Sixes per season went from 623 → 1,302** — a 2.1× increase
5. **Gujarat Titans top all-time win % at 60.9%** (min 50 matches)
6. **V Kohli leads career runs with 8,899** — the most in IPL history

---

## 👤 Built by

**Ankit Gupta** — final-year BCA student at J.C. Bose University (YMCA). Aspiring data analyst, currently open to internships and entry-level roles in Delhi NCR or remote.

- 🔗 [LinkedIn](https://linkedin.com/in/ankit-gupta-data-analyst)
- 🌐 [Portfolio (AllSmartCalculator)](https://allsmartcalculator.tech)

---

## ⚖️ Disclaimer & credits

This is a **non-commercial educational portfolio project**. All team names, player names, and statistics are referenced for analysis purposes only. Trademarks belong to their respective owners (BCCI, IPL franchises, individual players). This project is **not affiliated with or endorsed by the IPL, BCCI, or any team or player**.

**Data source:** Public IPL ball-by-ball records (2008–2026).
**Stadium photos:** Free-licensed images from Pexels.
**Icons:** Hand-coded SVG.

---

## 📜 License

MIT License. Use the code freely. The IPL data is public.

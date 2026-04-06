# IPL 2026 Analysis Hub — Sources & Build Documentation

## Overview

A Streamlit-based dashboard for comprehensive IPL 2026 match analysis. **All historical statistics are built dynamically from CricSheet ball-by-ball data** — no static/hardcoded stats. Data auto-refreshes every 12 hours.

---

## Data Architecture

```
┌──────────────────┐     ┌──────────────────────┐     ┌────────────────┐
│  cricsheet.org   │────▶│  cricsheet_fetcher.py │────▶│  Local Cache   │
│  (IPL CSV2 ZIP)  │     │  (download + extract) │     │  (.csv files)  │
└──────────────────┘     └──────────────────────┘     └───────┬────────┘
                                                              │
                          ┌──────────────────────┐            │
                          │   data_builder.py     │◀───────────┘
                          │   (pandas analytics)  │
                          └──────────┬───────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    ▼                ▼                 ▼
            Head-to-Head     Venue Stats      Batter vs Bowler
            (all teams)      (bat 1st/2nd)    (ball-by-ball)
                    │                │                 │
                    ▼                ▼                 ▼
              ┌──────────────────────────────────────────┐
              │             app.py (Streamlit UI)         │
              │   + data.py (schedule & team metadata)    │
              │   + logos.py (SVG team badges)             │
              └──────────────────────────────────────────┘
```

### What Is Dynamic (from CricSheet)

| Statistic | Source | Refresh |
|-----------|--------|---------|
| Head-to-Head records (all 45 team pairs) | Ball-by-ball + match info CSVs | Every 12 hours |
| Venue statistics (bat first vs chase %) | Ball-by-ball deliveries | Every 12 hours |
| Batter vs Bowler matchups | Ball-by-ball deliveries | Every 12 hours |
| Player career batting records | Ball-by-ball deliveries | Every 12 hours |
| Player career bowling records | Ball-by-ball deliveries | Every 12 hours |
| Approaching milestones | Computed from career records | Every 12 hours |

### What Is Static

| Data | Source | Why Static |
|------|--------|------------|
| IPL 2026 schedule (70 + 4 matches) | iplt20.com, Wisden, BBC | CricSheet doesn't include future fixtures |
| Team metadata (captains, coaches, squads) | iplt20.com, ESPNcricinfo | Roster changes are infrequent |
| Team SVG logos | Custom-built | Branding doesn't change mid-season |

---

## Primary Data Source: CricSheet.org

### What Is CricSheet?

[CricSheet](https://cricsheet.org) is an **open-source, free** cricket data project that provides ball-by-ball data for cricket matches worldwide. It is the most comprehensive freely-available cricket dataset.

### Data Used

| Item | URL | Format |
|------|-----|--------|
| IPL Ball-by-Ball Data (2008–present) | `https://cricsheet.org/downloads/ipl_male_csv2.zip` | "Ashwin" CSV2 format |

### CSV2 ("Ashwin") Format — Columns Used

**Ball-by-ball file** (one row per delivery):
- `match_id` — ESPNcricinfo match ID
- `season` — IPL season year
- `start_date` — Match date
- `venue` — Ground name
- `innings` — 1 or 2
- `ball` — Over.ball identifier
- `batting_team` — Full team name
- `bowling_team` — Full team name
- `striker` — Batter name
- `non_striker` — Non-striker name
- `bowler` — Bowler name
- `runs_off_bat` — Runs scored by batter
- `extras` — Total extras
- `wides`, `noballs`, `byes`, `legbyes` — Extra breakdown
- `wicket_type` — Type of dismissal (if any)
- `player_dismissed` — Name of dismissed player

**Match info file** (one row per metadata field):
- `info,team,<team_name>` — Teams involved
- `info,winner,<team_name>` — Match winner
- `info,toss_winner,<team_name>` — Toss winner
- `info,toss_decision,<bat|field>` — Toss decision
- `info,venue,<venue_name>` — Venue
- `info,date,<YYYY/MM/DD>` — Match date

### How Data Is Processed

1. **Download**: ZIP file from cricsheet.org (~15MB, contains all IPL matches since 2008)
2. **Extract**: Individual match CSVs are extracted
3. **Concat**: All delivery CSVs are concatenated into one DataFrame (~2M+ rows)
4. **Parse Info**: Match info files are parsed for winners, toss data, teams
5. **Filter**: Super over innings (innings > 2) are excluded
6. **Cache**: Results saved locally as CSV; Streamlit `@st.cache_data` with 12-hour TTL
7. **Analyse**: Pandas aggregations build H2H, venue stats, matchups, milestones

### Team Name Normalisation

CricSheet uses historical team names. The app normalises them:

| CricSheet Name | App Code |
|----------------|----------|
| Chennai Super Kings | CSK |
| Mumbai Indians | MI |
| Royal Challengers Bangalore / Bengaluru | RCB |
| Delhi Daredevils / Delhi Capitals | DC |
| Kings XI Punjab / Punjab Kings | PBKS |
| Deccan Chargers → Sunrisers Hyderabad | SRH |
| Rising Pune Supergiant / Supergiants | RPS (excluded from current stats) |
| Gujarat Lions | GL (excluded) |

---

## Schedule Sources

| Source | URL | Data Used |
|--------|-----|-----------|
| **iplt20.com** | https://www.ipl.com/cricket/series-matches/ipl-2026/ | Official fixture list |
| **Wisden** | https://www.wisden.com/series/ipl-2026/ | Phase 1 & 2 fixtures |
| **BBC Sport** | https://www.bbc.com/sport/cricket/articles/c4g2ne51903o | Schedule verification |
| **CNBC TV18** | https://www.cnbctv18.com/sports/ipl-2026-full-schedule/ | Full 70-match list |

---

## Reference Implementation

This project took inspiration from [anky19698/Cricket_Stats](https://github.com/anky19698/Cricket_Stats) for the CricSheet data fetching pattern (CSV2 download, zip extraction, pandas processing).

---

## How It's Built

### Tech Stack

| Component | Technology |
|-----------|-----------|
| **Framework** | [Streamlit](https://streamlit.io) (Python) |
| **Data Fetching** | `requests` + `zipfile` (CricSheet ZIP download) |
| **Data Processing** | `pandas` + `numpy` (aggregations, analytics) |
| **Caching** | `st.cache_data` (12-hour TTL) + local CSV cache |
| **Logos** | Inline SVG badges as base64 data URIs |
| **Styling** | Custom CSS via `st.markdown(unsafe_allow_html=True)` |

### Project Structure

```
IPL_Analysis/
├── app.py                 # Main Streamlit UI (pages, routing, rendering)
├── cricsheet_fetcher.py   # Downloads & caches CricSheet IPL data
├── data_builder.py        # Builds all analytics from raw CricSheet data
├── data.py                # Static: team metadata + IPL 2026 schedule
├── logos.py               # SVG team badges + base64 helper
├── requirements.txt       # Python dependencies
├── SOURCES.md             # This file
└── cricsheet_data/        # Auto-created: cached CricSheet data
    ├── all_ipl_deliveries.csv
    ├── all_ipl_match_info.csv
    ├── .last_fetch          # Timestamp for cache staleness check
    └── raw/                 # Extracted per-match CSVs
```

### Running the App

```bash
pip install -r requirements.txt
streamlit run app.py
```

On first launch, the app will download ~15MB of CricSheet data (takes ~30 seconds). Subsequent loads use cached data. Cache auto-refreshes every 12 hours.

---

## Data Accuracy Notes

- All stats derived from **CricSheet ball-by-ball data** covering every IPL match from **2008 to present**.
- CricSheet updates data within 1-2 days of each match being played.
- The app cache refreshes every **12 hours**, ensuring data is at most ~12 hours behind CricSheet.
- Head-to-head records account for all franchise name changes (e.g., Delhi Daredevils → Capitals).
- Venue stats normalise ~40+ venue name variants into canonical names.
- Batter vs bowler matchups require a minimum of **10 legal balls** to appear (reduces noise).

## Last Updated

**April 5, 2026**

---

*Built for cricket analysis. Not affiliated with BCCI, IPL, or CricSheet.*

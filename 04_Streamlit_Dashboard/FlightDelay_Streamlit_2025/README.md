# ✈️ When Delays Spread · 2025 U.S. Flight Delay Dashboard

A **working five-page, light-themed Streamlit analytics app** designed for the
`When Delays Spread` proposal (INFO-I590 Data Visualization, Fall 2026). Inspired
by the supplied three-page Power BI reference, but redesigned in pale blue,
white, soft teal, and coral for clearer labels and accessibility.

## Pages

| Page | What you'll see | Proposal question |
|---|---|---|
| 1. Overview | 2025 KPIs, monthly trend, on-time/delayed/cancelled/diverted donut, airline dot plot, airport volumes | Where / which airline? |
| 2. Cancellations | Monthly cancellations, cancellation-code breakdown, airline cancellation rates, airport cancellation rates | Why and where? |
| 3. Delay analysis | Delay cause minutes, severity counts, **100% stacked cause bars**, sampled arrival-delay box plots | Why and how severe? |
| 4. Delay Hotspots (when & where) | **Weekday × 4-hour window heatmap**, route explorer, engineered airline ranking shifts | When / where? |
| 5. Ripple Effect (domino effect) | Same-aircraft sequence explorer, flight-level delay timeline, average delay recovery | What happens next? |

**All 5 pages share filters** in the left sidebar for month, operating airline,
origin, destination, and scheduled departure time. The airline ranking comparison
uses a same-candidate national baseline (while retaining selected months). The
aircraft sequence explicitly **does not** remove intermediate legs based on
sidebar origin/destination/time filters, because doing so would create false
chains.

## Get started on Windows (Anaconda Prompt, PowerShell, VS Code terminal)

1. Extract the downloadable project ZIP to a folder on your computer, e.g.
   `Documents\\FlightDelay_Streamlit_2025`.
2. Open a terminal **inside that folder** (where `streamlit_app.py` appears).
3. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```powershell
   python -m streamlit run streamlit_app.py
   ```

5. Open the **Local URL** shown in the terminal, usually `http://localhost:8501`.

You can alternatively double-click `start_dashboard_windows.bat` after
installing dependencies. Stop with **Ctrl+C** in the terminal.

**Important:** The project ZIP already includes the pre-aggregated data derived
from the uploaded full-year 2025 CSV files. **You do not need to copy or upload
all 12 original CSVs to run the app.**

## Dataset and methodology

Source: U.S. Bureau of Transportation Statistics, **Reporting Carrier On-Time
Performance**, the 12 original 2025 monthly files uploaded for this project.
The prepared data is based on **7,001,619 scheduled flight records**.

- Arrival delay rate = completed, non-diverted arrivals **15+ minutes late** /
  completed, non-diverted flights with a known arrival deviation.
- Cancellation rate = cancelled / all scheduled flights.
- Severe disruption rate = cancelled, diverted, OR completed arrival **60+
  minutes late**, divided by scheduled flights.
- The monthly, airline, airport, route, and heatmap summaries are **exact
  aggregates of all 7,001,619 flights** within the selected dimensions (not a
  sample).
- Delay causes are **reported attributed minutes**, NOT mutually exclusive
  reasons/probabilities for flights. “Extreme weather” is distinct from weather
  reported within NAS.
- The arrival-delay box plot uses a **reproducible 2.5% sample of completed
  arrivals** to avoid rendering millions of individual points; y-axis display
  is clipped to -90 to +300 minutes to remain legible.
- The aircraft drill-down uses **99 representative aircraft registrations**
  (including proposal example `N304SY` on Jan 29). Its rows are real flight
  records but **not** an exhaustive tail-number dataset. Legs are matched by
  destination → next origin and plausible local same-airport turnaround order.
  It is illustrative, not proof of causal propagation or a verified flight log.
- This is a historical analytics dashboard, **not a live flight tracker**.
- The airline ranking shift feature (route-time rank − nationwide rank) is
  a project-derived perspective. It is **not** claimed to be a world-first
  statistical method.

## Your 2025 headline checks

| Metric | Verified count |
|---|---:|
| Scheduled flights | 7,001,619 |
| Eligible completed arrivals | 6,879,484 |
| Arrivals 15+ min late | 1,534,638 |
| Cancelled | 102,876 |
| Diverted | 19,258 |
| Canceled, diverted, or arrived 60+ min late | 684,688 |

The 2025 delay rate among eligible arrivals is **22.31%** and the severe
scheduled-flight disruption rate is **9.78%**.

## File layout

```
FlightDelay_Streamlit_2025/
├── streamlit_app.py           # Entry point, navigation, global filters
├── theme.py                   # Shared light theme + visualization helpers
├── dataset.py                 # Cached datasets (monthly pre-aggregates)
├── dashboard_core.py          # Pure-pandas calculations and ranking metric
├── prepare_data.py           # Optional reproducible data preparation
├── requirements.txt          # Exact tested versions (use Python 3.13)
├── tests/smoke_test.py       # Loads all five pages; run by GitHub Actions
├── .streamlit/config.toml
├── pages/
│   ├── 01_overview.py
│   ├── 02_cancellations.py
│   ├── 03_delays.py
│   ├── 04_when_where.py
│   └── 05_domino.py
└── data/
    ├── metadata.json
    ├── lookup.json
    ├── cube_parts/cube_01.csv.gz ... cube_12.csv.gz
    ├── sample_parts/sample_01.csv.gz ... sample_12.csv.gz
    └── aircraft_parts/aircraft_01.csv.gz ... aircraft_12.csv.gz
```

## Optional: recreate prepared data from your raw ZIP

If you want reproducibility for the final assignment, place either the original
`BTS 2025 Data.zip`, or a folder named `raw_data` holding the 12 monthly CSVs
(`JAN_2025.csv` … `DEC_2025.csv`), in this same project folder and run:

```powershell
python prepare_data.py
```

The script reads both date formats found in the 2025 files (June uses
`6/2/2025 0:00`; the other months use `1/6/2025 12:00:00 AM`) and stops with an
error if any date cannot be read. A full rebuild from the raw files reproduces
the shipped `data/` folder exactly (checked December 2026).

The script reuses already-prepared monthly parts. To force a complete rebuild,
remove `data/cube_parts`, `data/sample_parts`, and `data/aircraft_parts` first.
The original raw ZIP is **not** included in the project package because the
prepared dashboard data already covers it and is significantly smaller.

## Good design practice for the assignment

The dot chart compares **rates**, not just counts; all causal language is
avoided where it would be unsupported. In the dashboard narrative distinguish
*completed-arrival lateness*, *cancellation*, and *severe disruption* so the
seven million records are not incorrectly treated as seven million arrivals.

## AI assistance disclosure (edit for your team's actual use)

This app's starter structure and data-preparation code were developed with
AI assistance, and the team should independently review all analysis,
interpretations, and dashboard outputs before submission.

## December 2026 design refresh

The application has been refined for a consistent visual structure across all five pages. KPI cards and paired charts now follow uniform spacing, widths, heights, and soft colors. The When & Where heatmap uses a pale blue–teal scale. Sidebar filtering is more compact and includes a reset button. See `DESIGN_UPDATE.md` for changes and instructions for replacing an older version.

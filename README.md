# When Delays Spread · Why are US flights delayed?

![Dashboard check](https://github.com/jahanvi15/US-Flight--Delay/actions/workflows/dashboard-check.yml/badge.svg)

Group project for **INFO-I590 Data Visualization, Fall 2026**, by
**Sheetal Sreedhar, Suji Kim and Jahanvi Joshi**.

We use every 2025 US domestic flight record from the Bureau of Transportation
Statistics (BTS), **7,001,619 flights**, to show where, when and why flights
are delayed, and whether a late aircraft passes its delay on to its next flights.

**Live dashboard:** _link added after deployment on Streamlit Community Cloud_

## Main question

How do flight-delay frequency, reported causes and severity vary across
airports, airlines, routes and departure times?

| | Question | Where it is answered |
|---|---|---|
| Main 01 | Where and which airline? | Dashboard pages 1, 2, 4 |
| Main 02 | When? (hour, weekday, month) | Dashboard pages 1, 4 |
| Supporting 03 | Why and how severe? | Dashboard page 3 |
| Supporting 04 | What happens next? (same aircraft) | Dashboard page 5 |

## Repository layout

| Folder | What it holds |
|---|---|
| `01_Data_Validation/` | Step 1 report: checks on the 12 raw monthly files |
| `02_Data_Cleaning/` | Step 2 notebook that combines and cleans the files, plus summary tables |
| `03_Exploratory_Data_Analysis/` | Step 3 notebook, six charts and summary tables |
| `04_Streamlit_Dashboard/FlightDelay_Streamlit_2025/` | The five-page interactive dashboard and its prepared data |
| `05_Project_Documentation/` | Proposal slides and the Step 2 and Step 3 reports |

The airline ranking-shift and same-aircraft ("domino effect") analyses that the
Step 2 report calls "Step 4" are built into the dashboard (pages 4 and 5) and
`04_Streamlit_Dashboard/FlightDelay_Streamlit_2025/dashboard_core.py`.

## Data

| Data | Size | Where |
|---|---|---|
| 12 raw monthly BTS CSV files, 2025 | about 1.6 GB | [Project Google Drive folder](https://drive.google.com/drive/folders/1ZdcRokeqbQSDMOCSfeuEEN8Ci_EAmboZ), or download again from [BTS TranStats: Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/Tables.asp?QO_VQ=EFD) |
| Cleaned full dataset `BTS_2025_Cleaned.csv.gz` (Step 2 output) | about 448 MB | [Project Google Drive folder](https://drive.google.com/drive/folders/1ZdcRokeqbQSDMOCSfeuEEN8Ci_EAmboZ) |
| Dashboard summary data (`data/` in the dashboard folder) | about 37 MB | This repository |

The raw and cleaned files are not in this repository because they exceed
GitHub's 100 MB file limit. The dashboard does not need them: it reads exact
monthly summaries prepared by `prepare_data.py`, which can rebuild them from the
raw files (see the dashboard README).

**Numbers in this project vs. the official DOT report.** This project counts
flights by the airline that operated them (BTS reporting-carrier file):
7,001,619 flights, 22.31% of completed arrivals 15+ minutes late, 102,876
cancelled. The US DOT Air Travel Consumer Report counts by the airline that sold
the ticket (marketing carrier), so it reports a larger total (about 7.74 million
flights in 2025) and slightly different rates. Both are correct for their own
definition.

## Run the dashboard locally

Requires **Python 3.13**.

```bash
cd 04_Streamlit_Dashboard/FlightDelay_Streamlit_2025
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Then open the local address shown in the terminal (usually http://localhost:8501).

## Automatic check

Every push runs [`.github/workflows/dashboard-check.yml`](.github/workflows/dashboard-check.yml),
which installs the exact package versions and loads all five dashboard pages on
the real 2025 data. A red badge at the top means a page failed to load.

## Deploying on Streamlit Community Cloud

1. Sign in at https://share.streamlit.io with this GitHub account.
2. Create app → repository `jahanvi15/US-Flight--Delay`, branch `main`,
   main file `04_Streamlit_Dashboard/FlightDelay_Streamlit_2025/streamlit_app.py`.
3. Under Advanced settings choose **Python 3.13**, then Deploy.

With all 12 months selected the app uses roughly 0.6–1 GB of memory.

## Sources

- US Bureau of Transportation Statistics. Reporting Carrier On-Time Performance (1987–present). TranStats.
- US Department of Transportation (2026). Air Travel Consumer Report, February 2026.
- Full reference list: `05_Project_Documentation/When_Delays_Spread_Project_Proposal.pptx`.

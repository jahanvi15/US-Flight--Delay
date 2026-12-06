# BTS US Flight Delay Analytics — Step 2: Combined & Cleaned (2025)

**Source:** User-uploaded `BTS 2025 Data.zip` containing 12 monthly operating-carrier CSVs.  
**Method:** Chunked Python/pandas processing of the ZIP; original monthly files were **not modified**.  
**Completed dataset:** `BTS_2025_Cleaned.csv.gz` (448.1 MB, gzip-compressed CSV).  
**Fields:** Original 40 column names retained (dates standardized) + 8 derived data-cleaning/analysis columns = **48 columns**.

## 1. Post-cleaning verification

| Check | Result |
|---|---:|
| Monthly files combined | 12 |
| Total rows retained | **7,001,619** |
| Cancelled flights retained | 102,876 |
| Diverted flights retained | 19,258 |
| Eligible completed arrivals with arrival delay | **6,879,484** |
| Arrival delays >= 15 minutes (eligible flights) | **1,534,638** |
| Eligible arrival delay rate | **22.31%** |
| Severe disruptions (cancel, divert, or arrival delay >= 60 minutes) | 684,688 |
| Missing aircraft tail numbers | 12,501 |
| Missing outcome not explained by cancellation/diversion | **1** |
| Invalid flight dates after parsing | **0** |
| Flight-date/month mismatches | 0 |
| Recorded weekday/date mismatches | 0 |
| Invalid scheduled-departure HHMM values | 0 |
| Scheduled time `2400` (mapped to midnight for hour bucket) | 1 |
| Gzip integrity | PASS |

The 15-minute arrival delay rate is computed only over completed, non-diverted flights with a reported arrival delay. It is **not** the same metric as the national 2025 marketing-carrier on-time total quoted in the original proposal.

## 2. Monthly reconciliation

| Month | Scheduled flights | Cancelled | Eligible completed arrivals | Arrival delay rate (15+ min) |
|---|---:|---:|---:|---:|
| 01 | 539,747 | 16,312 | 522,269 | 18.79% |
| 02 | 504,884 | 7,405 | 496,476 | 20.77% |
| 03 | 600,872 | 6,923 | 592,301 | 19.59% |
| 04 | 583,950 | 4,914 | 577,730 | 19.66% |
| 05 | 605,648 | 6,344 | 597,574 | 23.60% |
| 06 | 611,575 | 9,736 | 599,472 | 28.26% |
| 07 | 631,428 | 15,473 | 612,811 | 28.89% |
| 08 | 602,378 | 6,483 | 593,733 | 22.56% |
| 09 | 562,439 | 2,886 | 558,328 | 16.63% |
| 10 | 605,844 | 3,204 | 601,570 | 20.32% |
| 11 | 570,550 | 14,195 | 555,296 | 20.56% |
| 12 | 582,304 | 9,001 | 571,924 | 26.77% |
| **Total** | **7,001,619** | **102,876** | **6,879,484** | **22.31%** |

## 3. What was cleaned

1. **Read and combined:** All 12 input files, with the same 40-column schema, into one compressed dataset. No blanket row deletion; all 7,001,619 rows retained.
2. **Standardized dates:** Parsed two source formats, including `1/6/2025 12:00:00 AM` and the June variation `6/2/2025 0:00`, then standardized `FL_DATE` to ISO `YYYY-MM-DD`. Zero invalid dates remain.
3. **Cleaned text:** Trimmed whitespace, replaced empty text values with missing, standardized uppercase codes for airline, tail number, and airport codes.
4. **Preserved missing values:** Did **not** fill missing `ARR_DELAY` with zero for cancellations/diversions. There is one otherwise-unexplained missing-arrival-delay record, retained as `Missing arrival delay`.
5. **Kept reported cause minutes:** Left `CARRIER_DELAY`, `WEATHER_DELAY`, `NAS_DELAY`, `SECURITY_DELAY`, `LATE_AIRCRAFT_DELAY` unchanged apart from numeric typing. These can be multiple contributors to a flight's delay; blank cause values are not automatically evidence of zero causal contribution.
6. **Added minimal derived fields:** See table below. Novelty-oriented feature engineering will be addressed separately in **Step 4**.

## 4. Eight derived columns

| Column | Definition |
|---|---|
| `DEPARTURE_HOUR` | Hour 0–23 from scheduled local departure HHMM; one `2400` is represented as hour 0 |
| `DEPARTURE_WINDOW` | Six four-hour departure bins |
| `ROUTE` | `ORIGIN → DEST` for a directional nonstop flight |
| `FLIGHT_OUTCOME` | `Completed`, `Cancelled`, `Diverted`, or `Missing arrival delay` |
| `ARRIVAL_ELIGIBLE` | 1 if completed, not diverted, with nonmissing `ARR_DELAY`; otherwise 0 |
| `ARR_DELAYED_15` | 1 if eligible arrival >=15 min late, 0 if otherwise eligible, missing if not eligible |
| `SEVERE_DISRUPTION_60` | 1 if cancelled, diverted, or eligible arrival >=60 min late; missing if outcome unknown |
| `DELAY_RECOVERY_MINUTES` | Departure delay minus arrival delay, only where both exist for eligible arrivals (positive = recovered minutes) |

## 5. File list and use

- **`BTS_2025_Cleaned.csv.gz`**: full cleaned dataset, all 7,001,619 rows. Read with `pd.read_csv('BTS_2025_Cleaned.csv.gz', compression='gzip', chunksize=100_000)` to avoid RAM exhaustion.
- **`BTS_2025_Step2_Combine_and_Clean.ipynb`**: fully reproducible Jupyter notebook. Place alongside the original ZIP and run top to bottom.
- **`BTS_2025_Step2_Cleaning.py`**: equivalent script for command-line use.
- **`BTS_2025_Monthly_Summary.csv`**, **`BTS_2025_Airline_Summary.csv`**: quick aggregate inputs for early dashboard charts.
- **`BTS_2025_Step2_Quality_Summary.json`**: field-level missingness and data checks.
- **`BTS_2025_Cleaned_Preview_300_Rows.csv`**: small, Excel-friendly preview (not the complete data).

## 6. Important limits for later analysis

- Carrier label is `OP_UNIQUE_CARRIER` (operating airline), not necessarily a consumer-facing marketing brand.
- Delay-cause fields are minutes attributed to causes, **not** one exclusive cause per delayed flight; technical problems are not individually identified by this data.
- For domino-effect timelines, `TAIL_NUM` linking requires careful sequencing with airport continuity and time-zone/overnight issues.
- The 1 unknown arrival outcome should not be counted as on time. We retain it and exclude it from arrival-delay rate calculations.

**Step 2 status: Complete.** Next: Step 3 exploratory analysis, to examine airlines, airports, routes, day/time patterns, severity and causes before finalizing novelty features.

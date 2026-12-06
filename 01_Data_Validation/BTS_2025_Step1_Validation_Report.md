# BTS 2025 — Step 1 Dataset Validation

Source: User-provided `BTS 2025 Data.zip` (12 CSV files).

## Summary

- **Flights (rows):** 7,001,619
- **Fields per CSV:** 40 (same exact header/order in every month)
- **Cancelled:** 102,876 (1.47%)
- **Diverted:** 19,258 (0.28%)
- **Completed flights with recorded arrival delays:** 6,879,484
- **Arrivals at least 15 minutes late:** 1,534,638 (22.31% of eligible arrivals)
- **Missing arrival delays:** 122,135 (1.74%)
- **Missing tail numbers:** 12,501 (0.18%)
- **Duplicate candidate flight identifiers within each month:** 0
- **Year/month and flight-date/month inconsistencies:** 0
- **Rows with incorrect number of fields:** 0

## Monthly file counts

| Month | Records | Cancelled | Diverted | Missing tail number |
|---|---:|---:|---:|---:|
| JAN | 539,747 | 16,312 | 1,166 | 2,530 |
| FEB | 504,884 | 7,405 | 1,003 | 804 |
| MAR | 600,872 | 6,923 | 1,648 | 768 |
| APR | 583,950 | 4,914 | 1,306 | 504 |
| MAY | 605,648 | 6,344 | 1,730 | 732 |
| JUNE | 611,575 | 9,736 | 2,367 | 921 |
| JULY | 631,428 | 15,473 | 3,144 | 1,694 |
| AUG | 602,378 | 6,483 | 2,162 | 1,035 |
| SEP | 562,439 | 2,886 | 1,224 | 219 |
| OCT | 605,844 | 3,204 | 1,070 | 293 |
| NOV | 570,550 | 14,195 | 1,059 | 2,148 |
| DEC | 582,304 | 9,001 | 1,379 | 853 |

## Cleaning guidance

1. Parse `FL_DATE` as a date: raw values resemble `1/6/2025 12:00:00 AM`.
2. Keep cancellations and diversions as valid outcome records; do not silently delete them due to missing arrival delays.
3. Report arrival-delay rates only among eligible flights with a recorded arrival delay.
4. Keep original five BTS delay-cause minute columns; missing causes are often expected for flights that are not delayed enough to require cause reporting.
5. Preserve `TAIL_NUM` for aircraft sequence analysis, but exclude missing-tail records only from that specific sequence analysis.
6. Investigate the small discrepancy between missing arrival-delay rows and cancelled/diverted counts before finalizing outcome cleaning.

## All 40 fields

YEAR, MONTH, DAY_OF_WEEK, FL_DATE, OP_UNIQUE_CARRIER, TAIL_NUM, OP_CARRIER_FL_NUM, ORIGIN_AIRPORT_ID, ORIGIN, ORIGIN_CITY_NAME, DEST_AIRPORT_ID, DEST, DEST_CITY_NAME, CRS_DEP_TIME, DEP_TIME, DEP_DELAY, DEP_DELAY_NEW, DEP_DEL15, DEP_TIME_BLK, TAXI_OUT, TAXI_IN, CRS_ARR_TIME, ARR_TIME, ARR_DELAY, ARR_DELAY_NEW, ARR_DEL15, ARR_TIME_BLK, CANCELLED, CANCELLATION_CODE, DIVERTED, CRS_ELAPSED_TIME, ACTUAL_ELAPSED_TIME, AIR_TIME, FLIGHTS, DISTANCE, CARRIER_DELAY, WEATHER_DELAY, NAS_DELAY, SECURITY_DELAY, LATE_AIRCRAFT_DELAY

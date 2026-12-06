# Step 3 — Exploratory Data Analysis (2025 BTS flight records)

## Source and definition
- **7,001,619** scheduled flight records from the 12 uploaded 2025 BTS operating-carrier CSVs.
- Arrival delay rate = eligible completed, non-diverted flights arriving **15+ minutes late** / eligible completed, non-diverted flights with known arrival delay.
- Severe disruption = cancelled, diverted, or completed and arriving **60+ minutes late**; the one unknown outcome is not classified as severe.
- Airline means **operating carrier**, not necessarily the ticket-marketing airline. Group comparisons are descriptive, not causal.

## Verified headline findings
- Eligible arrivals: **6,879,484**; arrivals 15+ minutes late: **1,534,638**, equivalent to **22.31%**.
- Cancelled flights: **102,876** (1.47% of scheduled); diverted: **19,258** (0.28% of scheduled).
- Severe disruptions: **684,688** (9.78% of scheduled; includes cancellations and diversions).
- Highest monthly late-arrival rate: **month 7 (28.89%)**; lowest: **month 9 (16.63%)**.
- Airlines with at least 10,000 scheduled records: lower delay rate **HA (17.28%)**; higher delay rate **F9 (27.91%)**. Compare similar routes and departure times before making passenger recommendations.
- Airports with at least 30,000 departures: delay rates range from **HNL (14.09%)** to **DFW (28.67%)**.
- Across **1,492,443** completed flights departing 15+ minutes late, average scheduled delay recovery was **3.7 minutes** (departure delay minus arrival delay). This is a descriptive mean, not a causal effect.
- Flight records with an unknown arrival outcome: **1**; kept out of eligible-arrival denominator.

## Charts included
1. Monthly arrival-delay rate line chart.
2. Airline delay-rate dot plot.
3. Weekday × scheduled departure-window heatmap.
4. Busiest-origin-airports comparison dot plot.
5. Reported delay-cause **minutes** composition.
6. Arrival-delay severity distribution among completed flights.

## Interpretation and cautions
- Delay cause bars are **shares of reported delay-cause minutes**, not the probability that a flight belongs to one mutually exclusive cause. Flights can have multiple causes; blank fields are not zero.
- Compare routes with adequate flight counts; small cells can create misleading rankings. Raw airline rankings reflect different route mixes.
- Weekday × time charts use **scheduled local departure time**, not actual departure time.
- Flight delays, cancellations and diversions have different denominators. Never include cancelled flights as on-time arrivals.
- This is **EDA**, not novel feature validation. Ranking shifts and domino-effect sequencing should be investigated in the next steps.

## Outputs
- CSV summaries: month, airline, origin, destination, route, departure window/hour, weekday, weekday × window, severity, causes, and causes by airline.
- Six PNG charts and this report.
# Streamlit dashboard redesign — light and consistent (December 2026)

This update changes **presentation and page layout** while retaining the same 2025 BTS prepared datasets and the existing five analytical questions.

## What's improved

- One visual design across all five pages: near-white background, soft blue/teal/coral accents, no heavy dark panels.
- Fixed-height KPI tiles with clear numbers, short labels, and consistent margins.
- Matching chart cards: chart title, explanatory subtitle, white panel and consistent Plotly dimensions.
- Overview, cancellations, and timing pages use balanced two-column chart rows.
- The weekday-by-departure heatmap uses an **extra-light blue–teal** scale and dark legible cell labels.
- Sidebar has grouped filters, a **one-click reset**, and an optional custom month selector instead of showing twelve month chips by default.
- Improved chart hover tips and labels without changing the definition of any rates or counts.
- The airline rank-shift comparison and aircraft drill-down remain in the dashboard.

## If you already downloaded the previous app

**Easiest option:** unzip `Streamlit_Dashboard_Design_Patch.zip`, then copy its `FlightDelay_Streamlit_2025` folder **into the same parent folder as your existing** `FlightDelay_Streamlit_2025` directory, and allow Windows to merge the folders and replace files. The patch contains **code and styling only**. Your original `data/` directory stays in place.

To apply the changes manually, replace:

- `theme.py`
- `streamlit_app.py`
- `.streamlit/config.toml`
- all five files under `pages/`

Do **not** delete your `data/` folder: the dashboard needs its prepared aggregate CSV files.

Start from inside the project directory:

```powershell
python -m streamlit run streamlit_app.py
```

Use a wide laptop/desktop window (ideally 1280px or more) for the side-by-side cards. The UI remains responsive, but smaller screens naturally stack more elements.

## Methodological boundaries

- Full-population dashboard rates use the prepared 2025 BTS aggregation; no new or fabricated metrics were introduced in this design revision.
- Reported cause shares are fractions of **delay-cause minutes**, not mutually exclusive causes of individual flights.
- The arrival deviation boxplot is sampled, and aircraft sequences are illustrative rather than an exhaustive UTC-verified tail-number chain.
- Airline ranking shifts are an engineered project analysis, not claimed to be a globally novel method.

## Testing

- Python modules compiled without syntax errors.
- The prepared dataset contains the columns required by the revised pages.
- Light heatmap and Plotly layout options tested successfully against January 2025 aggregates.
- **A live Streamlit browser session was not available in this environment**; run the application locally and check browser rendering before submission.

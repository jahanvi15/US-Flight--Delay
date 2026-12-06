"""Load every dashboard page on the real 2025 data and fail if any page errors.

Run from the dashboard folder:  python tests/smoke_test.py
GitHub Actions runs this on every push (see .github/workflows/dashboard-check.yml).
"""
from pathlib import Path
import sys

from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parent.parent
PAGES = [
    'pages/01_overview.py',
    'pages/02_cancellations.py',
    'pages/03_delays.py',
    'pages/04_when_where.py',
    'pages/05_domino.py',
]

failed = False
for page in PAGES:
    app = AppTest.from_file(str(APP_DIR / 'streamlit_app.py'), default_timeout=300)
    app.run()
    app.switch_page(page).run()
    errors = [str(e.value) for e in app.exception]
    charts = len(app.get('plotly_chart'))
    if errors or charts == 0:
        failed = True
        print(f'FAIL  {page}: {charts} charts, errors: {errors}')
    else:
        print(f'OK    {page}: {charts} charts')

sys.exit(1 if failed else 0)

"""When Delays Spread: five coordinated, light-theme Streamlit dashboard pages."""
from pathlib import Path
import base64
import streamlit as st
from dataset import lookup
from dashboard_core import WINDOWS, MONTH_NAMES
from theme import install_style

st.set_page_config(page_title='When Delays Spread · Flight analytics',page_icon='✈️',
                   layout='wide',initial_sidebar_state='expanded')
install_style()

# Project logo assets: keep this path relative to the application file.
ASSETS = Path(__file__).resolve().parent / 'assets'


def sidebar_logo():
    """Reuse the existing airplane artwork without creating a new asset."""
    logo_file = ASSETS / 'flight_explorer_icon.png'
    if logo_file.is_file():
        encoded = base64.b64encode(logo_file.read_bytes()).decode('ascii')
        mark = f'<img src="data:image/png;base64,{encoded}" alt="Flight Explorer airplane logo" />'
    else:
        mark = '<span class="fe-logo-fallback" aria-label="Airplane">✈</span>'

    st.markdown(
        f"""<div class="flight-sidebar-header" aria-label="Flight Explorer dashboard branding">
            <span class="fe-header-icon">{mark}</span>
            <span class="fe-header-title">
              <strong>Flight <span>Explorer</span></strong>
              <small>U.S. Flight Delay Analytics</small>
              <em>BTS · 2025</em>
            </span>
        </div>""", unsafe_allow_html=True)




PAGES=[
    st.Page('pages/01_overview.py',title='Overview',icon='🏠',default=True),
    st.Page('pages/02_cancellations.py',title='Cancellations',icon='✖️'),
    st.Page('pages/03_delays.py',title='Delay analysis',icon='📊'),
    st.Page('pages/04_when_where.py',title='Delay Hotspots',icon='🗓️'),
    st.Page('pages/05_domino.py',title='Ripple Effect',icon='🔗'),
]
nav=st.navigation(PAGES,position='top')

opts=lookup()

def reset_filters():
    """Reset sidebar widgets and the applied data filter in a single click.

    Deleting a widget's session-state key may reset the filtered charts while
    leaving the old selection visible in Streamlit's browser controls. Assign
    explicit defaults in the button callback instead, before widgets rerender.
    """
    st.session_state['fl_all_year'] = True
    st.session_state['fl_months'] = [1]   # Default if the month picker is later enabled.
    st.session_state['fl_carriers'] = []
    st.session_state['fl_origin'] = 'All'
    st.session_state['fl_dest'] = 'All'
    st.session_state['fl_windows'] = []
    st.session_state.pop('fl_custom_months', None)  # Legacy month filter key.

    # Keep the data selection consistent with what the controls now display.
    st.session_state['flt'] = {
        'months': tuple(range(1, 13)),
        'airlines': (),
        'origin': 'All',
        'dest': 'All',
        'windows': (),
    }

with st.sidebar:
    sidebar_logo()
    st.markdown('<div class="filter-caption">Time period</div>',unsafe_allow_html=True)
    full_year=st.checkbox('All 12 months',value=True,key='fl_all_year')
    if full_year:
        months=list(range(1,13))
    else:
        months=st.multiselect('Select months',list(range(1,13)),default=[1],
              format_func=lambda m:MONTH_NAMES[m],key='fl_months')
    if not months:
        st.warning('Choose at least one month.');st.stop()
    st.markdown('<div class="filter-caption">Choose flights</div>',unsafe_allow_html=True)
    carriers=st.multiselect('Operating airline',opts['airlines'],default=[],
                            placeholder='All airlines',key='fl_carriers')
    origin=st.selectbox('Origin airport', ['All']+opts['origin'],key='fl_origin')
    dest=st.selectbox('Destination airport', ['All']+opts['dest'],key='fl_dest')
    windows=st.multiselect('Departure time',WINDOWS,default=[],
                           placeholder='All hours',key='fl_windows')
    st.button('↺  Reset filters',on_click=reset_filters,use_container_width=True)
    st.divider()
    with st.expander('How are delays measured?'):
        st.write('**Late arrival:** at least 15 minutes after schedule, among completed, non-diverted flights with arrival delay recorded.')
        st.write('**Severe disruption:** cancelled, diverted, or arrival delayed at least 60 minutes.')

st.session_state['flt']={
  'months':tuple(sorted(months)),
  'airlines':tuple(carriers),
  'origin':origin,
  'dest':dest,
  'windows':tuple(windows)
}
nav.run()

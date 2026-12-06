"""Shared UI tokens, responsive chart cards and accessible light visuals."""
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha1
from html import escape
import streamlit as st
import plotly.graph_objects as go

# Deliberately calm, accessible palette: no navy panels or saturated heatmap fills.
BLUE='#3583C6'
TEAL='#169E9C'
CORAL='#DF846E'
AMBER='#DCAB62'
PURPLE='#8577BB'
INK='#24364F'
MUTED='#687E97'
BG='#F4F9FF'
COLORS=[BLUE,TEAL,CORAL,AMBER,PURPLE,'#69B2CF']
CHART_HEIGHT=325
TALL_CHART=390

# Keep each chart's name available to the shared chart renderer. ContextVar is
# isolated per Streamlit execution context and avoids passing chart titles into
# every one of the five dashboard pages.
_ACTIVE_PANEL_TITLE: ContextVar[str] = ContextVar('active_flight_panel_title', default='Flight visualization')
_ACTIVE_PANEL_TOOLBAR: ContextVar[object] = ContextVar('active_flight_panel_toolbar', default=None)


def install_style():
    st.markdown('''<style>
        :root {color-scheme:light;}
        html, body, [class*="css"] {font-family: "Segoe UI", Inter, system-ui, sans-serif;}
        .stApp, div[data-testid="stAppViewContainer"] { background:#F7FAFD; color:#24364F; }
        /* Match the navigation strip to the WHITE sidebar instead of
           the slightly blue page canvas. Keep selected links light blue. */
        [data-testid="stHeader"], .stAppHeader {
            background: #FFFFFF !important;
            border-bottom: 1px solid #E7ECF3 !important;
            box-shadow: none !important;
        }
        [data-testid="stHeader"] [data-testid="stNavigation"],
        .stAppHeader [data-testid="stNavigation"],
        [data-testid="stHeader"] .rc-overflow,
        .stAppHeader .rc-overflow {
            background: #FFFFFF !important;
        }
        /* Set a deliberate ~20 px gap below the fixed navigation bar.
           This moves the whole hero/card, not its text or the navigation. */
        .block-container {padding-top:2.30rem; padding-bottom:2.2rem; max-width:1450px;}
        [data-testid="stMain"] [data-testid="stElementContainer"]:has(.hero) {
            margin-top: 1.75rem !important;
        }
        @media (max-width: 900px) {
            [data-testid="stMain"] [data-testid="stElementContainer"]:has(.hero) {
                margin-top: 1.50rem !important;
            }
        }
        /* JobAvenir-inspired white sidebar: clean header, welcome section, filters. */
        [data-testid="stSidebar"] {
            background: #FFFFFF !important;
            border-right: 1px solid #E7ECF3 !important;
        }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 0 !important;
        }
        /* Keep Streamlit's own collapse control accessible in upper right. */
        [data-testid="stSidebarHeader"] {
            box-sizing:border-box;
            position:sticky !important;
            top:0 !important;
            z-index:150 !important;
            min-height:0 !important;
            height:0 !important;
            padding:0 !important;
            margin:0 !important;
            overflow:visible !important;
            pointer-events:none;
        }
        [data-testid="stSidebarHeader"] button {
            position:absolute !important;
            top:6px !important;
            right:8px !important;
            z-index:155 !important;
            border-radius:10px !important;
            background:rgba(255,255,255,.93) !important;
            color:#64748B !important;
            pointer-events:auto;
        }
        [data-testid="stSidebarHeader"] button:hover {
            background:#EAF5FE !important;
            color:#2479B8 !important;
        }
        [data-testid="stSidebarUserContent"] {
            box-sizing:border-box;
            padding:0 18px 24px !important;
            margin:0 !important;
        }
        [data-testid="stSidebarUserContent"] > div:first-child {
            padding-top:0 !important;
            margin-top:0 !important;
        }
        /* The brand header is flush to the top, not a separate rounded card.
           The logo has the same WHITE background as the whole sidebar. */
        [data-testid="stSidebarUserContent"] [data-testid="stElementContainer"]:has(.flight-sidebar-header) {
            position:sticky !important;
            top:0 !important;
            z-index:140 !important;
            background:#FFFFFF !important;
            width:calc(100% + 36px) !important;
            max-width:none !important;
            margin:0 0 0 -18px !important;
            padding:0 !important;
            box-sizing:border-box;
            border-bottom:1px solid #E6EAF1;
        }
        [data-testid="stSidebar"] p, [data-testid="stSidebar"] label{color:#39536D;}
        [data-testid="stSidebar"] div[data-testid="stWidgetLabel"] p {font-size:.83rem;font-weight:650;}
        [data-testid="stNavigation"] {background:#FFFFFF !important;}
        /* Center the five native top-navigation links in the available
           dashboard header; leave Streamlit's Deploy/settings controls alone.
           .rc-overflow is the native top-navigation link strip. */
        @media (min-width: 1050px) {
            .stAppHeader [data-testid="stNavigation"],
            [data-testid="stHeader"] [data-testid="stNavigation"] {
                display: flex !important;
                flex: 1 1 auto !important;
                min-width: 0 !important;
                justify-content: center !important;
                align-items: center !important;
            }
            .stAppHeader .rc-overflow,
            [data-testid="stHeader"] .rc-overflow {
                display: flex !important;
                flex: 1 1 auto !important;
                justify-content: center !important;
                align-items: center !important;
                min-width: 0 !important;
                margin-inline: auto !important;
            }
        }
        /* Smaller browser windows use Streamlit's normal overflow behaviour,
           rather than clipping navigation labels or covering Deploy. */
        [data-testid="stPageLink-NavLink"]{border-radius:10px;}
        [data-testid="stVerticalBlockBorderWrapper"] > div {border-radius:16px!important;}
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.panel-title) {
            background:white; border:1px solid #E1EAF2!important;
            border-radius:16px!important;
            box-shadow:0 5px 20px rgba(28,55,93,.035);
        }
        .stPlotlyChart{margin-top:-8px;}
        /* Light, unobtrusive full-screen-style button on every chart panel. */
        div[class*="st-key-flchart_expand_"] button {
            width:36px !important;
            min-width:36px !important;
            height:30px !important;
            min-height:30px !important;
            padding:0 !important;
            border:1px solid #DCE9F3 !important;
            border-radius:8px !important;
            color:#497DAA !important;
            background:#F1F7FC !important;
            font-size:20px !important;
            line-height:1 !important;
            box-shadow:none !important;
            transition:background .16s ease,border-color .16s ease;
        }
        div[class*="st-key-flchart_expand_"] button:hover {
            color:#1F5E9B !important;
            border-color:#9ECBE6 !important;
            background:#DDEFFD !important;
        }
        div[class*="st-key-flchart_expand_"] button:focus-visible {
            outline:2px solid #4786BA !important;
            outline-offset:2px !important;
        }
        /* Compact hero: tightly group the eyebrow, heading, and description.
           Use custom typography classes rather than Streamlit's large h1/p
           default padding, which created excessive vertical whitespace. */
        .hero {
            display:flex;
            flex-direction:column;
            gap:15px;
            background:linear-gradient(120deg,#E6F2FC 0%,#F5FAFD 56%,#EAF7F5 100%);
            border:1px solid #DFEAF3;
            border-radius:19px;
            padding:20px 26px 21px;
            margin:0 0 18px;
            box-sizing:border-box;
        }
        .hero-top {
            display:flex;
            align-items:center;
            justify-content:space-between;
            gap:12px;
            flex-wrap:wrap;
            min-height:28px;
        }
        .hero-eyebrow {
            font-size:11px;
            color:#437BAB;
            font-weight:800;
            letter-spacing:.12em;
            text-transform:uppercase;
            line-height:1.35;
        }
        .hero-pill {
            display:inline-flex;
            align-items:center;
            color:#366F89;
            font-size:11px;
            font-weight:700;
            background:#FFFFFFB8;
            border:1px solid #D4E4EE;
            padding:5px 11px;
            border-radius:999px;
            white-space:nowrap;
        }
        .hero-copy {
            display:flex;
            flex-direction:column;
            gap:9px;
            min-width:0;
        }
        .hero-heading {
            font-size:clamp(25px,2.75vw,34px);
            line-height:1.17;
            letter-spacing:-.025em;
            color:#1F3E5E;
            font-weight:780;
            margin:0 !important;
            padding:0 !important;
        }
        .hero-description {
            font-size:14px;
            color:#647B92;
            line-height:1.5;
            max-width:950px;
            margin:0 !important;
            padding:0 !important;
        }
        @media (max-width:650px) {
            .hero {padding:18px 18px 20px;gap:13px;}
            .hero-heading {font-size:26px;}
            .hero-top {gap:8px;}
        }
        .kpi{min-height:139px; height:139px; border:1px solid #E0EAF2;border-radius:15px;
             background:#FFFFFF;padding:16px 18px;box-shadow:0 5px 15px rgba(24,57,98,.035);
             display:flex;flex-direction:column;justify-content:flex-start;overflow:hidden;}
        .kpi-accent{width:33px;height:4px;border-radius:99px;margin-bottom:10px;flex:0 0 auto;}
        .kpi-label{font-size:12px;font-weight:700;color:#6E8095;min-height:17px;line-height:1.2;}
        .kpi-value{font-size:clamp(19px,2.2vw,29px);font-weight:800;line-height:1.18;
                   color:#244261;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:9px 0 6px;}
        .kpi-foot{font-size:11px;color:#7A8CA2;line-height:1.3;max-height:30px;overflow:hidden;}
        /* The title, subtitle and expand button share ONE compact header row.
           Fixed minimum header height aligns neighboring plots even when one
           description wraps to a second line. No empty toolbar row below. */
        .panel-heading {min-height:72px;display:flex;flex-direction:column;
                        justify-content:center;box-sizing:border-box;padding:2px 0 4px;}
        .panel-title{font-size:17px;font-weight:780;color:#254261;letter-spacing:-.015em;
                     line-height:1.25;margin:0 0 6px !important;padding:0 !important;}
        .panel-desc{font-size:12px;color:#72849B;line-height:1.45;
                    min-height:0;margin:0 !important;padding:0 !important;}
        @media (max-width:760px) {.panel-heading{min-height:0;padding:2px 0 6px;}}
        .sectiontitle{font-size:19px;font-weight:780;color:#294665;margin:17px 0 4px;}
        .sectiondesc{font-size:12px;color:#72849B;margin:0 0 12px;line-height:1.5;}
        .small-note{font-size:11px;color:#76889E;line-height:1.45;}
        /* Balanced brand header. Reserve the upper corner for the native
           sidebar collapse control instead of allowing it to cover the title. */
        [data-testid="stSidebar"] .flight-sidebar-header {
            box-sizing: border-box;
            display: grid;
            grid-template-columns: 76px minmax(0, 1fr);
            align-items: center;
            gap: 11px;
            width: 100%;
            min-height: 130px;
            margin: 0 !important;
            padding: 34px 43px 13px 4px;
            border: 0;
            background: #FFFFFF;
            color: #213A59;
            transition: background-color .2s ease;
        }
        [data-testid="stSidebar"] .fe-header-icon {
            width: 76px;
            height: 76px;
            min-width: 0;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        [data-testid="stSidebar"] .fe-header-icon img {
            width: 100%;
            height: 100%;
            display: block;
            object-fit: contain;
            mix-blend-mode: multiply;
        }
        [data-testid="stSidebar"] .fe-logo-fallback {
            font-size: 38px;
            color: #359FD7;
        }
        [data-testid="stSidebar"] .fe-header-title {
            min-width: 0;
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            justify-content: center;
        }
        [data-testid="stSidebar"] .fe-header-title strong {
            font-size: 18px;
            font-weight: 800;
            color: #244262;
            line-height: 1.18;
            letter-spacing: -.025em;
            white-space: nowrap;
        }
        [data-testid="stSidebar"] .fe-header-title strong span {
            color: #4389C0;
            transition: color .2s ease;
        }
        [data-testid="stSidebar"] .fe-header-title small {
            color: #697F96;
            font-size: 10.5px;
            line-height: 1.3;
            font-weight: 600;
            margin-top: 6px;
            white-space: normal;
        }
        [data-testid="stSidebar"] .fe-header-title em {
            color: #33968E;
            font-size: 10.5px;
            font-style: normal;
            font-weight: 800;
            margin-top: 5px;
            letter-spacing: .04em;
        }
        @media (hover:hover) and (pointer:fine) {
            [data-testid="stSidebar"] .flight-sidebar-header:hover {
                background: #EFF8FF;
            }
            [data-testid="stSidebar"] .flight-sidebar-header:hover .fe-header-title strong span {
                color: #0D75B2;
            }
        }
        @media (max-width: 460px) {
            [data-testid="stSidebar"] .flight-sidebar-header {
                grid-template-columns: 59px minmax(0, 1fr);
                min-height: 116px;
                gap: 8px;
                padding: 33px 40px 10px 3px;
            }
            [data-testid="stSidebar"] .fe-header-icon {
                width: 59px;
                height: 59px;
            }
            [data-testid="stSidebar"] .fe-header-title strong {font-size: 15.5px;}
            [data-testid="stSidebar"] .fe-header-title small,
            [data-testid="stSidebar"] .fe-header-title em {font-size: 10px;}
        }
        @media (prefers-reduced-motion:reduce) {
            [data-testid="stSidebar"] .flight-sidebar-header,
            [data-testid="stSidebar"] .fe-header-title strong span {transition:none;}
        }
        [data-testid="stSidebar"] .filter-caption {
            color:#8892A4;
            font-size:11px;
            font-weight:800;
            text-transform:uppercase;
            letter-spacing:.12em;
            margin:18px 0 9px;
        }
        @media (max-width:460px) {
            [data-testid="stSidebar"] .flight-sidebar-header {min-height:94px;padding:9px 41px 9px 12px;gap:8px;}
            [data-testid="stSidebar"] .fe-header-icon {width:66px;height:66px;flex-basis:66px;}
            [data-testid="stSidebar"] .fe-header-title strong {font-size:16px;}
            [data-testid="stSidebar"] .fe-header-title small,
            [data-testid="stSidebar"] .fe-header-title em {font-size:10px;}
        }
        @media (prefers-reduced-motion:reduce) {
            [data-testid="stSidebar"] .flight-sidebar-header,
            [data-testid="stSidebar"] .fe-header-title strong span {transition:none;}
        }
        /* Fit the full subtitle on a single line without cropping it.
           The collapse button sits above this brand row, so the right-side
           reserve can be smaller while the subtitle remains legible. */
        [data-testid="stSidebar"] .flight-sidebar-header {
            grid-template-columns: 70px minmax(0, 1fr);
            gap: 9px;
            padding-right: 10px;
        }
        [data-testid="stSidebar"] .fe-header-icon {
            width: 70px;
            height: 70px;
        }
        [data-testid="stSidebar"] .fe-header-title small {
            display: block;
            white-space: nowrap;
            font-size: 10px;
            letter-spacing: -0.08px;
        }
        .filter-caption{font-size:11px;color:#8892A4;font-weight:800;letter-spacing:.12em;
                        text-transform:uppercase;margin:8px 0 7px;}
        .thin-banner{border:1px solid #DDE9F0;background:#FFFFFF;border-radius:12px;
                     padding:10px 14px;font-size:12px;color:#617B94;margin-bottom:16px;}
        /* Data tables: gently framed, matching the dashboard's light palette. */
        [data-testid="stDataFrame"] {
            border: 1px solid #DBE7F2 !important;
            border-radius: 12px !important;
            overflow: hidden;
            background: #FFFFFF;
        }
        [data-testid="stSidebar"] .stButton button{border-radius:9px;}
        button[data-baseweb="tab"]{font-weight:650;}
        hr{border-color:#E4ECF3!important;}
        #MainMenu, footer {visibility:hidden;}
        @media (max-width: 1100px) {.kpi{height:148px;min-height:148px;padding:13px;}.kpi-value{font-size:22px;}}

        /* --------------------------------------------------------------------
           Flight Explorer - approved pale sky-blue theme (December 2026).
           Presentation-only overrides: flight data and computations unchanged.
           Keeps the sidebar LIGHT rather than strongly saturated blue.
           -------------------------------------------------------------------- */
        :root {
            --flight-blue: #1679D2;
            --flight-ink: #19395D;
            --flight-sky: #E7F4FF;
            --flight-line: #CDDEF2;
            --flight-surface: #FFFFFF;
        }
        .stApp, div[data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background: #F4F9FF !important;
            color: var(--flight-ink) !important;
        }
        /* White navigation bar, bold blue pill only on the selected page. */
        [data-testid="stHeader"], .stAppHeader,
        [data-testid="stNavigation"], .stAppHeader .rc-overflow {
            background: #FFFFFF !important;
            border-bottom-color: #E5EFFB !important;
        }
        [data-testid="stHeader"], .stAppHeader {
            box-shadow: 0 5px 18px rgba(44,102,165,.075) !important;
        }
        [data-testid="stNavigation"] a,
        [data-testid="stPageLink-NavLink"] {
            border-radius: 11px !important;
            transition: background .17s ease, color .17s ease,
                        box-shadow .17s ease, transform .17s ease;
        }
        [data-testid="stNavigation"] a:hover,
        [data-testid="stPageLink-NavLink"]:hover {
            background: #EAF4FF !important;
            color: #095CA8 !important;
        }
        [data-testid="stNavigation"] a[aria-current="page"],
        [data-testid="stNavigation"] a[data-active="true"],
        [data-testid="stNavigation"] [aria-selected="true"],
        [data-testid="stPageLink-NavLink"][aria-current="page"],
        [data-testid="stPageLink-NavLink"][data-active="true"] {
            background: linear-gradient(100deg,#0875D9,#005FC3) !important;
            color: #FFFFFF !important;
            box-shadow: 0 5px 14px rgba(17,113,211,.17) !important;
        }
        [data-testid="stNavigation"] a[aria-current="page"] *,
        [data-testid="stNavigation"] a[data-active="true"] *,
        [data-testid="stNavigation"] [aria-selected="true"] *,
        [data-testid="stPageLink-NavLink"][aria-current="page"] *,
        [data-testid="stPageLink-NavLink"][data-active="true"] * {
            color:#FFFFFF !important;
        }
        /* Very light, slightly dimensional BLUE sidebar with transparent waves. */
        [data-testid="stSidebar"] {
            background-image: url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAzOTAgMTM1IiBwcmVzZXJ2ZUFzcGVjdFJhdGlvPSJub25lIj4KPHBhdGggZD0iTTAgNjBDODAgMjAgMTE4IDEwOSAyMDAgNjljODAtMzUgMTE4LTExIDE5MC0yOXY5NUgwWiIgZmlsbD0iI0FFREZGQiIgb3BhY2l0eT0iLjY1Ii8+CjxwYXRoIGQ9Ik0wIDk3Yzc4LTM2IDExMi03IDE3NC0xMyA4OS00IDEyNS0zNCAyMTYtMTd2NjhIMFoiIGZpbGw9IiM4NkNBRjQiIG9wYWNpdHk9Ii40MyIvPgo8L3N2Zz4="),
                linear-gradient(155deg,#F2F9FF 0%,#E7F3FF 48%,#D8ECFF 100%) !important;
            background-color:#EAF5FF !important;
            background-position:center bottom,center center !important;
            background-size:100% 130px,cover !important;
            background-repeat:no-repeat,no-repeat !important;
            border-right:1px solid #C9E0F5 !important;
        }
        [data-testid="stSidebarUserContent"] [data-testid="stElementContainer"]:has(.flight-sidebar-header) {
            background: linear-gradient(155deg,#F2F9FF 0%,#EAF6FF 100%) !important;
            border-bottom: 1px solid #D3E7F9 !important;
        }
        [data-testid="stSidebar"] .flight-sidebar-header {
            background: transparent !important;
        }
        @media (hover:hover) and (pointer:fine) {
            [data-testid="stSidebar"] .flight-sidebar-header:hover {
                background: #DCEFFE !important;
            }
        }
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .fe-header-title strong {
            color: #173B64 !important;
        }
        [data-testid="stSidebar"] .filter-caption,
        .filter-caption {
            color:#2B659C !important;
            letter-spacing:.105em;
        }
        /* Crisp white input fields; blue focus cues. */
        [data-testid="stSidebar"] div[data-baseweb="select"] > div,
        [data-testid="stSidebar"] div[data-baseweb="input"] > div,
        [data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] > div,
        [data-testid="stSidebar"] .stMultiSelect [data-baseweb="select"] > div {
            background: #FFFFFF !important;
            border: 1px solid #C9DFF4 !important;
            border-radius: 10px !important;
            box-shadow: 0 1px 4px rgba(35,98,161,.025) !important;
        }
        [data-testid="stSidebar"] div[data-baseweb="select"] > div:focus-within {
            box-shadow: 0 0 0 2px rgba(20,125,218,.18) !important;
        }
        [data-testid="stSidebar"] input[type="checkbox"] {accent-color:#087CDA;}
        [data-testid="stSidebar"] div[data-testid="stCheckbox"]:hover {
            background: rgba(45,139,223,.065);
            border-radius: 9px;
        }
        /* Reset filters: softer blue gradient with legible dark lettering.
           Limited to sidebar's ordinary st.button; the collapse control is unchanged. */
        [data-testid="stSidebar"] .stButton button:not([data-testid="stSidebarCollapseButton"]),
        [data-testid="stSidebar"] [data-testid="stButton"] > button {
            background: linear-gradient(100deg, #C3E9FF 0%, #8CCBF5 100%) !important;
            color: #163D63 !important;
            border: 1px solid #91C9ED !important;
            border-radius: 11px !important;
            box-shadow: 0 4px 12px rgba(41,117,182,.10) !important;
            font-weight:700 !important;
            transition: background .18s ease, box-shadow .18s ease, transform .18s ease;
        }
        [data-testid="stSidebar"] .stButton button p,
        [data-testid="stSidebar"] [data-testid="stButton"] button p,
        [data-testid="stSidebar"] .stButton button span {
            color: #163D63 !important;
            font-weight: 700 !important;
        }
        [data-testid="stSidebar"] .stButton button:hover {
            background: linear-gradient(100deg, #ADE0FC 0%, #7BC0EF 100%) !important;
            box-shadow: 0 6px 14px rgba(41,117,182,.13) !important;
            transform: translateY(-1px);
        }
        [data-testid="stSidebarHeader"] button,
        [data-testid="stSidebarHeader"] button:hover {
            color: #1765A0 !important;
            border: 0 !important;
            background: #D9EEFF !important;
            box-shadow:none !important;
        }
        /* Bright sky-themed hero without loading a remote illustration. */
        .hero {
            position:relative;
            isolation:isolate;
            overflow:hidden;
            gap:13px;
            background:
                radial-gradient(ellipse at 79% 1%,rgba(255,255,255,.47),transparent 44%),
                linear-gradient(112deg,#EAF5FF 0%,#DCEEFF 56%,#B6DEFF 100%) !important;
            border:1px solid #D1E4F9 !important;
            border-radius:20px;
            padding:23px 27px 24px !important;
            box-shadow:0 8px 22px rgba(42,121,199,.075);
        }
        .hero::after {
            content:"";
            position:absolute;
            right:-5px;
            bottom:-7px;
            width:min(42%,410px);
            height:177px;
            background:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA0ODAgMjAwIiBmaWxsPSJub25lIj4KIDxnIG9wYWNpdHk9Ii42OCIgZmlsbD0iI0ZGRkZGRiI+PHBhdGggZD0iTTAgMTc5YzE0LTI4IDQyLTM5IDY1LTI5IDEzLTMwIDUxLTM5IDc2LTEzIDI5LTIxIDY0LTQgNzUgMTggMjAtMyAzNiA1IDQ1IDI0SDBaIi8+PHBhdGggZD0iTTI2MiAxOThjMTYtMjggNTAtMzggNzItMTggOS0yMyA0Mi0yNyA1OS03IDMxLTIyIDY1LTIgNzIgMjVIMjYyWiIvPjwvZz4KIDxnIHN0cm9rZT0iI0ZGRkZGRiIgc3Ryb2tlLXdpZHRoPSI1IiBzdHJva2UtbGluZWNhcD0icm91bmQiIG9wYWNpdHk9Ii44NSI+PHBhdGggZD0iTTM3IDE3NEMxMjQgMTU1IDIxNiAxMzcgMjk0IDg3Ii8+PHBhdGggZD0iTTY4IDE5M0MxNjIgMTczIDIzOSAxNDggMjk5IDEwNiIvPjwvZz4KIDxnIHRyYW5zZm9ybT0idHJhbnNsYXRlKDM0NyA3Mykgcm90YXRlKC0yMykgc2NhbGUoLjYyKSI+CiAgPHBhdGggZD0iTS0xMTUtOCA0MC0xMCA5My05NyAxMjAtMTAxIDEwMS0xMSAxNzctMTFjMjIgMCAzMSA4IDMxIDE1cy05IDEzLTMxIDEzbC03Ny0yIDIwIDg4LTI3LTQtNTMtODYtMTU1LTQtMjkgMzYtMTggMSAxNC00Ni0xNC00MyAxOCAxIDI5IDM1WiIgZmlsbD0iIzE3NkRBRiIvPgogIDxwYXRoIGQ9Ik00MC0xMCA5My05NyAxMjAtMTAxIDEwMS0xMSAxNzctMTEiIGZpbGw9IiM1NkI4RTkiIG9wYWNpdHk9Ii45NSIvPgogPC9nPgo8L3N2Zz4=") center bottom / contain no-repeat;
            opacity:.57;
            pointer-events:none;
            z-index:0;
        }
        .hero-top, .hero-copy {position:relative;z-index:1;}
        .hero-copy {
            gap:8px;
            padding-left:19px;
            border-left:4px solid #15B5ED;
        }
        .hero-eyebrow {color:#176BAF;font-weight:850;}
        .hero-heading {color:#14386E;font-size:clamp(26px,2.7vw,35px);}
        .hero-description {color:#2F587E;max-width:calc(100% - 145px);line-height:1.5;}
        .hero-pill {
            background:rgba(255,255,255,.93);
            color:#0B659F;
            border-color:#D6E9F8;
            box-shadow:0 2px 7px rgba(28,101,178,.04);
        }
        /* Consistent white visualization cards with subtle blue outline/shadow. */
        div[data-testid="stVerticalBlockBorderWrapper"]:has(.panel-title) {
            background: #FFFFFF !important;
            border: 1px solid #D1E3F8 !important;
            border-radius: 19px !important;
            box-shadow: 0 9px 22px rgba(29,101,178,.082) !important;
            transition: box-shadow .16s ease, border-color .16s ease;
        }
        @media (hover:hover) and (pointer:fine) {
            div[data-testid="stVerticalBlockBorderWrapper"]:has(.panel-title):hover {
                box-shadow: 0 12px 28px rgba(29,101,178,.115) !important;
                border-color: #B5D5F7 !important;
            }
        }
        .panel-title,.sectiontitle {color:#153F73 !important;}
        .panel-desc,.sectiondesc {color:#466788 !important;}
        .kpi {
            border-color:#D2E4F7 !important;
            border-radius:18px !important;
            box-shadow:0 8px 20px rgba(29,101,178,.07) !important;
        }
        .kpi-accent {width:39px;background:#2E85D0;}
        .kpi-value {color:#183F73;}
        div[class*="st-key-flchart_expand_"] button {
            background:#F5FAFF !important;
            border-color:#CDE4FA !important;
            color:#166AAE !important;
        }
        div[class*="st-key-flchart_expand_"] button:hover {
            background:#E4F3FF !important;
            border-color:#83BCE8 !important;
        }
        /* Preserve comfortable spacing below navigation and do not reintroduce
           the large overlapping header/card issue from earlier iterations. */
        [data-testid="stMain"] [data-testid="stElementContainer"]:has(.hero) {
            margin-top:1.45rem !important;
        }
        /* Keep mobile / narrower browsers readable and unclipped. */
        @media (max-width:1050px) {
            .hero::after {opacity:.27;width:36%;}
            .hero-description {max-width:100%;}
        }
        @media (max-width:650px) {
            .hero {padding:18px 18px 20px !important;}
            .hero-copy {padding-left:12px;}
            .hero::after {display:none;}
        }
        @media (prefers-reduced-motion:reduce) {
            [data-testid="stNavigation"] a,
            div[data-testid="stVerticalBlockBorderWrapper"]:has(.panel-title),
            [data-testid="stSidebar"] .stButton button {transition:none !important;}
        }
    </style>''',unsafe_allow_html=True)


def hero(title, subtitle, eyebrow='BTS 2025 · US domestic flights', badge='2025 historical data'):
    st.markdown(f'''<div class="hero">
      <div class="hero-top">
        <div class="hero-eyebrow">{escape(str(eyebrow))}</div>
        <div class="hero-pill">✈ &nbsp;{escape(str(badge))}</div>
      </div>
      <div class="hero-copy">
        <div class="hero-heading" role="heading" aria-level="1">{escape(str(title))}</div>
        <div class="hero-description">{escape(str(subtitle))}</div>
      </div>
    </div>''',unsafe_allow_html=True)


def kpis(items):
    cols=st.columns(len(items),gap='small')
    for col,(label,val,foot,color) in zip(cols,items):
        with col:
            st.markdown(f'''<div class="kpi"><div class="kpi-accent" style="background:{color}"></div>
               <div class="kpi-label">{escape(str(label))}</div>
               <div class="kpi-value" title="{escape(str(val))}">{escape(str(val))}</div>
               <div class="kpi-foot">{escape(str(foot))}</div></div>''',unsafe_allow_html=True)


@contextmanager
def panel(title, desc='', *, badge=None):
    """Compact chart card: the expand action sits beside its heading.

    A placeholder is created in the heading now, then populated by show_chart
    once the Plotly figure is ready. This avoids a tall, mostly empty button
    row BETWEEN the description and plot on every dashboard page.
    """
    with st.container(border=True):
        head = escape(str(title))
        if badge:
            head += (f' <span style="font-size:10px;font-weight:700;'
                     f'color:#548C91;margin-left:5px">{escape(str(badge))}</span>')
        heading_col, action_col = st.columns([12, 1], gap='small', vertical_alignment='center')
        with heading_col:
            st.markdown(
                f'<div class="panel-heading">'
                f'<div class="panel-title">{head}</div>'
                f'<div class="panel-desc">{escape(str(desc)) if desc else "&nbsp;"}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with action_col:
            expand_placeholder = st.empty()
        title_token = _ACTIVE_PANEL_TITLE.set(str(title))
        toolbar_token = _ACTIVE_PANEL_TOOLBAR.set(expand_placeholder)
        try:
            yield
        finally:
            _ACTIVE_PANEL_TOOLBAR.reset(toolbar_token)
            _ACTIVE_PANEL_TITLE.reset(title_token)


def section(title,desc=None):
    st.markdown(f'<div class="sectiontitle">{escape(str(title))}</div>',unsafe_allow_html=True)
    if desc: st.markdown(f'<div class="sectiondesc">{escape(str(desc))}</div>',unsafe_allow_html=True)


def clean_plot(fig:go.Figure, *, height=CHART_HEIGHT, percent=False):
    fig.update_layout(
        template='plotly_white',height=height,
        margin=dict(l=8,r=10,t=14,b=22),
        paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',
        font=dict(color=INK,size=11,family='Segoe UI, Arial, sans-serif'),
        colorway=COLORS,
        legend=dict(orientation='h',yanchor='bottom',y=1.02,xanchor='left',x=0,font=dict(size=10)),
        hoverlabel=dict(bgcolor='#FFFFFF',font_size=12,font_color=INK),
        hovermode='closest',
    )
    fig.update_xaxes(showgrid=False,zeroline=False,linecolor='#DAE5ED',tickfont=dict(size=10))
    fig.update_yaxes(gridcolor='#EDF2F7',zeroline=False,linecolor='#DAE5ED',tickfont=dict(size=10))
    if percent: fig.update_yaxes(ticksuffix='%')
    return fig


@st.dialog('Expanded visualization', width='large')
def _expanded_chart(fig: go.Figure, title: str):
    """Open a large interactive version of the chart without changing filters."""
    st.markdown(f'### {escape(title)}', unsafe_allow_html=True)
    expanded = go.Figure(fig)  # Don't change the chart on the underlying page.
    expanded.update_layout(
        autosize=True,
        height=640,
        margin=dict(l=42, r=36, t=30, b=52),
        font=dict(color=INK, size=13, family='Segoe UI, Arial, sans-serif'),
    )
    expanded.update_xaxes(tickfont=dict(size=12))
    expanded.update_yaxes(tickfont=dict(size=12))
    st.plotly_chart(
        expanded,
        theme=None,
        use_container_width=True,
        config={
            'responsive': True,
            'displayModeBar': True,
            'displaylogo': False,
            'toImageButtonOptions': {'format': 'png', 'scale': 2},
        },
    )
    st.caption('Use the Plotly toolbar to zoom, pan, reset the axes, or save an image. Close this window to return to the dashboard.')


def show_chart(fig):
    """Render the chart directly below its heading, with no blank button row.

    The expand button is drawn in panel()'s top-right header placeholder,
    preserving the existing modal, export, zoom and pan interactions.
    """
    title = _ACTIVE_PANEL_TITLE.get()
    identifier = sha1(title.encode('utf-8')).hexdigest()[:14]
    toolbar = _ACTIVE_PANEL_TOOLBAR.get()

    def expand_button():
        return st.button(
            '⛶', key=f'flchart_expand_{identifier}',
            help=f'Expand: {title}', type='tertiary',
            use_container_width=True,
        )

    if toolbar is not None:
        with toolbar:
            expand_requested = expand_button()
    else:
        # Fallback if a future chart is rendered outside a panel.
        _, actions = st.columns([12, 1], gap='small')
        with actions:
            expand_requested = expand_button()

    if expand_requested:
        _expanded_chart(fig, title)

    st.plotly_chart(
        fig, theme=None, use_container_width=True,
        config={'displayModeBar': False, 'responsive': True},
    )


def no_data(note='No flights match these filters. Try broadening the month, airline, airport or departure window selection.'):
    st.info(note)


def light_blue_table(data):
    """Alternating white and pale-blue rows for any st.dataframe table.

    This returns a Pandas Styler, not an HTML table: native Streamlit
    sorting, scrolling, copy/export and column_config remain available.
    Header colors are set globally by .streamlit/config.toml instead.
    """
    import pandas as pd

    if not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)

    def _stripe_rows(df):
        return pd.DataFrame(
            [(["background-color: #FFFFFF; color: #24364F"] * len(df.columns)
              if i % 2 == 0 else
              ["background-color: #EDF6FE; color: #24364F"] * len(df.columns))
             for i in range(len(df))],
            index=df.index,
            columns=df.columns,
        )

    return data.style.apply(_stripe_rows, axis=None)

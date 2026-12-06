"""Streamlit caching and joins for compact exact aggregates of the BTS records."""
from pathlib import Path
import json
import pandas as pd
import streamlit as st
from dashboard_core import apply_filters, WINDOWS
BASE=Path(__file__).resolve().parent/'data'

@st.cache_data(show_spinner=False)
def lookup():
    p=BASE/'lookup.json'
    if p.exists(): return json.loads(p.read_text())
    # Compatible with re-prepared projects.
    opts={'airlines':set(),'origin':set(),'dest':set()}
    for i in range(1,13):
        d=pd.read_csv(BASE/'cube_parts'/f'cube_{i:02d}.csv.gz',
                 usecols=['OP_UNIQUE_CARRIER','ORIGIN','DEST'])
        opts['airlines'].update(d.OP_UNIQUE_CARRIER.dropna().unique())
        opts['origin'].update(d.ORIGIN.dropna().unique())
        opts['dest'].update(d.DEST.dropna().unique())
    return {k:sorted(v) for k,v in opts.items()}

TEXT_KEYS=['OP_UNIQUE_CARRIER','ORIGIN','DEST','DEPARTURE_WINDOW']


def one_month(month):
    # Read the text keys as categories straight away: stored as plain text they
    # take several times more memory than the numbers themselves.
    d=pd.read_csv(BASE/'cube_parts'/f'cube_{int(month):02d}.csv.gz',
                  dtype={c:'category' for c in TEXT_KEYS})
    # Give every month the same category list so the months join without
    # falling back to plain text.
    opts=lookup()
    for c,values in [('OP_UNIQUE_CARRIER',opts['airlines']),
                     ('ORIGIN',sorted(set(opts['origin'])|set(opts['dest']))),
                     ('DEST',sorted(set(opts['origin'])|set(opts['dest']))),
                     ('DEPARTURE_WINDOW',WINDOWS)]:
        d[c]=d[c].cat.set_categories(sorted(set(values)|set(d[c].cat.categories)))
    # The exact aggregated counts fit in compact numeric types; retain 2025 data
    # with much less RAM than the 7-million-row raw dataset.
    for c in d.select_dtypes(include='number').columns:
        if c in ('MONTH','DAY_OF_WEEK'):
            d[c]=d[c].astype('int8')
        elif c in ('sum_arr_delay','sum_pos_arr_delay','sum_dep_delay','recovery_sum') or c.endswith('_delay'):
            d[c]=d[c].astype('float32')
        else:
            d[c]=d[c].astype('int32')
    return d


# cache_resource keeps ONE shared copy in memory for every visitor and rerun.
# (cache_data would hand each rerun its own full copy of ~1.6M rows.) Pages only
# read this frame or filter it into new frames; they never change it in place.
# Months are no longer cached one by one, so the year is not held twice.
@st.cache_resource(show_spinner='Loading selected months…',max_entries=2)
def load_cube(months):
    out=pd.concat([one_month(i) for i in months],ignore_index=True)
    for c in TEXT_KEYS:
        out[c]=out[c].astype('category')
    return out

@st.cache_data(show_spinner=False)
def example_legs(months):
    return pd.concat([pd.read_csv(BASE/'aircraft_parts'/f'aircraft_{m:02d}.csv.gz')
         for m in months],ignore_index=True)

@st.cache_data(show_spinner=False)
def delay_sample(months):
    return pd.concat([pd.read_csv(BASE/'sample_parts'/f'sample_{m:02d}.csv.gz')
         for m in months],ignore_index=True)

def selected_cube():
    x=st.session_state.get('flt',{})
    return apply_filters(load_cube(tuple(x.get('months',range(1,13)))),x.get('airlines'),
                         x.get('origin','All'),x.get('dest','All'),x.get('windows'))

def sample_filter(d):
    x=st.session_state.get('flt',{})
    return apply_filters(d,x.get('airlines'),x.get('origin','All'),
                         x.get('dest','All'),x.get('windows'))

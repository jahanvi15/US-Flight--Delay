"""Pure-pandas analytical helpers for the light 2025 BTS Streamlit dashboard."""
from __future__ import annotations
import pandas as pd
import numpy as np

MONTH_NAMES={i:m for i,m in enumerate(['January','February','March','April','May','June',
 'July','August','September','October','November','December'],1)}
DAY_NAMES={i:d for i,d in enumerate(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],1)}
WINDOWS=['00:00–03:59','04:00–07:59','08:00–11:59','12:00–15:59','16:00–19:59','20:00–23:59']
CAUSE={'carrier_delay':'Carrier','weather_delay':'Extreme weather',
       'nas_delay':'NAS / airspace','security_delay':'Security',
       'late_aircraft_delay':'Late aircraft'}
COUNT_COLS=['flights','eligible','late15','late60','cancelled','diverted','severe60']

def safe_div(a,b):
    return float(a)/float(b) if b else 0.0

def with_rates(d):
    d = d.copy()
    d['delay_pct'] = np.where(d.eligible.gt(0),100*d.late15/d.eligible,np.nan)
    d['cancel_pct'] = np.where(d.flights.gt(0),100*d.cancelled/d.flights,np.nan)
    d['severe_pct'] = np.where(d.flights.gt(0),100*d.severe60/d.flights,np.nan)
    d['mean_arr_delay'] = np.where(d.eligible.gt(0),d.sum_arr_delay/d.eligible,np.nan)
    return d

def grouped(df,keys):
    if isinstance(keys,str): keys=[keys]
    if df.empty:
        return pd.DataFrame(columns=keys + ['flights','eligible','late15','cancelled','diverted','severe60',
                    'sum_arr_delay','sum_pos_arr_delay','recovery_sum','recovery_count','delay_under15',
                    'delay_15_59','delay_60_119','delay_120_239','delay_240plus']+list(CAUSE.values()))
    numeric=list(df.select_dtypes('number').columns)
    cols=[x for x in numeric if x not in keys and x not in ['MONTH','DAY_OF_WEEK']]
    # Defensive: column names are unique; don't include accidentally grouped keys.
    return with_rates(df.groupby(keys,dropna=False,observed=True,sort=False)[cols].sum().reset_index())

def totals(df):
    result={k:float(df[k].sum()) for k in COUNT_COLS}
    for col in ['sum_arr_delay','recovery_sum','recovery_count','dep_delay_count','sum_dep_delay']:
        result[col]=float(df[col].sum()) if col in df.columns else 0.0
    result['delay_pct']=100*safe_div(result['late15'],result['eligible'])
    result['cancel_pct']=100*safe_div(result['cancelled'],result['flights'])
    result['severe_pct']=100*safe_div(result['severe60'],result['flights'])
    result['mean_arr_delay']=safe_div(result['sum_arr_delay'],result['eligible'])
    return result

def apply_filters(df,carriers=None,origin='All',dest='All',windows=None):
    out=df
    if carriers: out=out[out.OP_UNIQUE_CARRIER.isin(carriers)]
    if origin != 'All': out=out[out.ORIGIN.eq(origin)]
    if dest != 'All': out=out[out.DEST.eq(dest)]
    if windows: out=out[out.DEPARTURE_WINDOW.isin(windows)]
    return out

def airline_ranking_shift(cube, origin, dest, window, minimum=30):
    """Compare *the same set of airlines* nationally and on a route + window.

    Only airlines with >= minimum eligible arrivals in the selected route-time
    cell are compared. Both ranks are within this same candidate set to avoid
    misleading shifts caused solely by changing the set of ranked airlines.
    """
    subset=cube[cube.ORIGIN.eq(origin) & cube.DEST.eq(dest) & cube.DEPARTURE_WINDOW.eq(window)]
    local=grouped(subset,'OP_UNIQUE_CARRIER')
    local=local[local.eligible.ge(minimum)].sort_values('delay_pct')
    if len(local)<2: return local
    candidates=set(local.OP_UNIQUE_CARRIER)
    local=local.copy()
    local['route_time_rank']=local.delay_pct.rank(method='min').astype(int)
    nationwide=grouped(cube[cube.OP_UNIQUE_CARRIER.isin(candidates)],'OP_UNIQUE_CARRIER')
    nationwide=nationwide[['OP_UNIQUE_CARRIER','delay_pct']].rename(columns={'delay_pct':'nationwide_delay_pct'})
    nationwide['nationwide_rank']=nationwide.nationwide_delay_pct.rank(method='min').astype(int)
    local=local.merge(nationwide,on='OP_UNIQUE_CARRIER',how='inner')
    local['rank_shift']=local['route_time_rank']-local['nationwide_rank']
    return local.sort_values('route_time_rank')


def cause_long(df,group='OP_UNIQUE_CARRIER'):
    a=grouped(df,group)
    cols=[k for k in CAUSE.keys() if k in a]
    if not cols or a.empty: return pd.DataFrame(columns=[group,'Cause','Minutes','Share'])
    b=a.melt(id_vars=[group],value_vars=cols,var_name='cause_code',value_name='Minutes')
    b['Cause']=b.cause_code.map(CAUSE)
    b['Share']=100*b.Minutes/np.maximum(b.groupby(group,observed=True).Minutes.transform('sum'),1)
    return b


def flight_time(hhmm):
    try:
        val=int(hhmm)
        if val==2400: return '24:00'
        return f'{val//100:02d}:{val%100:02d}'
    except (TypeError,ValueError,OverflowError): return '—'


def kpi_fmt(n):
    n=int(n)
    if n >= 1_000_000: return f'{n/1e6:,.2f}M'
    if n >= 1000: return f'{n/1000:,.1f}K'
    return f'{n:,}'


def connected_chain(day_legs):
    """Find a longest same-day path of plausible consecutive flights.

    Consecutive legs require DEST of one to match ORIGIN of the next and the
    next local scheduled departure to follow previous local scheduled arrival
    at that SAME airport. Such times are comparable despite differing flight
    origin time zones. This is a candidate sequence, not a verified tail log.
    """
    d=day_legs.reset_index(drop=True).copy()
    if d.empty: return d
    def minutes(x):
        try:
            a=int(x)
            if a==2400: return 1440
            return (a//100)*60 + a%100
        except (TypeError,ValueError): return None
    dep=[minutes(x) for x in d.CRS_DEP_TIME]
    arr=[minutes(x) for x in d.CRS_ARR_TIME]
    nxt={i:[] for i in range(len(d))}
    for i in range(len(d)):
        for j in range(len(d)):
            if i==j or arr[i] is None or dep[j] is None: continue
            gap=dep[j]-arr[i]
            if str(d.iloc[i].DEST)==str(d.iloc[j].ORIGIN) and 0 <= gap <= 720:
                nxt[i].append(j)
    best=[]
    def walk(path):
        nonlocal best
        if len(path)>len(best): best=path[:]
        if len(path)>=len(d): return
        for k in nxt[path[-1]]:
            if k not in path: walk(path+[k])
    for i in range(len(d)):
        walk([i])
    return d.iloc[best].reset_index(drop=True)

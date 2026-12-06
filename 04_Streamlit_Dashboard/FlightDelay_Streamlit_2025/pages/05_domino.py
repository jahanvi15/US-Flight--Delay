"""A cautious exploratory look at aircraft sequences and delay recovery."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dataset import selected_cube,example_legs
from dashboard_core import totals,kpi_fmt,flight_time,connected_chain
from theme import (hero,kpis,panel,section,clean_plot,show_chart,no_data,light_blue_table,
                   BLUE,TEAL,CORAL,AMBER,TALL_CHART)

# Hide only this page's illustrative-sample badge; leave other pages unchanged.
st.markdown('<style>.hero .hero-pill { display: none !important; }</style>',
            unsafe_allow_html=True)
hero('Ripple Effect · Following Flight Delays',
     'Follow an aircraft through its recorded flight legs to see when delays persist and when time is recovered. Compare departure and arrival deviations for each leg. This chain reaction, where a delayed aircraft affects later flights, is also called the Domino Effect.',
     eyebrow='2025 · aircraft delay sequences', badge='')
df=selected_cube()
if df.empty:no_data();st.stop()
t=totals(df)
rec=t['recovery_sum']/t['recovery_count'] if t['recovery_count'] else 0.0
late_aircraft=float(df['late_aircraft_delay'].sum())
all_cause=float(df[['carrier_delay','weather_delay','nas_delay',
                    'security_delay','late_aircraft_delay']].sum().sum())
late_share=100*late_aircraft/all_cause if all_cause else 0.0
kpis([('Average delay recovery',f'{rec:+.1f} min','Flights departing ≥15 min late',TEAL),
      ('Late-aircraft cause share',f'{late_share:.1f}%','Of reported delay-cause minutes',CORAL),
      ('Severe disruptions',kpi_fmt(t['severe60']),'Cancellation, diversion or ≥60 min delay',AMBER)])
st.write('')
section('Follow one aircraft','Select a registration and a day to inspect a candidate chain of real recorded flight legs.')
months=st.session_state['flt']['months']
a=example_legs(months)
carrier_filter=st.session_state['flt']['airlines']
if carrier_filter:a=a[a.OP_UNIQUE_CARRIER.isin(carrier_filter)]
# Keep intermediate legs even if sidebar route/time is restricted: filtering them
# out creates a false impression of a continuous aircraft sequence.
a=a[a.TAIL_NUM.notna()&a.FL_DATE.notna()].copy()
if a.empty:no_data('No example aircraft match the selected airline/month.');st.stop()
a['flight_number']=a.OP_UNIQUE_CARRIER.astype(str)+' '+a.OP_CARRIER_FL_NUM.fillna(0).astype('int64').astype(str)
chains=a.groupby(['TAIL_NUM','FL_DATE'],observed=True).size().reset_index(name='legs')
maxes=chains.groupby('TAIL_NUM').legs.max().sort_values(ascending=False)
tails=maxes.head(70).index.tolist()
if 'N304SY' in maxes.index and 'N304SY' not in tails:tails=['N304SY']+tails
if not tails:no_data();st.stop()
chosen_index=tails.index('N304SY') if 'N304SY' in tails else 0
col_a,col_b=st.columns([.9,1.1],gap='medium')
with col_a:
    tail=st.selectbox('Aircraft registration',tails,index=chosen_index,key='domino_tail')
with col_b:
    candidate=chains[chains.TAIL_NUM.eq(tail)].sort_values(['legs','FL_DATE'],ascending=[False,True])
    day_list=candidate.FL_DATE.tolist()
    idx=day_list.index('2025-01-29') if tail=='N304SY' and '2025-01-29' in day_list else 0
    selected_date=st.selectbox('Flight date',day_list,index=idx,key='domino_date',
        format_func=lambda s:f'{s}  ·  {int(candidate.loc[candidate.FL_DATE.eq(s),"legs"].iloc[0])} recorded legs')
legs=a[a.TAIL_NUM.eq(tail)&a.FL_DATE.eq(selected_date)].copy()
raw_legs=len(legs)
legs=connected_chain(legs)
if len(legs)<raw_legs:
    st.caption(f'{len(legs)} route-linked legs identified from {raw_legs} recorded flight rows; unlinked legs omitted.')
legs['Leg']=range(1,len(legs)+1)
legs['Route']=legs.ORIGIN.astype(str)+' → '+legs.DEST.astype(str)
legs['Departure (local)']=legs.CRS_DEP_TIME.map(flight_time)
legs['Arrival (local)']=legs.CRS_ARR_TIME.map(flight_time)
legs['Flight']=legs.flight_number

with panel(f'{tail} · {selected_date} · flight sequence',
           'Departure and arrival deviations relative to schedule. Points indicate individual candidate flight legs.'):
    if len(legs)<2:st.info('Only one matched leg appears for this aircraft and date.')
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=legs.Leg,y=legs.DEP_DELAY,mode='lines+markers',
       name='Departure delay',marker=dict(color=BLUE,size=9),line=dict(color=BLUE,width=2.7),
       text=legs.Route,hovertemplate='Leg %{x} · %{text}<br>Departure: %{y:.0f} min<extra></extra>'))
    fig.add_trace(go.Scatter(x=legs.Leg,y=legs.ARR_DELAY,mode='lines+markers',
       name='Arrival delay',marker=dict(color=CORAL,size=9),line=dict(color=CORAL,width=2.7),
       text=legs.Route,hovertemplate='Leg %{x} · %{text}<br>Arrival: %{y:.0f} min<extra></extra>'))
    fig.add_hline(y=15,line_dash='dot',line_color='#A6B9C7',annotation_text='15 min late')
    fig.update_layout(xaxis=dict(title='Candidate flight leg',dtick=1),
                      yaxis_title='Minutes relative to schedule')
    show_chart(clean_plot(fig,height=TALL_CHART))

with st.expander('View individual flight records',expanded=True):
    cols=['Leg','Flight','Route','Departure (local)','Arrival (local)',
          'DEP_DELAY','ARR_DELAY','CANCELLED','DIVERTED']
    st.dataframe(light_blue_table(legs[cols].rename(columns={'DEP_DELAY':'Departure delay (min)',
                  'ARR_DELAY':'Arrival delay (min)','CANCELLED':'Cancelled','DIVERTED':'Diverted'})),
                  hide_index=True,use_container_width=True)
with panel('Delay recovery across selected 2025 flights',
           'How much time did flights make up after departing late? This covers the flights selected with your filters.'):
    if t['recovery_count']:
        if rec >= 0:
            finding = f'recovered **{rec:.1f} minutes** before arrival'
        else:
            finding = f'lost an additional **{abs(rec):.1f} minutes** before arrival'
        st.info(
            f'Among **{kpi_fmt(t["recovery_count"])}** flights that departed at least 15 minutes late, '
            f'flights on average {finding}. '
            'For example, if a flight leaves 30 minutes late but lands only 20 minutes late, '
            'it made up **10 minutes** during the journey.'
        )
    else:
        st.info('No eligible flights departed at least 15 minutes late with these filters.')

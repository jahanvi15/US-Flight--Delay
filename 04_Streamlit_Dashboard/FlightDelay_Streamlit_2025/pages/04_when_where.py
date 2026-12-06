"""Time, route, and engineered airline-ranking shifts in matching light panels."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dataset import selected_cube,load_cube
from dashboard_core import grouped,DAY_NAMES,WINDOWS,airline_ranking_shift
from theme import (hero,panel,section,clean_plot,show_chart,no_data,light_blue_table,
                   BLUE,TEAL,CORAL,CHART_HEIGHT,TALL_CHART,INK)

hero('Delay Hotspots · When & Where?',
     'Explore which days, departure times and routes have the highest late-arrival rates. Then compare how airline rankings shift for a particular route and time window.',
     eyebrow='2025 · time and route patterns')
df=selected_cube()
if df.empty:no_data();st.stop()
# Equal-width chart cards across the page, matching the route explorer below.
left,right=st.columns([1,1],gap='medium')
with left:
    with panel('Weekday × departure time','The percentage of completed, eligible arrivals delayed by at least 15 minutes.'):
        g=grouped(df,['DAY_OF_WEEK','DEPARTURE_WINDOW'])
        g['Day']=g.DAY_OF_WEEK.map(DAY_NAMES)
        pivot=g.pivot(index='Day',columns='DEPARTURE_WINDOW',values='delay_pct')
        pivot=pivot.reindex(index=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],columns=WINDOWS)
        fig=px.imshow(pivot,aspect='auto',
            color_continuous_scale=[[0,'#EDF8F8'],[.28,'#D5EAEC'],[.58,'#B9DBE4'],[1,'#8DB9D1']],
            labels={'x':'Scheduled departure window','y':'Day of week','color':'Late (%)'},
            text_auto='.0f',zmin=0,zmax=max(35,float(pivot.max().max()) if not pivot.isna().all().all() else 35))
        fig.update_traces(xgap=4,ygap=4,textfont=dict(color=INK,size=11),
                          hovertemplate='%{y} · %{x}<br>15+ min late: %{z:.1f}%<extra></extra>')
        fig.update_layout(coloraxis_colorbar=dict(title='Late %',thickness=10,len=.82),
                          margin=dict(l=0,r=4,t=8,b=24))
        show_chart(clean_plot(fig,height=CHART_HEIGHT))
with right:
    with panel('Departure-time comparison','Delay rates across the same selected airports, airlines and months.'):
        w=grouped(df,'DEPARTURE_WINDOW')
        w['DEPARTURE_WINDOW']=pd.Categorical(w.DEPARTURE_WINDOW,categories=WINDOWS,ordered=True)
        w=w.sort_values('DEPARTURE_WINDOW')
        fig=px.bar(w,x='delay_pct',y='DEPARTURE_WINDOW',orientation='h',
                   color_discrete_sequence=[TEAL],
                   hover_data={'eligible':':,','late15':':,','delay_pct':':.2f'})
        fig.update_layout(yaxis_title=None,xaxis_title='15+ min arrival delay rate (%)')
        show_chart(clean_plot(fig,height=CHART_HEIGHT))

section('Route explorer','Choose an origin–destination pair to see how airline reliability changes with geography and departure time.')
counts=df.groupby(['ORIGIN','DEST'],observed=True,sort=False)['flights'].sum().sort_values(ascending=False)
counts=counts[counts>=150]
if counts.empty:
    no_data('No routes meet the 150-flight threshold with these filters. Try a broader selection.')
else:
    top_pairs=list(counts.head(180).index)
    routes=[f'{o} → {d}' for o,d in top_pairs]
    default=routes.index('IND → ORD') if 'IND → ORD' in routes else 0
    # Use exactly the same 50/50 grid as the cards underneath; otherwise
    # the dropdown borders and chart-card borders do not align.
    pick1,pick2=st.columns([1,1],gap='medium')
    with pick1:
        route=st.selectbox('Origin → destination (top 180 by volume)',routes,index=default,
                           key='whenwhere_route')
    with pick2:
        window=st.selectbox('Ranking departure window',WINDOWS,index=2,key='rank_window')
    ro,rd=route.split(' → ')
    left,right=st.columns([1,1],gap='medium')
    with left:
        with panel(f'{ro} → {rd} · airline delay rates',
                   'Eligible arrivals delayed ≥15 min, by operating airline (minimum 30 eligible flights).'):
            rr=grouped(df[df.ORIGIN.eq(ro)&df.DEST.eq(rd)],'OP_UNIQUE_CARRIER')
            rr=rr[rr.eligible.ge(30)].sort_values('delay_pct')
            if rr.empty:no_data('No airlines have at least 30 eligible flights on this route.')
            else:
                fig=px.scatter(rr,x='delay_pct',y='OP_UNIQUE_CARRIER',size='eligible',
                    size_max=21,color_discrete_sequence=[BLUE],
                    hover_data={'eligible':':,','late15':':,','delay_pct':':.2f'})
                fig.update_layout(xaxis_title='Late arrival rate (%)',yaxis_title=None)
                show_chart(clean_plot(fig,height=TALL_CHART))
    with right:
        with panel('Airline Ranking Changes',
                   'See how each airline ranks nationally versus on this route at the selected departure time. Rank 1 has the lowest late-arrival rate.'):
            # Baseline uses all route/airline/time combinations for selected months,
            # intentionally independent of sidebar origin/destination/airline filters.
            national=load_cube(tuple(st.session_state['flt']['months']))
            shifts=airline_ranking_shift(national,ro,rd,window,minimum=30)
            if len(shifts)<2:
                no_data('Fewer than two airlines qualify for this route and time. Choose a busier route or another window.')
            else:
                shifts=shifts.sort_values('route_time_rank')
                fig=go.Figure()
                for _,row in shifts.iterrows():
                    fig.add_trace(go.Scatter(
                        x=[row.nationwide_rank,row.route_time_rank],
                        y=[row.OP_UNIQUE_CARRIER]*2,mode='lines',showlegend=False,
                        line=dict(color='#CEDDE7',width=3),hoverinfo='skip'))
                for col,label,color in [('nationwide_rank','National',BLUE),
                                        ('route_time_rank','Route + time',CORAL)]:
                    fig.add_trace(go.Scatter(x=shifts[col],y=shifts.OP_UNIQUE_CARRIER,
                        mode='markers',name=label,marker=dict(color=color,size=11),
                        customdata=shifts[['eligible','rank_shift']],
                        hovertemplate='%{y}<br>Rank %{x}<br>Route-time eligible arrivals: %{customdata[0]:,.0f}<extra></extra>'))
                fig.update_layout(xaxis_title='Rank (1 = fewest late arrivals)',
                    yaxis_title=None,xaxis=dict(dtick=1,autorange='reversed'),
                    legend=dict(orientation='h',y=1.08,x=0))
                show_chart(clean_plot(fig,height=TALL_CHART))
    if len(shifts) >= 2:
        with st.expander('✈️ Compare airline rankings — national vs. selected route'):
            st.caption(
                'Each row represents an airline serving your selected route and departure time. '
                'Compare how often its flights arrived at least 15 minutes late nationwide '
                'versus on this route at this time. Rank 1 means the lowest late-arrival rate '
                'among the airlines shown.'
            )

            airline_names = {
                'AA': 'American Airlines', 'AS': 'Alaska Airlines',
                'B6': 'JetBlue Airways', 'DL': 'Delta Air Lines',
                'F9': 'Frontier Airlines', 'G4': 'Allegiant Air',
                'HA': 'Hawaiian Airlines', 'MQ': 'Envoy Air',
                'NK': 'Spirit Airlines', 'OH': 'PSA Airlines',
                'OO': 'SkyWest Airlines', 'UA': 'United Airlines',
                'WN': 'Southwest Airlines', 'YX': 'Republic Airways',
            }

            columns = [
                'OP_UNIQUE_CARRIER', 'eligible', 'nationwide_delay_pct',
                'delay_pct', 'nationwide_rank', 'route_time_rank', 'rank_shift'
            ]
            display = shifts[columns].copy()
            display['OP_UNIQUE_CARRIER'] = display['OP_UNIQUE_CARRIER'].map(
                lambda code: f'{airline_names.get(code, code)} ({code})'
            )
            display = display.rename(columns={
                'OP_UNIQUE_CARRIER': 'Airline',
                'eligible': 'Flights analyzed',
                'nationwide_delay_pct': 'National late rate (%)',
                'delay_pct': 'Route + time late rate (%)',
                'nationwide_rank': 'National rank',
                'route_time_rank': 'Route + time rank',
                'rank_shift': 'Rank change',
            }).round(2)

            column_config = {
                'Airline': st.column_config.TextColumn('Airline', width='medium'),
                'Flights analyzed': st.column_config.NumberColumn(
                    'Flights analyzed', format='%d',
                    help='Number of completed flights measured on the selected route and departure window.'),
                'National late rate (%)': st.column_config.NumberColumn(
                    'National late rate (%)', format='%.2f%%'),
                'Route + time late rate (%)': st.column_config.NumberColumn(
                    'Route + time late rate (%)', format='%.2f%%'),
                'National rank': st.column_config.NumberColumn('National rank', format='%d'),
                'Route + time rank': st.column_config.NumberColumn('Route + time rank', format='%d'),
                'Rank change': st.column_config.NumberColumn(
                    'Rank change', format='%d',
                    help='Route + time rank minus national rank. Negative is better locally; positive is worse.'),
            }
            st.dataframe(
                light_blue_table(display), column_config=column_config,
                hide_index=True, use_container_width=True
            )
            st.caption(
                'How to read Rank change: −3 means the airline moves up three places '
                '(better); +5 means it moves down five places (worse); 0 means no change. '
                'The two rankings compare the same group of airlines that meet the '
                'minimum flight requirement for this route and time.'
            )
        st.caption(
            'Rank change is a derived feature: selected route + time rank − national rank. '
            'These comparisons describe historical patterns; they do not establish causation.'
        )

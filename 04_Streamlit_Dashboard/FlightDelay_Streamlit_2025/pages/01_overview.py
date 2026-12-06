"""Overview — a coordinated 2 × 2 chart grid with fixed-height cards."""
import pandas as pd
import plotly.express as px
import streamlit as st
from dataset import selected_cube
from dashboard_core import grouped,totals,kpi_fmt,MONTH_NAMES
from theme import (hero,kpis,panel,section,clean_plot,show_chart,no_data,light_blue_table,
                   BLUE,TEAL,CORAL,AMBER,CHART_HEIGHT,TALL_CHART)

hero('When Delays Spread',
     'Explore where, when, and why US flights were disrupted in 2025. Select a filter to update every view.')
df=selected_cube()
if df.empty:no_data();st.stop()
t=totals(df)
kpis([('Scheduled flights',kpi_fmt(t['flights']),'Reporting-carrier flights',BLUE),
      ('Arrivals 15+ min late',f"{t['delay_pct']:.1f}%",'Of eligible completed arrivals',CORAL),
      ('Cancelled',kpi_fmt(t['cancelled']),f"{t['cancel_pct']:.2f}% of scheduled flights",AMBER),
      ('Severe disruptions',f"{t['severe_pct']:.1f}%",'Cancelled, diverted or 60+ min late',TEAL)])
st.write('')
left,right=st.columns(2,gap='medium')
with left:
    with panel('Monthly arrival-delay rate','Percentage of completed, eligible arrivals at least 15 minutes late.'):
        m=grouped(df,'MONTH').sort_values('MONTH')
        m['Month']=m.MONTH.map({i:MONTH_NAMES[i][:3] for i in MONTH_NAMES})
        fig=px.line(m,x='Month',y='delay_pct',markers=True,
                    color_discrete_sequence=[BLUE],hover_data={'eligible':':,','late15':':,','delay_pct':':.2f'})
        fig.update_traces(line_width=3.2,marker_size=8,
                          fill='tozeroy',fillcolor='rgba(69,123,181,.08)')
        fig.update_layout(yaxis_title='Late arrivals (%)',xaxis_title=None)
        show_chart(clean_plot(fig,height=CHART_HEIGHT,percent=True))
with right:
    with panel('Flight outcomes','Breakdown of scheduled flights by arrival, cancellation, and diversion status.'):
        ontime=t['eligible']-t['late15']
        unknown=t['flights']-t['eligible']-t['cancelled']-t['diverted']
        vals=[('On time (<15 min)',ontime),('Arrived 15+ min late',t['late15']),
              ('Cancelled',t['cancelled']),('Diverted',t['diverted'])]
        if unknown:vals.append(('Unknown',unknown))
        pie=pd.DataFrame(vals,columns=['Outcome','Flights'])
        cmap={'On time (<15 min)':TEAL,'Arrived 15+ min late':CORAL,
              'Cancelled':AMBER,'Diverted':BLUE,'Unknown':'#AAB8C4'}
        fig=px.pie(pie,names='Outcome',values='Flights',hole=.7,color='Outcome',color_discrete_map=cmap)
        fig.update_traces(textposition='inside',textinfo='percent',textfont_size=11,
                          hovertemplate='%{label}: %{value:,} flights<extra></extra>')
        fig.update_layout(showlegend=True,legend=dict(orientation='v',x=1.00,y=.7),
                          margin=dict(l=5,r=0,t=12,b=10),annotations=[dict(text='2025',x=.5,y=.5,
                          font=dict(size=17,color='#607991'),showarrow=False)])
        show_chart(clean_plot(fig,height=CHART_HEIGHT))

left,right=st.columns(2,gap='medium')
with left:
    with panel('Which airlines arrive late most often?','Cleveland dot plot. Lower values indicate fewer late arrivals; ≥100 eligible flights.'):
        a=grouped(df,'OP_UNIQUE_CARRIER')
        a=a[a.eligible>=100].sort_values('delay_pct',ascending=False)
        if not a.empty:
            fig=px.scatter(a,x='delay_pct',y='OP_UNIQUE_CARRIER',size='eligible',
                           size_max=15,color_discrete_sequence=[BLUE],
                           hover_data={'eligible':':,','late15':':,','delay_pct':':.2f'})
            fig.update_traces(marker=dict(opacity=.90,line=dict(width=1,color='white')))
            fig.update_layout(xaxis_title='Late arrivals (%)',yaxis_title=None)
            show_chart(clean_plot(fig,height=TALL_CHART,percent=False))
        else:no_data('No airline has at least 100 eligible arrivals with these filters.')
with right:
    with panel('Busiest origin airports','The 10 busiest airports by scheduled departures in your selected scope.'):
        a=grouped(df,'ORIGIN').nlargest(10,'flights').sort_values('flights')
        fig=px.bar(a,x='flights',y='ORIGIN',orientation='h',color_discrete_sequence=[TEAL],
                   hover_data={'eligible':':,','late15':':,','delay_pct':':.1f'})
        fig.update_traces(marker_line_width=0)
        fig.update_layout(xaxis_title='Scheduled flights',yaxis_title=None)
        show_chart(clean_plot(fig,height=TALL_CHART))

# The table is a readable summary of airline performance for the current filters.
# Keep numeric values numeric so users can sort the table and export clean data.
with st.expander('✈️ Compare airlines · flight performance table'):
    st.caption(
        'Each row shows one operating airline for the selected filters. '
        'A late arrival means at least 15 minutes late; the percentage uses flights '
        'with a recorded arrival delay. Severe disruptions include cancellations, '
        'diversions, or arrivals at least 60 minutes late.'
    )
    g = grouped(df, 'OP_UNIQUE_CARRIER').sort_values('delay_pct')
    airline_names = {
        'AA': 'American Airlines', 'AS': 'Alaska Airlines',
        'B6': 'JetBlue Airways', 'DL': 'Delta Air Lines',
        'F9': 'Frontier Airlines', 'G4': 'Allegiant Air',
        'HA': 'Hawaiian Airlines', 'MQ': 'Envoy Air',
        'NK': 'Spirit Airlines', 'OH': 'PSA Airlines',
        'OO': 'SkyWest Airlines', 'UA': 'United Airlines',
        'WN': 'Southwest Airlines', 'YX': 'Republic Airways',
    }
    cols = ['OP_UNIQUE_CARRIER', 'flights', 'eligible', 'late15',
            'delay_pct', 'cancelled', 'cancel_pct', 'severe_pct']
    display = g[cols].copy()
    display['OP_UNIQUE_CARRIER'] = display['OP_UNIQUE_CARRIER'].map(
        lambda code: f"{airline_names.get(code, code)} ({code})"
    )
    display = display.rename(columns={
        'OP_UNIQUE_CARRIER': 'Airline',
        'flights': 'Scheduled flights',
        'eligible': 'Arrivals measured',
        'late15': 'Arrivals 15+ min late',
        'delay_pct': 'Late arrival rate (%)',
        'cancelled': 'Cancelled flights',
        'cancel_pct': 'Cancellation rate (%)',
        'severe_pct': 'Severe disruption rate (%)',
    })
    counts = ['Scheduled flights', 'Arrivals measured',
              'Arrivals 15+ min late', 'Cancelled flights']
    percents = ['Late arrival rate (%)', 'Cancellation rate (%)',
                'Severe disruption rate (%)']
    config = {'Airline': st.column_config.TextColumn(
        'Airline', help='Operating airline name and BTS carrier code.', width='medium')}
    config.update({name: st.column_config.NumberColumn(
        name, format='%d') for name in counts})
    config.update({name: st.column_config.NumberColumn(
        name, format='%.2f%%') for name in percents})
    st.dataframe(light_blue_table(display), column_config=config, hide_index=True,
                 use_container_width=True)
    st.download_button(
        '⬇️ Download airline performance (CSV)',
        data=display.round(2).to_csv(index=False).encode('utf-8'),
        file_name='2025_airline_performance_filtered.csv', mime='text/csv'
    )
st.caption('Source: BTS Reporting Carrier On-Time Performance (2025). Airline comparisons are descriptive and do not adjust for differences in route mix.')

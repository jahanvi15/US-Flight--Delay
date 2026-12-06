"""Cancellations — consistent card grid, rates as well as counts."""
import pandas as pd
import plotly.express as px
import streamlit as st
from dataset import selected_cube
from dashboard_core import grouped,totals,kpi_fmt,MONTH_NAMES
from theme import (hero,kpis,panel,clean_plot,show_chart,no_data,
                   BLUE,TEAL,CORAL,AMBER,CHART_HEIGHT,TALL_CHART)

hero('Cancelled Flight Analysis',
     'Find out when cancellations happened, why they were reported, and which routes and airlines were most affected.',
     eyebrow='2025 · cancellation patterns')
df=selected_cube()
if df.empty:no_data();st.stop()
t=totals(df)
kpis([('Scheduled flights',kpi_fmt(t['flights']),'Flights in selected scope',BLUE),
      ('Cancellations',kpi_fmt(t['cancelled']),'Scheduled flights not completed',CORAL),
      ('Cancellation rate',f"{t['cancel_pct']:.2f}%",'Of scheduled flights',AMBER),
      ('Diversions',kpi_fmt(t['diverted']),'Counted separately',TEAL)])
st.write('')
# Use the same 50/50 grid for both rows so the card edges line up.
left,right=st.columns([1, 1],gap='medium',vertical_alignment='top')
with left:
    with panel('Cancellations through the year','Raw cancellation counts by month; hover to compare cancellation rates.'):
        m=grouped(df,'MONTH').sort_values('MONTH')
        m['Month']=m.MONTH.map({i:MONTH_NAMES[i][:3] for i in MONTH_NAMES})
        fig=px.bar(m,x='Month',y='cancelled',color_discrete_sequence=[CORAL],
                   hover_data={'flights':':,','cancel_pct':':.2f'})
        fig.update_layout(xaxis_title=None,yaxis_title='Cancelled flights')
        show_chart(clean_plot(fig,height=CHART_HEIGHT))
with right:
    with panel('Reasons for cancellation','BTS cancellation codes A–D; separate from delay-cause minute fields.'):
        labels={'cancel_A':'Carrier','cancel_B':'Weather','cancel_C':'NAS / airspace','cancel_D':'Security'}
        z=pd.DataFrame({'Reason':list(labels.values()),
                        'Flights':[int(df[x].sum()) for x in labels]})
        z=z[z.Flights>0]
        if z.empty:no_data('No coded cancellations for the selection.')
        else:
            fig=px.pie(z,values='Flights',names='Reason',hole=.7,color='Reason',
                       color_discrete_map={'Carrier':CORAL,'Weather':BLUE,
                                           'NAS / airspace':AMBER,'Security':TEAL})
            fig.update_traces(textinfo='percent',textposition='inside',
                              hovertemplate='%{label}: %{value:,}<extra></extra>')
            fig.update_layout(legend=dict(orientation='v',x=1.0,y=.7),
                              annotations=[dict(text='Causes',x=.5,y=.5,showarrow=False,
                                                font=dict(size=16,color='#607991'))])
            show_chart(clean_plot(fig,height=CHART_HEIGHT))

left,right=st.columns([1, 1],gap='medium',vertical_alignment='top')
with left:
    with panel('Cancellation rate by airline','Compares percentages, not raw counts. Minimum 100 scheduled flights.'):
        a=grouped(df,'OP_UNIQUE_CARRIER')
        a=a[a.flights>=100].sort_values('cancel_pct')
        if not a.empty:
            fig=px.bar(a,x='cancel_pct',y='OP_UNIQUE_CARRIER',orientation='h',
                       color_discrete_sequence=[CORAL],
                       hover_data={'cancelled':':,','flights':':,','cancel_pct':':.2f'})
            fig.update_layout(yaxis_title=None,xaxis_title='Cancellation rate (%)')
            show_chart(clean_plot(fig,height=TALL_CHART))
        else:no_data()
with right:
    with panel('Origin airports with high cancellation rates','Top 12 rates; minimum 1,000 scheduled departing flights per airport.'):
        o=grouped(df,'ORIGIN')
        o=o[o.flights>=1000].nlargest(12,'cancel_pct').sort_values('cancel_pct')
        if not o.empty:
            fig=px.bar(o,x='cancel_pct',y='ORIGIN',orientation='h',color_discrete_sequence=[AMBER],
                       hover_data={'cancelled':':,','flights':':,','cancel_pct':':.2f'})
            fig.update_layout(yaxis_title=None,xaxis_title='Cancellation rate (%)')
            show_chart(clean_plot(fig,height=TALL_CHART))
        else:no_data('No origin airport has at least 1,000 flights for these filters.')
st.caption('BTS cancellation codes: A=carrier, B=weather, C=National Aviation System, D=security. These categories apply to cancelled flights, not arrival delay minutes.')

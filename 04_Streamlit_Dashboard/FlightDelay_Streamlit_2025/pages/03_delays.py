"""Delay analysis — symmetric panels and a dedicated cause mix visual."""
import pandas as pd
import plotly.express as px
import streamlit as st
from dataset import selected_cube,delay_sample,sample_filter
from dashboard_core import grouped,totals,kpi_fmt,cause_long,CAUSE
from theme import (hero,kpis,panel,section,clean_plot,show_chart,no_data,
                   BLUE,TEAL,CORAL,AMBER,PURPLE,CHART_HEIGHT,TALL_CHART)

hero('Flight Delay Analysis',
     'Explore how long flights are delayed and how BTS attributes their delay minutes across different causes.',
     eyebrow='2025 · delay causes and severity')
df=selected_cube()
if df.empty:no_data();st.stop()
t=totals(df)
causes={label:float(df[col].sum()) for col,label in CAUSE.items()}
leader=max(causes,key=causes.get) if any(causes.values()) else 'Not reported'
kpis([('Late arrivals (15+ min)',kpi_fmt(t['late15']),'Completed eligible arrivals',CORAL),
      ('Arrival delay rate',f"{t['delay_pct']:.1f}%",'At least 15 minutes late',BLUE),
      ('Average arrival deviation',f"{t['mean_arr_delay']:.1f} min",'Includes early arrivals',TEAL),
      ('Largest cause',leader,'By reported delay minutes',AMBER)])
st.write('')
left,right=st.columns([1.12,1],gap='medium')
with left:
    with panel('Total delay minutes by cause','Reported minutes attributed to each cause; one flight may have multiple causes.'):
        z=pd.DataFrame({'Cause':list(causes.keys()),'Minutes':list(causes.values())})
        z=z[z.Minutes>0].sort_values('Minutes')
        if not z.empty:
            fig=px.bar(z,x='Minutes',y='Cause',orientation='h',color='Cause',
                color_discrete_map={'Carrier':CORAL,'Extreme weather':BLUE,'NAS / airspace':AMBER,
                                    'Security':PURPLE,'Late aircraft':TEAL})
            fig.update_layout(showlegend=False,xaxis_title='Attributed minutes',yaxis_title=None)
            show_chart(clean_plot(fig,height=CHART_HEIGHT))
        else:no_data('No reported cause minutes for the selection.')
with right:
    with panel('Arrival-delay severity','Number of completed, eligible flights in each arrival deviation band.'):
        bands={'delay_under15':'Early / <15 min','delay_15_59':'15–59 min',
               'delay_60_119':'60–119 min','delay_120_239':'120–239 min',
               'delay_240plus':'240+ min'}
        z=pd.DataFrame({'Severity':list(bands.values()),'Flights':[int(df[k].sum()) for k in bands]})
        fig=px.bar(z,x='Severity',y='Flights',color_discrete_sequence=[TEAL])
        fig.update_layout(yaxis_title='Eligible arrivals',xaxis_title=None)
        fig.update_xaxes(tickangle=-18)
        show_chart(clean_plot(fig,height=CHART_HEIGHT))

with panel('How do delay causes differ between airlines?',
           '100% stacked composition of attributed delay minutes among the top 15 carriers by total cause minutes.'):
    z=cause_long(df)
    if not z.empty:
        vols=z.groupby('OP_UNIQUE_CARRIER',observed=True).Minutes.sum()
        vols=vols.loc[lambda v:v>0].sort_values(ascending=False)
        z=z[z.OP_UNIQUE_CARRIER.isin(vols.head(15).index)]
        if not z.empty:
            fig=px.bar(z,x='OP_UNIQUE_CARRIER',y='Share',color='Cause',
                       color_discrete_map={'Carrier':CORAL,'Extreme weather':BLUE,
                       'NAS / airspace':AMBER,'Security':PURPLE,'Late aircraft':TEAL})
            fig.update_layout(barmode='stack',xaxis_title='Operating airline',
                              yaxis_title='Share of delay-cause minutes (%)',yaxis_range=[0,103],
                              legend=dict(orientation='h',y=1.06,x=0))
            show_chart(clean_plot(fig,height=400))
        else:no_data('No cause data for selected airlines.')
    else:no_data('Not enough cause data with these filters.')

with panel('Arrival-deviation distribution by airline',
           'Box plots use a reproducible 2.5% sample, with displayed values clipped to −90 through +300 minutes.'):
    s=sample_filter(delay_sample(st.session_state['flt']['months']))
    if not s.empty:
        s=s.copy();s['ARR_DELAY_DISPLAY']=s.ARR_DELAY.clip(lower=-90,upper=300)
        popular=s.OP_UNIQUE_CARRIER.value_counts().head(14).index
        s=s[s.OP_UNIQUE_CARRIER.isin(popular)]
        fig=px.box(s,x='OP_UNIQUE_CARRIER',y='ARR_DELAY_DISPLAY',points=False,
                   color_discrete_sequence=[BLUE])
        fig.update_layout(xaxis_title='Operating airline',
                          yaxis_title='Arrival deviation (minutes)')
        show_chart(clean_plot(fig,height=TALL_CHART))
    else:no_data('The sample contains no matching records. The full-population charts above remain valid.')
st.caption('Delay-cause fields are populated mainly for flights with 15+ minute arrival delays. Missing cause values should not be read as measured zeros.')

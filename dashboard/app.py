import pandas as pd
import streamlit as st
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'dataset'
REPORTS=ROOT/'reports'
orders=pd.read_csv(DATA/'clean_delivered_orders_since_launch.csv',parse_dates=['created_local','local_date'])
assign=pd.read_csv(DATA/'experiment_assignment.csv')[['customer_id','experiment_group']].drop_duplicates('customer_id')
ledger=pd.read_csv(REPORTS/'store_night_ledger.csv',parse_dates=['local_date'])
orders=orders.merge(assign,on='customer_id',how='left')
orders['week']=((orders.local_date-pd.Timestamp('2026-09-28')).dt.days//7)+1
st.set_page_config(page_title='Zippto Night Owl',layout='wide')
st.title('Zippto Night Owl | Night delivery economics')
st.caption('Verified order analysis · INR · IST')

cities=sorted(orders.city_clean.dropna().unique())
bands=['Night','Day']
groups=sorted(orders.experiment_group.dropna().unique())
weeks=sorted(orders.week.dropna().astype(int).unique())
c1,c2,c3,c4=st.columns(4)
with c1: city=st.multiselect('City',cities,default=cities)
with c2: band=st.multiselect('Hour band',bands,default=bands)
with c3: week=st.multiselect('Week since launch',weeks,default=weeks)
with c4: group=st.multiselect('Experiment group',groups,default=groups)

f=orders[orders.city_clean.isin(city)&orders.band.isin(band)&orders.week.isin(week)&orders.experiment_group.isin(group)].copy()
base=orders[orders.city_clean.isin(city)&orders.week.isin(week)&orders.band.eq('Night')]
sel_night=f[f.band.eq('Night')]
# Allocate every city/week store-night cost, including empty store-nights, in proportion to selected-group night orders.
fixed_by_city_week=ledger[ledger.local_date.ge(pd.Timestamp('2026-09-28'))].copy()
fixed_by_city_week['week']=((fixed_by_city_week.local_date-pd.Timestamp('2026-09-28')).dt.days//7)+1
fixed_by_city_week=fixed_by_city_week[fixed_by_city_week.week.isin(week)&fixed_by_city_week.city_clean.isin(city)].groupby(['city_clean','week']).fixed_cost.sum()
all_counts=base.groupby(['city_clean','week']).size()
selected_counts=sel_night.groupby(['city_clean','week']).size()
alloc=fixed_by_city_week.rename('fixed').to_frame().join(all_counts.rename('all_orders')).join(selected_counts.rename('selected_orders')).fillna({'all_orders':0,'selected_orders':0})
alloc=alloc[alloc.all_orders.gt(0)]
fixed=float((alloc.fixed*alloc.selected_orders/alloc.all_orders).sum()) if len(alloc) else 0.0
variable=(f.net_revenue-f.rider_cost-f.packaging_cost).sum()
margin=float(variable-fixed)
margin_per_order=margin/len(f) if len(f) else 0night=f[f.band.eq('Night')].groupby(['store_id','local_date']).size().rename('selected_orders')
alloc=sel_night.to_frame().join(all_night).reset_index()
alloc=alloc.merge(ledger[['store_id','local_date','fixed_cost']],on=['store_id','local_date'],how='left')
fixed=float((alloc.fixed_cost.fillna(0)*alloc.selected_orders/alloc.all_orders).sum()) if len(alloc) else 0.0
variable=(f.net_revenue-f.rider_cost-f.packaging_cost).sum()
margin=float(variable-fixed)
margin_per_order=margin/len(f) if len(f) else 0
night=f[f.band.eq('Night')]
repeat=night.groupby('customer_id').size()
repeat_pct=100*(repeat.ge(2).sum()/len(repeat)) if len(repeat) else 0
ontime=100*f.delivered_minutes.le(f.promised_minutes).mean() if len(f) else 0

a,b,c,d,e=st.columns(5)
a.metric('Delivered orders',f'{len(f):,}')
b.metric('GMV',f'₹{f.gmv.sum():,.0f}')
c.metric('AOV',f'₹{f.gmv.mean():,.2f}' if len(f) else '—')
d.metric('Contribution margin / order',f'₹{margin_per_order:,.2f}' if len(f) else '—')
e.metric('Night repeat rate',f'{repeat_pct:.1f}%')
st.metric('On-time delivery',f'{ontime:.1f}%')

st.subheader('Weekly performance')
if len(f):
    weekly=f.groupby(['week','band']).agg(orders=('order_id','size'),gmv=('gmv','sum')).reset_index()
    weekly['AOV']=weekly.gmv/weekly.orders
    st.line_chart(weekly.pivot(index='week',columns='band',values='orders'))
    st.dataframe(weekly,hide_index=True,use_container_width=True)

st.subheader('Margin build-up by city and hour band')
rows=[]
for (c,b),g in f.groupby(['city_clean','band']):
    citycost=0.0
    if b=='Night':
        for w in week:
            key=(c,int(w))
            denom=all_counts.get(key,0)
            chosen=selected_counts.get(key,0)
            citycost+=float(fixed_by_city_week.get(key,0))*chosen/denom if denom else 0.0
    total=float((g.net_revenue-g.rider_cost-g.packaging_cost).sum()-citycost)
    rows.append({'city':c,'hour_band':b,'orders':len(g),'GMV':g.gmv.sum(),'contribution_margin':total,'margin_per_order':total/len(g)})
st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
st.subheader('Order drill-down')
show=['order_id','customer_id','city_clean','created_local','band','experiment_group','gmv','discount','refund_gmv','net_revenue','rider_cost','packaging_cost','night_store_cost','contribution_margin','promised_minutes','delivered_minutes']
st.dataframe(f[show].sort_values('created_local',ascending=False),hide_index=True,use_container_width=True)


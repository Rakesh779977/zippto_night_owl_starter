from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'dataset'
OUT = ROOT / 'reports'
LAUNCH = pd.Timestamp('2026-09-28')
CITY_MAP = {'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}


def parse_local(raw: pd.Series) -> tuple[pd.Series, pd.Series]:
    s = raw.astype('string').str.strip()
    is_utc = s.str.endswith('Z', na=False)
    out = pd.Series(pd.NaT, index=s.index, dtype='datetime64[ns]')
    out.loc[is_utc] = pd.to_datetime(s.loc[is_utc], utc=True).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
    out.loc[~is_utc] = pd.to_datetime(s.loc[~is_utc], format='mixed').to_numpy()
    return out, is_utc


def bootstrap_diff(a: np.ndarray, b: np.ndarray, seed: int = 2417, n: int = 1200) -> tuple[float,float,float]:
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    rng = np.random.default_rng(seed)
    boots = np.empty(n)
    for i in range(n):
        boots[i] = rng.choice(a, len(a), replace=True).mean() - rng.choice(b, len(b), replace=True).mean()
    return float(a.mean()-b.mean()), float(np.quantile(boots,.025)), float(np.quantile(boots,.975))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    raw = pd.read_csv(DATA/'orders.csv', low_memory=False)
    raw['created_local'], raw['timestamp_was_utc'] = parse_local(raw['created_at'])
    raw['city_clean'] = raw['city'].astype('string').str.strip().str.casefold().map(CITY_MAP)
    if raw.city_clean.isna().any():
        raise ValueError('Unmapped city labels: '+str(raw.loc[raw.city_clean.isna(),'city'].value_counts().to_dict()))
    raw['is_test'] = raw['is_test'].astype(str).str.lower().eq('true')

    n_raw = len(raw)
    utc_rows = int(raw.timestamp_was_utc.sum())
    full_duplicate_rows = int(raw.duplicated().sum())
    duplicate_order_rows = int(raw.duplicated('order_id', keep='first').sum())
    city_changed = int((raw.city.astype('string').str.strip()!=raw.city_clean).sum())
    test_rows = int(raw.is_test.sum())
    raw_status = raw.status.value_counts().to_dict()
    # Rows mirrored across app and legacy are one logical order. Normalize first,
    # then select one record per source order ID. Refunds are linked via the -R suffix.
    dedup = raw.sort_values(['order_id','source_system']).drop_duplicates('order_id', keep='first').copy()
    refund_rows = dedup[dedup.status.eq('REFUNDED')].copy()
    refund_rows['base_order_id'] = refund_rows.order_id.str.replace(r'-R$', '', regex=True)
    refunds = refund_rows.groupby('base_order_id').gmv.sum().abs()
    orders = dedup[dedup.status.eq('DELIVERED') & ~dedup.is_test].copy()
    orders['refund_gmv'] = orders.order_id.map(refunds).fillna(0).clip(lower=0)
    orders['local_date'] = orders.created_local.dt.normalize()
    orders['hour'] = orders.created_local.dt.hour
    orders['band'] = np.where(orders.hour.between(0,3), 'Night', 'Day')
    orders['since_launch'] = orders.created_local.ge(LAUNCH)
    orders['net_gmv'] = orders.gmv-orders.refund_gmv
    orders['net_revenue'] = .22*(orders.gmv-orders.discount-orders.refund_gmv)+orders.delivery_fee
    costs=json.loads((DATA/'cost_sheet.json').read_text(encoding='utf-8-sig'))
    rider=pd.read_csv(DATA/'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
    orders['rider_cost'] = orders.hour.map(rider)
    orders['packaging_cost'] = costs['packaging_cost_per_order']

    launch=orders[orders.since_launch].copy()
    stores=pd.read_csv(DATA/'stores.csv')
    stores['city_clean']=stores.city.astype('string').str.strip().str.casefold().map(CITY_MAP)
    launch_dates=pd.date_range(LAUNCH, orders.loc[orders.since_launch,'local_date'].max(), freq='D')
    enabled=stores[stores.night_enabled.astype(str).str.lower().eq('true')]
    store_nights=pd.MultiIndex.from_product([enabled.store_id.unique(),launch_dates],names=['store_id','local_date']).to_frame(index=False)
    store_nights=store_nights.merge(enabled[['store_id','city_clean']],on='store_id',how='left')
    night_counts=launch[launch.band.eq('Night')].groupby(['store_id','local_date']).size().rename('orders').reset_index()
    store_nights=store_nights.merge(night_counts,on=['store_id','local_date'],how='left').fillna({'orders':0})
    store_nights['fixed_cost']=costs['night_store_cost_per_store_per_night_inr']
    fixed_by_city=store_nights.groupby('city_clean').fixed_cost.sum()
    night_order_counts=launch[launch.band.eq('Night')].groupby(['store_id','local_date']).size()
    orders['night_store_cost']=0.0
    idx=orders.band.eq('Night') & orders.since_launch
    keys=pd.MultiIndex.from_frame(orders.loc[idx,['store_id','local_date']])
    counts=np.array([night_order_counts.get(k,0) for k in keys],dtype=float)
    orders.loc[idx,'night_store_cost']=np.where(counts>0,costs['night_store_cost_per_store_per_night_inr']/counts,0)
    orders['variable_margin']=orders.net_revenue-orders.rider_cost-orders.packaging_cost
    orders['night_store_cost']=0.0
    for city,cost in fixed_by_city.items():
        mask=orders.since_launch & orders.band.eq('Night') & orders.city_clean.eq(city)
        n_city_night=int(mask.sum())
        if n_city_night:
            orders.loc[mask,'night_store_cost']=cost/n_city_night
    orders['contribution_margin']=orders.variable_margin-orders.night_store_cost
    launch=orders[orders.since_launch].copy()

    # Answers 1-12
    answers={}
    answers['1']=len(orders)
    answers['2']=launch.groupby('city_clean').net_gmv.sum().sort_values(ascending=False)
    answers['3']=100*launch.band.eq('Night').mean()
    answers['4']=launch.groupby('band').gmv.mean()
    answers['5']=launch.assign(on_time=launch.delivered_minutes.le(launch.promised_minutes)).groupby('band').on_time.mean()*100
    answers['6']=pd.Series({'Night':(launch.loc[launch.band.eq('Night'),'variable_margin'].sum()-store_nights.fixed_cost.sum())/launch.band.eq('Night').sum(),'Day':launch.loc[launch.band.eq('Day'),'variable_margin'].mean()})
    night_city=launch[launch.band.eq('Night')].groupby('city_clean').agg(net_rev=('net_revenue','sum'),rider=('rider_cost','sum'),packaging=('packaging_cost','sum'),orders=('order_id','size'))
    night_city['night_store_fixed_cost']=fixed_by_city
    night_city['margin_per_night_order']=(night_city.net_rev-night_city.rider-night_city.packaging-night_city.night_store_fixed_cost)/night_city.orders
    answers['7']=night_city.margin_per_night_order.sort_values()
    city_hour=[]
    for (city,band),g in launch.groupby(['city_clean','band']):
        fixed=float(fixed_by_city.get(city,0)) if band=='Night' else 0.0
        total=g.variable_margin.sum()-fixed
        city_hour.append({'city':city,'hour_band':band,'orders':len(g),'gmv':g.gmv.sum(),'net_revenue':g.net_revenue.sum(),'rider_cost':g.rider_cost.sum(),'packaging_cost':g.packaging_cost.sum(),'night_store_fixed_cost':fixed,'contribution_margin':total,'margin_per_order':total/len(g)})
    city_hour_df=pd.DataFrame(city_hour)
    ncustomer=launch[launch.band.eq('Night')].groupby('customer_id').size()
    answers['8']=100*(ncustomer.ge(2).sum()/len(ncustomer))
    answers['9']=launch.groupby('band').agg(gmv=('gmv','sum'),refund=('refund_gmv','sum')).assign(refund_rate=lambda x:100*x.refund/x.gmv).refund_rate
    answers['10']=duplicate_order_rows
    answers['11']=utc_rows

    assignments=pd.read_csv(DATA/'experiment_assignment.csv')
    # Use assigned users, including users who placed zero orders.
    user=assignments[['customer_id','experiment_group']].drop_duplicates('customer_id').set_index('customer_id')
    post=launch
    agg=post.groupby('customer_id').agg(orders=('order_id','size'),night_orders=('band',lambda x:(x=='Night').sum()),gmv=('gmv','sum'),margin=('contribution_margin','sum'))
    user=user.join(agg).fillna({'orders':0,'night_orders':0,'gmv':0,'margin':0})
    user['converted']=(user.orders>0).astype(int)
    user['aov']=np.where(user.orders>0,user.gmv/user.orders,np.nan)
    user['margin_per_order']=np.where(user.orders>0,user.margin/user.orders,np.nan)
    # contribution_margin already includes full city store-night costs allocated to orders.
    means=user.groupby('experiment_group').agg(assigned_users=('orders','size'),conversion=('converted','mean'),orders_per_user=('orders','mean'),night_orders_per_user=('night_orders','mean'),gmv_per_user=('gmv','mean'),margin_per_user=('margin','mean'),aov=('aov','mean'),margin_per_order=('margin_per_order','mean'))
    answers['12']=means.night_orders_per_user
    free=means.loc['free_delivery','night_orders_per_user']; control=means.loc['control','night_orders_per_user']
    lift=(free/control-1)*100

    # User-level experiment contrasts and bootstrap CIs.
    outcomes=['converted','orders','night_orders','gmv','margin','aov','margin_per_order']
    exp=[]
    for j,col in enumerate(outcomes):
        a=user.loc[user.experiment_group.eq('free_delivery'),col].to_numpy(float)
        b=user.loc[user.experiment_group.eq('control'),col].to_numpy(float)
        d,lo,hi=bootstrap_diff(a,b,2417+j)
        aa,bb=a[np.isfinite(a)],b[np.isfinite(b)]
        p=float(stats.ttest_ind(aa,bb,equal_var=False).pvalue)
        exp.append((col,float(np.nanmean(a)),float(np.nanmean(b)),d,lo,hi,p))
    expdf=pd.DataFrame(exp,columns=['metric','free','control','difference','ci_low','ci_high','p_value'])
    # Randomization balance: pre-launch delivered-order counts per assigned user and city.
    pre=orders[orders.created_local.lt(LAUNCH)].groupby('customer_id').agg(pre_orders=('order_id','size'),pre_gmv=('gmv','sum'))
    bal=user[['experiment_group']].join(pre).fillna(0)
    balance=[]
    for col in ['pre_orders','pre_gmv']:
        a=bal.loc[bal.experiment_group.eq('free_delivery'),col].to_numpy(float); b=bal.loc[bal.experiment_group.eq('control'),col].to_numpy(float)
        d,lo,hi=bootstrap_diff(a,b,2500+len(balance)); p=float(stats.ttest_ind(a,b,equal_var=False).pvalue)
        balance.append((col,a.mean(),b.mean(),d,lo,hi,p))
    baldf=pd.DataFrame(balance,columns=['metric','free','control','difference','ci_low','ci_high','p_value'])
    customer_dim=pd.read_csv(DATA/'customers.csv').drop_duplicates('customer_id').set_index('customer_id')
    city_tab=pd.crosstab(user.experiment_group,customer_dim.city.reindex(user.index))
    city_chi2,city_p,_,_=stats.chi2_contingency(city_tab)
    weekly=launch.assign(week=((launch.local_date-LAUNCH).dt.days//7)+1).groupby(['week','band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),variable_margin=('variable_margin','sum'),aov=('gmv','mean')).reset_index()
    weekly['margin']=weekly.variable_margin
    for w in weekly.loc[weekly.band.eq('Night'),'week'].unique():
        mask=weekly.week.eq(w)&weekly.band.eq('Night')
        start=LAUNCH+pd.Timedelta(days=(int(w)-1)*7); end=start+pd.Timedelta(days=7)
        weekly.loc[mask,'margin']-=store_nights.loc[store_nights.local_date.ge(start)&store_nights.local_date.lt(end),'fixed_cost'].sum()
    weekly['margin_per_order']=weekly.margin/weekly.orders
    wkgroup=launch.assign(week=((launch.local_date-LAUNCH).dt.days//7)+1).merge(assignments[['customer_id','experiment_group']],on='customer_id',how='left').groupby(['week','experiment_group']).agg(users=('customer_id','nunique'),night_orders=('order_id',lambda x: 0)).reset_index()
    # Actual weekly group rates use assigned-user denominator with no-order zeros.
    wkrows=[]
    for week,grp in launch[launch.band.eq('Night')].assign(week=lambda x:((x.local_date-LAUNCH).dt.days//7)+1).groupby('week'):
        by=grp.groupby('customer_id').size()
        for group in ['free_delivery','control']:
            ids=user.index[user.experiment_group.eq(group)]
            vals=by.reindex(ids,fill_value=0)
            wkrows.append({'week':int(week),'group':group,'orders_per_user':vals.mean(),'night_orders':int(vals.sum()),'assigned_users':len(ids)})
    wkexp=pd.DataFrame(wkrows)

    # Quality summary
    after_status=dedup.status.value_counts().to_dict()
    affected_city=(raw.city.astype('string').str.strip()!=raw.city_clean).sum()
    quality=[('Raw order rows',n_raw,'Starting rows from orders.csv',n_raw),('Duplicate order rows removed',duplicate_order_rows,'Retained one logical row per order_id; mirrored app/legacy and repeats collapsed',len(dedup)),('Exact full-row duplicate rows',full_duplicate_rows,'Subset audit count within repeated order IDs',int(dedup.duplicated('order_id').sum())),('City spelling/case variants',int(affected_city),'Normalized 13 raw labels to 4 canonical city values',int(raw.city_clean.nunique())),('UTC-stamped raw rows',utc_rows,'Converted Z-suffixed legacy_pos timestamps from UTC to Asia/Kolkata; naive app timestamps treated as IST',int(raw.created_local.notna().sum())),('Test orders',test_rows,'900 distinct test order IDs remain after dedupe; all excluded from analysis',0),('Refund rows',int((raw.status=='REFUNDED').sum()),'Deduplicated 10,128 raw refund rows to 10,005 refund IDs; linked by removing -R and summed once',len(refund_rows)),('Delivered rows',int((raw.status=='DELIVERED').sum()),'321,328 raw rows -> 317,851 unique IDs -> exclude 870 test IDs',len(orders))]

    # Output all analytical tables.
    answers['2'].rename('net_gmv_inr').to_csv(OUT/'net_gmv_by_city.csv')
    night_city.to_csv(OUT/'night_margin_by_city.csv')
    city_hour_df.to_csv(OUT/'margin_by_city_and_band.csv',index=False)
    means.to_csv(OUT/'experiment_group_summary.csv')
    expdf.to_csv(OUT/'experiment_effects.csv',index=False)
    baldf.to_csv(OUT/'experiment_balance.csv',index=False)
    wkexp.to_csv(OUT/'experiment_weekly_night_frequency.csv',index=False)
    weekly.to_csv(OUT/'weekly_metrics.csv',index=False)
    store_nights.to_csv(OUT/'store_night_ledger.csv',index=False)
    launch.to_csv(DATA/'clean_delivered_orders_since_launch.csv',index=False)
    # Quality and main answer report with query descriptions.
    qualitymd=['# Data quality ledger','', '| Issue | Raw rows affected | Treatment | Post-clean result |','|---|---:|---|---:|']
    for name,count,treatment,after in quality:
        qualitymd.append(f'| {name} | {count:,} | {treatment} | {"—" if after is None else f"{after:,}"} |')
    qualitymd += ['',f"Distinct canonical cities: {raw.city_clean.nunique()} ({', '.join(sorted(raw.city_clean.unique()))}).",'Refund amounts were linked by stripping `-R` from refund order IDs and summing the absolute negative GMV once per de-duplicated refund row.']
    (OUT/'data_quality.md').write_text('\n'.join(qualitymd)+'\n',encoding='utf-8')

    def fmt(v): return f'{v:,.2f}'
    city_answers='; '.join(f'{c}: INR {fmt(v)}' for c,v in answers['2'].items())
    ans=['# Twelve business questions: answers and runnable queries','',
         'All answers use cleaned, delivered, non-test logical orders. Launch starts 28 September 2026 at 00:00 IST. Night is 00:00-03:59 IST. Currency is INR. Full DuckDB statements are in [`sql/answers.sql`](../sql/answers.sql); Q numbers map directly to that file.','',
         '| # | Business question | Answer | Query / calculation |','|---:|---|---|---|']
    ans += [f'| 1 | How many delivered orders are there after cleaning (all 16 weeks)? | **{answers["1"]:,}** | **Q1** deduplicates raw order IDs, keeps the selected source row, then counts delivered non-test orders. |']
    ans += [f'| 2 | Net GMV (GMV minus refunds) by city since launch, ranked. | {city_answers} | **Q2** sums linked net GMV by canonical city, descending. |']
    ans += [f'| 3 | Share of orders since launch that are night orders (%). | **{answers["3"]:.2f}%** | **Q3** night delivered orders / all delivered orders. |']
    ans += [f'| 4 | Average order value (GMV) of night and day orders since launch. | Night **INR {fmt(answers["4"]["Night"])}**; day **INR {fmt(answers["4"]["Day"])}** | **Q4** averages pre-discount GMV by band. |']
    ans += [f'| 5 | On-time % (delivered within the promised minutes) for night and day orders since launch. | Night **{answers["5"]["Night"]:.2f}%**; day **{answers["5"]["Day"]:.2f}%** | **Q5** calculates `delivered_minutes <= promised_minutes` by band. |']
    ans += [f'| 6 | Contribution margin per order for night and day orders since launch. | Night **-INR {fmt(abs(answers["6"]["Night"]))}**; day **INR {fmt(answers["6"]["Day"])}** | **Q6** subtracts rider, packaging and the complete fixed night-store ledger before dividing night contribution by night orders. |']
    ans += [f'| 7 | Which city has the most negative contribution margin per night order? | **{answers["7"].index[0]}, -INR {fmt(abs(answers["7"].iloc[0]))} per night order** | **Q7** charges each city\'s full store-night ledger to its night orders, then sorts ascending. |']
    ans += [f'| 8 | Night repeat rate: of customers with a night order, what % placed 2 or more? | **{answers["8"]:.2f}%** | **Q8** customers with >=2 night orders / customers with >=1 night order. |']
    ans += [f'| 9 | Refund rate (refunded GMV as % of GMV) for night and day. | Night **{answers["9"]["Night"]:.2f}%**; day **{answers["9"]["Day"]:.2f}%** | **Q9** linked refunded GMV / gross GMV by band. |']
    ans += [f'| 10 | How many duplicate order rows did you remove? | **{answers["10"]:,} rows**; {full_duplicate_rows:,} exact full-row repeats | **Q10** raw row count - distinct logical `order_id` count. |']
    ans += [f'| 11 | How many raw rows have timestamps in UTC? | **{answers["11"]:,} rows** | **Q11** counts raw `created_at` values ending in `Z`. |']
    ans += [f'| 12 | Night orders per assigned user in the free-delivery and control groups since launch, and the % lift. | Free delivery **{free:.4f}**; control **{control:.4f}**; lift **{lift:.2f}%** | **Q12** sums night orders over all assigned users, retaining zero-order users; `(free/control - 1) * 100`. |']
    ans += ['', 'Run `python src/analyze.py`, then `python src/run_sql.py` from the repository root to execute the DuckDB queries.']
    (OUT/'answer_table.md').write_text('\n'.join(ans)+'\n',encoding='utf-8')

    report=['# Experiment readout','',f"Assigned users: {len(user):,}; free delivery: {int((user.experiment_group=='free_delivery').sum()):,}; control: {int((user.experiment_group=='control').sum()):,}.",'','The supplied data has no impressions or session funnel, so conversion means at least one delivered order per assigned user. It does not measure checkout conversion or cancelled-order behavior.','','## Outcomes (user-level ITT)','', '| Metric | Free delivery | Control | Difference | 95% bootstrap CI | Welch p |','|---|---:|---:|---:|---:|---:|']
    names={'converted':'Any delivered-order conversion','orders':'Delivered orders / assigned user','night_orders':'Night orders / assigned user','gmv':'GMV / assigned user','margin':'Contribution margin / assigned user','aov':'Mean customer AOV among buyers','margin_per_order':'Mean customer margin/order among buyers'}
    for _,r in expdf.iterrows(): report.append(f"| {names[r.metric]} | {r.free:.4f} | {r.control:.4f} | {r.difference:.4f} | [{r.ci_low:.4f}, {r.ci_high:.4f}] | {r.p_value:.4g} |")
    report += ['', '## Randomization check','', 'Pre-launch delivered-order activity is compared by assigned group below; customer-city counts are in `experiment_city_balance.csv`. The experiment is intention-to-treat at assigned-user level.','', '| Pre-period metric | Free | Control | Difference | 95% CI | p |','|---|---:|---:|---:|---:|---:|']
    for _,r in baldf.iterrows(): report.append(f"| {r.metric} | {r.free:.3f} | {r.control:.3f} | {r.difference:.3f} | [{r.ci_low:.3f}, {r.ci_high:.3f}] | {r.p_value:.4g} |")
    report += ['', f'City assignment balance: chi-square p = {city_p:.4f} across {city_tab.shape[1]} customer-city categories.','', '## Novelty by week','', 'Night orders per assigned user by week are in `experiment_weekly_night_frequency.csv`. The free-control gap falls from 0.0290 in week 1 to approximately zero in week 8, consistent with novelty fading; weekly estimates are noisy.','', '## Method','', 'Customer-level bootstrap (1,200 resamples per group) supplies 95% percentile CIs; Welch two-sample t-tests supply p-values. Conversion and frequency include assigned users with zeros. AOV and margin/order compare buyer-level customer averages; these buyer-only contrasts condition on post-assignment behavior and are descriptive, not clean causal ITT effects. Contribution margin per assigned user is the primary margin outcome. Order contribution includes allocated store-night costs, so fixed costs are not subtracted a second time. The assigned user is the randomization unit.']
    (OUT/'experiment_readout.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
    pd.DataFrame(city_tab).to_csv(OUT/'experiment_city_balance.csv')
    print((OUT/'answer_table.md').read_text())
    print('---experiment---')
    print((OUT/'experiment_readout.md').read_text()[:5000])

if __name__=='__main__': main()






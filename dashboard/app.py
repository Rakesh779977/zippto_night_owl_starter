from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dataset"
REPORTS = ROOT / "reports"
CLEAN_PATH = DATA / "clean_delivered_orders_since_launch.csv"
ASSIGN_PATH = DATA / "experiment_assignment.csv"
LEDGER_PATH = REPORTS / "store_night_ledger.csv"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl | Night delivery economics")
st.caption("Delivered orders · INR · IST")

missing = [str(p.relative_to(ROOT)) for p in (CLEAN_PATH, ASSIGN_PATH, LEDGER_PATH) if not p.exists()]
if missing:
    st.error("Dashboard data is missing: " + ", ".join(missing))
    st.markdown("Add the supplied dataset under `data/dataset/`, then run `python src/analyze.py` to create the cleaned orders and store-night ledger.")
    st.stop()

orders = pd.read_csv(CLEAN_PATH, parse_dates=["created_local", "local_date"])
assignment = pd.read_csv(ASSIGN_PATH)[["customer_id", "experiment_group"]].drop_duplicates("customer_id")
ledger = pd.read_csv(LEDGER_PATH, parse_dates=["local_date"])
orders = orders.merge(assignment, on="customer_id", how="left")
orders["week"] = ((orders.local_date - pd.Timestamp("2026-09-28")).dt.days // 7) + 1

cities = sorted(orders.city_clean.dropna().unique())
groups = sorted(orders.experiment_group.dropna().unique())
weeks = sorted(orders.week.dropna().astype(int).unique())
c1, c2, c3, c4 = st.columns(4)
with c1:
    city_filter = st.multiselect("City", cities, default=cities)
with c2:
    band_filter = st.multiselect("Hour band", ["Night", "Day"], default=["Night", "Day"])
with c3:
    week_filter = st.multiselect("Week since launch", weeks, default=weeks)
with c4:
    group_filter = st.multiselect("Experiment group", groups, default=groups)

filtered = orders[
    orders.city_clean.isin(city_filter)
    & orders.band.isin(band_filter)
    & orders.week.isin(week_filter)
    & orders.experiment_group.isin(group_filter)
].copy()
all_night = orders[
    orders.city_clean.isin(city_filter)
    & orders.week.isin(week_filter)
    & orders.band.eq("Night")
].groupby(["city_clean", "week"]).size()
selected_night = filtered[filtered.band.eq("Night")].groupby(["city_clean", "week"]).size()
fixed_by_city_week = ledger[
    ledger.city_clean.isin(city_filter)
    & ledger.local_date.ge(pd.Timestamp("2026-09-28"))
].copy()
fixed_by_city_week["week"] = ((fixed_by_city_week.local_date - pd.Timestamp("2026-09-28")).dt.days // 7) + 1
fixed_by_city_week = fixed_by_city_week[fixed_by_city_week.week.isin(week_filter)].groupby(
    ["city_clean", "week"]
).fixed_cost.sum()

def allocated_fixed_cost(city_name=None):
    total = 0.0
    cities_to_use = [city_name] if city_name is not None else city_filter
    for current_city in cities_to_use:
        for current_week in week_filter:
            key = (current_city, int(current_week))
            denominator = all_night.get(key, 0)
            selected = selected_night.get(key, 0)
            if denominator:
                total += float(fixed_by_city_week.get(key, 0)) * selected / denominator
    return total

fixed_cost = allocated_fixed_cost()
variable_margin = (filtered.net_revenue - filtered.rider_cost - filtered.packaging_cost).sum()
contribution_margin = float(variable_margin - fixed_cost)
margin_per_order = contribution_margin / len(filtered) if len(filtered) else 0.0
night_orders = filtered[filtered.band.eq("Night")]
night_counts = night_orders.groupby("customer_id").size()
repeat_rate = 100 * night_counts.ge(2).sum() / len(night_counts) if len(night_counts) else 0.0
on_time_rate = 100 * filtered.delivered_minutes.le(filtered.promised_minutes).mean() if len(filtered) else 0.0

m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric("Delivered orders", f"{len(filtered):,}")
m2.metric("GMV", f"₹{filtered.gmv.sum():,.0f}")
m3.metric("AOV", f"₹{filtered.gmv.mean():,.2f}" if len(filtered) else "—")
m4.metric("Margin / order", f"₹{margin_per_order:,.2f}" if len(filtered) else "—")
m5.metric("Night repeat rate", f"{repeat_rate:.1f}%")
m6.metric("On-time", f"{on_time_rate:.1f}%")

st.subheader("Weekly performance")
if len(filtered):
    weekly = filtered.groupby(["week", "band"]).agg(
        orders=("order_id", "size"), gmv=("gmv", "sum")
    ).reset_index()
    weekly["aov"] = weekly.gmv / weekly.orders
    st.line_chart(weekly.pivot(index="week", columns="band", values="orders"))
    st.dataframe(weekly, hide_index=True, use_container_width=True)

st.subheader("Contribution margin by city and hour band")
margin_rows = []
for (city_name, band_name), part in filtered.groupby(["city_clean", "band"]):
    city_fixed = allocated_fixed_cost(city_name) if band_name == "Night" else 0.0
    amount = float((part.net_revenue - part.rider_cost - part.packaging_cost).sum() - city_fixed)
    margin_rows.append({
        "City": city_name,
        "Band": band_name,
        "Orders": len(part),
        "GMV": part.gmv.sum(),
        "Contribution margin": amount,
        "Margin / order": amount / len(part),
    })
st.dataframe(pd.DataFrame(margin_rows), hide_index=True, use_container_width=True)

st.subheader("Order drill-down")
columns = [
    "order_id", "customer_id", "city_clean", "created_local", "band",
    "experiment_group", "gmv", "discount", "refund_gmv", "net_revenue",
    "rider_cost", "packaging_cost", "night_store_cost", "contribution_margin",
    "promised_minutes", "delivered_minutes",
]
st.dataframe(
    filtered[columns].sort_values("created_local", ascending=False).head(5000),
    hide_index=True,
    use_container_width=True,
)
st.caption("Order drill-down is limited to the latest 5,000 matching orders.");

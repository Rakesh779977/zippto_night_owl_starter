from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "dataset"
REPORTS = ROOT / "reports"
CLEAN_PATH = DATA / "clean_delivered_orders_since_launch.csv"
ASSIGN_PATH = DATA / "experiment_assignment.csv"
LEDGER_PATH = REPORTS / "store_night_ledger.csv"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.markdown("""
<style>
.stApp { background: #f6f8fb; color: #203047; }
[data-testid="stSidebar"] { background: #ffffff; border-right: 1px solid #e1e8f0; }
[data-testid="stSidebar"] * { color: #203047 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #203047 !important; }
.hero { background: linear-gradient(120deg,#101c35 0%,#193d5a 65%,#167d82 100%); color:white;
        border-radius:18px; padding:26px 30px; margin:0 0 18px 0; box-shadow:0 10px 28px #18334b22; }
.hero-kicker { color:#9be4d5; text-transform:uppercase; letter-spacing:.13em; font-size:12px; font-weight:700; }
.hero h1 { color:white; margin:8px 0 6px 0; font-size:32px; }
.hero p { color:#d8e7f2; margin:0; font-size:15px; }
[data-testid="stMetric"] { background:white; border:1px solid #e4eaf1; border-radius:14px; padding:16px 18px; box-shadow:0 3px 14px #142d4510; }
[data-testid="stMetricLabel"] { color:#52657b; }
h1, h2, h3, h4, [data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3 {
  color:#17283d !important; opacity:1 !important; font-weight:700 !important;
}
.hero h1 { color:white !important; }
div[data-testid="stDataFrame"] { border:1px solid #e4eaf1; border-radius:12px; overflow:hidden; }
div[data-testid="stDataFrame"] [role="gridcell"],
div[data-testid="stDataFrame"] [role="columnheader"] {
  color:#17283d !important; font-size:14px !important; font-weight:500 !important;
}
div[data-testid="stDataFrame"] [role="columnheader"] { font-weight:700 !important; }
</style>
<div class="hero">
  <div class="hero-kicker">Zippto | Decision dashboard</div>
  <h1>Night Owl economics</h1>
  <p>Are late-night orders making money, and what changes with the free-delivery test?</p>
</div>
""", unsafe_allow_html=True)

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
st.sidebar.markdown("## Explore the data")
st.sidebar.caption("Filters update the KPIs, trends and order detail.")
city_filter = st.sidebar.multiselect("City", cities, default=cities)
band_filter = st.sidebar.multiselect("Hour band", ["Night", "Day"], default=["Night", "Day"])
week_filter = st.sidebar.multiselect("Week since launch", weeks, default=weeks)
group_filter = st.sidebar.multiselect("Experiment group", groups, default=groups)
st.sidebar.divider()
st.sidebar.caption("Night = 00:00 to 04:00 IST | Launch = 28 Sep 2026")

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

st.markdown("### At a glance")
k1, k2, k3 = st.columns(3)
k1.metric("Delivered orders", f"{len(filtered):,}")
k2.metric("GMV", f"INR {filtered.gmv.sum():,.0f}")
k3.metric("Average order value", f"INR {filtered.gmv.mean():,.2f}" if len(filtered) else "-")
k4, k5, k6 = st.columns(3)
k4.metric("Contribution margin / order", f"INR {margin_per_order:,.2f}" if len(filtered) else "-")
k5.metric("Night repeat rate", f"{repeat_rate:.1f}%")
k6.metric("On-time delivery", f"{on_time_rate:.1f}%")

night_margin = filtered.loc[filtered.band.eq("Night"), "contribution_margin"].mean() if filtered.band.eq("Night").any() else None
if night_margin is not None:
    if night_margin < 0:
        st.warning(f"Night orders are margin-negative in this selection: INR {night_margin:,.2f} per order on average.")
    else:
        st.success(f"Night orders are margin-positive in this selection: INR {night_margin:,.2f} per order on average.")

st.subheader("Weekly performance")
if len(filtered):
    weekly = filtered.groupby(["week", "band"]).agg(
        orders=("order_id", "size"), gmv=("gmv", "sum")
    ).reset_index()
    weekly["aov"] = weekly.gmv / weekly.orders
    st.line_chart(weekly.pivot(index="week", columns="band", values="orders"))
    st.dataframe(weekly.style.format({
        "week": "{:,.0f}", "orders": "{:,.0f}",
        "gmv": "INR {:,.0f}", "aov": "INR {:,.2f}"
    }), hide_index=True, use_container_width=True)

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
margin_table = pd.DataFrame(margin_rows)
if not margin_table.empty:
    margin_table = margin_table.style.format({
        "Orders": "{:,.0f}", "GMV": "INR {:,.0f}",
        "Contribution margin": "INR {:,.0f}", "Margin / order": "INR {:,.2f}"
    })
st.dataframe(margin_table, hide_index=True, use_container_width=True)

st.subheader("Order drill-down")
columns = [
    "order_id", "customer_id", "city_clean", "created_local", "band",
    "experiment_group", "gmv", "discount", "refund_gmv", "net_revenue",
    "rider_cost", "packaging_cost", "night_store_cost", "contribution_margin",
    "promised_minutes", "delivered_minutes",
]
drilldown = filtered[columns].sort_values("created_local", ascending=False).head(5000)
drilldown_display = drilldown.style.format({
    "gmv": "INR {:,.2f}", "discount": "INR {:,.2f}",
    "refund_gmv": "INR {:,.2f}", "net_revenue": "INR {:,.2f}",
    "rider_cost": "INR {:,.2f}", "packaging_cost": "INR {:,.2f}",
    "night_store_cost": "INR {:,.2f}", "contribution_margin": "INR {:,.2f}",
    "promised_minutes": "{:,.0f}", "delivered_minutes": "{:,.0f}",
    "created_local": lambda value: value.strftime("%d %b %Y, %H:%M") if pd.notna(value) else ""
})
st.dataframe(
    drilldown_display,
    hide_index=True,
    use_container_width=True,
)
st.caption("Order drill-down is limited to the latest 5,000 matching orders.");


st.subheader("Bonus | Day orders by night-user cohort")
bonus_scope = orders[
    orders.city_clean.isin(city_filter)
    & orders.week.isin(week_filter)
    & orders.experiment_group.isin(group_filter)
]
bonus_counts = bonus_scope.pivot_table(
    index="customer_id", columns="band", values="order_id", aggfunc="count", fill_value=0
).reindex(columns=["Day", "Night"], fill_value=0)
bonus_users = assignment[assignment.experiment_group.isin(group_filter)][["customer_id"]].drop_duplicates()
bonus_counts = bonus_users.merge(bonus_counts, left_on="customer_id", right_index=True, how="left").fillna(0)
night_cohort = bonus_counts[bonus_counts.Night.gt(0)]
no_night_cohort = bonus_counts[bonus_counts.Night.eq(0)]
b1, b2 = st.columns(2)
with b1:
    st.metric("Day orders / night user", f"{night_cohort.Day.mean():.3f}" if len(night_cohort) else "?")
    st.caption(f"{len(night_cohort):,} assigned users with at least one night order")
with b2:
    st.metric("Day orders / no-night user", f"{no_night_cohort.Day.mean():.3f}" if len(no_night_cohort) else "?")
    st.caption(f"{len(no_night_cohort):,} assigned users with no night order in the selected scope")
st.caption("Descriptive only; follows the city, week and experiment filters, and uses both hour bands regardless of the hour-band selector. Cohort membership is post-launch, so this is not a causal effect.")

st.subheader("Bonus | Four-week night-order forecast")
forecast_base = orders[
    orders.city_clean.isin(city_filter)
    & orders.experiment_group.isin(group_filter)
    & orders.band.eq("Night")
    & orders.week.between(1, 8)
]
forecast_rows = []
for city_name, part in forecast_base.groupby("city_clean"):
    actual = part.groupby("week").size().reindex(range(1, 9), fill_value=0).to_numpy(dtype=float)
    x = np.arange(1, 9, dtype=float)
    slope, intercept = np.polyfit(x, actual, 1)
    fitted = slope * x + intercept
    mse = float(np.square(actual - fitted).sum() / 6)
    sxx = float(np.square(x - x.mean()).sum())
    for forecast_week in range(9, 13):
        prediction = float(slope * forecast_week + intercept)
        standard_error = (mse * (1 + 1 / len(x) + (forecast_week - x.mean()) ** 2 / sxx)) ** 0.5
        half_width = 2.447 * standard_error
        forecast_rows.append({"City": city_name, "Week": forecast_week,
                              "Forecast night orders": max(0, round(prediction)),
                              "Lower 95%": max(0, round(prediction - half_width)),
                              "Upper 95%": max(0, round(prediction + half_width))})
if forecast_rows:
    st.dataframe(pd.DataFrame(forecast_rows), hide_index=True, use_container_width=True)
    st.caption("OLS trend from the eight complete post-launch weeks; week selection does not alter the forecast. Prediction intervals are approximate and should be refreshed weekly.")
else:
    st.info("No night orders match the selected cities and experiment groups.")



import pandas as pd
import numpy as np
import json
import re
from pathlib import Path

# ============================================================
# ZIPTTO NIGHT OWL - FINAL MASTER ANALYSIS
# India AI Open Round 2 | Data Analyst
# ============================================================

BASE = Path(__file__).resolve().parent
OUT = BASE / "final_analysis_outputs"
OUT.mkdir(exist_ok=True)

print("=" * 75)
print("ZIPTTO NIGHT OWL - FINAL MASTER ANALYSIS")
print("=" * 75)

# ------------------------------------------------------------
# 1. LOAD FILES
# ------------------------------------------------------------

orders = pd.read_csv(BASE / "cleaned_orders_stage1.csv")
raw = pd.read_csv(BASE / "orders.csv")
stores = pd.read_csv(BASE / "stores.csv")
experiment = pd.read_csv(BASE / "experiment_assignment.csv")
rider_costs = pd.read_csv(BASE / "cost_rider_by_hour.csv")

with open(BASE / "cost_sheet.json", "r") as f:
    costs = json.load(f)

print("\n[1] FILES LOADED")
print("Cleaned orders:", len(orders))
print("Raw orders:", len(raw))
print("Stores:", len(stores))
print("Experiment assignments:", len(experiment))

# ------------------------------------------------------------
# 2. COMMON PREPARATION
# ------------------------------------------------------------

def parse_bool(series):
    return (
        series.astype(str).str.strip().str.lower()
        .isin(["true", "1", "yes", "y"])
    )

def require_columns(df, columns, name):
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"{name} is missing columns: {missing}")

require_columns(
    orders,
    [
        "order_id", "customer_id", "city", "created_at_ist",
        "status", "gmv", "discount", "delivery_fee",
        "promised_minutes", "delivered_minutes", "is_test"
    ],
    "Cleaned orders"
)

require_columns(
    experiment,
    ["customer_id", "experiment_group", "assigned_at"],
    "Experiment assignments"
)

require_columns(
    rider_costs,
    ["hour", "rider_cost_per_order"],
    "Rider costs"
)

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"], errors="coerce"
)

# Normalize all timestamps to IST-aware datetime.
# Naive values in this cleaned column are assumed to be IST.
if orders["created_at_ist"].dt.tz is None:
    orders["created_at_ist"] = orders["created_at_ist"].dt.tz_localize(
        "Asia/Kolkata"
    )
else:
    orders["created_at_ist"] = orders["created_at_ist"].dt.tz_convert(
        "Asia/Kolkata"
    )

orders["customer_id"] = orders["customer_id"].astype(str).str.strip()
orders["order_id"] = orders["order_id"].astype(str).str.strip()
orders["city"] = orders["city"].astype(str).str.strip().str.title()
orders["status"] = orders["status"].astype(str).str.upper().str.strip()

orders["is_test"] = parse_bool(orders["is_test"])

for col in ["gmv", "discount", "delivery_fee",
            "promised_minutes", "delivered_minutes"]:
    orders[col] = pd.to_numeric(orders[col], errors="coerce")

launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# All analysis excludes test orders.
valid = orders[~orders["is_test"]].copy()

# Original orders are all rows except separate refund rows.
originals = valid[~valid["order_id"].str.endswith("-R")].copy()
refunds = valid[valid["order_id"].str.endswith("-R")].copy()

originals["hour"] = originals["created_at_ist"].dt.hour
originals["is_night"] = originals["hour"].between(0, 3)

# Refund timestamps are shifted by six hours.
# Therefore, refund classification uses the linked original order.
original_lookup = originals[
    ["order_id", "customer_id", "city", "created_at_ist",
     "status", "is_test"]
].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

refunds = refunds.merge(
    original_lookup,
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    validate="many_to_one"
)

if refunds["created_at_ist_original"].isna().any():
    raise ValueError("Some refunds could not be linked to original orders.")

refunds["original_hour"] = (
    refunds["created_at_ist_original"].dt.hour
)
refunds["is_night"] = refunds["original_hour"].between(0, 3)

# Only records whose original order was placed since launch.
since_originals = originals[
    originals["created_at_ist"] >= launch
].copy()

since_refunds = refunds[
    refunds["created_at_ist_original"] >= launch
].copy()

delivered_all = originals[
    originals["status"] == "DELIVERED"
].copy()

delivered_since = since_originals[
    since_originals["status"] == "DELIVERED"
].copy()

night_delivered = delivered_since[
    delivered_since["is_night"]
].copy()

day_delivered = delivered_since[
    ~delivered_since["is_night"]
].copy()

# ------------------------------------------------------------
# 3. Q1 - DELIVERED ORDERS AFTER CLEANING
# ------------------------------------------------------------

q1 = len(delivered_all)

# ------------------------------------------------------------
# 4. Q2 - NET GMV BY CITY SINCE LAUNCH
# ------------------------------------------------------------

city_gmv = delivered_since.groupby("city")["gmv"].sum().rename(
    "delivered_gmv"
)

city_refunds = since_refunds.groupby("city_original")["gmv"].sum().rename(
    "refund_gmv"
)

q2_table = pd.concat([city_gmv, city_refunds], axis=1).fillna(0)
q2_table.index.name = "city"
q2_table["net_gmv"] = (
    q2_table["delivered_gmv"] + q2_table["refund_gmv"]
)
q2_table = q2_table.sort_values("net_gmv", ascending=False)
q2_table["rank"] = range(1, len(q2_table) + 1)

# ------------------------------------------------------------
# 5. Q3 - NIGHT ORDER SHARE SINCE LAUNCH
# ------------------------------------------------------------

q3_night_orders = len(night_delivered)
q3_total_orders = len(delivered_since)

q3 = (
    q3_night_orders / q3_total_orders * 100
    if q3_total_orders else np.nan
)

# ------------------------------------------------------------
# 6. Q4 - AOV NIGHT VS DAY
# ------------------------------------------------------------

def aov(df):
    return df["gmv"].sum() / len(df) if len(df) else np.nan

q4_table = pd.DataFrame({
    "period": ["Night", "Day"],
    "delivered_orders": [
        len(night_delivered), len(day_delivered)
    ],
    "total_gmv": [
        night_delivered["gmv"].sum(),
        day_delivered["gmv"].sum()
    ],
    "aov": [
        aov(night_delivered),
        aov(day_delivered)
    ]
})

# ------------------------------------------------------------
# 7. Q5 - ON-TIME DELIVERY RATE
# ------------------------------------------------------------

def on_time_rate(df):
    eligible = df.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )
    if len(eligible) == 0:
        return np.nan
    return (
        (eligible["delivered_minutes"] <=
         eligible["promised_minutes"]).mean() * 100
    )

q5_table = pd.DataFrame({
    "period": ["Night", "Day"],
    "on_time_pct": [
        on_time_rate(night_delivered),
        on_time_rate(day_delivered)
    ]
})

# ------------------------------------------------------------
# 8. Q6 - CONTRIBUTION PROFITABILITY
# ------------------------------------------------------------

gross_margin = float(costs["gross_margin_on_goods"])
packaging_cost = float(costs["packaging_cost_per_order"])
night_store_cost = float(
    costs["night_store_cost_per_store_per_night_inr"]
)

rider_costs["hour"] = pd.to_numeric(
    rider_costs["hour"], errors="coerce"
)
rider_costs["rider_cost_per_order"] = pd.to_numeric(
    rider_costs["rider_cost_per_order"], errors="coerce"
)

rider_cost_map = dict(zip(
    rider_costs["hour"],
    rider_costs["rider_cost_per_order"]
))

delivered_since["hour"] = delivered_since["created_at_ist"].dt.hour
delivered_since["rider_cost"] = delivered_since["hour"].map(
    rider_cost_map
)

if delivered_since["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for a delivered order hour.")

# Net revenue for delivered orders.
delivered_since["net_revenue"] = (
    gross_margin *
    (delivered_since["gmv"] - delivered_since["discount"])
    + delivered_since["delivery_fee"]
)

delivered_since["packaging_cost"] = packaging_cost
# Recreate day/night subsets AFTER adding profitability columns.
# This ensures both subsets contain net_revenue, rider_cost,
# and packaging_cost.

night_delivered = delivered_since[
    delivered_since["hour"].isin([0, 1, 2, 3])
].copy()

day_delivered = delivered_since[
    ~delivered_since["hour"].isin([0, 1, 2, 3])
].copy()

# Refund adjustment uses refund row's negative GMV,
# but original order's launch period and night/day classification.
since_refunds["refund_net_revenue"] = (
    gross_margin *
    (since_refunds["gmv"] - since_refunds["discount"])
    + since_refunds["delivery_fee"]
)

# Store-night fixed costs: every night since launch,
# including nights with zero orders.
number_of_nights = len(
    pd.date_range("2026-09-28", "2026-11-23", freq="D")
)

# Identify the night-enabled store flag.
enabled_candidates = [
    "night_enabled", "is_night_enabled",
    "night_store_enabled", "night_enabled_store"
]

enabled_col = next(
    (c for c in enabled_candidates if c in stores.columns),
    None
)

if enabled_col is None:
    raise ValueError(
        "Could not identify night-enabled store column in stores.csv. "
        "Inspect the column names before proceeding."
    )

enabled_stores = stores[parse_bool(stores[enabled_col])].copy()

if "city" not in enabled_stores.columns:
    raise ValueError("stores.csv must contain city for city cost allocation.")

enabled_stores["city"] = (
    enabled_stores["city"].astype(str).str.strip().str.title()
)

store_count = len(enabled_stores)
fixed_cost_total = (
    store_count * number_of_nights * night_store_cost
)

fixed_cost_by_city = (
    enabled_stores.groupby("city").size() *
    number_of_nights * night_store_cost
)

# Night/day contribution calculations.
def contribution_summary(period, delivered_df, refund_df, fixed_cost):
    revenue = delivered_df["net_revenue"].sum()
    refund_adjustment = refund_df["refund_net_revenue"].sum()
    rider = delivered_df["rider_cost"].sum()
    packaging = delivered_df["packaging_cost"].sum()

    contribution = (
        revenue + refund_adjustment - rider - packaging - fixed_cost
    )

    count = len(delivered_df)

    return {
        "period": period,
        "delivered_orders": count,
        "delivered_net_revenue": revenue,
        "refund_adjustment": refund_adjustment,
        "rider_cost": rider,
        "packaging_cost": packaging,
        "fixed_store_cost": fixed_cost,
        "contribution": contribution,
        "contribution_per_delivered_order": (
            contribution / count if count else np.nan
        )
    }

night_refunds = since_refunds[since_refunds["is_night"]]
day_refunds = since_refunds[~since_refunds["is_night"]]

night_fixed = fixed_cost_total
day_fixed = 0

q6_table = pd.DataFrame([
    contribution_summary(
        "Night", night_delivered, night_refunds, night_fixed
    ),
    contribution_summary(
        "Day", day_delivered, day_refunds, day_fixed
    )
])

# ------------------------------------------------------------
# 9. Q7 - CITY WITH WORST NIGHT CONTRIBUTION PER ORDER
# ------------------------------------------------------------

city_night = delivered_since[
    delivered_since["is_night"]
].copy()

city_night["net_revenue"] = (
    gross_margin * (city_night["gmv"] - city_night["discount"])
    + city_night["delivery_fee"]
)

city_night["rider_cost"] = city_night["hour"].map(rider_cost_map)
city_night["packaging_cost"] = packaging_cost

city_night_refunds = since_refunds[
    since_refunds["is_night"]
].copy()

city_night_refunds["city"] = city_night_refunds["city_original"]

city_refund_adjustment = (
    city_night_refunds.groupby("city")["refund_net_revenue"].sum()
)

city_result = city_night.groupby("city").agg(
    delivered_orders=("order_id", "count"),
    delivered_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum")
)

city_result["refund_adjustment"] = city_refund_adjustment
city_result["refund_adjustment"] = (
    city_result["refund_adjustment"].fillna(0)
)
city_result["fixed_store_cost"] = (
    fixed_cost_by_city.reindex(city_result.index).fillna(0)
)

city_result["contribution"] = (
    city_result["delivered_revenue"]
    + city_result["refund_adjustment"]
    - city_result["rider_cost"]
    - city_result["packaging_cost"]
    - city_result["fixed_store_cost"]
)

city_result["contribution_per_order"] = (
    city_result["contribution"] /
    city_result["delivered_orders"]
)

city_result = city_result.sort_values("contribution_per_order")

q7_city = city_result.index[0]

# ------------------------------------------------------------
# 10. Q8 - NIGHT REPEAT RATE
# ------------------------------------------------------------

night_customer_counts = night_delivered.groupby(
    "customer_id"
).size()

customers_with_night_orders = len(night_customer_counts)
repeat_night_customers = int((night_customer_counts >= 2).sum())

q8 = (
    repeat_night_customers / customers_with_night_orders * 100
    if customers_with_night_orders else np.nan
)

# ------------------------------------------------------------
# 11. Q9 - REFUND RATE NIGHT VS DAY
# ------------------------------------------------------------

# Refund GMV is negative. Use its absolute value for the rate.
refund_by_period = pd.DataFrame({
    "period": ["Night", "Day"],
    "refunded_gmv": [
        abs(night_refunds["gmv"].sum()),
        abs(day_refunds["gmv"].sum())
    ],
    "original_delivered_gmv": [
        night_delivered["gmv"].sum(),
        day_delivered["gmv"].sum()
    ]
})

refund_by_period["refund_rate_pct"] = (
    refund_by_period["refunded_gmv"] /
    refund_by_period["original_delivered_gmv"] * 100
)

# ------------------------------------------------------------
# 12. Q10 - DUPLICATE ORDER ROWS REMOVED
# ------------------------------------------------------------

q10 = len(raw) - len(orders)

# Detailed duplicate audit for transparency.
raw_exact_duplicates = int(raw.duplicated().sum())
raw_duplicate_ids = int(raw["order_id"].duplicated(keep="first").sum())

# ------------------------------------------------------------
# 13. Q11 - RAW UTC-STAMPED TIMESTAMP ROWS
# ------------------------------------------------------------

require_columns(raw, ["created_at", "source_system"], "Raw orders")

raw["created_at"] = raw["created_at"].astype(str)

utc_stamped = raw["created_at"].str.contains(
    r"(?:Z|[+-]00:00)$", case=False, regex=True, na=False
)

q11 = int(utc_stamped.sum())

# ------------------------------------------------------------
# 14. Q12 - EXPERIMENT ANALYSIS
# ------------------------------------------------------------

experiment["customer_id"] = (
    experiment["customer_id"].astype(str).str.strip()
)
experiment["experiment_group"] = (
    experiment["experiment_group"].astype(str).str.strip()
)

if experiment["customer_id"].duplicated().any():
    raise ValueError("Duplicate experiment customer assignments.")

if not experiment["experiment_group"].isin(
    ["control", "free_delivery"]
).all():
    raise ValueError("Unexpected experiment group found.")

# Customer-level delivered night order count.
experiment_night_counts = night_delivered.groupby(
    "customer_id"
).size().rename("night_orders")

experiment_users = experiment.merge(
    experiment_night_counts,
    on="customer_id",
    how="left"
)

experiment_users["night_orders"] = (
    experiment_users["night_orders"].fillna(0).astype(int)
)

experiment_summary = experiment_users.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    users_with_night_orders=("night_orders", lambda x: (x > 0).sum()),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean"),
    median_night_orders_per_user=("night_orders", "median")
)

experiment_summary["night_ordering_user_rate_pct"] = (
    experiment_summary["users_with_night_orders"] /
    experiment_summary["assigned_users"] * 100
)

control_rate = experiment_summary.loc[
    "control", "avg_night_orders_per_user"
]
treatment_rate = experiment_summary.loc[
    "free_delivery", "avg_night_orders_per_user"
]

q12_lift = (
    (treatment_rate - control_rate) / control_rate * 100
    if control_rate else np.nan
)

# Welch confidence interval and p-value.
control_values = experiment_users.loc[
    experiment_users["experiment_group"] == "control",
    "night_orders"
].to_numpy(dtype=float)

treatment_values = experiment_users.loc[
    experiment_users["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy(dtype=float)

difference = treatment_values.mean() - control_values.mean()

se = np.sqrt(
    treatment_values.var(ddof=1) / len(treatment_values)
    + control_values.var(ddof=1) / len(control_values)
)

try:
    from scipy.stats import t

    a = treatment_values.var(ddof=1) / len(treatment_values)
    b = control_values.var(ddof=1) / len(control_values)

    df = (a + b) ** 2 / (
        a ** 2 / (len(treatment_values) - 1)
        + b ** 2 / (len(control_values) - 1)
    )

    critical = t.ppf(0.975, df)
    ci_low = difference - critical * se
    ci_high = difference + critical * se
    p_value = (
        2 * t.sf(abs(difference / se), df)
        if se > 0 else np.nan
    )

except ImportError:
    ci_low = difference - 1.96 * se
    ci_high = difference + 1.96 * se
    p_value = np.nan

# ------------------------------------------------------------
# 15. FINAL ANSWER SHEET
# ------------------------------------------------------------

answers = pd.DataFrame([
    ["Q1", "Delivered orders after cleaning", q1, "orders"],
    ["Q2", "Highest net GMV city since launch",
     q2_table.index[0], "city"],
    ["Q3", "Night order share since launch", q3, "%"],
    ["Q4", "Night AOV", q4_table.loc[0, "aov"], "INR"],
    ["Q4", "Day AOV", q4_table.loc[1, "aov"], "INR"],
    ["Q5", "Night on-time rate", q5_table.loc[0, "on_time_pct"], "%"],
    ["Q5", "Day on-time rate", q5_table.loc[1, "on_time_pct"], "%"],
    ["Q6", "Night contribution per delivered order",
     q6_table.loc[0, "contribution_per_delivered_order"], "INR"],
    ["Q6", "Day contribution per delivered order",
     q6_table.loc[1, "contribution_per_delivered_order"], "INR"],
    ["Q7", "Worst night contribution city", q7_city, "city"],
    ["Q8", "Night repeat customer rate", q8, "%"],
    ["Q9", "Night refund rate",
     refund_by_period.loc[0, "refund_rate_pct"], "%"],
    ["Q9", "Day refund rate",
     refund_by_period.loc[1, "refund_rate_pct"], "%"],
    ["Q10", "Duplicate order rows removed", q10, "rows"],
    ["Q11", "Raw UTC-stamped timestamp rows", q11, "rows"],
    ["Q12", "Free delivery experiment lift", q12_lift, "%"]
], columns=["question", "metric", "answer", "unit"])

# ------------------------------------------------------------
# 16. VALIDATION CHECKS
# ------------------------------------------------------------

checks = []

def add_check(name, actual, expected, passed):
    checks.append({
        "check": name,
        "actual": actual,
        "expected": expected,
        "passed": bool(passed)
    })

add_check(
    "Cleaned order count",
    len(orders), 336547, len(orders) == 336547
)

add_check(
    "Unique cleaned order IDs",
    orders["order_id"].nunique(),
    len(orders),
    orders["order_id"].nunique() == len(orders)
)

add_check(
    "Delivered orders all periods excluding test orders",
    q1, 316981, q1 == 316981
)

add_check(
    "Delivered since launch",
    len(delivered_since), 173726,
    len(delivered_since) == 173726
)

add_check(
    "Night delivered since launch",
    len(night_delivered), 29343,
    len(night_delivered) == 29343
)

add_check(
    "Refund rows linked to originals",
    int(refunds["created_at_ist_original"].notna().sum()),
    len(refunds),
    refunds["created_at_ist_original"].notna().all()
)

add_check(
    "Experiment assigned users",
    experiment["customer_id"].nunique(),
    42000,
    experiment["customer_id"].nunique() == 42000
)

validation = pd.DataFrame(checks)

# ------------------------------------------------------------
# 17. EXPORT FINAL OUTPUTS
# ------------------------------------------------------------

answers.to_csv(OUT / "final_answers_all_12_questions.csv", index=False)
q2_table.to_csv(OUT / "q2_city_net_gmv.csv")
q4_table.to_csv(OUT / "q4_night_day_aov.csv", index=False)
q5_table.to_csv(OUT / "q5_on_time_performance.csv", index=False)
q6_table.to_csv(OUT / "q6_contribution_profitability.csv", index=False)
city_result.to_csv(OUT / "q7_city_night_profitability.csv")
night_customer_counts.rename(
    "night_orders"
).to_csv(OUT / "q8_night_customer_frequency.csv")
refund_by_period.to_csv(OUT / "q9_refund_rates.csv", index=False)
experiment_summary.to_csv(OUT / "q12_experiment_summary.csv")
experiment_users.to_csv(
    OUT / "q12_experiment_customer_level.csv", index=False
)

pd.DataFrame([{
    "control_orders_per_assigned_user": control_rate,
    "free_delivery_orders_per_assigned_user": treatment_rate,
    "lift_pct": q12_lift,
    "absolute_difference": difference,
    "ci_95_lower": ci_low,
    "ci_95_upper": ci_high,
    "welch_p_value": p_value
}]).to_csv(OUT / "q12_experiment_lift.csv", index=False)

validation.to_csv(OUT / "validation_checks.csv", index=False)

# Record methodology and assumptions.
methodology = {
    "launch_date": "2026-09-28",
    "launch_date_timezone": "Asia/Kolkata",
    "night_definition": "00:00 inclusive to 04:00 exclusive IST",
    "delivery_metrics": "Delivered orders only",
    "test_orders": "Excluded",
    "refund_linkage": "Refund order ID suffix -R linked to original order",
    "refund_period_classification": "Original order timestamp",
    "contribution_formula": (
        "22% * (GMV - discount) + delivery fee "
        "- rider cost - packaging cost - allocated night store cost"
    ),
    "contribution_denominator": "Delivered orders",
    "night_store_fixed_cost": night_store_cost,
    "night_enabled_stores": store_count,
    "calendar_nights_since_launch": number_of_nights,
    "total_night_store_fixed_cost": fixed_cost_total,
    "experiment_denominator": "All assigned users including zero-order users",
    "experiment_outcome": "Delivered night orders per assigned user",
    "utc_timestamp_detection": (
        "Raw created_at values ending in Z or +00:00"
    )
}

with open(OUT / "methodology_and_assumptions.json", "w") as f:
    json.dump(methodology, f, indent=4)

# ------------------------------------------------------------
# 18. PRINT FINAL RESULTS
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("FINAL ANSWERS - ALL 12 QUESTIONS")
print("=" * 75)
print(answers.to_string(index=False))

print("\n========== NIGHT VS DAY PROFITABILITY ==========")
print(q6_table.round(2).to_string(index=False))

print("\n========== CITY NIGHT PROFITABILITY ==========")
print(city_result.round(2).to_string())

print("\n========== EXPERIMENT RESULTS ==========")
print(experiment_summary.round(6).to_string())

print("\n========== VALIDATION CHECKS ==========")
print(validation.to_string(index=False))

print("\n========== VALIDATION STATUS ==========")
if validation["passed"].all():
    print("ALL BASELINE VALIDATION CHECKS PASSED")
else:
    print("WARNING: SOME BASELINE VALIDATION CHECKS FAILED")
    print(validation[~validation["passed"]].to_string(index=False))

print("\nOutput folder:", OUT)
print("\nFINAL MASTER ANALYSIS COMPLETED")
print("=" * 75)

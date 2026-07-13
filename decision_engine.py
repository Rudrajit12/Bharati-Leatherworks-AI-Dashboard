"""
DECISION ENGINE
================
This is the layer that matters. Raw sales/inventory data alone is a report.
This script turns it into flagged, prioritized, actionable insights -
the actual "decision dashboard" thesis.

Output: insights_feed.csv -> this is what Looker Studio will display
as a "Decision Feed" table, plus the supporting aggregated tables for charts.

Flag categories:
1. MARGIN_LEAK   - cost has risen but price hasn't moved -> margin erosion
2. DEAD_STOCK    - high inventory + near-zero recent sales velocity
3. STOCKOUT_RISK - low weeks-of-cover given current sales trend
4. CHANNEL_DRAG  - blended margin falling due to channel mix shift
"""

import pandas as pd
import numpy as np

sales_df = pd.read_csv("/home/claude/dashboard_project/sales_transactions.csv", parse_dates=["date"])
inventory_df = pd.read_csv("/home/claude/dashboard_project/weekly_inventory.csv", parse_dates=["week"])
product_df = pd.read_csv("/home/claude/dashboard_project/product_catalog.csv")

sales_df["week"] = sales_df["date"].dt.to_period("W-SAT").dt.start_time
sales_df["month"] = sales_df["date"].dt.to_period("M").dt.start_time

latest_week = sales_df["week"].max()
trailing_4w_cutoff = latest_week - pd.Timedelta(weeks=4)
trailing_8w_cutoff = latest_week - pd.Timedelta(weeks=8)
prior_8w_cutoff = latest_week - pd.Timedelta(weeks=16)

insights = []

# ---------------------------------------------------------------
# FLAG 1: MARGIN LEAK
# Compare current margin % vs. margin % from the start of the year.
# Rationale: cost increases on a SKU often happen in several small steps.
# A rolling 16-week-ago baseline can understate the full damage if some
# step-ups already happened inside that window. Comparing to the true
# year-start baseline catches the full cumulative erosion.
# ---------------------------------------------------------------
year_start_cutoff = sales_df["week"].min() + pd.Timedelta(weeks=8)  # first 8 weeks = "normal" baseline

for sku in product_df["sku_id"]:
    sku_sales = sales_df[sales_df["sku_id"] == sku]
    if sku_sales.empty:
        continue

    recent = sku_sales[sku_sales["week"] >= trailing_4w_cutoff]
    baseline = sku_sales[sku_sales["week"] < year_start_cutoff]

    if recent.empty or baseline.empty:
        continue

    recent_margin_pct = recent["gross_margin"].sum() / recent["revenue"].sum() * 100
    baseline_margin_pct = baseline["gross_margin"].sum() / baseline["revenue"].sum() * 100
    margin_drop = baseline_margin_pct - recent_margin_pct

    if margin_drop >= 3:  # threshold: 3+ point sustained margin compression
        product_name = sku_sales["product_name"].iloc[0]
        monthly_revenue = recent["revenue"].sum() / 1  # last 4 weeks
        annualized_impact = (margin_drop / 100) * (monthly_revenue * 13)  # rough annualized rupee impact

        insights.append({
            "flag_type": "MARGIN_LEAK",
            "severity": "HIGH" if margin_drop >= 6 else "MEDIUM",
            "sku_id": sku,
            "product_name": product_name,
            "metric_current": round(recent_margin_pct, 1),
            "metric_baseline": round(baseline_margin_pct, 1),
            "metric_change": round(-margin_drop, 1),
            "est_annual_impact_inr": round(annualized_impact, 0),
            "recommendation": f"Margin on {product_name} has compressed {margin_drop:.1f} points "
                               f"vs. the start of the year, likely from supplier cost increases not passed through. "
                               f"Review cost base and reprice or renegotiate supplier terms.",
        })

# ---------------------------------------------------------------
# FLAG 2: DEAD STOCK
# High closing stock + sales velocity has collapsed relative to its
# own historical peak (not just a recent rolling window - a product
# that spiked and crashed 6+ months ago would look "flat" if we only
# compare two recent windows, since both would already be low).
# ---------------------------------------------------------------
for sku in product_df["sku_id"]:
    sku_inv = inventory_df[inventory_df["sku_id"] == sku].sort_values("week")
    if sku_inv.empty:
        continue

    latest_stock = sku_inv.iloc[-1]["closing_stock"]
    recent_4w_sales = sku_inv[sku_inv["week"] >= trailing_4w_cutoff]["units_sold_this_week"].sum()
    avg_weekly_velocity_recent = recent_4w_sales / 4

    # Peak velocity: best rolling 4-week average across the SKU's whole history
    sku_inv["roll4"] = sku_inv["units_sold_this_week"].rolling(4).mean()
    peak_velocity = sku_inv["roll4"].max()

    if pd.isna(peak_velocity) or peak_velocity < 3:
        continue  # never had meaningful velocity to begin with

    velocity_collapse_pct = (peak_velocity - avg_weekly_velocity_recent) / peak_velocity * 100

    if latest_stock > 150 and avg_weekly_velocity_recent < 2 and velocity_collapse_pct > 60:
        weeks_of_cover = latest_stock / max(avg_weekly_velocity_recent, 0.1)
        product_name = sales_df[sales_df["sku_id"] == sku]["product_name"].iloc[0]
        cost = product_df[product_df["sku_id"] == sku]["base_cost"].iloc[0]
        capital_tied_up = latest_stock * cost

        insights.append({
            "flag_type": "DEAD_STOCK",
            "severity": "HIGH" if weeks_of_cover > 100 else "MEDIUM",
            "sku_id": sku,
            "product_name": product_name,
            "metric_current": round(avg_weekly_velocity_recent, 1),
            "metric_baseline": round(peak_velocity, 1),
            "metric_change": round(avg_weekly_velocity_recent - peak_velocity, 1),
            "est_annual_impact_inr": round(capital_tied_up, 0),
            "recommendation": f"{product_name} demand collapsed {velocity_collapse_pct:.0f}% from its peak of "
                               f"{peak_velocity:.1f} units/week to just {avg_weekly_velocity_recent:.1f}/week now. "
                               f"{int(latest_stock)} units (₹{capital_tied_up:,.0f} tied up) sitting idle at "
                               f"~{weeks_of_cover:.0f} weeks of cover. Recommend clearance promo or discontinue "
                               f"next production run.",
        })

# ---------------------------------------------------------------
# FLAG 3: STOCKOUT RISK
# Demand trending up week-over-week AND weeks-of-cover critically low.
# Uses last 2 weeks vs. prior 2 weeks (short window) to detect direction
# without crossing into a different seasonal period - the 8-vs-16-week
# comparison used for margin/dead-stock flags spans Oct-Nov festive season
# vs. Feb-Mar low season, which would falsely flag almost every SKU here.
# ---------------------------------------------------------------
trailing_2w_cutoff = latest_week - pd.Timedelta(weeks=2)
prior_2w_cutoff = latest_week - pd.Timedelta(weeks=4)

for sku in product_df["sku_id"]:
    sku_inv = inventory_df[inventory_df["sku_id"] == sku].sort_values("week")
    if sku_inv.empty:
        continue

    latest_stock = sku_inv.iloc[-1]["closing_stock"]
    recent_2w_sales = sku_inv[sku_inv["week"] >= trailing_2w_cutoff]["units_sold_this_week"].sum()
    avg_weekly_velocity_recent = recent_2w_sales / 2

    prior_2w_sales = sku_inv[(sku_inv["week"] >= prior_2w_cutoff) & (sku_inv["week"] < trailing_2w_cutoff)]["units_sold_this_week"].sum()
    avg_weekly_velocity_prior = prior_2w_sales / 2

    if avg_weekly_velocity_recent < 1:
        continue  # too low volume to call a meaningful trend

    weeks_of_cover = latest_stock / avg_weekly_velocity_recent
    demand_growth_pct = ((avg_weekly_velocity_recent - avg_weekly_velocity_prior) / max(avg_weekly_velocity_prior, 1)) * 100

    # Tightened: cover under 3 weeks AND genuine recent acceleration (>=30%)
    if weeks_of_cover < 3 and demand_growth_pct >= 30:
        product_name = sales_df[sales_df["sku_id"] == sku]["product_name"].iloc[0]
        unit_price = product_df[product_df["sku_id"] == sku]["base_price"].iloc[0]
        at_risk_revenue = avg_weekly_velocity_recent * 4 * unit_price

        insights.append({
            "flag_type": "STOCKOUT_RISK",
            "severity": "HIGH" if weeks_of_cover < 1.5 else "MEDIUM",
            "sku_id": sku,
            "product_name": product_name,
            "metric_current": round(weeks_of_cover, 1),
            "metric_baseline": round(demand_growth_pct, 1),
            "metric_change": round(demand_growth_pct, 1),
            "est_annual_impact_inr": round(at_risk_revenue, 0),
            "recommendation": f"{product_name} demand is up {demand_growth_pct:.0f}% week-over-week "
                               f"but only {weeks_of_cover:.1f} weeks of stock cover remain. "
                               f"Recommend expediting next production run now to avoid stockout "
                               f"on a trending product (~₹{at_risk_revenue:,.0f}/month at risk).",
        })

# ---------------------------------------------------------------
# FLAG 4: CHANNEL MIX DRAG
# Blended margin falling because B2B (lower margin) share is growing
# ---------------------------------------------------------------
monthly_channel = sales_df.groupby(["month", "channel"]).agg(
    revenue=("revenue", "sum"), margin=("gross_margin", "sum")
).reset_index()

months_sorted = sorted(sales_df["month"].unique())
first_3 = months_sorted[:3]
last_3 = months_sorted[-3:]

early = sales_df[sales_df["month"].isin(first_3)]
late = sales_df[sales_df["month"].isin(last_3)]

early_b2b_share = early[early["channel"] == "B2B"]["revenue"].sum() / early["revenue"].sum() * 100
late_b2b_share = late[late["channel"] == "B2B"]["revenue"].sum() / late["revenue"].sum() * 100
early_blended_margin = early["gross_margin"].sum() / early["revenue"].sum() * 100
late_blended_margin = late["gross_margin"].sum() / late["revenue"].sum() * 100

if (late_b2b_share - early_b2b_share) > 8 and (early_blended_margin - late_blended_margin) > 1.5:
    annual_revenue = sales_df["revenue"].sum()
    margin_impact = (early_blended_margin - late_blended_margin) / 100 * annual_revenue

    insights.append({
        "flag_type": "CHANNEL_DRAG",
        "severity": "MEDIUM",
        "sku_id": "ALL",
        "product_name": "Portfolio-wide (channel mix)",
        "metric_current": round(late_blended_margin, 1),
        "metric_baseline": round(early_blended_margin, 1),
        "metric_change": round(late_blended_margin - early_blended_margin, 1),
        "est_annual_impact_inr": round(margin_impact, 0),
        "recommendation": f"B2B revenue share grew from {early_b2b_share:.0f}% to {late_b2b_share:.0f}% "
                           f"of total, pulling blended margin down {early_blended_margin - late_blended_margin:.1f} "
                           f"points (B2B carries lower margin than D2C). Recommend a D2C demand push "
                           f"or B2B price floor revision to protect blended margin.",
    })

# ---------------------------------------------------------------
# Compile and rank
# ---------------------------------------------------------------
insights_df = pd.DataFrame(insights)
severity_rank = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
insights_df["severity_rank"] = insights_df["severity"].map(severity_rank)
insights_df = insights_df.sort_values(["severity_rank", "est_annual_impact_inr"], ascending=[True, False])
insights_df = insights_df.drop(columns=["severity_rank"])
insights_df.insert(0, "report_week", latest_week.strftime("%Y-%m-%d"))
insights_df.insert(1, "insight_id", range(1, len(insights_df) + 1))

insights_df.to_csv("/home/claude/dashboard_project/insights_feed.csv", index=False)

print(f"Generated {len(insights_df)} flagged insights for week of {latest_week.date()}")
print("\n" + "="*100)
for _, row in insights_df.iterrows():
    print(f"\n[{row['severity']}] {row['flag_type']} — {row['product_name']}")
    print(f"  Impact: ₹{row['est_annual_impact_inr']:,.0f}")
    print(f"  → {row['recommendation']}")
print("\n" + "="*100)
print("\nSaved: insights_feed.csv")

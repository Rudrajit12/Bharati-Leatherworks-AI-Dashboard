# AI Executive Decision Center for Bharati Leatherworks

## Overview

This project demonstrates how analytics can move beyond reporting and become a decision-support system.

Bharati Leatherworks is a fictional leather goods manufacturer used as a business case study. The company sells 18 leather products across four categories:

* Bags
* Wallets
* Belts
* Accessories

through two sales channels:

* B2B Wholesale
* D2C E-Commerce

Using a year of synthetic transactional data, the project simulates how hidden operational and profitability issues can exist beneath seemingly healthy revenue growth.

Instead of focusing on descriptive reporting, the system automatically identifies business risks, estimates financial impact, and recommends corrective actions.

---

## Business Objective

Build an Executive Decision Intelligence System capable of answering:

* What happened?
* Why did it happen?
* How much money is at risk?
* What should management do next?

The goal is to help executives move from reporting to decision-making.

---

## Project Highlights

### Annual Business Volume

| Metric         | Value               |
| -------------- | ------------------- |
| Revenue        | ₹3.92 Cr            |
| Transactions   | 11,400+             |
| SKUs           | 18                  |
| Categories     | 4                   |
| Sales Channels | 2                   |
| Time Period    | Jul 2025 – Jun 2026 |

---

## Simulated Business Problems

Four realistic business issues were intentionally embedded into the data.

### 1. Margin Leakage

**Product:** Classic Bifold Wallet (Tan)

Supplier costs increased three times throughout the year while the selling price remained unchanged.

#### Result

* Margin compressed from approximately 58% to 48.6%
* Revenue appeared stable
* Profitability steadily deteriorated

#### Estimated Impact

₹2.75L annual profit leakage

---

### 2. Dead Stock

**Product:** Embossed Clutch (Maroon)

The product launched with strong initial demand but collapsed after week 10.

#### Result

* Demand fell 98%
* 222 units remained unsold
* Approximately 222 weeks of inventory cover

#### Estimated Impact

₹1.38L in tied-up working capital

---

### 3. Stockout Risk

**Product:** Everyday Tote (Black)

Demand grew organically over the final eight weeks while replenishment failed to keep pace.

#### Result

* Stock cover reduced to 1.7 weeks
* Revenue risk increased rapidly

#### Estimated Impact

₹7.35L annual revenue exposure

---

### 4. Channel Margin Drag

A gradual shift from D2C toward B2B sales altered the overall profitability profile.

#### Channel Mix

| Channel | Revenue Share |
| ------- | ------------- |
| B2B     | 41% → 51%     |
| D2C     | 59% → 49%     |

#### Margin Comparison

| Channel | Margin |
| ------- | ------ |
| D2C     | ~66%   |
| B2B     | ~48%   |

#### Result

Blended company margin declined by approximately 2–3 percentage points.

---

## Decision Intelligence Layer

A rule-based analytics engine evaluates the business every week and automatically generates alerts.

Examples include:

* Margin Leak Detection
* Stockout Risk Detection
* Dead Stock Detection
* Channel Profitability Drag
* Inventory Coverage Monitoring

Each alert includes:

* Severity
* Financial Impact
* Recommended Action

### Total Identified Exposure

Approximately ₹29.8L annually.

---

# Dashboard Overview

The dashboard is designed for executive decision-making.

---

## Executive Overview

Provides a high-level business snapshot.

Metrics:

* Total Revenue
* Gross Margin
* Margin %
* Units Sold
* Revenue at Risk
* Executive Health Score

---

## Revenue Intelligence

Visualizations include:

* Monthly Revenue Trend
* Revenue vs Margin Comparison
* Category Revenue Mix
* Channel Revenue Mix
* Seasonal Performance Analysis

Questions Answered:

* Is the business growing?
* Which categories drive revenue?
* Which channels contribute most?

---

## Profitability Center

Focuses on profit rather than sales.

Visualizations include:

* Margin Trend
* Margin Leakage Analysis
* Product Profitability Comparison
* Channel Profitability Analysis

Questions Answered:

* Where are we losing money?
* Which products need repricing?

---

## Product Intelligence

Provides SKU-level visibility.

Features:

* Top Products
* Pareto Analysis
* Revenue Contribution
* Product Health Ranking

Questions Answered:

* Which products matter most?
* Which products should be reviewed?

---

## Inventory Control Tower

Provides operational visibility.

Features:

* Inventory Health
* Weeks of Cover
* Stockout Risk Monitoring
* Dead Stock Detection
* Reorder Recommendations

Questions Answered:

* Which products need replenishment?
* Where is capital being locked up?

---

## Risk Radar

Centralized risk monitoring.

Risk Types:

* Margin Leak
* Stockout Risk
* Dead Stock
* Channel Drag

Each risk is quantified in rupees and ranked by priority.

---

## AI Action Center

The most important section of the dashboard.

Instead of showing data, it recommends actions.

Example:

**Urgent**

Increase Laptop Sleeve production.

Potential revenue protected:

₹1.95L/month

---

**Medium Priority**

Review Wallet pricing.

Potential profit recovery:

₹2.75L/year

---

**Growth Opportunity**

Increase D2C sales share.

Potential gain:

₹9.17L/year

---

# Dataset Structure

## 1. sales_transactions.csv

Daily transaction-level sales data.

Contains:

* Date
* SKU
* Category
* Channel
* Units Sold
* Revenue
* Cost
* Gross Margin

---

## 2. product_catalog.csv

Master product information.

Contains:

* SKU
* Product Name
* Category
* Base Cost
* Base Price

---

## 3. weekly_inventory.csv

Weekly inventory snapshots.

Contains:

* Stock Levels
* Reorder Activity
* Weeks of Cover

---

## 4. insights_feed.csv

Decision engine output.

Contains:

* Flag Type
* Severity
* Product
* Financial Impact
* Recommendation

---

## 5. Aggregated Tables

Created for dashboard performance.

### agg_monthly_summary.csv

Monthly KPIs.

### agg_category_monthly.csv

Category-level performance.

### agg_channel_monthly.csv

Channel-level performance.

### agg_sku_summary.csv

Product-level performance.

### agg_weekly_inventory.csv

Inventory analytics.

---

# Project Architecture

```text
Synthetic Data Generation
            │
            ▼
Daily Transactions
            │
            ▼
Inventory Simulation
            │
            ▼
Business Rule Engine
            │
            ▼
Insight Detection
            │
            ▼
Aggregated Analytics Tables
            │
            ▼
Executive Dashboard
            │
            ▼
Decision Recommendations
```

---

# Technology Stack

## Data Generation

* Python
* Pandas
* NumPy

## Analytics

* Pandas
* Business Rule Engine

## Dashboard

* HTML
* CSS
* JavaScript
* Plotly

## Visualization

* Plotly.js

---

# Key Skills Demonstrated

* Business Analytics
* Executive Reporting
* Customer Analytics
* Product Analytics
* Inventory Optimization
* Profitability Analysis
* Forecasting Readiness
* Decision Intelligence
* Dashboard Design
* Data Storytelling

---

# Future Improvements

* Demand Forecasting (Prophet / SARIMA)
* Inventory Forecasting
* Automated GPT-generated executive summaries
* Scenario Planning Engine
* Price Optimization Module
* Inventory Optimization Module
* AI Copilot for Business Questions

---

# Author

**Rudrajit Bhattacharyya**

AI Consultant | Customer Analytics | Forecasting & Optimization | Decision Intelligence

Focused on building analytics systems that translate data into business decisions.

# Business Methodology

## KPI Definitions

| KPI | Formula | Notes |
|---|---|---|
| Total Revenue | `SUM(Sales)` | Gross revenue after discounts applied |
| Total Profit | `SUM(Profit)` | Revenue minus cost of goods |
| Profit Margin | `Total Profit / Total Revenue` | Expressed as a percentage |
| Loss Order Rate | `Loss Orders / Total Orders` | Orders where Profit < 0 |
| Avg Order Value | `Total Revenue / Total Orders` | Per-order average |
| Avg Discount Rate | `AVG(Discount)` | Fraction (0–1); multiply by 100 for % |

## Profitability Classification

### Profit Margin Thresholds

| Margin | Classification |
|---|---|
| ≥ 15% | Healthy |
| 5% – 14.9% | Acceptable |
| 0% – 4.9% | Marginal |
| < 0% | Loss-making |

### Discount Risk Tiers

| Discount Range | Tier | Risk Level |
|---|---|---|
| 0% | No Discount | — |
| 1% – 15% | Low | Low |
| 16% – 30% | Medium | Moderate |
| 31% – 50% | High | High |
| > 50% | Very High | Critical |

> **Rule of thumb:** Orders with a discount above 30% are flagged as revenue-at-risk because empirical analysis shows that profit margins turn negative in most sub-categories at this threshold.

## Business Health Score

The platform computes a 0–100 health score as a quick summary for leadership:

```
Score = 100
  - max(0, (15 - margin_pct) × 2)        # penalise margins below 15%
  - min(30, loss_rate_pct × 0.8)          # penalise high loss-order rates
  - min(20, max(0, (avg_disc_pct - 15) × 1.5))  # penalise heavy discounting
  - count(loss_making_subcategories) × 3  # penalise structural loss categories
  Clamped to [0, 100]
```

| Score Range | Label |
|---|---|
| 70 – 100 | Healthy |
| 45 – 69 | Needs Attention |
| 0 – 44 | Critical |

## Feature Engineering

The following derived columns are added to the dataset during the pipeline:

| Column | Derivation |
|---|---|
| `Profit Margin` | `Profit / Sales` (0 when Sales = 0) |
| `Revenue Per Unit` | `Sales / Quantity` |
| `Days to Ship` | `Ship Date - Order Date` (clipped to ≥ 0) |
| `Is Loss` | `Profit < 0` (boolean) |
| `Is High Discount` | `Discount > HIGH_DISCOUNT_THRESHOLD` |
| `Discount Tier` | Binned: No Discount / Low / Medium / High / Very High |
| `Sales Tier` | Quartile-based: Low / Medium / High / Premium |
| `Year`, `Month`, `Quarter` | Extracted from Order Date |
| `YearMonth`, `YearQuarter` | Period strings for grouping |

## Analytical Approach

### Why SQLite?

SQLite is used as an in-session analytical layer to demonstrate SQL proficiency and enable clean, readable business queries (see `sql/` folder). It is not a persistent production database.

### Why Plotly?

Plotly provides interactive charts that allow business users to hover, zoom, and filter — behaviour that is not possible with static charting libraries.

### Discount-Margin Relationship

A linear relationship between discount rate and profit margin is modelled using `numpy.polyfit` (avoiding statsmodels/scipy dependencies). This trendline confirms the expected negative correlation: as discount increases, margin decreases sharply.

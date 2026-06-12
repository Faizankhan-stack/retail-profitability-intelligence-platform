# Retail Profitability Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?logo=plotly&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite%20Analytics-003B57?logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-Tested-0A9EDC?logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Overview

An end-to-end **retail profitability analytics platform** built with Python, SQL, pandas, Plotly, and Streamlit. The platform analyses retail sales data across four years, seven dashboard pages, and eight analytical SQL queries to identify revenue trends, profit leakage, discount risk, regional performance gaps, and product-level margin issues.

Designed to demonstrate production-grade analytics engineering skills for data analyst, business intelligence, and analytics engineering roles.

**Live Demo:** Coming soon (Streamlit Cloud deployment in progress)

---

## Business Problem

A multi-region US retail company generates strong top-line revenue across three product categories and four geographic regions — but profitability is inconsistent and poorly understood.

Key questions the platform answers:

- Where is the company losing margin and why?
- Which products are high-revenue but loss-making?
- How is discounting behaviour eroding profit?
- Which regions and states underperform, and by how much?
- What specific actions should leadership take to recover margin?

---

## Project Objective

Build an interactive analytics platform that enables business users to:

| Objective | Output |
|---|---|
| Monitor key performance indicators | Executive Overview dashboard with live KPI cards |
| Analyse revenue and profit trends | Monthly, quarterly, and annual charts with YoY growth |
| Evaluate regional performance | US choropleth map + state-level profit ranking |
| Detect underperforming products | Loss product identification and margin heatmap |
| Quantify discount risk | Revenue-at-risk calculation and tier analysis |
| Generate leadership recommendations | Health score gauge, prioritised actions, priority matrix |

---

## Dataset

### Primary Dataset — Kaggle Sample Superstore

This project uses the **Sample Superstore** dataset as its primary data source.

**Download here:** [Kaggle — Sample Superstore (Vivek468)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final)

After downloading, place the file at:

```
data/raw/superstore.csv
```

> **The CSV file is not included in this repository** (excluded via `.gitignore`).  
> You must download it from Kaggle before running the app.

### Dataset Schema

| Column | Type | Description |
|---|---|---|
| Order ID | string | Unique order identifier |
| Order Date | date | Date order was placed |
| Ship Date | date | Date order was shipped |
| Ship Mode | category | Shipping service level |
| Customer ID | string | Unique customer identifier |
| Segment | category | Consumer / Corporate / Home Office |
| Region | category | East / West / Central / South |
| Category | category | Furniture / Office Supplies / Technology |
| Sub-Category | category | 17 sub-categories |
| Sales | float | Revenue after discount |
| Quantity | int | Units ordered |
| Discount | float | Discount rate (0.0 – 1.0) |
| Profit | float | Profit on the line item |

Full column reference: [docs/data_dictionary.md](docs/data_dictionary.md)

### Optional Demo Data (Fallback Only)

If you want to explore the app without downloading from Kaggle, run:

```bash
python generate_data.py
```

This generates ~10,000 rows of **synthetic demo data** with realistic embedded patterns (seasonal spikes, loss-making sub-categories, discount risk). Use this **for testing or demonstration only**, not for drawing real business conclusions.

---

## Key Features

- **Interactive KPI dashboard** — Revenue, Profit, Margin %, Orders, YoY growth
- **Multi-year trend analysis** — Monthly/quarterly/annual patterns with rolling averages
- **Seasonality heatmap** — Month × Year revenue visualisation
- **US choropleth map** — State-level profit/loss visualisation
- **Product profitability drill-down** — Category → Sub-Category → Product level
- **Discount impact analysis** — Scatter plot, tier buckets, revenue-at-risk calculation
- **SQL business analysis** — 8 purpose-built SQLite queries across 3 query files
- **Business health score** — 0–100 composite metric for leadership briefings
- **Prioritised recommendation cards** — Data-backed action items with estimated impact
- **Impact-effort priority matrix** — Plotly scatter for initiative ranking
- **Sidebar filters** — Year, Region, Segment, Category — all pages independently filterable
- **Streamlit Cloud ready** — `app/main.py` entry point, `.streamlit/config.toml` committed

---

## Dashboard Pages

| # | Page | Key Visualisations |
|---|---|---|
| Home | Landing Page | Platform overview, architecture diagram, tech stack |
| 1 | Executive Overview | KPI cards, revenue/profit trend, category donut, region bars |
| 2 | Sales Trends | Monthly trend, 3-month rolling avg, seasonality heatmap, quarterly chart |
| 3 | Regional Performance | US choropleth, region margin bars, segment mix, top/bottom state tables |
| 4 | Product Profitability | Sub-category profit bar, sales vs margin scatter, margin heatmap, loss products |
| 5 | Discount Impact | Discount-margin scatter, tier analysis bars, box plot, revenue-at-risk |
| 6 | Business Recommendations | Health score gauge, action cards, priority matrix, SQL results |

---

## Tools and Technologies

| Category | Tools |
|---|---|
| Language | Python 3.11 / 3.12 |
| Dashboard | Streamlit |
| Charts | Plotly (interactive), Matplotlib, Seaborn |
| Data | pandas, NumPy |
| Database | SQLite (stdlib) |
| Machine Learning | scikit-learn (available for extensions) |
| Notebooks | Jupyter |
| Testing | pytest |
| Config | python-dotenv |
| Export | openpyxl |

---

## Architecture

```
Kaggle Superstore CSV  (data/raw/superstore.csv)
           |
    src/data_loader.py          Schema validation, CSV loading
           |
    src/data_cleaning.py        Type casting, null removal, sanity checks
           |
    src/feature_engineering.py  Profit margin, discount tiers, seasonality columns
           |
    ┌──────────────────────────────────────┐
    │  src/kpi_calculations.py             │  Business KPI functions
    │  src/sql_analysis.py                 │  SQLite queries (8 business queries)
    │  src/charts.py                       │  Reusable Plotly figure factory
    │  src/config.py                       │  Centralised paths + constants
    │  src/utils.py                        │  Shared formatting helpers
    └──────────────────────────────────────┘
           |
    app/main.py                 Landing page (Streamlit entry point)
    app/pages/1-6               Multi-page interactive dashboard
           |
    Streamlit Cloud             Deployment target
```

---

## Folder Structure

```
retail-profitability-intelligence-platform/
├── app/
│   ├── main.py                        # Entry point — landing page
│   └── pages/
│       ├── 1_executive_overview.py
│       ├── 2_sales_trends.py
│       ├── 3_regional_performance.py
│       ├── 4_product_profitability.py
│       ├── 5_discount_impact.py
│       └── 6_recommendations.py
├── data/
│   ├── raw/
│   │   └── .gitkeep                   # Place superstore.csv here (not committed)
│   └── processed/
│       └── .gitkeep                   # SQLite DB written here at runtime
├── notebooks/
│   ├── 01_data_quality_check.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   └── 03_insight_summary.ipynb
├── sql/
│   ├── 01_kpi_queries.sql
│   ├── 02_profitability_queries.sql
│   └── 03_discount_analysis_queries.sql
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── data_cleaning.py
│   ├── feature_engineering.py
│   ├── kpi_calculations.py
│   ├── sql_analysis.py
│   ├── charts.py
│   └── utils.py
├── tests/
│   └── test_kpi_calculations.py
├── images/
│   └── .gitkeep                       # Add screenshots here
├── docs/
│   ├── project_overview.md
│   ├── business_methodology.md
│   ├── data_dictionary.md
│   └── deployment_guide.md
├── .streamlit/
│   └── config.toml
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── run_app.ps1
└── generate_data.py                   # Optional demo data generator
```

---

## Setup and Installation

### Prerequisites

- Python **3.11** or **3.12** (recommended)
- pip

> Python 3.11/3.12 are the recommended versions for full compatibility with all dependencies.

### Step 1 — Clone the Repository

```bash
git clone https://github.com/<your-username>/retail-profitability-intelligence-platform.git
cd retail-profitability-intelligence-platform
```

### Step 2 — Create a Virtual Environment

```bash
# macOS / Linux
python3.12 -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Add the Dataset

**Option A — Kaggle Superstore (recommended)**

1. Download [Sample Superstore](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) from Kaggle
2. Rename the file to `superstore.csv` if needed
3. Place it at `data/raw/superstore.csv`

**Option B — Synthetic Demo Data (testing / exploration only)**

```bash
python generate_data.py
```

### Step 5 — Run the App

```bash
streamlit run app/main.py
```

On **Windows PowerShell**, use the included launcher:

```powershell
.\run_app.ps1
```

Open **http://localhost:8501** in your browser.

---

## Running Tests

```bash
pytest tests/ -v
```

Expected output:

```
39 passed in ~1s
```

The test suite covers:
- Data cleaning (7 tests) — type casting, null removal, edge cases
- Feature engineering (7 tests) — derived columns, discount tiers, zero-sales edge case
- KPI calculations (16 tests) — totals, margins, trend functions, YoY growth
- SQL analysis (6 tests) — connection, table creation, query correctness

---

## SQL Analysis

Three standalone SQL query files in `sql/` document the business queries:

| File | Queries |
|---|---|
| `01_kpi_queries.sql` | Total KPIs, annual growth, monthly/quarterly trends, loss order rate, segment performance |
| `02_profitability_queries.sql` | Category/sub-category ranking, loss products, regional/state profit, ship mode analysis |
| `03_discount_analysis_queries.sql` | Discount tier analysis, revenue at risk, category discount profile, monthly discount trend |

At runtime, the app loads the cleaned dataset into an in-session **SQLite database** and executes 8 business queries. Results are displayed in the Recommendations page SQL expanders.

---

## Data Cleaning Pipeline

`src/data_cleaning.py` applies the following transformations:

| Step | Action |
|---|---|
| Date parsing | Convert `Order Date` and `Ship Date` from `MM/DD/YYYY` strings to `datetime` |
| Type coercion | Cast `Sales`, `Profit`, `Discount`, `Quantity` to numeric |
| Null removal | Drop rows where any of `Order Date`, `Ship Date`, `Sales`, `Profit` are null |
| Range validation | Remove rows with negative Sales, Discount outside [0, 1], Quantity < 1 |
| Whitespace stripping | Strip leading/trailing whitespace from all categorical columns |

`src/feature_engineering.py` then adds: Profit Margin, Days to Ship, Is Loss flag, Is High Discount flag, Discount Tier, Sales Tier, Year/Month/Quarter/YearMonth/YearQuarter columns.

---

## Business Recommendations

The platform generates a **Business Health Score** (0–100) and a set of prioritised action items:

| Score Range | Status |
|---|---|
| 70 – 100 | Healthy |
| 45 – 69 | Needs Attention |
| 0 – 44 | Critical |

The health score penalises:
- Profit margins below 15%
- High loss-order rates
- Average discounts above 15%
- Presence of loss-making sub-categories

Recommendations are categorised as Critical, High Priority, or Opportunity, with estimated business impact for each.

See [docs/business_methodology.md](docs/business_methodology.md) for full scoring methodology.

---

## Deployment — Streamlit Cloud

1. Fork or push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repository
4. Set **Main file path** to `app/main.py`
5. Click **Deploy**

> **Dataset note**: The Kaggle CSV is not committed. For Streamlit Cloud, run `python generate_data.py` locally, commit `data/raw/superstore.csv` to a **private** fork, or configure Streamlit Secrets to load from cloud storage.

See [docs/deployment_guide.md](docs/deployment_guide.md) for full instructions.

---

## Screenshots

> Screenshots will be added after the first live deployment.  
> Place images in `images/` and link them here.

---

## Skills Demonstrated

This project demonstrates the following skills relevant to **Data Analyst**, **Business Intelligence Engineer**, and **Analytics Engineering** roles:

| Skill Area | Evidence |
|---|---|
| Python (pandas, NumPy) | Full ETL pipeline — loading, cleaning, feature engineering |
| SQL | 8+ business queries across 3 files, executed via SQLite |
| Data Visualisation | 10+ interactive Plotly charts — dual-axis, choropleth, scatter, heatmap |
| Dashboard Development | Streamlit multi-page app with sidebar filters and KPI cards |
| Analytics Engineering | Modular `src/` pipeline — loader → cleaner → features → KPIs → charts |
| Business Intelligence | KPI design, health scoring, discount risk quantification |
| Software Engineering | pytest test suite (39 tests), `from __future__ import annotations`, config centralisation |
| GitHub Portfolio | Clean structure, `.gitignore`, documentation, MIT licence |
| Deployment | Streamlit Cloud-ready `app/main.py` entry point and `config.toml` |

---

## Resume Bullet Points

Copy and customise these for your resume:

- Built an end-to-end retail profitability analytics platform using Python, pandas, SQL, Plotly, and Streamlit — analysing 10,000+ orders across 4 years, 3 categories, and 4 US regions
- Engineered a modular Python pipeline (data loading → cleaning → feature engineering → KPIs → SQL → charts) following analytics engineering best practices
- Designed 6 interactive dashboard pages with 10+ Plotly charts including a US choropleth, discount-margin scatter, and seasonality heatmap
- Wrote 8 SQL business queries in SQLite identifying loss-making products, regional margin gaps, and discount risk exposure
- Developed a data-driven Business Health Score (0–100) and prioritised recommendation system to support executive decision-making
- Built a 39-test pytest suite covering data cleaning, KPI calculations, and SQL query correctness

---

## LinkedIn Project Description

**Retail Profitability Intelligence Platform**  
*Python | SQL | Streamlit | Plotly | pandas | pytest*

Built an end-to-end retail analytics platform to analyse 10,000+ orders and identify where a multi-region retail company is losing profitability. The platform includes 6 interactive dashboard pages, a modular Python pipeline, 8 SQL business queries, a Business Health Score, and a prioritised recommendation engine. Developed using analytics engineering best practices with a 39-test pytest suite.

---

## Future Improvements

- [ ] Add forecasting (Prophet or ARIMA) for revenue predictions
- [ ] Add customer lifetime value (CLV) analysis
- [ ] Add cohort analysis for repeat purchase behaviour
- [ ] Add PDF export for the Recommendations page
- [ ] Add CSV data upload via Streamlit file uploader
- [ ] Deploy to Streamlit Community Cloud with live URL
- [ ] Add GitHub Actions CI/CD pipeline for automated testing

---

## Documentation

| Document | Description |
|---|---|
| [Project Overview](docs/project_overview.md) | Goals, architecture, and key findings |
| [Business Methodology](docs/business_methodology.md) | KPI definitions, health score, discount tiers |
| [Data Dictionary](docs/data_dictionary.md) | Full column reference for raw and engineered fields |
| [Deployment Guide](docs/deployment_guide.md) | Local setup and Streamlit Cloud instructions |

---

## Author

**Faizan**  
Data Analytics Engineer

- GitHub: [github.com/your-username](https://github.com/your-username)
- LinkedIn: [linkedin.com/in/your-profile](https://linkedin.com/in/your-profile)

---

## License

This project is licensed under the [MIT License](LICENSE).

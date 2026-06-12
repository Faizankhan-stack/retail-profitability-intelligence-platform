# Data Dictionary

## Source Dataset

**Kaggle Sample Superstore** — a retail sales dataset widely used for business analytics projects.  
Download: https://www.kaggle.com/datasets/vivek468/superstore-dataset-final

Place the file at: `data/raw/superstore.csv`

---

## Raw Columns (Superstore Schema)

| Column | Type | Description | Example |
|---|---|---|---|
| `Order ID` | string | Unique order identifier | `CA-2021-152156` |
| `Order Date` | string (MM/DD/YYYY) | Date the order was placed | `11/08/2021` |
| `Ship Date` | string (MM/DD/YYYY) | Date the order was shipped | `11/11/2021` |
| `Ship Mode` | string | Shipping service level | `Second Class` |
| `Customer ID` | string | Unique customer identifier | `CG-12520` |
| `Customer Name` | string | Customer full name | `Claire Gute` |
| `Segment` | string | Customer segment | `Consumer` / `Corporate` / `Home Office` |
| `Country` | string | Country of delivery | `United States` |
| `City` | string | City of delivery | `Henderson` |
| `State` | string | US state of delivery | `Kentucky` |
| `Postal Code` | string | Delivery postal code | `42420` |
| `Region` | string | US geographic region | `East` / `West` / `Central` / `South` |
| `Product ID` | string | Unique product identifier | `FUR-BO-10001798` |
| `Category` | string | Product top-level category | `Furniture` / `Office Supplies` / `Technology` |
| `Sub-Category` | string | Product sub-category | `Bookcases` / `Chairs` / `Phones` |
| `Product Name` | string | Full product name | `Bush Somerset Collection Bookcase` |
| `Sales` | float | Revenue after discount applied | `261.96` |
| `Quantity` | int | Units ordered | `2` |
| `Discount` | float | Discount rate (0.0 – 1.0) | `0.0` |
| `Profit` | float | Profit on the order | `41.91` |

---

## Engineered Columns (Added by Pipeline)

| Column | Type | Description |
|---|---|---|
| `Profit Margin` | float | `Profit / Sales`; 0 when Sales = 0 |
| `Revenue Per Unit` | float | `Sales / Quantity` |
| `Days to Ship` | int | `Ship Date - Order Date` (days, ≥ 0) |
| `Is Loss` | bool | `True` when `Profit < 0` |
| `Is High Discount` | bool | `True` when `Discount > 0.30` |
| `Discount Tier` | category | No Discount / Low / Medium / High / Very High |
| `Sales Tier` | category | Low / Medium / High / Premium (quartile-based) |
| `Year` | int | Calendar year extracted from Order Date |
| `Month` | int | Calendar month (1–12) |
| `Quarter` | int | Calendar quarter (1–4) |
| `YearMonth` | string | Period string e.g. `2021-01` |
| `YearQuarter` | string | Period string e.g. `2021Q1` |

---

## Categorical Value Reference

### Segment
- `Consumer` — individual retail buyers (~52%)
- `Corporate` — business accounts (~30%)
- `Home Office` — home business buyers (~18%)

### Region
- `East` — Eastern US states
- `West` — Western US states
- `Central` — Midwestern states
- `South` — Southern states

### Ship Mode
- `Standard Class` — longest delivery (~50% of orders)
- `Second Class` — 4–6 days
- `First Class` — 1–3 days
- `Same Day` — same-day delivery

### Category / Sub-Category

| Category | Sub-Categories |
|---|---|
| Furniture | Bookcases, Chairs, Furnishings, Tables |
| Office Supplies | Appliances, Art, Binders, Envelopes, Fasteners, Labels, Paper, Storage, Supplies |
| Technology | Accessories, Copiers, Machines, Phones |

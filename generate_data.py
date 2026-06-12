"""
OPTIONAL DEMO / FALLBACK ONLY — generates synthetic Superstore-style data (~10,000 rows).

The primary dataset is the Kaggle Sample Superstore CSV. Only run this script if you
do not have access to the real dataset and want to explore the dashboards with demo data.

    python generate_data.py

Output: data/raw/superstore.csv  (synthetic — not for drawing real business conclusions)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

REGIONS = {
    "East":    ["New York", "Pennsylvania", "New Jersey", "Virginia", "Massachusetts",
                "North Carolina", "Indiana", "Maryland", "Ohio", "Connecticut"],
    "West":    ["California", "Washington", "Oregon", "Colorado", "Arizona",
                "Nevada", "Utah", "New Mexico"],
    "Central": ["Texas", "Illinois", "Michigan", "Wisconsin", "Missouri",
                "Kansas", "Iowa", "Oklahoma"],
    "South":   ["Florida", "Georgia", "Alabama", "Tennessee", "Louisiana",
                "Mississippi", "Arkansas", "South Carolina"],
}

STATE_CITIES = {
    "New York": ["New York City", "Buffalo", "Albany", "Rochester"],
    "Pennsylvania": ["Philadelphia", "Pittsburgh", "Allentown"],
    "New Jersey": ["Newark", "Jersey City", "Trenton"],
    "Virginia": ["Virginia Beach", "Norfolk", "Richmond"],
    "Massachusetts": ["Boston", "Worcester", "Springfield"],
    "North Carolina": ["Charlotte", "Raleigh", "Greensboro"],
    "Indiana": ["Indianapolis", "Fort Wayne", "Evansville"],
    "Maryland": ["Baltimore", "Annapolis", "Rockville"],
    "Ohio": ["Columbus", "Cleveland", "Cincinnati"],
    "Connecticut": ["Bridgeport", "New Haven", "Hartford"],
    "California": ["Los Angeles", "San Francisco", "San Diego", "San Jose"],
    "Washington": ["Seattle", "Spokane", "Tacoma"],
    "Oregon": ["Portland", "Eugene", "Salem"],
    "Colorado": ["Denver", "Colorado Springs", "Aurora"],
    "Arizona": ["Phoenix", "Tucson", "Mesa"],
    "Nevada": ["Las Vegas", "Reno", "Henderson"],
    "Utah": ["Salt Lake City", "Provo", "Ogden"],
    "New Mexico": ["Albuquerque", "Santa Fe", "Las Cruces"],
    "Texas": ["Houston", "Dallas", "San Antonio", "Austin"],
    "Illinois": ["Chicago", "Aurora", "Naperville"],
    "Michigan": ["Detroit", "Grand Rapids", "Warren"],
    "Wisconsin": ["Milwaukee", "Madison", "Green Bay"],
    "Missouri": ["Kansas City", "St. Louis", "Springfield"],
    "Kansas": ["Wichita", "Overland Park", "Kansas City"],
    "Iowa": ["Des Moines", "Cedar Rapids", "Davenport"],
    "Oklahoma": ["Oklahoma City", "Tulsa", "Norman"],
    "Florida": ["Jacksonville", "Miami", "Tampa", "Orlando"],
    "Georgia": ["Atlanta", "Columbus", "Savannah"],
    "Alabama": ["Birmingham", "Montgomery", "Mobile"],
    "Tennessee": ["Nashville", "Memphis", "Knoxville"],
    "Louisiana": ["New Orleans", "Baton Rouge", "Shreveport"],
    "Mississippi": ["Jackson", "Gulfport", "Hattiesburg"],
    "Arkansas": ["Little Rock", "Fort Smith", "Fayetteville"],
    "South Carolina": ["Columbia", "Charleston", "Greenville"],
}

CATEGORIES = {
    "Furniture": {
        "Bookcases":  {"price_range": (80, 900),   "base_margin": 0.20, "avg_qty": 2},
        "Chairs":     {"price_range": (100, 1500),  "base_margin": 0.18, "avg_qty": 2},
        "Furnishings":{"price_range": (10, 200),    "base_margin": 0.27, "avg_qty": 3},
        "Tables":     {"price_range": (150, 2000),  "base_margin": 0.04, "avg_qty": 1},
    },
    "Office Supplies": {
        "Appliances": {"price_range": (40, 400),    "base_margin": 0.22, "avg_qty": 2},
        "Art":        {"price_range": (5, 80),      "base_margin": 0.30, "avg_qty": 4},
        "Binders":    {"price_range": (2, 200),     "base_margin": 0.32, "avg_qty": 3},
        "Envelopes":  {"price_range": (3, 30),      "base_margin": 0.35, "avg_qty": 5},
        "Fasteners":  {"price_range": (2, 20),      "base_margin": 0.34, "avg_qty": 6},
        "Labels":     {"price_range": (5, 40),      "base_margin": 0.38, "avg_qty": 4},
        "Paper":      {"price_range": (10, 100),    "base_margin": 0.36, "avg_qty": 5},
        "Storage":    {"price_range": (20, 300),    "base_margin": 0.25, "avg_qty": 3},
        "Supplies":   {"price_range": (5, 60),      "base_margin": 0.28, "avg_qty": 4},
    },
    "Technology": {
        "Accessories":{"price_range": (20, 500),    "base_margin": 0.28, "avg_qty": 2},
        "Copiers":    {"price_range": (500, 8000),  "base_margin": 0.38, "avg_qty": 1},
        "Machines":   {"price_range": (200, 3000),  "base_margin": 0.15, "avg_qty": 1},
        "Phones":     {"price_range": (80, 1200),   "base_margin": 0.25, "avg_qty": 2},
    },
}

PRODUCT_NAMES = {
    "Bookcases": ["Bush Somerset Collection Bookcase", "Sauder 5-Shelf Bookcase",
                  "O'Sullivan 3-Shelf Bookcase", "Concepts in Wood 4-Shelf Bookcase"],
    "Chairs": ["Hon 4070 Series Task Chair", "Iceberg OfficeWorks Chair",
               "Global High-Back Manager Chair", "Bevis Round Table Chair"],
    "Furnishings": ["Eldon Fold N Roll Cart", "Sanford Canvas Series Memo Board",
                    "Howard Miller 11 Piece Office Set", "Fiskars 8 Scissors"],
    "Tables": ["Chromcraft Round Conference Tables", "Bretford CR4500 Mobi Cart",
               "Bevis 36x72 Conference Table", "Harbour Creations Folding Table"],
    "Appliances": ["Hoover Portapower Vacuum", "Belkin Mini Travel Hub",
                   "Holmes Replacement Filter", "Tennsco Steel Storage Cabinet"],
    "Art": ["Avery 49", "Faber-Castell PITT Artist Pens",
            "Imation Disc Stakka Storage", "Sanford Sharpie Markers"],
    "Binders": ["Avery Durable Slant Ring Binder", "Wilson Jones 200 Series Binders",
                "Cardinal Slant-D Ring Binder", "Ibico ProClick Binding System"],
    "Envelopes": ["Kraft Clasp Envelopes", "Poly String & Button Envelopes",
                  "Office Portfolio Envelopes", "Staple Envelopes"],
    "Fasteners": ["Swingline SmartTouch Stapler", "Universal Standard Staples",
                  "Clips and Staples Set", "Universal Paper Clips"],
    "Labels": ["Avery Self-Adhesive File Folder Labels", "Avery Shipping Labels",
               "Avery Laser Labels", "Xerox Color Laser Labels"],
    "Paper": ["Xerox 4200 Series Multi-Use Copy Paper", "Hammermill Copy Plus Paper",
              "Staple Copy Paper", "Avery Index Maker Clear Label Dividers"],
    "Storage": ["Storex Durable Binder", "Bankers Box Fireproof Storage Box",
                "Eldon Mobile Organizer", "Smead File Jackets"],
    "Supplies": ["Dixon Ticonderoga Pencils", "BIC Round Stic Ballpoint Pens",
                 "Sanford Liquid Expo Markers", "Post-it Note Pads"],
    "Accessories": ["Logitech G700s Rechargeable Gaming Mouse", "Logitech Wireless Combo",
                    "Plantronics CS510 Headset", "Kensington Trackball Mouse"],
    "Copiers": ["Hewlett Packard LaserJet 3310 Copier", "Canon imageCLASS MF4880dw",
                "Xerox DocuMate 520", "HP LaserJet Pro 400"],
    "Machines": ["Cisco SPA 501G IP Phone", "Sharp AL-1530CS Digital Copier",
                 "Ativa Heavy Duty Micro-Cut Shredder", "Fellowes C-40 Shredder"],
    "Phones": ["Samsung Galaxy S5", "Apple iPhone", "Motorola Smart Phone",
               "AT&T CL84215 DECT 6.0 Phone"],
}

SHIP_MODES = ["First Class", "Same Day", "Second Class", "Standard Class"]
SHIP_MODE_WEIGHTS = [0.15, 0.05, 0.30, 0.50]
SHIP_MODE_DAYS = {"First Class": 2, "Same Day": 0, "Second Class": 4, "Standard Class": 6}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_WEIGHTS = [0.52, 0.30, 0.18]

DISCOUNT_LEVELS = [0.0, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80]
DISCOUNT_WEIGHTS = [0.35, 0.12, 0.12, 0.15, 0.12, 0.06, 0.04, 0.02, 0.01, 0.01]

START_DATE = datetime(2021, 1, 1)
END_DATE = datetime(2024, 12, 31)
N_ROWS = 9994


def random_date(start, end):
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)


def seasonal_weight(dt):
    """Higher probability in Q4 (Oct-Dec) for seasonality."""
    if dt.month in [11, 12]:
        return 1.6
    if dt.month in [10]:
        return 1.2
    if dt.month in [1, 2]:
        return 0.7
    return 1.0


def generate_order_dates(n):
    dates = []
    date_range = [(START_DATE + timedelta(days=i)) for i in range((END_DATE - START_DATE).days + 1)]
    weights = [seasonal_weight(d) for d in date_range]
    total = sum(weights)
    weights = [w / total for w in weights]
    chosen = np.random.choice(len(date_range), size=n, p=weights)
    return [date_range[i] for i in chosen]


def generate_rows():
    rows = []
    order_dates = generate_order_dates(N_ROWS)

    customer_pool = [f"C-{str(i).zfill(5)}" for i in range(1, 801)]
    customer_names = [f"Customer {i}" for i in range(1, 801)]

    for i in range(N_ROWS):
        order_date = order_dates[i]
        ship_mode = np.random.choice(SHIP_MODES, p=SHIP_MODE_WEIGHTS)
        ship_days = SHIP_MODE_DAYS[ship_mode] + random.randint(0, 2)
        ship_date = order_date + timedelta(days=ship_days)

        region = np.random.choice(list(REGIONS.keys()), p=[0.25, 0.32, 0.22, 0.21])
        state = random.choice(REGIONS[region])
        city = random.choice(STATE_CITIES.get(state, ["Unknown"]))
        postal_code = str(random.randint(10000, 99999))

        segment = np.random.choice(SEGMENTS, p=SEGMENT_WEIGHTS)

        cust_idx = random.randint(0, len(customer_pool) - 1)
        customer_id = customer_pool[cust_idx]
        customer_name = customer_names[cust_idx]

        category = np.random.choice(
            list(CATEGORIES.keys()), p=[0.21, 0.46, 0.33]
        )
        sub_category = random.choice(list(CATEGORIES[category].keys()))
        meta = CATEGORIES[category][sub_category]

        product_name = random.choice(PRODUCT_NAMES[sub_category])
        product_id = f"{category[:3].upper()}-{sub_category[:2].upper()}-{str(random.randint(10000, 99999))}"

        price_lo, price_hi = meta["price_range"]
        base_price = round(np.random.uniform(price_lo, price_hi), 2)
        quantity = max(1, int(np.random.poisson(meta["avg_qty"])))

        discount = np.random.choice(DISCOUNT_LEVELS, p=DISCOUNT_WEIGHTS)

        # Tables and some Furniture get higher discount rates (embedded pattern)
        if sub_category == "Tables":
            discount = np.random.choice([0.3, 0.4, 0.5, 0.6, 0.7], p=[0.15, 0.25, 0.25, 0.20, 0.15])
        if sub_category == "Bookcases" and random.random() < 0.3:
            discount = np.random.choice([0.3, 0.4, 0.5], p=[0.4, 0.4, 0.2])

        sales = round(base_price * quantity * (1 - discount), 2)

        # Profit = sales * margin; margin drops sharply with discount
        margin_hit = meta["base_margin"] - (discount * 1.2)
        profit = round(sales * margin_hit + np.random.normal(0, sales * 0.02), 2)

        # Region-level profitability adjustment (West slightly better)
        if region == "West":
            profit = round(profit * 1.05, 2)
        elif region == "South":
            profit = round(profit * 0.95, 2)

        order_id = f"CA-{order_date.year}-{str(random.randint(100000, 999999))}"

        rows.append({
            "Order ID": order_id,
            "Order Date": order_date.strftime("%m/%d/%Y"),
            "Ship Date": ship_date.strftime("%m/%d/%Y"),
            "Ship Mode": ship_mode,
            "Customer ID": customer_id,
            "Customer Name": customer_name,
            "Segment": segment,
            "Country": "United States",
            "City": city,
            "State": state,
            "Postal Code": postal_code,
            "Region": region,
            "Product ID": product_id,
            "Category": category,
            "Sub-Category": sub_category,
            "Product Name": product_name,
            "Sales": sales,
            "Quantity": quantity,
            "Discount": discount,
            "Profit": profit,
        })

    return rows


def main():
    print("Generating Superstore dataset...")
    rows = generate_rows()
    df = pd.DataFrame(rows)

    out_path = os.path.join("data", "raw", "superstore.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df.to_csv(out_path, index=False)

    print(f"Saved {len(df):,} rows -> {out_path}")
    print(f"Date range: {df['Order Date'].min()} – {df['Order Date'].max()}")
    print(f"Total Sales:  ${df['Sales'].sum():,.2f}")
    print(f"Total Profit: ${df['Profit'].sum():,.2f}")
    print(f"Profit Margin: {df['Profit'].sum() / df['Sales'].sum() * 100:.1f}%")
    print(f"Categories:\n{df['Category'].value_counts().to_string()}")
    print(f"Regions:\n{df['Region'].value_counts().to_string()}")


if __name__ == "__main__":
    main()

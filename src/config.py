"""
Centralised path and application configuration.
All other modules import from here so paths are defined in one place.
"""

import os

# ── Directory layout ───────────────────────────────────────────────────────────
# src/ is one level below project root, so ROOT_DIR climbs one level up.
ROOT_DIR           = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR           = os.path.join(ROOT_DIR, "data")
RAW_DATA_DIR       = os.path.join(DATA_DIR, "raw")
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, "processed")

# ── Key file paths ────────────────────────────────────────────────────────────
# Place the Kaggle Sample Superstore CSV here before running the app.
RAW_DATA_PATH = os.path.join(RAW_DATA_DIR, "superstore.csv")

# SQLite database written at runtime during the session.
DB_PATH = os.path.join(PROCESSED_DATA_DIR, "retail.db")

# ── Application constants ─────────────────────────────────────────────────────
APP_TITLE       = "Retail Profitability Intelligence Platform"
APP_ICON        = "📊"
DATE_FORMAT     = "%m/%d/%Y"

# Minimum data rows required before the app considers the dataset valid.
MIN_ROWS        = 100

# Discount threshold (as a fraction) above which an order is flagged as risky.
HIGH_DISCOUNT_THRESHOLD = 0.30

"""Loads raw CSV into a DataFrame and performs basic schema validation."""

from __future__ import annotations
import os
import pandas as pd
from src.config import RAW_DATA_PATH

REQUIRED_COLUMNS = [
    "Order ID", "Order Date", "Ship Date", "Ship Mode",
    "Customer ID", "Customer Name", "Segment", "Country",
    "City", "State", "Postal Code", "Region",
    "Product ID", "Category", "Sub-Category", "Product Name",
    "Sales", "Quantity", "Discount", "Profit",
]


def load_raw(path: str = RAW_DATA_PATH) -> pd.DataFrame:
    """
    Read the Superstore CSV and verify required columns are present.

    Download the dataset from Kaggle:
    https://www.kaggle.com/datasets/vivek468/superstore-dataset-final
    and place it at  data/raw/superstore.csv
    (or run  python generate_data.py  to use synthetic demo data).
    """
    path = os.path.abspath(path)
    if not os.path.exists(path):
        raise FileNotFoundError(
            "\n"
            "Dataset not found.\n"
            "\n"
            "To fix this, choose one of the following options:\n"
            "\n"
            "  Option A — Kaggle dataset (recommended):\n"
            "    1. Download 'Sample Superstore' from Kaggle:\n"
            "       https://www.kaggle.com/datasets/vivek468/superstore-dataset-final\n"
            "    2. Rename the file to superstore.csv if needed\n"
            "    3. Place it at:  data/raw/superstore.csv\n"
            "\n"
            "  Option B — Synthetic demo data (for testing only):\n"
            "    Run:  python generate_data.py\n"
            "\n"
            f"Expected path: {path}\n"
        )
    df = pd.read_csv(path, dtype={"Postal Code": str})
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in dataset: {missing}")
    return df

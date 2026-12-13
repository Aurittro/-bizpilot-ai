"""Loading, validation and feature engineering for BizPilot sales data."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "date", "order_id", "customer_id", "region", "category", "product",
    "units_sold", "unit_price", "unit_cost", "marketing_spend",
}


def prepare_sales_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize a sales CSV; return a copy with derived metrics."""
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    data = frame.copy()
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    if data["date"].isna().any():
        raise ValueError("The date column contains invalid or empty dates.")

    numeric = ["units_sold", "unit_price", "unit_cost", "marketing_spend"]
    for column in numeric:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any():
            raise ValueError(f"The {column} column must contain valid numbers.")
    if (data["units_sold"] < 0).any() or (data["unit_price"] < 0).any() or (data["unit_cost"] < 0).any() or (data["marketing_spend"] < 0).any():
        raise ValueError("Units, prices, costs and marketing spend cannot be negative.")

    for column in ["order_id", "customer_id", "region", "category", "product"]:
        data[column] = data[column].astype("string").str.strip()
        if data[column].isna().any() or data[column].eq("").any():
            raise ValueError(f"The {column} column contains empty values.")

    data["revenue"] = data["units_sold"] * data["unit_price"]
    data["profit"] = data["units_sold"] * (data["unit_price"] - data["unit_cost"]) - data["marketing_spend"]
    data["date"] = data["date"].dt.normalize()
    return data.sort_values("date").reset_index(drop=True)


def load_sales_csv(path: str | Path) -> pd.DataFrame:
    """Load and prepare sales data from a CSV path."""
    return prepare_sales_data(pd.read_csv(path))

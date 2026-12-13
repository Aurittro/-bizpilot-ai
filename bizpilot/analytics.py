"""Business KPIs, forecasting, customer segmentation and anomaly detection."""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor


def calculate_kpis(data: pd.DataFrame) -> dict[str, float | int]:
    if data.empty:
        return {"revenue": 0.0, "profit": 0.0, "orders": 0, "customers": 0, "aov": 0.0, "margin": 0.0}
    revenue = float(data["revenue"].sum())
    profit = float(data["profit"].sum())
    orders = int(data["order_id"].nunique())
    return {
        "revenue": revenue, "profit": profit, "orders": orders,
        "customers": int(data["customer_id"].nunique()),
        "aov": revenue / orders if orders else 0.0,
        "margin": profit / revenue * 100 if revenue else 0.0,
    }


def daily_revenue(data: pd.DataFrame) -> pd.DataFrame:
    result = data.groupby("date", as_index=False)["revenue"].sum()
    if result.empty:
        return pd.DataFrame(columns=["date", "revenue"])
    calendar = pd.date_range(result["date"].min(), result["date"].max(), freq="D")
    return (result.set_index("date").reindex(calendar, fill_value=0)
            .rename_axis("date").reset_index())


def forecast_revenue(data: pd.DataFrame, horizon: int = 14) -> pd.DataFrame:
    """Forecast daily revenue with a calendar-feature Random Forest baseline."""
    if horizon < 1 or horizon > 90:
        raise ValueError("Forecast horizon must be between 1 and 90 days.")
    history = daily_revenue(data)
    if history.empty:
        return pd.DataFrame(columns=["date", "forecast"])
    if len(history) < 14:
        baseline = float(history["revenue"].tail(7).mean())
        future = pd.date_range(history["date"].max() + pd.Timedelta(days=1), periods=horizon)
        return pd.DataFrame({"date": future, "forecast": [baseline] * horizon})

    def features(dates: pd.Series | pd.DatetimeIndex) -> np.ndarray:
        idx = pd.DatetimeIndex(dates)
        return np.column_stack([
            idx.dayofweek, idx.day, idx.month, idx.dayofyear,
            np.sin(2 * np.pi * idx.dayofyear / 365.25),
            np.cos(2 * np.pi * idx.dayofyear / 365.25),
        ])

    model = RandomForestRegressor(n_estimators=160, min_samples_leaf=2, random_state=42)
    model.fit(features(history["date"]), history["revenue"])
    future = pd.date_range(history["date"].max() + pd.Timedelta(days=1), periods=horizon)
    predictions = np.maximum(model.predict(features(future)), 0)
    return pd.DataFrame({"date": future, "forecast": predictions})


def segment_customers(data: pd.DataFrame) -> pd.DataFrame:
    """Create simple RFM-style customer groups from observed transactions."""
    if data.empty:
        return pd.DataFrame(columns=["customer_id", "recency_days", "orders", "spend", "segment"])
    reference = data["date"].max() + pd.Timedelta(days=1)
    rfm = data.groupby("customer_id").agg(
        last_purchase=("date", "max"),
        orders=("order_id", "nunique"),
        spend=("revenue", "sum"),
    ).reset_index()
    rfm["recency_days"] = (reference - rfm["last_purchase"]).dt.days
    spend_cut = rfm["spend"].quantile(0.75)
    order_cut = rfm["orders"].quantile(0.75)
    recent_cut = rfm["recency_days"].median()
    conditions = [
        (rfm["spend"] >= spend_cut) & (rfm["orders"] >= order_cut) & (rfm["recency_days"] <= recent_cut),
        (rfm["recency_days"] > recent_cut),
        (rfm["orders"] <= rfm["orders"].median()),
    ]
    rfm["segment"] = np.select(conditions, ["Loyal high-value", "At risk", "New / occasional"], default="Regular")
    return rfm[["customer_id", "recency_days", "orders", "spend", "segment"]].sort_values("spend", ascending=False)


def detect_anomalies(data: pd.DataFrame, contamination: float = 0.08) -> pd.DataFrame:
    """Flag unusual daily revenue observations with Isolation Forest."""
    daily = daily_revenue(data)
    if len(daily) < 10 or daily["revenue"].nunique() < 2:
        daily["anomaly"] = False
        return daily
    model = IsolationForest(contamination=contamination, random_state=42)
    daily["anomaly"] = model.fit_predict(daily[["revenue"]]) == -1
    return daily

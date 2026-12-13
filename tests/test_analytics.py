import pandas as pd
import pytest

from bizpilot.analytics import calculate_kpis, daily_revenue, detect_anomalies, forecast_revenue, segment_customers
from bizpilot.data import prepare_sales_data


@pytest.fixture
def sales():
    dates = pd.date_range("2025-01-01", periods=30, freq="D")
    rows = []
    for i, date in enumerate(dates):
        rows.append({
            "date": date, "order_id": f"O{i}", "customer_id": f"C{i % 8}",
            "region": "Dhaka" if i % 2 else "Rajshahi", "category": "Tech",
            "product": "Keyboard", "units_sold": 2, "unit_price": 100 + i,
            "unit_cost": 60, "marketing_spend": 5,
        })
    return prepare_sales_data(pd.DataFrame(rows))


def test_prepare_calculates_revenue_and_profit(sales):
    assert sales.loc[0, "revenue"] == 200
    assert sales.loc[0, "profit"] == 75


def test_missing_columns_raise():
    with pytest.raises(ValueError, match="Missing required columns"):
        prepare_sales_data(pd.DataFrame({"date": ["2025-01-01"]}))


def test_kpis_are_consistent(sales):
    kpis = calculate_kpis(sales)
    assert kpis["orders"] == 30
    assert kpis["customers"] == 8
    assert kpis["revenue"] == sales["revenue"].sum()


def test_daily_revenue_and_forecast(sales):
    assert len(daily_revenue(sales)) == 30
    forecast = forecast_revenue(sales, 7)
    assert len(forecast) == 7
    assert (forecast["forecast"] >= 0).all()


def test_customer_segments_cover_all_customers(sales):
    segments = segment_customers(sales)
    assert len(segments) == sales["customer_id"].nunique()
    assert segments["segment"].notna().all()


def test_anomaly_detection_returns_boolean_flags(sales):
    result = detect_anomalies(sales)
    assert len(result) == 30
    assert result["anomaly"].dtype == bool

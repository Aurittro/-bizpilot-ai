# Architecture

BizPilot AI uses a simple, modular application architecture.

```text
CSV sample / user upload
        |
        v
bizpilot.data (validation + feature engineering)
        |
        v
Pandas prepared sales table
        |
        +--> bizpilot.analytics
        |       +--> KPIs and daily aggregates
        |       +--> Random Forest revenue forecast
        |       +--> RFM-style customer segmentation
        |       +--> Isolation Forest anomaly flags
        |
        +--> bizpilot.assistant (aggregate metrics only)
        |
        v
app.py (Streamlit tabs + Plotly visualizations)
```

## Design choices

- **Separation of concerns:** data preparation, analytics and assistant logic are isolated from the UI.
- **Reproducibility:** machine-learning models use fixed random seeds.
- **Graceful degradation:** the app remains useful without an OpenAI API key.
- **Privacy-aware prompting:** the assistant receives aggregate KPI values rather than raw customer-level records.
- **Input validation:** required columns, date parsing, numeric fields and non-negative amounts are checked before analysis.

## Known limitations

The forecasting model is a demonstration baseline, not a production forecasting system. It does not currently run rolling-origin backtests or account for holidays, promotions, stockouts or external events. The segmentation rules are interpretable heuristics rather than learned clusters. Production use would require access controls, monitoring, audit logs, validated data pipelines and business-owner review.

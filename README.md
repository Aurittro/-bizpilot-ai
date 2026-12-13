# BizPilot AI — Enterprise Business Intelligence & Decision Assistant

> Turn business data into clear decisions with machine learning, analytics, and an AI-powered business copilot.

**Created by Aurittro Hossain** · Python · Streamlit · Scikit-learn · Plotly

BizPilot AI is a portfolio-ready decision-support application for small and medium-sized businesses. It transforms sales records into an interactive dashboard, forecasts near-term revenue, groups customers into actionable segments, flags unusual sales days, and answers business questions using an optional generative-AI connection.

![BizPilot AI dashboard preview](docs/dashboard-preview.svg)

## Why this project?

Business teams often have sales data but lack a simple way to turn it into action. BizPilot AI brings several practical capabilities into one lightweight application:

- **Business intelligence:** revenue, profit, orders, average order value, category and regional performance.
- **Machine learning:** short-term revenue forecasting with a Random Forest model.
- **Customer analytics:** RFM-inspired customer segmentation.
- **Anomaly detection:** Isolation Forest identifies unusual daily revenue patterns.
- **Generative AI:** optional OpenAI-powered question answering, with a local rule-based fallback when no API key is configured.
- **Data upload:** explore your own sales CSV using the documented schema.

## Features

| Module | What it does | Technology |
|---|---|---|
| Executive dashboard | Tracks revenue, profit, orders and average order value | Pandas, Plotly |
| Revenue forecasting | Estimates revenue for the next 14 days | Scikit-learn Random Forest |
| Customer segmentation | Groups customers by recency, frequency and spending | Pandas |
| Anomaly detection | Highlights unusually high or low sales days | Scikit-learn Isolation Forest |
| AI Business Copilot | Answers questions using current dashboard metrics | OpenAI API (optional) + local fallback |
| Data explorer | Uploads and inspects business sales records | Streamlit |

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/Aurittro/-bizpilot-ai.git
cd -bizpilot-ai
```

### 2. Create and activate a virtual environment

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

The app opens in your browser. It uses the included sample dataset by default, so you can explore it without configuring an API key.

## Optional: enable the generative-AI copilot

The dashboard, forecasting, segmentation and anomaly detection work without an API key. To enable OpenAI-backed answers:

1. Copy `.env.example` to `.env`.
2. Add your own API key to `OPENAI_API_KEY`.
3. Set `OPENAI_MODEL` to a model available to your account.
4. Restart Streamlit.

Never commit your `.env` file or expose an API key in screenshots, source code or public repositories. If the key is missing or the API request fails, BizPilot AI uses its local business-insight fallback.

## Use your own data

Use the sidebar uploader to provide a CSV file. The required columns are:

| Column | Description | Example |
|---|---|---|
| `date` | Order date | `2025-03-12` |
| `order_id` | Unique order identifier | `ORD-1001` |
| `customer_id` | Customer identifier | `CUST-014` |
| `region` | Sales region | `Dhaka` |
| `category` | Product category | `Electronics` |
| `product` | Product name | `Wireless Mouse` |
| `units_sold` | Units in the order | `2` |
| `unit_price` | Selling price per unit | `850` |
| `unit_cost` | Cost per unit | `510` |
| `marketing_spend` | Marketing cost attributed to the order | `35` |

Revenue and estimated profit are calculated by the application:

- **Revenue** = units sold × unit price
- **Estimated profit** = units sold × (unit price − unit cost) − marketing spend

Use consistent currencies and date formats in your own file. The included sample data is synthetic and is provided only for demonstration.

## Project structure

```text
-bizpilot-ai/
├── app.py                    # Streamlit application
├── bizpilot/
│   ├── __init__.py
│   ├── analytics.py          # KPIs, forecasting, segmentation, anomalies
│   ├── assistant.py          # Optional GenAI + local fallback
│   └── data.py               # CSV loading and validation
├── sample_data/
│   └── sales.csv             # Synthetic demonstration data
├── tests/
│   └── test_analytics.py     # Automated tests
├── docs/
│   ├── architecture.md
│   ├── data_dictionary.md
│   └── dashboard-preview.svg
├── .github/workflows/tests.yml
├── .env.example
├── .gitignore
├── LICENSE
└── requirements.txt
```

## Run the tests

```bash
pytest -q
```

## Architecture

The application follows a small, modular pipeline:

1. Load a sample or uploaded CSV.
2. Validate columns, normalize dates and calculate revenue/profit.
3. Generate KPIs and analytical outputs.
4. Render interactive visualizations in Streamlit.
5. Pass aggregated metrics—not raw customer records—to the optional AI copilot.

See [the architecture notes](docs/architecture.md) and [data dictionary](docs/data_dictionary.md).

## Responsible use and limitations

- The included dataset is synthetic, not real customer or company data.
- Forecasts are estimates, not guarantees. Seasonality, promotions, stockouts and external events can affect results.
- Anomaly flags indicate unusual patterns and should be reviewed by a person before action is taken.
- Customer segments are descriptive groups, not judgments about individuals.
- Do not upload confidential, personal or regulated data unless you have permission and an approved data-handling process.
- AI-generated answers may be incomplete or incorrect. Verify important business decisions against source records.

## Roadmap

- [ ] Connectors for approved ERP, CRM and spreadsheet sources.
- [ ] Forecast evaluation with rolling backtests and error metrics.
- [ ] Inventory and stockout risk analysis.
- [ ] Role-based access and audit logging for team deployments.
- [ ] More model monitoring and explainability.

## Author

**Aurittro Hossain**  
GitHub: [@Aurittro](https://github.com/Aurittro)

Built as an independent AI and business analytics portfolio project.

---

If you find this project useful, consider starring the repository.

"""BizPilot AI — interactive business intelligence dashboard."""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from bizpilot.analytics import calculate_kpis, daily_revenue, detect_anomalies, forecast_revenue, segment_customers
from bizpilot.assistant import answer_business_question
from bizpilot.data import load_sales_csv, prepare_sales_data

load_dotenv()
st.set_page_config(page_title="BizPilot AI | Business Intelligence", page_icon="📊", layout="wide")

st.markdown("""
<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
    .hero {padding: 1.35rem 1.5rem; border-radius: 16px; background: linear-gradient(115deg,#10243b,#1c5266); color: white; margin-bottom: 1rem;}
    .hero h1 {color: white; margin: 0; font-size: 2.1rem;}
    .hero p {color: #d9e8f2; margin: .35rem 0 0 0;}
    [data-testid="stMetric"] {background: #f4f7fb; border: 1px solid #e3eaf2; padding: 13px 15px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>📊 BizPilot AI</h1><p>Enterprise Business Intelligence & Decision Assistant · Built by Aurittro Hossain</p></div>', unsafe_allow_html=True)

@st.cache_data
def sample_data():
    return load_sales_csv(Path(__file__).parent / "sample_data" / "sales.csv")

with st.sidebar:
    st.title("Control Center")
    st.caption("Explore the demo data or bring your own sales records.")
    uploaded = st.file_uploader("Upload sales CSV", type=["csv"])
    if uploaded:
        try:
            raw = pd.read_csv(uploaded)
            data = prepare_sales_data(raw)
            st.success(f"Loaded {len(data):,} rows.")
        except Exception as exc:
            st.error(str(exc))
            data = sample_data()
    else:
        data = sample_data()
        st.info("Using the included synthetic sample dataset.")
    st.divider()
    st.caption("BizPilot AI · Portfolio MVP")
    st.caption("Forecasts and anomaly flags are decision-support estimates.")

kpis = calculate_kpis(data)
daily = daily_revenue(data)
tab_overview, tab_forecast, tab_customers, tab_anomalies, tab_copilot, tab_data = st.tabs([
    "Overview", "Revenue forecast", "Customers", "Anomaly detection", "AI copilot", "Data explorer"
])

with tab_overview:
    st.subheader("Executive overview")
    st.caption(f"Data coverage: {data['date'].min():%d %b %Y} – {data['date'].max():%d %b %Y}")
    c1,c2,c3,c4,c5 = st.columns(5)
    c1.metric("Revenue", f"{kpis['revenue']:,.0f}")
    c2.metric("Estimated profit", f"{kpis['profit']:,.0f}")
    c3.metric("Orders", f"{kpis['orders']:,}")
    c4.metric("Customers", f"{kpis['customers']:,}")
    c5.metric("Profit margin", f"{kpis['margin']:.1f}%")
    left,right = st.columns([1.6,1])
    with left:
        st.markdown("#### Daily revenue")
        st.plotly_chart(px.area(daily, x="date", y="revenue", template="plotly_white", labels={"date":"Date","revenue":"Revenue"}, color_discrete_sequence=["#2878a5"]), use_container_width=True)
    with right:
        st.markdown("#### Revenue by category")
        category = data.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        st.plotly_chart(px.pie(category, names="category", values="revenue", hole=.55, template="plotly_white"), use_container_width=True)
    left,right = st.columns(2)
    with left:
        st.markdown("#### Regional performance")
        region = data.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=True)
        st.plotly_chart(px.bar(region, x="revenue", y="region", orientation="h", template="plotly_white", labels={"region":"Region","revenue":"Revenue"}), use_container_width=True)
    with right:
        st.markdown("#### Top products")
        products = data.groupby("product", as_index=False)["revenue"].sum().nlargest(7,"revenue").sort_values("revenue")
        st.plotly_chart(px.bar(products, x="revenue", y="product", orientation="h", template="plotly_white"), use_container_width=True)

with tab_forecast:
    st.subheader("Revenue forecasting")
    horizon = st.slider("Forecast horizon (days)", 7, 30, 14)
    prediction = forecast_revenue(data, horizon)
    st.caption("A Random Forest baseline learns calendar patterns from daily historical revenue. Short histories use a trailing-average baseline.")
    chart = pd.concat([daily.rename(columns={"revenue":"value"}).assign(series="Historical"), prediction.rename(columns={"forecast":"value"}).assign(series="Forecast")])
    st.plotly_chart(px.line(chart, x="date", y="value", color="series", markers=True, template="plotly_white", labels={"date":"Date","value":"Revenue","series":"Series"}), use_container_width=True)
    st.metric(f"Total forecast over next {horizon} days", f"{prediction['forecast'].sum():,.2f}")
    st.dataframe(prediction, use_container_width=True, hide_index=True)

with tab_customers:
    st.subheader("Customer segmentation")
    segments = segment_customers(data)
    counts = segments["segment"].value_counts().rename_axis("segment").reset_index(name="customers")
    left,right = st.columns([1,1.5])
    with left:
        st.plotly_chart(px.pie(counts, names="segment", values="customers", hole=.45, template="plotly_white"), use_container_width=True)
    with right:
        st.markdown("#### Segment summary")
        summary = segments.groupby("segment").agg(customers=("customer_id","count"), avg_spend=("spend","mean"), avg_recency=("recency_days","mean")).reset_index()
        st.dataframe(summary.round(1), use_container_width=True, hide_index=True)
    st.markdown("#### Customer-level segment assignments")
    st.dataframe(segments, use_container_width=True, hide_index=True)

with tab_anomalies:
    st.subheader("Unusual daily sales patterns")
    anomalies = detect_anomalies(data)
    st.caption("Isolation Forest flags statistically unusual daily revenue values. A flag is a prompt for investigation, not proof of fraud or an error.")
    fig = px.scatter(anomalies, x="date", y="revenue", color="anomaly", color_discrete_map={True:"#d1495b",False:"#2878a5"}, template="plotly_white", labels={"date":"Date","revenue":"Revenue","anomaly":"Flagged"})
    st.plotly_chart(fig, use_container_width=True)
    flagged = anomalies[anomalies["anomaly"]]
    st.metric("Days flagged for review", len(flagged))
    st.dataframe(flagged, use_container_width=True, hide_index=True)

with tab_copilot:
    st.subheader("Ask your business copilot")
    st.caption("The assistant receives aggregate dashboard metrics only. Configure OPENAI_API_KEY for generative answers; otherwise a local rule-based assistant is used.")
    question = st.text_input("Your question", placeholder="How can I improve profit?")
    if st.button("Generate insight", type="primary") and question:
        with st.spinner("Preparing an insight..."):
            st.write(answer_business_question(question, kpis))
    st.markdown("**Try asking:**")
    st.markdown("- What is my profit margin?\n- Summarize my revenue performance.\n- How many customers and orders do I have?")

with tab_data:
    st.subheader("Data explorer")
    st.write(f"**{len(data):,} rows** · **{data['order_id'].nunique():,} unique orders** · **{data['customer_id'].nunique():,} customers**")
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button("Download prepared data as CSV", data.to_csv(index=False).encode("utf-8"), "bizpilot_prepared_sales.csv", "text/csv")

st.divider()
st.caption("BizPilot AI is an independent portfolio demonstration by Aurittro Hossain. Sample data is synthetic. Validate model outputs before making business decisions.")

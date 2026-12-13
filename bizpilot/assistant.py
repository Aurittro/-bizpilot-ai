"""Optional generative-AI business copilot with a local fallback."""
from __future__ import annotations

import os


def answer_business_question(question: str, metrics: dict, api_key: str | None = None, model: str | None = None) -> str:
    """Answer using aggregate dashboard metrics; never pass raw customer records."""
    question = question.strip()
    if not question:
        return "Please enter a business question."

    key = api_key or os.getenv("OPENAI_API_KEY")
    if key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key)
            response = client.responses.create(
                model=model or os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
                instructions=(
                    "You are BizPilot AI, a careful business analytics copilot. "
                    "Use only the supplied aggregate metrics. Do not invent causes or data. "
                    "State uncertainty and give concise, practical suggestions."
                ),
                input=f"Aggregate business metrics: {metrics}\nBusiness question: {question}",
            )
            return response.output_text
        except Exception:
            # Keep the dashboard usable if credentials, network, quota or model access fail.
            pass

    revenue = metrics.get("revenue", 0)
    profit = metrics.get("profit", 0)
    orders = metrics.get("orders", 0)
    margin = metrics.get("margin", 0)
    q = question.lower()
    if any(word in q for word in ["profit", "margin"]):
        return f"Recorded estimated profit is {profit:,.2f}, with an estimated profit margin of {margin:.1f}%. Review product costs and marketing spend to understand the drivers."
    if any(word in q for word in ["order", "customer"]):
        return f"The selected data contains {orders:,} unique orders and {metrics.get('customers', 0):,} customers. Compare repeat purchase frequency and average order value to understand customer activity."
    if any(word in q for word in ["revenue", "sales", "earning"]):
        return f"Total recorded revenue is {revenue:,.2f}. Check the daily trend, top-performing categories and regions before deciding where to invest."
    return (
        f"Current snapshot: revenue {revenue:,.2f}, estimated profit {profit:,.2f}, "
        f"{orders:,} orders and {margin:.1f}% estimated margin. "
        "Try asking about revenue, profit, orders or customer activity. "
        "For richer natural-language analysis, configure OPENAI_API_KEY."
    )

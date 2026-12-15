"""Standalone RFM dashboard driven by the committed customer-level CSV export."""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
RFM_FILE = ROOT / "reports" / "rfm" / "customer_rfm.csv"
SUMMARY_FILE = ROOT / "reports" / "rfm" / "segment_summary.csv"

st.set_page_config(page_title="CUSTOMER360 | RFM Dashboard", page_icon="📊", layout="wide")
st.title("CUSTOMER360 — Customer Segmentation")
st.caption("RFM dashboard | Olist Brazilian e-commerce dataset | Historical snapshot: 30 Aug 2018")

if not RFM_FILE.exists() or not SUMMARY_FILE.exists():
    st.error("RFM exports are missing. Run the RFM pipeline or restore reports/rfm exports.")
    st.stop()

@st.cache_data
def load_data():
    customers = pd.read_csv(RFM_FILE)
    summary = pd.read_csv(SUMMARY_FILE)
    customers["Monetary"] = pd.to_numeric(customers["Monetary"], errors="raise")
    return customers, summary

customers, summary = load_data()

with st.sidebar:
    st.header("Dashboard filters")
    segments = sorted(customers["Segment"].dropna().unique().tolist())
    selected = st.multiselect("Customer segment", segments, default=segments)
    min_frequency = st.number_input("Minimum delivered orders", min_value=1, max_value=int(customers.Frequency.max()), value=1)
    min_score = st.slider("Minimum total RFM score", min_value=3, max_value=15, value=3)

filtered = customers[
    customers["Segment"].isin(selected)
    & (customers["Frequency"] >= min_frequency)
    & (customers["RFM_Total"] >= min_score)
].copy()

revenue = filtered["Monetary"].sum()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Customers", f"{len(filtered):,}")
col2.metric("Delivered orders", f"{int(filtered.Frequency.sum()):,}")
col3.metric("Item-price revenue", f"R$ {revenue:,.2f}")
col4.metric("Average recency", f"{filtered.Recency_Days.mean():,.1f} days" if len(filtered) else "—")

left, right = st.columns(2)
with left:
    st.subheader("Customer count by segment")
    count_data = filtered.groupby("Segment").size().sort_values(ascending=False)
    st.bar_chart(count_data)
with right:
    st.subheader("Item-price revenue by segment")
    revenue_data = filtered.groupby("Segment").Monetary.sum().sort_values(ascending=False)
    st.bar_chart(revenue_data)

st.subheader("RFM score distribution")
score_data = filtered.groupby("RFM_Score").size().sort_values(ascending=False).head(20)
st.bar_chart(score_data)

st.subheader("Customer-level detail")
st.dataframe(filtered.sort_values(["RFM_Total", "Monetary"], ascending=False), use_container_width=True, height=420)
st.download_button("Download filtered customer data", filtered.to_csv(index=False).encode("utf-8"), "customer360_filtered_rfm.csv", "text/csv")
st.caption("Monetary is item-price value only; freight, refunds, discounts, costs and profit are not represented in this source dataset.")

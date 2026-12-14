"""CUSTOMER360 interactive executive and customer intelligence dashboard."""
from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data/processed/customer360.db"
st.set_page_config(page_title="CUSTOMER360 | Revenue Intelligence",page_icon="📊",layout="wide")
st.title("CUSTOMER360")
st.caption("Intelligent Customer Segmentation & Revenue Intelligence | Source: Brazilian E-Commerce Public Dataset by Olist")
@st.cache_data
def load():
    with sqlite3.connect(DB) as c:
        o=pd.read_sql_query("SELECT * FROM fact_orders",c,parse_dates=["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"])
        i=pd.read_sql_query("SELECT * FROM fact_order_items",c)
        cu=pd.read_sql_query("SELECT customer_id,customer_unique_id,customer_state FROM dim_customers",c)
        p=pd.read_sql_query("SELECT product_id,product_category_name_english FROM dim_products",c)
        r=pd.read_sql_query("SELECT order_id,review_score FROM fact_reviews",c)
    return o,i,cu,p,r
if not DB.exists(): st.error("Database not found. Run the documented pipeline first."); st.stop()
orders,items,customers,products,reviews=load()
orders=orders.merge(customers,on="customer_id",how="left")
orders["month"]=orders.order_purchase_timestamp.dt.to_period("M").astype(str)
orders["revenue_cents"]=orders.order_id.map(items.groupby("order_id").price_cents.sum()).fillna(0)
states=["All"]+sorted(orders.customer_state.dropna().unique().tolist())
statuses=["All"]+sorted(orders.order_status.dropna().unique().tolist())
with st.sidebar:
    st.header("Filters")
    state=st.selectbox("Customer state",states)
    status=st.selectbox("Order status",statuses)
    start,end=st.date_input("Purchase date range",(orders.order_purchase_timestamp.min().date(),orders.order_purchase_timestamp.max().date()))
f=orders[(orders.order_purchase_timestamp.dt.date>=start)&(orders.order_purchase_timestamp.dt.date<=end)]
if state!="All": f=f[f.customer_state==state]
if status!="All": f=f[f.order_status==status]
fi=items[items.order_id.isin(f.order_id)]
rev=fi.price_cents.sum()/100
a,b,c,d=st.columns(4)
a.metric("Orders",f.order_id.nunique())
b.metric("Customers",f.customer_unique_id.nunique())
c.metric("Item revenue",f"R$ {rev:,.2f}")
d.metric("Avg item revenue / order",f"R$ {rev/max(1,f.order_id.nunique()):,.2f}")
left,right=st.columns(2)
with left:
    st.subheader("Monthly item revenue")
    m=f.groupby("month").revenue_cents.sum()/100
    st.line_chart(m)
with right:
    st.subheader("Orders by state")
    st.bar_chart(f.groupby("customer_state").order_id.nunique().sort_values(ascending=False))
st.subheader("Product category revenue")
cat=fi.merge(products,on="product_id").groupby("product_category_name_english").price_cents.sum().sort_values(ascending=False).head(15)/100
st.bar_chart(cat)
st.subheader("Order detail")
st.dataframe(f[["order_id","customer_unique_id","customer_state","order_status","order_purchase_timestamp","revenue_cents"]].head(500),use_container_width=True)
st.caption("Revenue is the sum of item prices. The source does not provide explicit returns, refunds, discount or promotion fields.")

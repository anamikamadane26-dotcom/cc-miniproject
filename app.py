import streamlit as st
import pandas as pd
import time
from datetime import datetime
import plotly.express as px

from utils.bigquery import fetch_data
from utils.processing import process_data, detect_anomalies

# ------------------ CONFIG ------------------
st.set_page_config(page_title="E-Commerce Dashboard", layout="wide")

st.title("📊 Real-Time E-Commerce Dashboard")

# ------------------ SIDEBAR ------------------
st.sidebar.header("⚙️ Controls")

refresh_rate = st.sidebar.slider("⏱ Refresh rate (seconds)", 2, 10, 5)

if st.sidebar.button("🔄 Refresh Now"):
    st.rerun()

# ------------------ FETCH DATA ------------------
raw_df = fetch_data()

if raw_df.empty:
    st.warning("No data available")
    st.stop()

# ✅ FIXED: Proper unpacking
df, trend_series, event_counts = process_data(raw_df)

# Convert trend to dataframe (for plotly)
trend = trend_series.reset_index()
trend.columns = ["time_bucket", "count"]

event_counts_df = event_counts.reset_index()
event_counts_df.columns = ["event_type", "count"]

# ------------------ METRICS ------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("📊 Total Events", len(df))
col2.metric("👤 Unique Users", df["user_id"].nunique())
col3.metric("💰 Revenue", f"₹ {df['price'].sum():,}")
col4.metric("🛒 Purchases", len(df[df["event_type"] == "purchase"]))

# ------------------ EVENT TREND ------------------
st.subheader("📈 Event Trend Over Time")

fig_trend = px.line(
    trend,
    x="time_bucket",
    y="count",
    markers=True,
    title="Events Over Time"
)
st.plotly_chart(fig_trend, use_container_width=True)

# ------------------ EVENT DISTRIBUTION ------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Event Type Distribution")
    fig_bar = px.bar(
        event_counts_df,
        x="event_type",
        y="count",
        color="event_type"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col2:
    st.subheader("🥧 Event Type Share")
    fig_pie = px.pie(df, names="event_type")
    st.plotly_chart(fig_pie, use_container_width=True)

# ------------------ CATEGORY ANALYSIS ------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📦 Category Distribution")
    cat_df = df["category"].value_counts().reset_index()
    cat_df.columns = ["category", "count"]

    fig_cat = px.bar(cat_df, x="category", y="count", color="category")
    st.plotly_chart(fig_cat, use_container_width=True)

with col2:
    st.subheader("💰 Revenue by Category")
    revenue_cat = df.groupby("category")["price"].sum().reset_index()

    fig_rev = px.bar(revenue_cat, x="category", y="price", color="category")
    st.plotly_chart(fig_rev, use_container_width=True)

# ------------------ USER ACTIVITY ------------------
st.subheader("👤 Top Active Users")

top_users = df["user_id"].value_counts().head(10).reset_index()
top_users.columns = ["user_id", "count"]

fig_users = px.bar(top_users, x="user_id", y="count")
st.plotly_chart(fig_users, use_container_width=True)

# ------------------ ANOMALY DETECTION ------------------
st.subheader("🚨 High Value Transactions")

anomalies = detect_anomalies(df)

if anomalies.empty:
    st.success("No anomalies detected")
else:
    fig_anomaly = px.scatter(
        anomalies,
        x="timestamp",
        y="price",
        color="event_type",
        title="Anomalies (High Value Events)"
    )
    st.plotly_chart(fig_anomaly, use_container_width=True)
    st.dataframe(anomalies, use_container_width=True)

# ------------------ RAW DATA ------------------
with st.expander("📄 Show Raw Data"):
    st.dataframe(df.tail(100), use_container_width=True)

# ------------------ LAST UPDATED ------------------
st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")

# ------------------ AUTO REFRESH ------------------
time.sleep(refresh_rate)
st.rerun()
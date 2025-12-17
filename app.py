import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="E-Commerce Analytics Platform",
    layout="wide"
)

# Load data
@st.cache_data
def load_data():
    return pd.read_csv("ecommerce_data.csv", parse_dates=["OrderDate"])

df = load_data()

# Sidebar Filters
st.sidebar.title("🎛 Filters")

date_range = st.sidebar.date_input(
    "Order Date Range",
    [df["OrderDate"].min(), df["OrderDate"].max()]
)

region = st.sidebar.multiselect("Region", df["Region"].unique(), df["Region"].unique())
category = st.sidebar.multiselect("Category", df["Category"].unique(), df["Category"].unique())
segment = st.sidebar.multiselect("Customer Segment", df["Segment"].unique(), df["Segment"].unique())

# Apply filters
filtered_df = df[
    (df["OrderDate"] >= pd.to_datetime(date_range[0])) &
    (df["OrderDate"] <= pd.to_datetime(date_range[1])) &
    (df["Region"].isin(region)) &
    (df["Category"].isin(category)) &
    (df["Segment"].isin(segment))
]

# KPIs
total_revenue = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
orders = filtered_df["OrderID"].nunique()
customers = filtered_df["CustomerID"].nunique()
aov = total_revenue / orders if orders else 0
profit_margin = (total_profit / total_revenue) * 100 if total_revenue else 0

# Title
st.title("🛒 E-Commerce Analytics Platform")
st.caption("Business Intelligence Dashboard for Online Sales")

# KPI Section
k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Revenue", f"₹{total_revenue:,.0f}")
k2.metric("Profit", f"₹{total_profit:,.0f}")
k3.metric("Orders", orders)
k4.metric("Customers", customers)
k5.metric("Avg Order Value", f"₹{aov:,.0f}")
k6.metric("Profit Margin", f"{profit_margin:.2f}%")

st.divider()

# Sales Trend
st.subheader("📈 Sales Trend")
daily_sales = filtered_df.groupby("OrderDate")["Sales"].sum().reset_index()
fig1 = px.line(daily_sales, x="OrderDate", y="Sales", markers=True)
st.plotly_chart(fig1, use_container_width=True)

# Category Performance
col1, col2 = st.columns(2)

with col1:
    st.subheader("Sales by Category")
    fig2 = px.bar(
        filtered_df.groupby("Category")["Sales"].sum().reset_index(),
        x="Category", y="Sales"
    )
    st.plotly_chart(fig2, use_container_width=True)

with col2:
    st.subheader("Profit by Region")
    fig3 = px.bar(
        filtered_df.groupby("Region")["Profit"].sum().reset_index(),
        x="Region", y="Profit"
    )
    st.plotly_chart(fig3, use_container_width=True)

# Discount Impact
st.subheader("💸 Discount vs Profit")
fig4 = px.scatter(
    filtered_df,
    x="Discount",
    y="Profit",
    size="Sales",
    color="Category"
)
st.plotly_chart(fig4, use_container_width=True)

# Top Products
st.subheader("🏆 Top Products by Revenue")
top_products = (
    filtered_df.groupby("Product")["Sales"]
    .sum().sort_values(ascending=False).head(10).reset_index()
)
fig5 = px.bar(top_products, x="Sales", y="Product", orientation="h")
st.plotly_chart(fig5, use_container_width=True)

# Data Table
st.subheader("📄 Order Data")
st.dataframe(filtered_df, use_container_width=True)

# Download
csv = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇ Download Filtered Data",
    csv,
    "ecommerce_filtered_data.csv",
    "text/csv"
)

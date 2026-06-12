"""Product Profitability — category, sub-category, and product-level margin deep dive."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from src.config import APP_TITLE, APP_ICON
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import category_kpis, subcategory_kpis, high_revenue_loss_products
from src.charts import (
    category_donut, subcategory_profit_bar, scatter_sales_vs_margin, CATEGORY_COLORS
)
from src.utils import inject_css

st.set_page_config(
    page_title=f"Product Profitability | {APP_TITLE}",
    page_icon=APP_ICON, layout="wide",
)
inject_css()


@st.cache_data(show_spinner="Loading...")
def load_data():
    return engineer(clean(load_raw()))


try:
    df = load_data()
except FileNotFoundError as e:
    st.error(str(e)); st.stop()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Filters")
    sel_years = st.multiselect("Year",    sorted(df["Year"].unique()),    default=sorted(df["Year"].unique()))
    sel_regs  = st.multiselect("Region",  sorted(df["Region"].unique()),  default=sorted(df["Region"].unique()))
    sel_segs  = st.multiselect("Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))

filtered = df[
    df["Year"].isin(sel_years) &
    df["Region"].isin(sel_regs) &
    df["Segment"].isin(sel_segs)
]

st.title("📦 Product Profitability")
st.caption("Category, sub-category, and product-level profitability deep dive")

# ── KPI row ────────────────────────────────────────────────────────────────────
cat  = category_kpis(filtered)
sub  = subcategory_kpis(filtered)
best = cat.loc[cat["Profit_Margin"].idxmax()]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Categories",                cat.shape[0])
c2.metric("Sub-Categories",            sub.shape[0])
c3.metric("Loss-Making Sub-Categories",len(sub[sub["Profit"] < 0]))
c4.metric("Highest Margin Category",
          f"{best['Category']} ({best['Profit_Margin']*100:.1f}%)")

st.markdown("---")

col_l, col_r = st.columns([1, 2])
with col_l:
    st.plotly_chart(category_donut(cat), use_container_width=True)
with col_r:
    st.plotly_chart(subcategory_profit_bar(sub), use_container_width=True)

st.plotly_chart(scatter_sales_vs_margin(filtered), use_container_width=True)

# ── Category summary table ─────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Category Performance Summary")
cd = cat.copy()
cd["Sales"]         = cd["Sales"].apply(lambda v: f"${v:,.0f}")
cd["Profit"]        = cd["Profit"].apply(lambda v: f"${v:,.0f}")
cd["Profit_Margin"] = cd["Profit_Margin"].apply(lambda v: f"{v*100:.1f}%")
cd["Avg_Discount"]  = cd["Avg_Discount"].apply(lambda v: f"{v*100:.1f}%")
cd.columns = ["Category","Revenue","Profit","Orders","Avg Discount","Profit Margin"]
st.dataframe(cd, use_container_width=True, hide_index=True)

# ── Sub-category margin heatmap ────────────────────────────────────────────────
st.markdown("---")
st.subheader("Sub-Category Profit Margin Heatmap")
pivot = sub.pivot_table(values="Profit_Margin", index="Category", columns="Sub-Category")
fig_heat = px.imshow(
    pivot * 100,
    color_continuous_scale=["#DC2626","#FBBF24","#16A34A"],
    color_continuous_midpoint=0, text_auto=".1f",
    labels=dict(color="Margin %"),
)
fig_heat.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=40,b=40))
st.plotly_chart(fig_heat, use_container_width=True)

# ── High-revenue loss products ─────────────────────────────────────────────────
st.markdown("---")
st.subheader("High-Revenue Loss-Making Products")
st.caption("Products generating significant revenue but negative profit")

loss_prods = high_revenue_loss_products(filtered)
if loss_prods.empty:
    st.success("No loss-making products in the current filter selection.")
else:
    fig_loss = go.Figure(go.Bar(
        x=loss_prods["Sales"], y=loss_prods["Product Name"],
        orientation="h", marker_color="#DC2626",
        customdata=loss_prods[["Profit","Category"]].values,
        hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<br>Profit: $%{customdata[0]:,.0f}<br>%{customdata[1]}<extra></extra>",
    ))
    fig_loss.update_layout(title="Top Loss Products by Revenue", xaxis_title="Revenue ($)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40,r=20,t=50,b=40), height=420)
    fig_loss.update_xaxes(showgrid=False)
    fig_loss.update_yaxes(gridcolor="#E2E8F0")
    st.plotly_chart(fig_loss, use_container_width=True)

    lp = loss_prods.copy()
    lp["Sales"]         = lp["Sales"].apply(lambda v: f"${v:,.0f}")
    lp["Profit"]        = lp["Profit"].apply(lambda v: f"${v:,.0f}")
    lp["Profit_Margin"] = lp["Profit_Margin"].apply(lambda v: f"{v*100:.1f}%")
    lp.columns = ["Product","Category","Sub-Category","Revenue","Profit","Margin"]
    st.dataframe(lp, use_container_width=True, hide_index=True)

# ── Top 10 most profitable products ───────────────────────────────────────────
st.markdown("---")
st.subheader("Top 10 Most Profitable Products")
top = (
    filtered.groupby(["Product Name","Category"])
    .agg(Sales=("Sales","sum"), Profit=("Profit","sum"))
    .sort_values("Profit", ascending=False).head(10).reset_index()
)
fig_top = px.bar(top, x="Profit", y="Product Name", orientation="h",
    color="Category", color_discrete_map=CATEGORY_COLORS,
    text=top["Profit"].apply(lambda v: f"${v:,.0f}"))
fig_top.update_traces(textposition="outside")
fig_top.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=40,r=20,t=50,b=40), showlegend=True,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
fig_top.update_xaxes(showgrid=False)
fig_top.update_yaxes(showgrid=False)
st.plotly_chart(fig_top, use_container_width=True)

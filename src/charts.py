"""
Reusable Plotly chart factory functions (renamed from visualizations.py).
All functions return a go.Figure ready for st.plotly_chart().
"""

from __future__ import annotations
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Brand palette ──────────────────────────────────────────────────────────────
PRIMARY  = "#2563EB"
SUCCESS  = "#16A34A"
DANGER   = "#DC2626"
WARNING  = "#D97706"
NEUTRAL  = "#64748B"
CATEGORY_COLORS = {
    "Furniture":       "#F59E0B",
    "Office Supplies": "#2563EB",
    "Technology":      "#16A34A",
}
REGION_COLORS = {
    "East":    "#6366F1",
    "West":    "#0EA5E9",
    "Central": "#F59E0B",
    "South":   "#EF4444",
}

_BASE_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", size=13),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def _apply(fig: go.Figure, title: str = "") -> go.Figure:
    """Apply shared layout and gridline styling to any figure."""
    fig.update_layout(title=dict(text=title, font=dict(size=15)), **_BASE_LAYOUT)
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0")
    fig.update_yaxes(showgrid=True, gridcolor="#E2E8F0", linecolor="#E2E8F0")
    return fig


# ── Revenue & Profit Trend ────────────────────────────────────────────────────

def sales_profit_trend(monthly: pd.DataFrame) -> go.Figure:
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=monthly["YearMonth"], y=monthly["Sales"],
               name="Revenue", marker_color=PRIMARY, opacity=0.7),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=monthly["YearMonth"], y=monthly["Profit"],
                   name="Profit", line=dict(color=SUCCESS, width=2.5),
                   mode="lines+markers", marker=dict(size=4)),
        secondary_y=True,
    )
    fig.update_yaxes(title_text="Revenue ($)", secondary_y=False)
    fig.update_yaxes(title_text="Profit ($)", secondary_y=True, showgrid=False)
    return _apply(fig, "Monthly Revenue & Profit Trend")


def annual_bar(annual: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=annual["Year"].astype(str), y=annual["Sales"],
                         name="Revenue", marker_color=PRIMARY, opacity=0.8))
    fig.add_trace(go.Bar(x=annual["Year"].astype(str), y=annual["Profit"],
                         name="Profit",  marker_color=SUCCESS, opacity=0.8))
    fig.update_layout(barmode="group")
    return _apply(fig, "Annual Revenue vs Profit")


# ── Category / Sub-Category ───────────────────────────────────────────────────

def category_donut(cat_kpis: pd.DataFrame) -> go.Figure:
    fig = px.pie(
        cat_kpis, names="Category", values="Sales", hole=0.55,
        color="Category", color_discrete_map=CATEGORY_COLORS,
    )
    fig.update_traces(textposition="outside", textinfo="percent+label")
    return _apply(fig, "Revenue Share by Category")


def subcategory_profit_bar(sub_kpis: pd.DataFrame) -> go.Figure:
    sub = sub_kpis.sort_values("Profit")
    colors = [DANGER if p < 0 else SUCCESS for p in sub["Profit"]]
    fig = go.Figure(go.Bar(
        x=sub["Profit"], y=sub["Sub-Category"], orientation="h",
        marker_color=colors,
        text=sub["Profit"].apply(lambda v: f"${v:,.0f}"),
        textposition="outside",
    ))
    fig.add_vline(x=0, line_color="#94A3B8", line_dash="dash")
    return _apply(fig, "Profit by Sub-Category")


def scatter_sales_vs_margin(df: pd.DataFrame) -> go.Figure:
    agg = (
        df.groupby(["Sub-Category","Category"])
        .agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Orders=("Order ID","nunique"))
        .assign(Margin=lambda x: x["Profit"] / x["Sales"] * 100)
        .reset_index()
    )
    fig = px.scatter(
        agg, x="Sales", y="Margin", size="Orders", color="Category",
        text="Sub-Category", color_discrete_map=CATEGORY_COLORS,
        labels={"Sales":"Total Revenue ($)", "Margin":"Profit Margin (%)"},
    )
    fig.add_hline(y=0, line_color=DANGER, line_dash="dash", annotation_text="Break-even")
    fig.update_traces(textposition="top center", textfont_size=10)
    return _apply(fig, "Revenue vs Margin by Sub-Category")


# ── Regional ──────────────────────────────────────────────────────────────────

def region_grouped_bar(region_kpis: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(x=region_kpis["Region"], y=region_kpis["Sales"],
                         name="Revenue", marker_color=PRIMARY, opacity=0.8))
    fig.add_trace(go.Bar(x=region_kpis["Region"], y=region_kpis["Profit"],
                         name="Profit",  marker_color=SUCCESS, opacity=0.8))
    fig.update_layout(barmode="group")
    return _apply(fig, "Revenue & Profit by Region")


def region_margin_bar(region_kpis: pd.DataFrame) -> go.Figure:
    df = region_kpis.copy()
    df["Margin %"] = df["Profit_Margin"] * 100
    colors = [SUCCESS if m > 0 else DANGER for m in df["Margin %"]]
    fig = go.Figure(go.Bar(
        x=df["Region"], y=df["Margin %"], marker_color=colors,
        text=df["Margin %"].apply(lambda v: f"{v:.1f}%"),
        textposition="outside",
    ))
    return _apply(fig, "Profit Margin % by Region")


def state_choropleth(state_df: pd.DataFrame) -> go.Figure:
    _abbr = {
        "Alabama":"AL","Alaska":"AK","Arizona":"AZ","Arkansas":"AR","California":"CA",
        "Colorado":"CO","Connecticut":"CT","Delaware":"DE","Florida":"FL","Georgia":"GA",
        "Hawaii":"HI","Idaho":"ID","Illinois":"IL","Indiana":"IN","Iowa":"IA","Kansas":"KS",
        "Kentucky":"KY","Louisiana":"LA","Maine":"ME","Maryland":"MD","Massachusetts":"MA",
        "Michigan":"MI","Minnesota":"MN","Mississippi":"MS","Missouri":"MO","Montana":"MT",
        "Nebraska":"NE","Nevada":"NV","New Hampshire":"NH","New Jersey":"NJ","New Mexico":"NM",
        "New York":"NY","North Carolina":"NC","North Dakota":"ND","Ohio":"OH","Oklahoma":"OK",
        "Oregon":"OR","Pennsylvania":"PA","Rhode Island":"RI","South Carolina":"SC",
        "South Dakota":"SD","Tennessee":"TN","Texas":"TX","Utah":"UT","Vermont":"VT",
        "Virginia":"VA","Washington":"WA","West Virginia":"WV","Wisconsin":"WI","Wyoming":"WY",
    }
    df = state_df.copy()
    df["State Code"] = df["State"].map(_abbr)
    fig = px.choropleth(
        df.dropna(subset=["State Code"]),
        locations="State Code", locationmode="USA-states",
        color="Total_Profit", scope="usa",
        color_continuous_scale=["#DC2626","#FBBF24","#16A34A"],
        color_continuous_midpoint=0,
        hover_name="State",
        hover_data={"Total_Sales":":.0f","Total_Profit":":.0f","Margin_Pct":":.1f"},
        labels={"Total_Profit":"Profit ($)"},
    )
    fig.update_layout(coloraxis_colorbar=dict(title="Profit ($)"))
    return _apply(fig, "Profit by State")


# ── Discount ──────────────────────────────────────────────────────────────────

def discount_scatter(df: pd.DataFrame) -> go.Figure:
    import numpy as np
    sample = df.sample(min(2000, len(df)), random_state=42)
    fig = px.scatter(
        sample, x="Discount", y="Profit Margin", color="Category",
        opacity=0.5, color_discrete_map=CATEGORY_COLORS,
        labels={"Discount":"Discount Rate","Profit Margin":"Profit Margin"},
    )
    # Manual linear trendline (avoids statsmodels dependency)
    x = sample["Discount"].values
    y = sample["Profit Margin"].values
    mask = ~(pd.isna(x) | pd.isna(y))
    if mask.sum() > 2:
        m, b = np.polyfit(x[mask], y[mask], 1)
        x_line = np.array([x[mask].min(), x[mask].max()])
        fig.add_trace(go.Scatter(
            x=x_line, y=m * x_line + b, mode="lines", name="Trend",
            line=dict(color="#1E293B", width=2, dash="dot"),
        ))
    fig.add_hline(y=0, line_color=DANGER, line_dash="dash", annotation_text="Break-even")
    fig.update_xaxes(tickformat=".0%")
    fig.update_yaxes(tickformat=".0%")
    return _apply(fig, "Discount Rate vs Profit Margin")


def discount_tier_bars(tier_df: pd.DataFrame) -> go.Figure:
    tier_df = tier_df[tier_df["Discount Tier"].astype(str) != "nan"]
    colors  = [SUCCESS if m >= 0 else DANGER for m in tier_df["Avg_Margin"]]
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=("Revenue by Discount Tier","Avg Margin % by Tier"))
    fig.add_trace(go.Bar(x=tier_df["Discount Tier"], y=tier_df["Sales"],
                         marker_color=PRIMARY, name="Revenue"), row=1, col=1)
    fig.add_trace(go.Bar(x=tier_df["Discount Tier"], y=tier_df["Avg_Margin"] * 100,
                         marker_color=colors, name="Avg Margin %"), row=1, col=2)
    fig.update_layout(showlegend=False)
    return _apply(fig, "")


def discount_category_box(df: pd.DataFrame) -> go.Figure:
    fig = px.box(df[df["Discount"] > 0], x="Category", y="Discount",
                 color="Category", color_discrete_map=CATEGORY_COLORS)
    fig.update_yaxes(tickformat=".0%")
    return _apply(fig, "Discount Distribution by Category")

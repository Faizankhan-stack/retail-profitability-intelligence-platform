"""Business Recommendations — health score, prioritised actions, impact-effort matrix."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.config import APP_TITLE, APP_ICON, HIGH_DISCOUNT_THRESHOLD
from src.data_loader import load_raw
from src.data_cleaning import clean
from src.feature_engineering import engineer
from src.kpi_calculations import (
    compute_kpis, subcategory_kpis, region_kpis,
    discount_profit_buckets, high_revenue_loss_products
)
from src.sql_analysis import get_connection, run_query, QUERIES
from src.utils import inject_css, health_color, health_label

st.set_page_config(
    page_title=f"Recommendations | {APP_TITLE}",
    page_icon=APP_ICON, layout="wide",
)

st.markdown("""
<style>
[data-testid="stMetricValue"] { font-size: 1.5rem !important; font-weight: 700; }
div[data-testid="metric-container"] {
    background: #F8FAFC; border: 1px solid #E2E8F0;
    border-radius: 10px; padding: 16px 20px;
}
.rec-card {
    background: #F8FAFC; border-left: 4px solid #2563EB;
    border-radius: 8px; padding: 16px 20px; margin-bottom: 12px;
}
.rec-card-danger  { border-left-color: #DC2626; }
.rec-card-warning { border-left-color: #D97706; }
.rec-card-success { border-left-color: #16A34A; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading...")
def load_data():
    return engineer(clean(load_raw()))


@st.cache_resource(show_spinner="Initialising DB...")
def get_db(_df):
    return get_connection(_df)


try:
    df = load_data()
except FileNotFoundError as e:
    st.error(str(e)); st.stop()

conn = get_db(df)

st.title("💡 Business Recommendations")
st.caption("Data-driven insights and prioritised actions for leadership")

# ── Compute signals ────────────────────────────────────────────────────────────
kpis      = compute_kpis(df)
sub       = subcategory_kpis(df)
reg       = region_kpis(df)
loss_p    = high_revenue_loss_products(df, top_n=5)

margin       = kpis["profit_margin"] * 100
loss_rate    = kpis["loss_rate"]     * 100
avg_disc     = kpis["avg_discount"]  * 100
loss_subs    = sub[sub["Profit"] < 0]["Sub-Category"].tolist()
worst_region = reg.loc[reg["Profit_Margin"].idxmin(), "Region"]
worst_margin = reg["Profit_Margin"].min() * 100
best_region  = reg.loc[reg["Profit_Margin"].idxmax(), "Region"]
best_margin  = reg["Profit_Margin"].max() * 100
heavy_disc   = df[df["Discount"] > HIGH_DISCOUNT_THRESHOLD]
revenue_risk = heavy_disc["Sales"].sum()

# ── Business Health Score ──────────────────────────────────────────────────────
score = 100
score -= max(0, (15 - margin) * 2)
score -= min(30, loss_rate * 0.8)
score -= min(20, max(0, (avg_disc - 15) * 1.5))
score -= len(loss_subs) * 3
score  = max(0, min(100, round(score)))

hc = health_color(score)
hl = health_label(score)

col_score, col_summary = st.columns([1, 3])
with col_score:
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        title={"text": "Business Health Score", "font": {"size": 14}},
        gauge={
            "axis": {"range": [0, 100]},
            "bar":  {"color": hc},
            "steps": [
                {"range": [0, 45],   "color": "#FEE2E2"},
                {"range": [45, 70],  "color": "#FEF9C3"},
                {"range": [70, 100], "color": "#DCFCE7"},
            ],
        },
        number={"suffix": "/100", "font": {"color": hc}},
    ))
    fig_gauge.update_layout(height=260, margin=dict(l=20,r=20,t=40,b=20),
                            paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_gauge, use_container_width=True)
    st.markdown(f"<center><b style='color:{hc};font-size:1.1rem;'>{hl}</b></center>",
                unsafe_allow_html=True)

with col_summary:
    st.subheader("Executive Summary")
    st.markdown(f"""
- **Overall Profit Margin**: {margin:.1f}%
- **Loss-Making Order Rate**: {loss_rate:.1f}% of all orders
- **Average Discount**: {avg_disc:.1f}%
- **Loss-Making Sub-Categories**: {', '.join(loss_subs) if loss_subs else 'None'}
- **Weakest Region**: {worst_region} ({worst_margin:.1f}% margin)
- **Strongest Region**: {best_region} ({best_margin:.1f}% margin)
- **Revenue at Discount Risk (>{HIGH_DISCOUNT_THRESHOLD*100:.0f}%)**: ${revenue_risk:,.0f}
""")

st.markdown("---")

# ── Prioritised Recommendations ────────────────────────────────────────────────
st.subheader("Prioritised Action Items")

recs = []
if loss_subs:
    recs.append({"priority":"🔴 Critical","area":"Discount Policy",
        "finding":f"Sub-categories {', '.join(loss_subs)} are generating negative profit.",
        "action":"Implement minimum price floor and cap discounts at 20% for these sub-categories.",
        "impact":f"Potential profit recovery: ${abs(sub[sub['Profit']<0]['Profit'].sum()):,.0f}",
        "level":"danger"})
if avg_disc > 20:
    recs.append({"priority":"🔴 Critical","area":"Margin Erosion",
        "finding":f"Average discount rate of {avg_disc:.1f}% is above the 20% profitability threshold.",
        "action":"Introduce discount approval workflows. Retrain sales teams on value-based selling.",
        "impact":f"Revenue at risk from heavy discounting: ${revenue_risk:,.0f}",
        "level":"danger"})
if worst_margin < 5:
    recs.append({"priority":"🟡 High","area":"Regional Strategy",
        "finding":f"{worst_region} region has a profit margin of only {worst_margin:.1f}%.",
        "action":f"Review logistics costs and pricing strategy in {worst_region}. Benchmark against {best_region}.",
        "impact":"Closing the regional margin gap could add significant profit.",
        "level":"warning"})
if loss_rate > 25:
    recs.append({"priority":"🟡 High","area":"Order Quality",
        "finding":f"{loss_rate:.1f}% of all orders are loss-making.",
        "action":"Identify common attributes of loss orders and implement guardrails.",
        "impact":f"Eliminating loss orders could recover ${abs(df[df['Profit']<0]['Profit'].sum()):,.0f}",
        "level":"warning"})
if not loss_p.empty:
    recs.append({"priority":"🟡 High","area":"Product Portfolio",
        "finding":f"'{loss_p.iloc[0]['Product Name']}' and {len(loss_p)-1} other products drive high revenue but negative profit.",
        "action":"Review cost-to-serve; consider repricing or restricting discount eligibility.",
        "impact":f"Top {len(loss_p)} loss products: ${loss_p['Sales'].sum():,.0f} revenue, negative returns.",
        "level":"warning"})
recs.append({"priority":"🟢 Opportunity","area":"Growth Lever",
    "finding":f"{best_region} region maintains a {best_margin:.1f}% margin.",
    "action":f"Scale the pricing model from {best_region} to underperforming regions. Invest in profitable sub-categories.",
    "impact":"Replicating best-region margins could drive 15-25% profit uplift.",
    "level":"success"})
recs.append({"priority":"🟢 Opportunity","area":"Customer Segmentation",
    "finding":"Corporate and Home Office segments show differentiated margin profiles.",
    "action":"Develop segment-specific pricing tiers and loyalty programs.",
    "impact":"Segment-driven pricing can improve overall margin by 2-4 percentage points.",
    "level":"success"})

for r in recs:
    st.markdown(f"""
<div class="rec-card rec-card-{r['level']}">
<strong>{r['priority']} — {r['area']}</strong><br/>
<em>Finding:</em> {r['finding']}<br/>
<em>Action:</em> {r['action']}<br/>
<em>Estimated Impact:</em> <strong>{r['impact']}</strong>
</div>""", unsafe_allow_html=True)

# ── Priority matrix ────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("Priority Matrix: Impact vs Effort")
matrix = pd.DataFrame([
    {"Initiative":"Cap discounts at 20%",          "Effort":2, "Impact":9, "Category":"Quick Win"},
    {"Initiative":"Discontinue loss SKUs",          "Effort":5, "Impact":8, "Category":"Strategic"},
    {"Initiative":"Regional pricing review",        "Effort":6, "Impact":7, "Category":"Strategic"},
    {"Initiative":"Sales team retraining",          "Effort":7, "Impact":8, "Category":"Strategic"},
    {"Initiative":"Segment-based pricing tiers",    "Effort":8, "Impact":7, "Category":"Strategic"},
    {"Initiative":"Loss order guardrails",          "Effort":4, "Impact":6, "Category":"Quick Win"},
    {"Initiative":"Cost review (Tables sub-cat)",   "Effort":5, "Impact":7, "Category":"Strategic"},
    {"Initiative":"Expand high-margin regions",     "Effort":8, "Impact":9, "Category":"Long-Term"},
])
fig_m = px.scatter(matrix, x="Effort", y="Impact", text="Initiative",
    color="Category", size=[10]*len(matrix),
    color_discrete_map={"Quick Win":"#16A34A","Strategic":"#2563EB","Long-Term":"#D97706"},
    labels={"Effort":"Implementation Effort (1=Low, 10=High)",
            "Impact":"Business Impact (1=Low, 10=High)"})
fig_m.add_vline(x=5, line_dash="dash", line_color="#94A3B8", opacity=0.5)
fig_m.add_hline(y=5, line_dash="dash", line_color="#94A3B8", opacity=0.5)
fig_m.update_traces(textposition="top center", textfont_size=10)
fig_m.update_layout(
    annotations=[
        dict(x=2.5, y=9.5, text="Quick Wins",     showarrow=False, font=dict(color="#16A34A",size=11)),
        dict(x=7.5, y=9.5, text="Major Projects", showarrow=False, font=dict(color="#2563EB",size=11)),
        dict(x=2.5, y=1.5, text="Fill-ins",       showarrow=False, font=dict(color="#94A3B8",size=11)),
        dict(x=7.5, y=1.5, text="Thankless Tasks",showarrow=False, font=dict(color="#DC2626",size=11)),
    ],
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=40,r=20,t=50,b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
fig_m.update_xaxes(range=[0,11], showgrid=True, gridcolor="#E2E8F0")
fig_m.update_yaxes(range=[0,11], showgrid=True, gridcolor="#E2E8F0")
st.plotly_chart(fig_m, use_container_width=True)

# ── SQL results expanders ──────────────────────────────────────────────────────
st.markdown("---")
st.subheader("SQL Analysis Results")
with st.expander("Top Profitable Sub-Categories (SQL)"):
    st.dataframe(run_query(conn, QUERIES["top_profitable_subcategories"]),
                 use_container_width=True, hide_index=True)
with st.expander("Loss-Making Sub-Categories (SQL)"):
    st.dataframe(run_query(conn, QUERIES["loss_making_subcategories"]),
                 use_container_width=True, hide_index=True)
with st.expander("Segment Performance (SQL)"):
    st.dataframe(run_query(conn, QUERIES["segment_performance"]),
                 use_container_width=True, hide_index=True)
with st.expander("Regional Profit Ranking (SQL)"):
    st.dataframe(run_query(conn, QUERIES["regional_profit_rank"]),
                 use_container_width=True, hide_index=True)

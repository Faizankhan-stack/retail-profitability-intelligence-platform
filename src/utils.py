"""
Shared helper utilities used across the Streamlit pages and src modules.
"""

from __future__ import annotations
import pandas as pd


# ── Number formatting ─────────────────────────────────────────────────────────

def fmt_currency(value: float, decimals: int = 0) -> str:
    """Return a human-readable currency string (e.g. $1.23M, $456.7K, $89)."""
    abs_v = abs(value)
    sign  = "-" if value < 0 else ""
    if abs_v >= 1_000_000:
        return f"{sign}${abs_v / 1_000_000:.2f}M"
    if abs_v >= 1_000:
        return f"{sign}${abs_v / 1_000:.1f}K"
    return f"{sign}${abs_v:.{decimals}f}"


def fmt_pct(value: float, decimals: int = 1) -> str:
    """Return a percentage string from a fraction (0.123 → '12.3%')."""
    return f"{value * 100:.{decimals}f}%"


def fmt_number(value: float, decimals: int = 0) -> str:
    """Return a comma-formatted number string."""
    return f"{value:,.{decimals}f}"


# ── Streamlit helpers ─────────────────────────────────────────────────────────

SHARED_CSS = """
<style>
[data-testid="stMetricValue"] { font-size: 1.6rem !important; font-weight: 700; }
[data-testid="stMetricDelta"] { font-size: 0.85rem !important; }
.block-container { padding-top: 1.5rem; }
div[data-testid="metric-container"] {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 16px 20px;
}
</style>
"""


def inject_css() -> None:
    """Inject shared CSS into the current Streamlit page."""
    import streamlit as st
    st.markdown(SHARED_CSS, unsafe_allow_html=True)


# ── Data helpers ──────────────────────────────────────────────────────────────

def delta_label(series: pd.Series, last_n: int = 1) -> str | None:
    """
    Return a YoY or period-over-period delta string for a metric series.
    Returns None if there are fewer than 2 data points.
    """
    if len(series) < 2:
        return None
    latest   = series.iloc[-1]
    previous = series.iloc[-(1 + last_n)]
    if previous == 0:
        return None
    pct = (latest - previous) / abs(previous) * 100
    return f"{pct:+.1f}%"


def top_n_by(df: pd.DataFrame, group_col: str, value_col: str, n: int = 10,
             ascending: bool = False) -> pd.DataFrame:
    """Aggregate df by group_col, sum value_col, and return top n rows."""
    return (
        df.groupby(group_col)[value_col]
        .sum()
        .sort_values(ascending=ascending)
        .head(n)
        .reset_index()
    )


def health_color(score: float) -> str:
    """Map a 0-100 health score to a hex colour."""
    if score >= 70:
        return "#16A34A"   # green
    if score >= 45:
        return "#D97706"   # amber
    return "#DC2626"        # red


def health_label(score: float) -> str:
    """Map a 0-100 health score to a text label."""
    if score >= 70:
        return "Healthy"
    if score >= 45:
        return "Needs Attention"
    return "Critical"

"""
Streamlit Dashboard — E-Commerce Analytics
==========================================
Connects to FastAPI → displays real-time analytics
"""

import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
import warnings
warnings.filterwarnings("ignore")

# ── Config ─────────────────────────────────────────────────────────────────
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="E-Commerce Analytics",
    page_icon="🛒",
    layout="wide"
)

# ── CSS ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .main { background: #f8fafc; }
    .kpi-card {
        background: white; border-radius: 12px; padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07); text-align: center;
        border-top: 4px solid #6366f1;
    }
    .kpi-val   { font-size: 26px; font-weight: 700; color: #1e293b; }
    .kpi-label { font-size: 12px; color: #64748b; margin-top: 4px; }
    .hero {
        background: linear-gradient(135deg, #0f172a, #1e3a5f);
        border-radius: 14px; padding: 24px 28px; margin-bottom: 20px;
    }
    .hero h1 { color: white; font-size: 24px; margin: 0; }
    .hero p  { color: #94a3b8; font-size: 13px; margin: 6px 0 0; }
    .badge {
        display: inline-block; background: rgba(99,102,241,0.25);
        border: 1px solid rgba(99,102,241,0.5); color: #a5b4fc;
        font-size: 11px; font-weight: 600; padding: 3px 9px;
        border-radius: 100px; margin-top: 8px; margin-right: 5px;
    }
</style>
""", unsafe_allow_html=True)


# ── API helpers ────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def fetch(endpoint):
    try:
        r = requests.get(f"{API_URL}{endpoint}", timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return None


def check_api():
    h = fetch("/health")
    return h is not None and h.get("status") == "healthy"


# ── Header ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🛒 E-Commerce Sales Analytics Dashboard</h1>
    <p>Real-time analytics powered by PySpark ETL Pipeline + MongoDB + FastAPI</p>
    <span class="badge">PySpark</span>
    <span class="badge">MongoDB</span>
    <span class="badge">FastAPI</span>
    <span class="badge">ETL Pipeline</span>
    <span class="badge">Streamlit</span>
</div>
""", unsafe_allow_html=True)

# ── API status ─────────────────────────────────────────────────────────────
if not check_api():
    st.error("❌ API not running. Start it with: `uvicorn api.api:app --reload`")
    st.stop()

st.success("✅ API Connected")

# ── KPIs ───────────────────────────────────────────────────────────────────
kpis = fetch("/api/kpis")
if kpis:
    c1, c2, c3, c4 = st.columns(4)
    for col, val, label in zip(
        [c1, c2, c3, c4],
        [
            f"₹{kpis['total_revenue']:,.0f}",
            f"{kpis['total_orders']:,}",
            f"₹{kpis['avg_order_value']:,.0f}",
            f"⭐ {kpis['avg_rating']}"
        ],
        ["Total Revenue", "Total Orders", "Avg Order Value", "Avg Rating"]
    ):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val">{val}</div>
            <div class="kpi-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Charts row 1 ───────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📦 Revenue by Category")
    cat_data = fetch("/api/categories")
    if cat_data:
        df_cat = pd.DataFrame(cat_data["categories"]).sort_values("total_revenue", ascending=True)
        fig, ax = plt.subplots(figsize=(7, 4))
        bars = ax.barh(df_cat["category"], df_cat["total_revenue"] / 1e6,
                       color="#6366f1", edgecolor="white")
        ax.set_xlabel("Revenue (₹ Millions)")
        ax.set_title("Revenue by Category", fontweight="bold")
        ax.grid(axis="x", alpha=0.3)
        for bar, val in zip(bars, df_cat["total_revenue"] / 1e6):
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                    f"₹{val:.1f}M", va="center", fontsize=9)
        plt.tight_layout()
        st.pyplot(fig)

with col2:
    st.subheader("🌍 Revenue by Region")
    reg_data = fetch("/api/regions")
    if reg_data:
        df_reg = pd.DataFrame(reg_data["regions"])
        fig, ax = plt.subplots(figsize=(7, 4))
        colors = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#ddd6fe"]
        wedges, texts, autotexts = ax.pie(
            df_reg["total_revenue"], labels=df_reg["region"],
            autopct="%1.1f%%", colors=colors,
            wedgeprops={"edgecolor": "white", "linewidth": 2}
        )
        for at in autotexts:
            at.set_fontsize(9)
        ax.set_title("Revenue Distribution by Region", fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig)

# ── Monthly trend ──────────────────────────────────────────────────────────
st.subheader("📈 Monthly Revenue Trend")
monthly_data = fetch("/api/monthly")
if monthly_data:
    df_monthly = pd.DataFrame(monthly_data["monthly_trend"])
    df_monthly["period"] = df_monthly["order_year"].astype(str) + "-" + \
                           df_monthly["order_month"].astype(str).str.zfill(2)
    fig, ax = plt.subplots(figsize=(14, 4))
    ax.plot(df_monthly["period"], df_monthly["revenue"] / 1e6,
            color="#6366f1", linewidth=2, marker="o", markersize=4)
    ax.fill_between(df_monthly["period"], df_monthly["revenue"] / 1e6,
                    alpha=0.1, color="#6366f1")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (₹ Millions)")
    ax.set_title("Monthly Revenue Trend", fontweight="bold")
    ax.grid(alpha=0.3)
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)

# ── Top Products ───────────────────────────────────────────────────────────
st.subheader("🏆 Top 10 Products by Revenue")
top_data = fetch("/api/top-products?limit=10")
if top_data:
    df_top = pd.DataFrame(top_data["top_products"])
    df_top["total_revenue"] = df_top["total_revenue"].apply(lambda x: f"₹{x:,.0f}")
    df_top["avg_rating"]    = df_top["avg_rating"].apply(lambda x: f"⭐ {x}")
    df_top.index = range(1, len(df_top) + 1)
    st.dataframe(df_top, use_container_width=True)

# ── Orders explorer ────────────────────────────────────────────────────────
st.subheader("🔍 Orders Explorer")
col_a, col_b, col_c = st.columns(3)
with col_a:
    cat_filter = st.selectbox("Category", ["All", "Electronics", "Clothing",
                              "Books", "Home & Kitchen", "Sports", "Beauty", "Toys", "Automotive"])
with col_b:
    reg_filter = st.selectbox("Region", ["All", "North", "South", "East", "West", "Central"])
with col_c:
    lim = st.slider("Records", 10, 200, 50)

params = f"?limit={lim}"
if cat_filter != "All": params += f"&category={cat_filter}"
if reg_filter != "All": params += f"&region={reg_filter}"

orders_data = fetch(f"/api/orders{params}")
if orders_data:
    df_orders = pd.DataFrame(orders_data["orders"])
    if not df_orders.empty:
        display_cols = ["order_id", "order_date", "category", "product_name",
                        "revenue", "region", "order_status", "rating"]
        display_cols = [c for c in display_cols if c in df_orders.columns]
        st.dataframe(df_orders[display_cols], use_container_width=True)
    else:
        st.info("No orders found for the selected filters.")

st.markdown("---")
st.caption("Built by Harshit Srivastava · E-Commerce Data Pipeline · PySpark + MongoDB + FastAPI + Streamlit")

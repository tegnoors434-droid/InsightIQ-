
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "cleaned" / "online_retail_cleaned.csv"

st.set_page_config(
    page_title="InsightIQ | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #e2e8f0;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid #263449;
    }

    .main-title {
        font-size: 36px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 15px;
        margin-bottom: 30px;
    }

    .section-title {
        font-size: 23px;
        font-weight: 700;
        color: #f1f5f9;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #17243a, #172033);
        border: 1px solid #293c59;
        padding: 20px;
        border-radius: 14px;
    }

    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
    }
    div[data-testid="stMetricValue"] {
    color: #60a5fa;
    font-weight: 700;
    font-size: clamp(18px, 2vw, 27px);
    white-space: normal;
    overflow-wrap: anywhere;
}

    
    

    .footer {
        text-align: center;
        color: #64748b;
        padding: 25px;
        font-size: 13px;
    }

    hr {
        border-color: #263449;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. LOAD DATA
# ==========================================

@st.cache_data
def load_data(path):
    data = pd.read_csv(path)

    data.columns = data.columns.str.strip().str.lower()

    data["invoice_date"] = pd.to_datetime(
        data["invoice_date"], errors="coerce"
    )

    if "sales_amount" in data.columns:
        data["revenue"] = pd.to_numeric(
            data["sales_amount"], errors="coerce"
        )
    elif "revenue" in data.columns:
        data["revenue"] = pd.to_numeric(
            data["revenue"], errors="coerce"
        )
    else:
        data["revenue"] = (
            pd.to_numeric(data["quantity"], errors="coerce") *
            pd.to_numeric(data["unit_price"], errors="coerce")
        )

    data["quantity"] = pd.to_numeric(
        data["quantity"], errors="coerce"
    )

    return data


if not DATA_FILE.exists():
    st.error("Cleaned dataset not found.")
    st.info("Run notebooks/02_data_cleaning.ipynb first.")
    st.stop()

df = load_data(DATA_FILE)

required = ["invoice", "customer_id", "country",
            "invoice_date", "quantity", "revenue"]

missing = [col for col in required if col not in df.columns]

if missing:
    st.error(f"Missing required columns: {missing}")
    st.stop()

# Use the project's existing valid-sales flag.
if "is_valid_sale" in df.columns:
    sales = df[df["is_valid_sale"].astype(str).str.lower().isin(
        ["true", "1"]
    )].copy()
else:
    sales = df[
        (df["quantity"] > 0) &
        (df["revenue"] > 0)
    ].copy()

sales = sales.dropna(subset=["invoice_date", "country"])

# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("## 📊 InsightIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

countries = sorted(sales["country"].dropna().unique())

selected_country = st.sidebar.selectbox(
    "Select Country",
    ["All Countries"] + countries
)

min_date = sales["invoice_date"].min().date()
max_date = sales["invoice_date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

filtered = sales.copy()

if selected_country != "All Countries":
    filtered = filtered[
        filtered["country"] == selected_country
    ]

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range

    filtered = filtered[
        (filtered["invoice_date"].dt.date >= start_date) &
        (filtered["invoice_date"].dt.date <= end_date)
    ]

st.sidebar.divider()
st.sidebar.caption("InsightIQ | Business Intelligence")

# ==========================================
# 5. HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📊 InsightIQ</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'E-Commerce Sales Analytics & Business Intelligence Dashboard'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")

if filtered.empty:
    st.warning("No sales data available for the selected filters.")
    st.stop()

# ==========================================
# 6. KPI CALCULATIONS
# ==========================================

total_revenue = filtered["revenue"].sum()
total_orders = filtered["invoice"].nunique()
total_customers = filtered["customer_id"].nunique()
units_sold = filtered["quantity"].sum()

# ==========================================
# 7. KPI DISPLAY
# ==========================================

st.markdown(
    '<div class="section-title">Business Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Total Revenue",
    f"{total_revenue:,.2f}"
)

c2.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

c3.metric(
    "👥 Total Customers",
    f"{total_customers:,}"
)

c4.metric(
    "📦 Units Sold",
    f"{units_sold:,.0f}"
)

st.markdown("---")

# ==========================================
# 8. MONTHLY REVENUE ANALYSIS
# ==========================================

st.markdown(
    '<div class="section-title">📈 Revenue Performance</div>',
    unsafe_allow_html=True
)

monthly = (
    filtered.groupby(
        pd.Grouper(key="invoice_date", freq="MS")
    )["revenue"]
    .sum()
    .reset_index()
)

monthly.columns = ["Month", "Revenue"]

fig_monthly = px.area(
    monthly,
    x="Month",
    y="Revenue",
    markers=True,
    title="Monthly Revenue Trend",
    color_discrete_sequence=["#38bdf8"]
)

fig_monthly.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e2e8f0",
    height=430,
    margin=dict(l=20, r=20, t=60, b=20)
)

st.plotly_chart(fig_monthly, use_container_width=True)

# ==========================================
# 9. COUNTRY PERFORMANCE
# ==========================================

st.markdown(
    '<div class="section-title">🌍 Geographical Performance</div>',
    unsafe_allow_html=True
)

country_data = (
    filtered.groupby("country")["revenue"]
    .sum()
    .nlargest(10)
    .reset_index()
)

left, right = st.columns(2)

with left:
    fig_country = px.bar(
        country_data.sort_values("revenue"),
        x="revenue",
        y="country",
        orientation="h",
        title="Top 10 Countries by Revenue",
        color="revenue",
        color_continuous_scale="Blues"
    )

    fig_country.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        height=430
    )

    st.plotly_chart(fig_country, use_container_width=True)

with right:
    fig_pie = px.pie(
        country_data,
        names="country",
        values="revenue",
        title="Revenue Share by Country",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_pie.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        font_color="#e2e8f0",
        height=430
    )

    st.plotly_chart(fig_pie, use_container_width=True)

# ==========================================
# 10. TOP PRODUCTS
# ==========================================

st.markdown(
    '<div class="section-title">🏆 Product Performance</div>',
    unsafe_allow_html=True
)

if "description" in filtered.columns:
    products = (
        filtered.groupby("description")["revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig_products = px.bar(
        products.sort_values("revenue"),
        x="revenue",
        y="description",
        orientation="h",
        title="Top 10 Products by Revenue",
        color="revenue",
        color_continuous_scale="Teal"
    )

    fig_products.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        height=480
    )

    st.plotly_chart(fig_products, use_container_width=True)

# ==========================================
# 11. BUSINESS INSIGHTS
# ==========================================

st.markdown(
    '<div class="section-title">💡 Business Insights</div>',
    unsafe_allow_html=True
)

avg_order_value = (
    total_revenue / total_orders if total_orders else 0
)

avg_customer_revenue = (
    total_revenue / total_customers if total_customers else 0
)

i1, i2 = st.columns(2)

with i1:
    st.metric("Average Order Value", f"{avg_order_value:,.2f}")

with i2:
    st.metric(
        "Average Revenue per Customer",
        f"{avg_customer_revenue:,.2f}"
    )

if not country_data.empty:
    st.info(
        f"Your highest-revenue country in the selected period is "
        f"**{country_data.iloc[0]['country']}**."
    )

# ==========================================
# 12. DATA PREVIEW
# ==========================================

with st.expander("View Filtered Sales Data"):
    st.dataframe(
        filtered.head(100),
        use_container_width=True
    )

st.markdown("---")

st.markdown(
    '<div class="footer">'
    'InsightIQ | E-Commerce Analytics Platform<br>'
    'Built with Python, Streamlit, Pandas and Plotly'
    '</div>',
    unsafe_allow_html=True
)

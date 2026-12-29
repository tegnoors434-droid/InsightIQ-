
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "cleaned" / "online_retail_cleaned.csv"

st.set_page_config(
    page_title="Product Analysis | InsightIQ",
    page_icon="📦",
    layout="wide"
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

    .page-title {
        font-size: 36px;
        font-weight: 800;
        color: #f8fafc;
    }

    .page-subtitle {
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

    hr {
        border-color: #263449;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. HEADER
# ==========================================

st.markdown(
    '<div class="page-title">📦 Product Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Product performance, sales contribution and revenue insights'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# 4. LOAD DATA
# ==========================================

if not DATA_PATH.exists():
    st.error("Cleaned dataset not found.")
    st.info("Run notebooks/02_data_cleaning.ipynb first.")
    st.stop()

@st.cache_data
def load_data(path):
    data = pd.read_csv(path)
    data.columns = data.columns.str.strip().str.lower()
    return data

df = load_data(str(DATA_PATH))

# ==========================================
# 5. VALIDATE DATA
# ==========================================

required_columns = [
    "description",
    "quantity",
    "sales_amount",
    "is_valid_sale",
    "invoice"
]

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

df["quantity"] = pd.to_numeric(
    df["quantity"], errors="coerce"
)

df["sales_amount"] = pd.to_numeric(
    df["sales_amount"], errors="coerce"
)

valid_flag = df["is_valid_sale"].astype(str).str.lower().isin(
    ["true", "1"]
)

sales = df[
    valid_flag &
    (df["quantity"] > 0) &
    (df["sales_amount"] > 0)
].copy()

sales = sales.dropna(
    subset=["description", "sales_amount", "quantity"]
)

if sales.empty:
    st.warning("No valid product sales found.")
    st.stop()

# ==========================================
# 6. PRODUCT CALCULATIONS
# ==========================================

product_data = (
    sales.groupby("description")
    .agg(
        revenue=("sales_amount", "sum"),
        units_sold=("quantity", "sum"),
        transactions=("invoice", "nunique")
    )
    .reset_index()
)

product_data = product_data.sort_values(
    "revenue",
    ascending=False
)

total_products = sales["description"].nunique()
total_revenue = sales["sales_amount"].sum()
total_units = sales["quantity"].sum()
total_transactions = sales["invoice"].nunique()

top_product = (
    product_data.iloc[0]["description"]
    if not product_data.empty else "N/A"
)

# ==========================================
# 7. SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("## 📊 InsightIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Product Filters")

search_product = st.sidebar.text_input(
    "Search Product",
    placeholder="Enter product name..."
)

sort_option = st.sidebar.selectbox(
    "Sort Products By",
    [
        "Revenue",
        "Units Sold",
        "Transactions"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Product Intelligence | InsightIQ")

# Apply product search
filtered_products = product_data.copy()

if search_product:
    filtered_products = filtered_products[
        filtered_products["description"].str.contains(
            search_product,
            case=False,
            na=False
        )
    ]

sort_columns = {
    "Revenue": "revenue",
    "Units Sold": "units_sold",
    "Transactions": "transactions"
}

filtered_products = filtered_products.sort_values(
    sort_columns[sort_option],
    ascending=False
)

# ==========================================
# 8. KPI CARDS
# ==========================================

st.markdown(
    '<div class="section-title">Product Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "📦 Total Products",
    f"{total_products:,}"
)

c2.metric(
    "💰 Product Revenue",
    f"{total_revenue:,.2f}"
)

c3.metric(
    "🛒 Units Sold",
    f"{total_units:,.0f}"
)

c4.metric(
    "🔝 Top Product",
    top_product[:22] + ("..." if len(top_product) > 22 else "")
)

st.divider()

# ==========================================
# 9. TOP PRODUCTS BY REVENUE
# ==========================================

st.markdown(
    '<div class="section-title">🏆 Revenue Performance</div>',
    unsafe_allow_html=True
)

if filtered_products.empty:
    st.warning("No products match your search.")
else:
    top_15 = (
        filtered_products.nlargest(15, "revenue")
        .sort_values("revenue")
    )

    fig = px.bar(
        top_15,
        x="revenue",
        y="description",
        orientation="h",
        color="revenue",
        color_continuous_scale="Blues",
        title="Top 15 Products by Revenue",
        labels={
            "revenue": "Revenue",
            "description": "Product"
        }
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        height=600,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ==========================================
# 10. TOP PRODUCTS BY UNITS
# ==========================================

st.markdown(
    '<div class="section-title">📊 Sales Volume Analysis</div>',
    unsafe_allow_html=True
)

top_units = (
    filtered_products.nlargest(10, "units_sold")
    .sort_values("units_sold")
)

if not top_units.empty:
    fig2 = px.bar(
        top_units,
        x="units_sold",
        y="description",
        orientation="h",
        color="units_sold",
        color_continuous_scale="Teal",
        title="Top 10 Products by Units Sold",
        labels={
            "units_sold": "Units Sold",
            "description": "Product"
        }
    )

    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        height=500,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# ==========================================
# 11. PRODUCT PERFORMANCE TABLE
# ==========================================

st.markdown(
    '<div class="section-title">📋 Product Performance Details</div>',
    unsafe_allow_html=True
)

display_data = filtered_products.copy()

display_data.columns = [
    "Product",
    "Revenue",
    "Units Sold",
    "Transactions"
]

st.dataframe(
    display_data.head(100),
    use_container_width=True,
    hide_index=True,
    column_config={
        "Revenue": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Units Sold": st.column_config.NumberColumn(
            format="%d"
        )
    }
)

# ==========================================
# 12. BUSINESS INSIGHTS
# ==========================================

st.markdown(
    '<div class="section-title">💡 Product Insights</div>',
    unsafe_allow_html=True
)

if not product_data.empty:
    best_revenue = product_data.iloc[0]
    best_volume = product_data.nlargest(
        1, "units_sold"
    ).iloc[0]

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            f"**Highest Revenue Product**\n\n"
            f"{best_revenue['description']}\n\n"
            f"Revenue: {best_revenue['revenue']:,.2f}"
        )

    with col2:
        st.info(
            f"**Best Selling Product**\n\n"
            f"{best_volume['description']}\n\n"
            f"Units Sold: {best_volume['units_sold']:,.0f}"
        )

# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#64748b; padding:20px;">
        InsightIQ | Product Analytics Module<br>
        Built with Python, Streamlit, Pandas and Plotly
    </div>
    """,
    unsafe_allow_html=True
)

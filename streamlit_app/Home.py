
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "cleaned" / "online_retail_cleaned.csv"

st.set_page_config(
    page_title="InsightIQ | Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. CUSTOM CSS
# =====================================================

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


# =====================================================
# 3. LOAD AND PREPROCESS DATA
# =====================================================

@st.cache_data(show_spinner="Loading sales dataset...")
def load_data(path):

    data = pd.read_csv(path, low_memory=False)

    data.columns = (
        data.columns
        .str.strip()
        .str.lower()
    )

    # Convert invoice date
    if "invoice_date" in data.columns:
        data["invoice_date"] = pd.to_datetime(
            data["invoice_date"],
            errors="coerce"
        )

    # Convert numeric columns
    for column in ["quantity", "unit_price", "sales_amount"]:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

    # Calculate revenue
    if "sales_amount" in data.columns:
        data["revenue"] = data["sales_amount"]

    elif "revenue" in data.columns:
        data["revenue"] = pd.to_numeric(
            data["revenue"],
            errors="coerce"
        )

    elif {"quantity", "unit_price"}.issubset(data.columns):
        data["revenue"] = (
            data["quantity"] * data["unit_price"]
        )

    else:
        raise ValueError(
            "Dataset does not contain the columns required to calculate revenue."
        )

    return data


# Check dataset availability
if not DATA_FILE.exists():
    st.error("Cleaned dataset not found.")
    st.write("Expected dataset location:")
    st.code(str(DATA_FILE))
    st.info(
        "Check that online_retail_cleaned.csv exists "
        "inside data/cleaned/ in your GitHub repository."
    )
    st.stop()


# Load dataset safely
try:
    df = load_data(DATA_FILE)

except Exception as error:
    st.error("Unable to load the sales dataset.")
    st.exception(error)
    st.stop()


# =====================================================
# 4. VALIDATE DATA
# =====================================================

required_columns = [
    "invoice",
    "customer_id",
    "country",
    "invoice_date",
    "quantity",
    "revenue"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        f"Missing required dataset columns: {missing_columns}"
    )
    st.stop()


# =====================================================
# 5. FILTER VALID SALES
# =====================================================

if "is_valid_sale" in df.columns:

    valid_mask = (
        df["is_valid_sale"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1"])
    )

    sales = df[valid_mask].copy()

else:

    sales = df[
        (df["quantity"] > 0) &
        (df["revenue"] > 0)
    ].copy()


sales = sales.dropna(
    subset=["invoice_date", "country", "revenue"]
)

if sales.empty:
    st.error("No valid sales records were found in the dataset.")
    st.stop()


# =====================================================
# 6. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("## 📊 InsightIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Dashboard Filters")

countries = sorted(
    sales["country"].dropna().unique().tolist()
)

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

# Country filter
if selected_country != "All Countries":

    filtered = filtered[
        filtered["country"] == selected_country
    ]

# Date filter
if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered = filtered[
            (filtered["invoice_date"].dt.date >= start_date) &
            (filtered["invoice_date"].dt.date <= end_date)
        ]

elif date_range:

    filtered = filtered[
        filtered["invoice_date"].dt.date == date_range
    ]


st.sidebar.divider()
st.sidebar.caption("InsightIQ | Business Intelligence")


# =====================================================
# 7. HEADER
# =====================================================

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
    st.warning(
        "No sales data available for the selected filters. "
        "Please change your filters."
    )
    st.stop()


# =====================================================
# 8. KPI CALCULATIONS
# =====================================================

total_revenue = filtered["revenue"].sum()

total_orders = filtered["invoice"].nunique()

total_customers = filtered["customer_id"].nunique()

units_sold = filtered["quantity"].sum()


# =====================================================
# 9. KPI DISPLAY
# =====================================================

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


# =====================================================
# 10. MONTHLY REVENUE ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">📈 Revenue Performance</div>',
    unsafe_allow_html=True
)

monthly = (
    filtered.groupby(
        pd.Grouper(
            key="invoice_date",
            freq="MS"
        )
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
    margin=dict(
        l=20,
        r=20,
        t=60,
        b=20
    )
)

st.plotly_chart(
    fig_monthly,
    width="stretch"
)


# =====================================================
# 11. COUNTRY PERFORMANCE
# =====================================================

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

    st.plotly_chart(
        fig_country,
        width="stretch"
    )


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

    st.plotly_chart(
        fig_pie,
        width="stretch"
    )


# =====================================================
# 12. TOP PRODUCTS
# =====================================================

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

    products = products.dropna(
        subset=["description"]
    )

    if not products.empty:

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

        st.plotly_chart(
            fig_products,
            width="stretch"
        )

else:

    st.info(
        "Product descriptions are not available in this dataset."
    )


# =====================================================
# 13. BUSINESS INSIGHTS
# =====================================================

st.markdown(
    '<div class="section-title">💡 Business Insights</div>',
    unsafe_allow_html=True
)

avg_order_value = (
    total_revenue / total_orders
    if total_orders else 0
)

avg_customer_revenue = (
    total_revenue / total_customers
    if total_customers else 0
)

i1, i2 = st.columns(2)

with i1:

    st.metric(
        "Average Order Value",
        f"{avg_order_value:,.2f}"
    )

with i2:

    st.metric(
        "Average Revenue per Customer",
        f"{avg_customer_revenue:,.2f}"
    )


if not country_data.empty:

    highest_country = country_data.iloc[0]["country"]

    st.info(
        f"Your highest-revenue country in the selected period is "
        f"**{highest_country}**."
    )


# =====================================================
# 14. DATA PREVIEW
# =====================================================

with st.expander("View Filtered Sales Data"):

    st.dataframe(
        filtered.head(100),
        width="stretch"
    )


# =====================================================
# 15. FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    '<div class="footer">'
    'InsightIQ | E-Commerce Analytics Platform<br>'
    'Built with Python, Streamlit, Pandas and Plotly'
    '</div>',
    unsafe_allow_html=True
)



from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Geography Analysis | InsightIQ",
    page_icon="🌍",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "cleaned" / "online_retail_cleaned.csv"


# ==========================================
# 2. CUSTOM UI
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
        margin-bottom: 25px;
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
    '<div class="page-title">🌍 Geographical Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'Global sales distribution, country performance and market insights'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# 4. LOAD DATA
# ==========================================

if not DATA_PATH.exists():
    st.error("Cleaned dataset not found.")
    st.info("Run your data cleaning notebook first.")
    st.stop()


@st.cache_data
def load_data(path):
    data = pd.read_csv(path)

    data.columns = (
        data.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    return data


try:
    df = load_data(str(DATA_PATH))

except Exception as e:
    st.error(f"Dataset loading failed: {e}")
    st.stop()


# ==========================================
# 5. COLUMN VALIDATION
# ==========================================

if "country" not in df.columns:
    st.error("Country column is missing from dataset.")
    st.stop()

revenue_column = next(
    (
        col for col in [
            "sales_amount",
            "revenue",
            "total_amount"
        ]
        if col in df.columns
    ),
    None
)

if revenue_column is None:
    st.error("Revenue column not found.")
    st.stop()


df[revenue_column] = pd.to_numeric(
    df[revenue_column],
    errors="coerce"
)

df["country"] = (
    df["country"]
    .astype("string")
    .str.strip()
)


# ==========================================
# 6. VALID SALES FILTERING
# ==========================================

sales = df.copy()

if "is_valid_sale" in sales.columns:

    valid = sales["is_valid_sale"].astype(str).str.lower().isin(
        ["true", "1", "yes"]
    )

    sales = sales[valid]

elif "quantity" in sales.columns:

    sales["quantity"] = pd.to_numeric(
        sales["quantity"],
        errors="coerce"
    )

    sales = sales[sales["quantity"] > 0]

    if "invoice" in sales.columns:
        sales = sales[
            ~sales["invoice"].astype(str).str.startswith("C")
        ]


sales = sales.dropna(
    subset=["country", revenue_column]
)

sales = sales[
    sales["country"].str.lower() != ""
]


# ==========================================
# 7. COUNTRY AGGREGATION
# ==========================================

country_data = (
    sales.groupby("country")
    .agg(
        revenue=(revenue_column, "sum"),
        transactions=(
            "invoice", "nunique"
        ) if "invoice" in sales.columns
        else (revenue_column, "count")
    )
    .reset_index()
)

if country_data.empty:
    st.warning("No valid geographical sales data available.")
    st.stop()


if "quantity" in sales.columns:

    units = (
        sales.groupby("country")["quantity"]
        .sum()
        .reset_index(name="units_sold")
    )

    country_data = country_data.merge(
        units,
        on="country",
        how="left"
    )


# ==========================================
# 8. SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("## 🌍 InsightIQ")
st.sidebar.caption("Global E-Commerce Intelligence")
st.sidebar.divider()

st.sidebar.markdown("### Geography Filters")

all_countries = sorted(
    country_data["country"].unique().tolist()
)

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    all_countries,
    default=all_countries
)

sort_by = st.sidebar.selectbox(
    "Rank Countries By",
    ["Revenue", "Transactions"]
)

st.sidebar.divider()

st.sidebar.caption(
    "Geographical Intelligence | InsightIQ"
)


# ==========================================
# 9. APPLY FILTERS
# ==========================================

filtered = country_data[
    country_data["country"].isin(selected_countries)
].copy()

if filtered.empty:
    st.warning("Select at least one country.")
    st.stop()


# ==========================================
# 10. KPI CALCULATIONS
# ==========================================

total_revenue = filtered["revenue"].sum()

total_countries = filtered["country"].nunique()

total_transactions = filtered["transactions"].sum()

top_country = filtered.loc[
    filtered["revenue"].idxmax(),
    "country"
]

avg_revenue = (
    total_revenue / total_countries
    if total_countries else 0
)


# ==========================================
# 11. KPI DASHBOARD
# ==========================================

st.markdown(
    '<div class="section-title">Global Sales Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Total Revenue",
    f"{total_revenue:,.2f}"
)

c2.metric(
    "🌎 Active Countries",
    f"{total_countries:,}"
)

c3.metric(
    "🧾 Transactions",
    f"{total_transactions:,.0f}"
)

c4.metric(
    "🏆 Top Market",
    top_country
)

st.divider()


# ==========================================
# 12. GLOBAL REVENUE MAP
# ==========================================

st.markdown(
    '<div class="section-title">🗺️ Global Sales Distribution</div>',
    unsafe_allow_html=True
)

fig_map = px.choropleth(
    filtered,
    locations="country",
    locationmode="country names",
    color="revenue",
    hover_name="country",
    hover_data={
        "revenue": ":,.2f",
        "transactions": True
    },
    color_continuous_scale="Blues",
    title="Global Revenue Distribution"
)

fig_map.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e2e8f0",
    geo=dict(
        bgcolor="#111827",
        showframe=False,
        showcoastlines=True,
        coastlinecolor="#64748b",
        showland=True,
        landcolor="#1e293b"
    ),
    height=550,
    margin=dict(l=10, r=10, t=60, b=10)
)

st.plotly_chart(
    fig_map,
    use_container_width=True
)

st.divider()


# ==========================================
# 13. COUNTRY PERFORMANCE RANKINGS
# ==========================================

st.markdown(
    '<div class="section-title">🏆 Country Performance Rankings</div>',
    unsafe_allow_html=True
)

if sort_by == "Revenue":
    ranking = filtered.sort_values(
        "revenue",
        ascending=False
    )
else:
    ranking = filtered.sort_values(
        "transactions",
        ascending=False
    )

top_10 = ranking.head(10).sort_values(
    sort_by.lower(),
    ascending=True
)

fig_bar = px.bar(
    top_10,
    x=sort_by.lower(),
    y="country",
    orientation="h",
    color=sort_by.lower(),
    color_continuous_scale="Blues",
    title=f"Top 10 Countries by {sort_by}",
    text=sort_by.lower()
)

fig_bar.update_traces(
    texttemplate="%{text:,.0f}",
    textposition="outside"
)

fig_bar.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    plot_bgcolor="#111827",
    font_color="#e2e8f0",
    height=500,
    showlegend=False
)

st.plotly_chart(
    fig_bar,
    use_container_width=True
)

st.divider()


# ==========================================
# 14. MARKET REVENUE SHARE
# ==========================================

st.markdown(
    '<div class="section-title">📊 Market Revenue Share</div>',
    unsafe_allow_html=True
)

fig_pie = px.pie(
    filtered.nlargest(10, "revenue"),
    names="country",
    values="revenue",
    title="Top 10 Countries Revenue Share",
    hole=0.5,
    color_discrete_sequence=px.colors.qualitative.Pastel
)

fig_pie.update_traces(
    textposition="inside",
    textinfo="percent+label",
    hovertemplate=(
        "<b>%{label}</b><br>"
        "Revenue: %{value:,.2f}<br>"
        "Share: %{percent}"
        "<extra></extra>"
    )
)

fig_pie.update_layout(
    template="plotly_dark",
    paper_bgcolor="#111827",
    font_color="#e2e8f0",
    height=550,
    showlegend=True,
    legend_title_text="Countries"
)

st.plotly_chart(
    fig_pie,
    use_container_width=True
)

st.divider()


# ==========================================
# 15. COUNTRY PERFORMANCE TABLE
# ==========================================

st.markdown(
    '<div class="section-title">📋 Country Performance Details</div>',
    unsafe_allow_html=True
)

table = filtered.sort_values(
    "revenue",
    ascending=False
).copy()

table["revenue_share"] = (
    table["revenue"] / total_revenue * 100
).round(2)

st.dataframe(
    table,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# 16. BUSINESS INSIGHTS
# ==========================================

st.markdown(
    '<div class="section-title">💡 Geographical Insights</div>',
    unsafe_allow_html=True
)

best = filtered.loc[
    filtered["revenue"].idxmax()
]

insight_left, insight_right = st.columns(2)

with insight_left:

    st.info(
        f"**Leading Market**\n\n"
        f"{best['country']}\n\n"
        f"Revenue: {best['revenue']:,.2f}"
    )

with insight_right:

    st.info(
        f"**Average Revenue per Country**\n\n"
        f"{avg_revenue:,.2f}"
    )


# ==========================================
# 17. DOWNLOAD REPORT
# ==========================================

st.divider()

csv = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "⬇️ Download Geography Report",
    data=csv,
    file_name="insightiq_geography_report.csv",
    mime="text/csv"
)


# ==========================================
# 18. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#64748b;
    padding:20px;
">
    InsightIQ | Global Business Intelligence<br>
    Built with Python, Streamlit, Pandas and Plotly
</div>
""", unsafe_allow_html=True)


from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Customer Analysis | InsightIQ",
    page_icon="👥",
    layout="wide"
)

ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = ROOT / "data" / "processed" / "customer_segments.csv"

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
    '<div class="page-title">👥 Customer Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="page-subtitle">'
    'RFM-based customer segmentation and behavioral analytics'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# ==========================================
# 4. LOAD CUSTOMER DATA
# ==========================================

if not DATA_PATH.exists():
    st.warning(
        "Customer segmentation dataset not found. "
        "Run notebooks/04_customer_segmentation.ipynb first."
    )
    st.stop()


@st.cache_data
def load_customer_data(path):
    data = pd.read_csv(path)

    data.columns = (
        data.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    return data


try:
    rfm = load_customer_data(str(DATA_PATH))

except Exception as e:
    st.error(f"Unable to load customer dataset: {e}")
    st.stop()

# ==========================================
# 5. DATA VALIDATION
# ==========================================

if "segment" not in rfm.columns:
    st.error(
        f"Missing segment column. Available columns: "
        f"{rfm.columns.tolist()}"
    )
    st.stop()

rfm["segment"] = rfm["segment"].astype("string").str.strip()

rfm = rfm.dropna(subset=["segment"]).copy()

rfm = rfm[
    rfm["segment"].str.lower().ne("")
].copy()

if rfm.empty:
    st.warning("No valid customer records found.")
    st.stop()

# Convert numeric columns safely
numeric_columns = [
    "recency",
    "frequency",
    "monetary",
    "r_score",
    "f_score",
    "m_score"
]

for col in numeric_columns:
    if col in rfm.columns:
        rfm[col] = pd.to_numeric(
            rfm[col], errors="coerce"
        )

# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("## 📊 InsightIQ")
st.sidebar.caption("E-Commerce Intelligence Platform")
st.sidebar.divider()

st.sidebar.markdown("### Customer Filters")

segments = sorted(rfm["segment"].unique().tolist())

selected_segment = st.sidebar.selectbox(
    "Select Customer Segment",
    ["All Segments"] + segments
)

search_customer = ""

if "customer_id" in rfm.columns:
    search_customer = st.sidebar.text_input(
        "Search Customer ID",
        placeholder="Enter customer ID..."
    )

st.sidebar.divider()

st.sidebar.caption("Customer Intelligence | InsightIQ")

# Apply filters
filtered = rfm.copy()

if selected_segment != "All Segments":
    filtered = filtered[
        filtered["segment"] == selected_segment
    ]

if search_customer and "customer_id" in filtered.columns:
    filtered = filtered[
        filtered["customer_id"].astype(str).str.contains(
            search_customer,
            case=False,
            na=False
        )
    ]

if filtered.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# ==========================================
# 7. KPI CALCULATIONS
# ==========================================

total_customers = len(filtered)

# Overall number of segments in the dataset
total_segments = rfm["segment"].nunique()

champions = (
    filtered["segment"].str.lower() == "champions"
).sum()

champion_percentage = (
    champions / total_customers * 100
    if total_customers else 0
)

total_monetary = (
    filtered["monetary"].sum()
    if "monetary" in filtered.columns else None
)

# ==========================================
# 8. KPI CARDS
# ==========================================

st.markdown(
    '<div class="section-title">Customer Overview</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "👥 Total Customers",
    f"{total_customers:,}"
)

c2.metric(
    "🎯 Customer Segments",
    f"{total_segments:,}"
)

c3.metric(
    "🏆 Champions",
    f"{champions:,}"
)

c4.metric(
    "⭐ Champion Share",
    f"{champion_percentage:.1f}%"
)

st.divider()

# ==========================================
# 9. CUSTOMER SEGMENT DISTRIBUTION
# ==========================================

st.markdown(
    '<div class="section-title">📊 Customer Segmentation</div>',
    unsafe_allow_html=True
)

segment_counts = (
    filtered["segment"]
    .value_counts()
    .rename_axis("segment")
    .reset_index(name="customers")
)

left, right = st.columns(2)

with left:

    fig_bar = px.bar(
        segment_counts.sort_values("customers"),
        x="customers",
        y="segment",
        orientation="h",
        color="segment",
        title="Customers by Segment",
        text="customers",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_bar.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        showlegend=False,
        height=450,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig_bar,
        use_container_width=True
    )

with right:

    fig_pie = px.pie(
        segment_counts,
        names="segment",
        values="customers",
        title="Customer Segment Share",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig_pie.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        font_color="#e2e8f0",
        height=450,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig_pie,
        use_container_width=True
    )

st.divider()

# ==========================================
# 10. CUSTOMER MONETARY ANALYSIS
# ==========================================

if "monetary" in filtered.columns:

    st.markdown(
        '<div class="section-title">💰 Customer Value Analysis</div>',
        unsafe_allow_html=True
    )

    monetary_data = (
        filtered.groupby("segment")["monetary"]
        .mean()
        .reset_index()
        .sort_values("monetary", ascending=False)
    )

    fig_monetary = px.bar(
        monetary_data,
        x="segment",
        y="monetary",
        color="monetary",
        text_auto=".2s",
        title="Average Monetary Value by Segment",
        color_continuous_scale="Blues"
    )

    fig_monetary.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#e2e8f0",
        height=430
    )

    st.plotly_chart(
        fig_monetary,
        use_container_width=True
    )

# ==========================================
# 11. RFM ANALYSIS
# ==========================================

st.markdown(
    '<div class="section-title">📈 RFM Behavioral Analysis</div>',
    unsafe_allow_html=True
)

available_rfm = [
    col for col in [
        "recency",
        "frequency",
        "monetary"
    ]
    if col in filtered.columns
]

if len(available_rfm) >= 2:

    if "segment" in filtered.columns:

        rfm_summary = (
            filtered.groupby("segment")[available_rfm]
            .mean()
            .reset_index()
        )

        st.markdown("#### Average RFM Metrics by Segment")

        st.dataframe(
            rfm_summary.round(2),
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("Additional RFM metrics are not available.")

# ==========================================
# 12. SEGMENT SUMMARY
# ==========================================

st.markdown(
    '<div class="section-title">📋 Segment Performance Details</div>',
    unsafe_allow_html=True
)

summary = (
    filtered.groupby("segment")
    .agg(
        customers=("segment", "count")
    )
    .reset_index()
)

summary["customer_share"] = (
    summary["customers"] /
    summary["customers"].sum() * 100
).round(2)

if "monetary" in filtered.columns:

    revenue_summary = (
        filtered.groupby("segment")["monetary"]
        .sum()
        .reset_index(name="total_monetary")
    )

    summary = summary.merge(
        revenue_summary,
        on="segment",
        how="left"
    )

st.dataframe(
    summary,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# 13. CUSTOMER DATA EXPLORER
# ==========================================

st.markdown(
    '<div class="section-title">🔍 Customer Data Explorer</div>',
    unsafe_allow_html=True
)

rfm_columns = [
    col for col in [
        "customer_id",
        "recency",
        "frequency",
        "monetary",
        "r_score",
        "f_score",
        "m_score",
        "segment"
    ]
    if col in filtered.columns
]

if rfm_columns:

    st.dataframe(
        filtered[rfm_columns].head(100),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No additional RFM columns available.")

# ==========================================
# 14. BUSINESS INSIGHTS
# ==========================================

st.markdown(
    '<div class="section-title">💡 Customer Insights</div>',
    unsafe_allow_html=True
)

insight_left, insight_right = st.columns(2)

largest_segment = segment_counts.iloc[0]

with insight_left:
    st.info(
        f"**Largest Customer Segment**\n\n"
        f"{largest_segment['segment']}\n\n"
        f"Customers: {largest_segment['customers']:,}"
    )

with insight_right:

    if "monetary" in filtered.columns:

        avg_value = filtered["monetary"].mean()

        st.info(
            f"**Average Customer Monetary Value**\n\n"
            f"{avg_value:,.2f}"
        )

    else:
        st.info("Monetary information is unavailable.")

# ==========================================
# 15. DOWNLOAD CUSTOMER DATA
# ==========================================

st.divider()

csv = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Customer Segmentation CSV",
    data=csv,
    file_name="customer_segments_filtered.csv",
    mime="text/csv"
)

# ==========================================
# 16. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#64748b; padding:20px;">
        InsightIQ | Customer Intelligence Module<br>
        Built with Python, Streamlit, Pandas and Plotly
    </div>
    """,
    unsafe_allow_html=True
)

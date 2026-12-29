
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="InsightIQ | Sales Forecast",
    page_icon="📈",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[2]

FORECAST_PATH = BASE_DIR / "data" / "processed" / "sales_forecast.csv"
CLEANED_PATH = BASE_DIR / "data" / "cleaned" / "online_retail_cleaned.csv"

# --------------------------------------------------
# THEME
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #080f1e;
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background: #101a2d;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #f8fafc;
}

p, label, span {
    color: #cbd5e1;
}

.metric-card {
    background: linear-gradient(135deg, #14233d, #101a2d);
    border: 1px solid #263b5c;
    border-radius: 14px;
    padding: 20px;
    min-height: 120px;
}

.metric-label {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 10px;
}

.metric-value {
    color: #60a5fa;
    font-size: 26px;
    font-weight: 700;
}

.metric-caption {
    color: #94a3b8;
    font-size: 12px;
    margin-top: 6px;
}

.section-card {
    background: #101a2d;
    border: 1px solid #263b5c;
    border-radius: 14px;
    padding: 18px;
}

div[data-testid="stMetricValue"] {
    color: #60a5fa;
    font-weight: 700;
    font-size: clamp(18px, 2vw, 27px);
    white-space: normal;
    overflow-wrap: anywhere;
}

.stDownloadButton button {
    background: #2563eb;
    color: white;
    border: none;
    border-radius: 8px;
}

hr {
    border-color: #263b5c;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def money(value):
    if pd.isna(value):
        return "£0"
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"£{value / 1_000:.1f}K"
    return f"£{value:,.0f}"


def metric_card(label, value, caption=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-caption">{caption}</div>
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# LOAD FORECAST DATA
# --------------------------------------------------

@st.cache_data
def load_forecast():
    if not FORECAST_PATH.exists():
        return pd.DataFrame()

    df = pd.read_csv(FORECAST_PATH)

    if "ds" not in df.columns or "yhat" not in df.columns:
        return pd.DataFrame()

    df["ds"] = pd.to_datetime(df["ds"], errors="coerce")
    df["yhat"] = pd.to_numeric(df["yhat"], errors="coerce")

    for col in ["yhat_lower", "yhat_upper"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["ds", "yhat"])
    df = df.sort_values("ds")

    return df


@st.cache_data
def load_actual_data():
    if not CLEANED_PATH.exists():
        return pd.DataFrame()

    df = pd.read_csv(CLEANED_PATH)

    if "invoice_date" not in df.columns:
        return pd.DataFrame()

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"], errors="coerce"
    )

    if "is_valid_sale" in df.columns:
        df = df[df["is_valid_sale"].astype(str).str.lower().isin(
            ["true", "1", "1.0"]
        )]

    if "sales_amount" not in df.columns:
        if "quantity" in df.columns and "unit_price" in df.columns:
            df["sales_amount"] = (
                pd.to_numeric(df["quantity"], errors="coerce") *
                pd.to_numeric(df["unit_price"], errors="coerce")
            )
        else:
            return pd.DataFrame()

    df["sales_amount"] = pd.to_numeric(
        df["sales_amount"], errors="coerce"
    )

    df = df.dropna(subset=["invoice_date", "sales_amount"])

    monthly = (
        df.set_index("invoice_date")["sales_amount"]
        .resample("MS")
        .sum()
        .reset_index()
    )

    monthly.columns = ["ds", "actual"]

    return monthly


forecast = load_forecast()
actual = load_actual_data()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📈 Sales Forecast")
st.caption(
    "Predict future sales trends using time-series forecasting "
    "and historical retail performance."
)

st.markdown("---")


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

if forecast.empty:
    st.error(
        "Forecast data could not be loaded. "
        "Check that data/processed/sales_forecast.csv exists "
        "and contains the columns 'ds' and 'yhat'."
    )
    st.stop()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Forecast Controls")

period_options = {
    "All periods": len(forecast),
    "Last 6 periods": 6,
    "Last 12 periods": 12
}

selected_period = st.sidebar.selectbox(
    "Forecast display range",
    list(period_options.keys())
)

display_forecast = forecast.tail(
    period_options[selected_period]
).copy()

if display_forecast.empty:
    st.warning("No forecast periods are available.")
    st.stop()

show_confidence = st.sidebar.checkbox(
    "Show confidence interval",
    value=True
)

show_actual = st.sidebar.checkbox(
    "Show historical actual sales",
    value=True
)


# --------------------------------------------------
# KPI CALCULATIONS
# --------------------------------------------------

total_forecast = display_forecast["yhat"].sum()
average_forecast = display_forecast["yhat"].mean()
highest_forecast = display_forecast["yhat"].max()
lowest_forecast = display_forecast["yhat"].min()

peak_date = display_forecast.loc[
    display_forecast["yhat"].idxmax(), "ds"
]

period_count = len(display_forecast)


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.subheader("Forecast Overview")

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card(
        "Total Forecast Revenue",
        money(total_forecast),
        f"Across {period_count} displayed periods"
    )

with c2:
    metric_card(
        "Average Forecast",
        money(average_forecast),
        "Average predicted revenue"
    )

with c3:
    metric_card(
        "Highest Prediction",
        money(highest_forecast),
        f"Expected peak: {peak_date:%b %Y}"
    )

with c4:
    metric_card(
        "Lowest Prediction",
        money(lowest_forecast),
        "Lowest predicted period"
    )

st.markdown("<br>", unsafe_allow_html=True)


# --------------------------------------------------
# ACTUAL VS PREDICTED CHART
# --------------------------------------------------

st.subheader("Actual vs Predicted Revenue")

fig = go.Figure()

if show_actual and not actual.empty:
    fig.add_trace(go.Scatter(
        x=actual["ds"],
        y=actual["actual"],
        mode="lines+markers",
        name="Actual Revenue",
        line=dict(color="#60a5fa", width=3),
        marker=dict(size=5)
    ))

fig.add_trace(go.Scatter(
    x=display_forecast["ds"],
    y=display_forecast["yhat"],
    mode="lines+markers",
    name="Predicted Revenue",
    line=dict(color="#a78bfa", width=3, dash="dash"),
    marker=dict(size=7)
))

if (
    show_confidence
    and "yhat_lower" in display_forecast.columns
    and "yhat_upper" in display_forecast.columns
):
    fig.add_trace(go.Scatter(
        x=pd.concat([
            display_forecast["ds"],
            display_forecast["ds"].iloc[::-1]
        ]),
        y=pd.concat([
            display_forecast["yhat_upper"],
            display_forecast["yhat_lower"].iloc[::-1]
        ]),
        fill="toself",
        fillcolor="rgba(167,139,250,0.13)",
        line=dict(color="rgba(255,255,255,0)"),
        name="Confidence Interval",
        hoverinfo="skip"
    ))

fig.update_layout(
    template="plotly_dark",
    height=440,
    hovermode="x unified",
    paper_bgcolor="#101a2d",
    plot_bgcolor="#101a2d",
    xaxis_title="Date",
    yaxis_title="Revenue (£)",
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    margin=dict(l=20, r=20, t=40, b=20)
)

st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# FORECAST TREND
# --------------------------------------------------

st.subheader("Predicted Revenue Trend")

trend_fig = px.area(
    display_forecast,
    x="ds",
    y="yhat",
    markers=True,
    labels={
        "ds": "Forecast Date",
        "yhat": "Predicted Revenue (£)"
    }
)

trend_fig.update_traces(
    line_color="#60a5fa",
    fillcolor="rgba(96,165,250,0.16)"
)

trend_fig.update_layout(
    template="plotly_dark",
    height=350,
    paper_bgcolor="#101a2d",
    plot_bgcolor="#101a2d",
    margin=dict(l=20, r=20, t=30, b=20)
)

st.plotly_chart(trend_fig, use_container_width=True)


# --------------------------------------------------
# FORECAST DETAILS
# --------------------------------------------------

st.subheader("Forecast Details")

table = display_forecast.copy()
table["ds"] = table["ds"].dt.strftime("%B %Y")

rename_columns = {
    "ds": "Forecast Period",
    "yhat": "Predicted Revenue (£)",
    "yhat_lower": "Lower Estimate (£)",
    "yhat_upper": "Upper Estimate (£)"
}

table = table.rename(columns=rename_columns)

st.dataframe(
    table,
    use_container_width=True,
    hide_index=True
)


# --------------------------------------------------
# BUSINESS INSIGHTS
# --------------------------------------------------

st.subheader("Business Insights")

first_value = display_forecast["yhat"].iloc[0]
last_value = display_forecast["yhat"].iloc[-1]

if first_value != 0:
    change = ((last_value - first_value) / abs(first_value)) * 100
else:
    change = 0

if change > 0:
    trend_message = (
        f"Forecast revenue increases by approximately "
        f"{change:.1f}% from the first to the last displayed period."
    )
elif change < 0:
    trend_message = (
        f"Forecast revenue decreases by approximately "
        f"{abs(change):.1f}% from the first to the last displayed period."
    )
else:
    trend_message = "Forecast revenue remains approximately stable."

i1, i2 = st.columns(2)

with i1:
    st.markdown(
        f"""
        <div class="section-card">
            <h4>📊 Revenue Direction</h4>
            <p>{trend_message}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with i2:
    st.markdown(
        f"""
        <div class="section-card">
            <h4>🎯 Expected Peak</h4>
            <p>
                The highest predicted revenue is
                <b>{money(highest_forecast)}</b>,
                expected in <b>{peak_date:%B %Y}</b>.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# DOWNLOAD FORECAST
# --------------------------------------------------

st.markdown("---")

st.subheader("Export Forecast Report")

download_df = display_forecast.copy()

download_df["ds"] = download_df["ds"].dt.strftime("%Y-%m-%d")

csv = download_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇ Download Forecast CSV",
    data=csv,
    file_name="insightiq_sales_forecast.csv",
    mime="text/csv"
)

st.caption(
    "InsightIQ | Sales Analytics and Forecasting Dashboard"
)

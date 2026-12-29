
import pandas as pd
from pathlib import Path
from prophet import Prophet


def prepare_forecasting_data(df):

    # Keep valid sales only
    sales = df[df["is_valid_sale"] == True].copy()

    # Convert invoice date
    sales["invoice_date"] = pd.to_datetime(
        sales["invoice_date"]
    )

    # Calculate monthly revenue
    monthly = (
        sales
        .set_index("invoice_date")
        .resample("MS")["sales_amount"]
        .sum()
        .reset_index()
    )

    monthly.columns = ["ds", "y"]

    return monthly


def forecast_sales(df, periods=6):

    # Prepare monthly sales data
    monthly = prepare_forecasting_data(df)

    if len(monthly) < 12:
        raise ValueError(
            "At least 12 months of sales data is required."
        )

    # Create Prophet model
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=False,
        daily_seasonality=False,
        interval_width=0.95
    )

    # Train model
    model.fit(monthly)

    # Generate future dates
    future = model.make_future_dataframe(
        periods=periods,
        freq="MS"
    )

    # Predict future revenue
    forecast = model.predict(future)

    # Select useful columns
    result = forecast[
        ["ds", "yhat", "yhat_lower", "yhat_upper"]
    ].copy()

    return monthly, forecast, result


def save_forecast_data(result):

    output_path = Path(
        "data/processed/sales_forecast.csv"
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(output_path, index=False)

    print(f"Forecast saved: {output_path}")

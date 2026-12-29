
from pathlib import Path
import pandas as pd


def clean_online_retail(df):

    df = df.copy()

    print("Starting data cleaning...")
    print("Original shape:", df.shape)

    # 1. Remove exact duplicate records
    before = len(df)
    df = df.drop_duplicates()
    print("Duplicates removed:", before - len(df))

    # 2. Clean text columns
    for col in ["invoice", "stock_code", "description", "country"]:
        df[col] = df[col].astype("string").str.strip()

    # 3. Handle missing descriptions
    df["description"] = df["description"].fillna("Unknown Product")

    # 4. Convert numeric columns
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")

    # 5. Convert dates
    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"], errors="coerce"
    )

    # 6. Create transaction flags
    df["is_cancelled"] = df["invoice"].str.startswith(
        "C", na=False
    )

    df["is_return"] = df["quantity"] < 0

    df["is_adjustment"] = df["unit_price"] < 0

    # 7. Identify valid sales
    df["is_valid_sale"] = (
        (~df["is_cancelled"])
        & (~df["is_return"])
        & (~df["is_adjustment"])
        & (df["quantity"] > 0)
        & (df["unit_price"] >= 0)
        & (df["invoice_date"].notna())
    )

    # 8. Calculate sales amount
    df["sales_amount"] = (
        df["quantity"] * df["unit_price"]
    )

    # 9. Create date features
    df["year"] = df["invoice_date"].dt.year
    df["month"] = df["invoice_date"].dt.month
    df["year_month"] = (
        df["invoice_date"].dt.to_period("M").astype("string")
    )

    print("\nCleaning completed!")
    print("Final shape:", df.shape)
    print("Valid sales:", df["is_valid_sale"].sum())
    print("Cancelled records:", df["is_cancelled"].sum())
    print("Returns:", df["is_return"].sum())
    print("Adjustments:", df["is_adjustment"].sum())

    return df


def save_cleaned_data(df):

    output_path = Path("data/cleaned/online_retail_cleaned.csv")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print("Cleaned dataset saved:", output_path)

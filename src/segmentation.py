
import pandas as pd
from pathlib import Path


def create_rfm(df):

    # Keep valid sales and customers
    sales = df[
        (df["is_valid_sale"] == True) &
        (df["customer_id"].notna())
    ].copy()

    # Calculate RFM metrics
    reference_date = sales["invoice_date"].max() + pd.Timedelta(days=1)

    rfm = sales.groupby("customer_id").agg(
        Recency=("invoice_date", lambda x: (reference_date - x.max()).days),
        Frequency=("invoice", "nunique"),
        Monetary=("sales_amount", "sum")
    ).reset_index()

    # Create RFM scores using four quartiles
    rfm["R_Score"] = pd.qcut(
        rfm["Recency"].rank(method="first"),
        4,
        labels=[4, 3, 2, 1]
    ).astype(int)

    rfm["F_Score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    rfm["M_Score"] = pd.qcut(
        rfm["Monetary"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4]
    ).astype(int)

    # Combined RFM score
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str) +
        rfm["F_Score"].astype(str) +
        rfm["M_Score"].astype(str)
    )

    # Customer segmentation
    def segment_customer(row):

        r = row["R_Score"]
        f = row["F_Score"]
        m = row["M_Score"]

        if r >= 3 and f >= 3 and m >= 3:
            return "Champions"

        elif r >= 3 and f >= 2:
            return "Loyal Customers"

        elif r >= 3 and f == 1:
            return "Potential Loyalists"

        elif r <= 2 and f >= 3:
            return "At Risk"

        elif r == 1 and f <= 2:
            return "Lost Customers"

        else:
            return "Needs Attention"

    rfm["Segment"] = rfm.apply(segment_customer, axis=1)

    return rfm


def save_rfm_data(rfm):

    output_path = Path("data/processed/customer_segments.csv")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    rfm.to_csv(output_path, index=False)

    print(f"Customer segmentation saved: {output_path}")
    print(f"Total customers segmented: {len(rfm)}")

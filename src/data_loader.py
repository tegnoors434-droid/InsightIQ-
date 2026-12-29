
from pathlib import Path
import pandas as pd

# Default dataset location
DEFAULT_FILE = Path("data/raw/online_retail_II.csv")

# Standardize column names
COLUMN_MAP = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "unit_price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def load_online_retail(path=DEFAULT_FILE):

    path = Path(path)

    # Check whether dataset exists
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {path}"
        )

    # Load CSV or Excel dataset
    if path.suffix.lower() == ".csv":
        df = pd.read_csv(
            path,
            encoding="ISO-8859-1"
        )

    elif path.suffix.lower() in [".xlsx", ".xls"]:
        sheets = pd.read_excel(
            path,
            sheet_name=None
        )

        frames = [
            sheet for sheet in sheets.values()
            if not sheet.empty
        ]

        if not frames:
            raise ValueError("Excel workbook is empty.")

        df = pd.concat(
            frames,
            ignore_index=True
        )

    else:
        raise ValueError(
            "Unsupported file format. Use CSV or Excel."
        )

    # Clean column names
    df.columns = [
        str(column).strip()
        for column in df.columns
    ]

    # Validate required columns
    missing = set(COLUMN_MAP) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing expected columns: {sorted(missing)}"
        )

    # Rename columns
    df = df.rename(columns=COLUMN_MAP)

    return df

"""Load and validate sales datasets from Excel or CSV files."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "Order ID",
    "Order Date",
    "Customer ID",
    "Customer Name",
    "Product",
    "Category",
    "Region",
    "Quantity",
    "Unit Price",
    "Discount",
    "Revenue",
    "Cost",
    "Profit",
    "Payment Method",
    "Order Status",
}


def load_sales_data(file_path: str | Path) -> pd.DataFrame:
    """Read a sales file and check the columns and values used by the dashboard.

    Raises:
        FileNotFoundError: If the supplied path does not exist.
        ValueError: If the file type is unsupported or the data is invalid.
        OSError: If the file cannot be accessed.
        pandas.errors.ParserError: If a CSV cannot be parsed.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Sales data file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        data = pd.read_csv(path)
    elif suffix in {".xlsx", ".xls"}:
        data = pd.read_excel(path)
    else:
        raise ValueError(f"Unsupported sales data format: {suffix or '(no extension)'}")

    if data.empty:
        raise ValueError(f"Sales data file contains no records: {path}")

    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        names = ", ".join(sorted(missing_columns))
        raise ValueError(f"Sales data is missing required columns: {names}")

    if data["Order ID"].isna().any() or data["Order ID"].duplicated().any():
        raise ValueError("Order ID values must be present and unique.")

    data["Order Date"] = pd.to_datetime(data["Order Date"], errors="coerce")
    if data["Order Date"].isna().any():
        raise ValueError("Order Date contains a missing or invalid date.")

    numeric_columns = ["Quantity", "Unit Price", "Discount", "Revenue", "Cost", "Profit"]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    if data[numeric_columns].isna().any().any():
        raise ValueError("One or more required numeric sales values are missing or invalid.")

    return data

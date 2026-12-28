"""Sales KPI calculations and analytical functions."""

import pandas as pd


def calculate_sales_kpis(data: pd.DataFrame) -> dict[str, float | int]:
    """Summarize filtered transactions and recognised sales.

    Revenue and profit use completed orders only. Order and customer counts
    include all statuses so the headline order total agrees with the status
    breakdown. The input should be validated sales data.
    """
    completed = data.loc[data["Order Status"].eq("Completed")]
    return {
        "total_revenue": float(completed["Revenue"].sum()),
        "total_orders": int(len(data)),
        "total_profit": float(completed["Profit"].sum()),
        "unique_customers": int(data["Customer ID"].nunique()),
    }

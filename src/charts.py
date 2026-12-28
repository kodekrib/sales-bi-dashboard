"""Reusable Plotly visualizations for the sales dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def _empty_figure(message: str) -> go.Figure:
    """Make a readable empty state for a chart with no matching sales."""
    figure = go.Figure()
    figure.add_annotation(text=message, x=0.5, y=0.5, showarrow=False)
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    figure.update_layout(margin={"l": 12, "r": 12, "t": 20, "b": 12})
    return figure


def _completed_orders(data: pd.DataFrame) -> pd.DataFrame:
    """Return completed rows, which are the only recognised sales."""
    return data.loc[data["Order Status"].eq("Completed")].copy()


def sales_trend_chart(data: pd.DataFrame) -> go.Figure:
    """Plot monthly recognised revenue and profit for completed orders."""
    completed = _completed_orders(data)
    if completed.empty:
        return _empty_figure("No completed sales for this selection")

    completed["Month"] = completed["Order Date"].dt.to_period("M").dt.to_timestamp()
    monthly = completed.groupby("Month")[["Revenue", "Profit"]].sum()
    months = pd.date_range(monthly.index.min(), monthly.index.max(), freq="MS")
    monthly = monthly.reindex(months, fill_value=0).rename_axis("Month").reset_index()
    long_data = monthly.melt(
        id_vars="Month", var_name="Measure", value_name="Amount"
    )

    figure = px.line(
        long_data,
        x="Month",
        y="Amount",
        color="Measure",
        markers=True,
        category_orders={"Measure": ["Revenue", "Profit"]},
    )
    figure.update_traces(hovertemplate="%{x|%b %Y}<br>₦%{y:,.2f}<extra>%{fullData.name}</extra>")
    figure.update_layout(
        xaxis_title=None,
        yaxis_title="Amount (NGN)",
        hovermode="x unified",
        legend_title_text=None,
        margin={"l": 8, "r": 8, "t": 8, "b": 8},
    )
    figure.update_xaxes(dtick="M3", tickformat="%b %Y")
    figure.update_yaxes(tickprefix="₦", tickformat=",.0f", rangemode="tozero")
    return figure


def category_revenue_chart(data: pd.DataFrame) -> go.Figure:
    """Show the completed-order revenue mix across product categories."""
    completed = _completed_orders(data)
    summary = completed.groupby("Category", as_index=False)["Revenue"].sum()
    if summary.empty:
        return _empty_figure("No completed sales for this selection")

    figure = px.pie(summary, names="Category", values="Revenue", hole=0.62)
    figure.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="%{label}<br>Revenue: ₦%{value:,.2f}<br>Share: %{percent}<extra></extra>",
    )
    figure.add_annotation(
        text=f"₦{summary['Revenue'].sum() / 1_000_000:.1f}M<br>Revenue",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 15},
    )
    figure.update_layout(
        legend_title_text=None,
        margin={"l": 8, "r": 8, "t": 8, "b": 8},
    )
    return figure


def regional_revenue_chart(data: pd.DataFrame, limit: int = 8) -> go.Figure:
    """Rank regions by completed-order revenue."""
    summary = (
        _completed_orders(data)
        .groupby("Region", as_index=False)["Revenue"]
        .sum()
        .nlargest(limit, "Revenue")
        .sort_values("Revenue")
    )
    if summary.empty:
        return _empty_figure("No completed sales for this selection")

    figure = px.bar(
        summary,
        x="Revenue",
        y="Region",
        orientation="h",
        text="Revenue",
    )
    figure.update_traces(
        texttemplate="₦%{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Revenue: ₦%{x:,.2f}<extra></extra>",
    )
    figure.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
        margin={"l": 8, "r": 30, "t": 8, "b": 8},
    )
    figure.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
    return figure


def top_products_chart(data: pd.DataFrame, limit: int = 5) -> go.Figure:
    """Rank products by completed-order revenue."""
    summary = (
        _completed_orders(data)
        .groupby("Product", as_index=False)["Revenue"]
        .sum()
        .nlargest(limit, "Revenue")
        .sort_values("Revenue")
    )
    if summary.empty:
        return _empty_figure("No completed sales for this selection")

    figure = px.bar(
        summary,
        x="Revenue",
        y="Product",
        orientation="h",
        text="Revenue",
    )
    figure.update_traces(
        texttemplate="₦%{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Revenue: ₦%{x:,.2f}<extra></extra>",
    )
    figure.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
        margin={"l": 8, "r": 30, "t": 8, "b": 8},
    )
    figure.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
    return figure


def payment_method_revenue_chart(data: pd.DataFrame) -> go.Figure:
    """Compare recognised revenue across payment methods."""
    summary = (
        _completed_orders(data)
        .groupby("Payment Method", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue")
    )
    if summary.empty:
        return _empty_figure("No completed sales for this selection")

    figure = px.bar(
        summary,
        x="Revenue",
        y="Payment Method",
        orientation="h",
        text="Revenue",
    )
    figure.update_traces(
        texttemplate="₦%{x:,.0f}",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Revenue: ₦%{x:,.2f}<extra></extra>",
    )
    figure.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
        margin={"l": 8, "r": 30, "t": 8, "b": 8},
    )
    figure.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
    return figure


def order_status_chart(data: pd.DataFrame) -> go.Figure:
    """Show completed, pending, and cancelled transaction counts."""
    summary = (
        data["Order Status"]
        .value_counts()
        .reindex(["Completed", "Pending", "Cancelled"], fill_value=0)
        .rename_axis("Order Status")
        .rename("Orders")
        .reset_index()
    )
    if summary["Orders"].sum() == 0:
        return _empty_figure("No orders for this selection")

    figure = px.pie(summary, names="Order Status", values="Orders", hole=0.62)
    figure.update_traces(
        textinfo="percent",
        hovertemplate="%{label}<br>Orders: %{value:,}<br>Share: %{percent}<extra></extra>",
    )
    figure.add_annotation(
        text=f"{summary['Orders'].sum():,}<br>Orders",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 15},
    )
    figure.update_layout(
        legend_title_text=None,
        margin={"l": 8, "r": 8, "t": 8, "b": 8},
    )
    return figure

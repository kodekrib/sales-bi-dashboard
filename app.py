"""Sales dashboard overview built with Streamlit and Plotly."""

from pathlib import Path

import pandas as pd
import streamlit as st

from src import analytics, charts, data_loader

st.set_page_config(page_title="Sales Intelligence Dashboard", layout="wide")


@st.cache_data
def get_sales_data(file_path: str) -> pd.DataFrame:
    """Load and cache the local sales file between Streamlit reruns."""
    return data_loader.load_sales_data(file_path)


def apply_filters(
    data: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
    region: str,
    category: str,
    payment_method: str,
) -> pd.DataFrame:
    """Apply the dashboard's global date and category filters."""
    mask = data["Order Date"].between(start_date, end_date)
    if region != "All regions":
        mask &= data["Region"].eq(region)
    if category != "All categories":
        mask &= data["Category"].eq(category)
    if payment_method != "All methods":
        mask &= data["Payment Method"].eq(payment_method)
    return data.loc[mask].copy()


def reset_filters() -> None:
    """Restore the default dashboard filters."""
    st.session_state["date_period"] = "Last 12 months"
    st.session_state["region_filter"] = "All regions"
    st.session_state["category_filter"] = "All categories"
    st.session_state["payment_filter"] = "All methods"
    st.session_state["custom_date_range"] = (first_date.date(), last_date.date())


data_path = Path(__file__).parent / "data" / "sales_data.csv"
try:
    sales_data = get_sales_data(str(data_path))
except (FileNotFoundError, ValueError, OSError) as error:
    st.error(f"Could not load the sales dataset: {error}")
    st.stop()

first_date = sales_data["Order Date"].min().normalize()
last_date = sales_data["Order Date"].max().normalize()

with st.sidebar:
    st.image(
        Path(__file__).parent / "assets" / "Kodekrib.jpg",
        width="stretch",
        alt="Kodekrib Technologies logo",
    )
    st.caption("Insights. Growth. Impact.")
    st.divider()
    st.subheader("Overview")
    st.caption("Choose filters to update the dashboard.")

    period = st.selectbox(
        "Date range",
        ["Last 12 months", "Last 6 months", "Last 3 months", "All dates", "Custom range"],
        help="The preset periods end on the latest date in the dataset.",
        key="date_period",
    )

    if period.startswith("Last "):
        month_count = int(period.split()[1])
        start_date = last_date.to_period("M").start_time - pd.DateOffset(
            months=month_count - 1
        )
        end_date = last_date
    elif period == "Custom range":
        selected_dates = st.date_input(
            "Custom date range",
            value=(first_date.date(), last_date.date()),
            min_value=first_date.date(),
            max_value=last_date.date(),
            key="custom_date_range",
        )
        if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
            start_date, end_date = map(pd.Timestamp, selected_dates)
        else:
            start_date = end_date = pd.Timestamp(selected_dates)
    else:
        start_date, end_date = first_date, last_date

    region = st.selectbox(
        "Region",
        ["All regions", *sorted(sales_data["Region"].unique())],
        key="region_filter",
    )
    category = st.selectbox(
        "Category",
        ["All categories", *sorted(sales_data["Category"].unique())],
        key="category_filter",
    )
    payment_method = st.selectbox(
        "Payment method",
        ["All methods", *sorted(sales_data["Payment Method"].unique())],
        key="payment_filter",
    )

    st.button(
        "Reset filters",
        icon=":material/restart_alt:",
        type="tertiary",
        width="stretch",
        on_click=reset_filters,
    )
    st.divider()
    st.caption("Synthetic demo data · January 2024 to December 2026")

filtered_data = apply_filters(
    sales_data,
    pd.Timestamp(start_date),
    pd.Timestamp(end_date),
    region,
    category,
    payment_method,
)

with st.container(horizontal=True, vertical_alignment="center"):
    with st.container():
        st.title("Sales Intelligence Dashboard", icon=":material/monitoring:")
        st.caption("Monitor performance, discover insights, and drive growth")
    st.download_button(
        "Download CSV",
        data=filtered_data.to_csv(index=False).encode("utf-8"),
        file_name="sales_dashboard_filtered_data.csv",
        mime="text/csv",
        icon=":material/download:",
        width="content",
    )

st.caption(
    f"{start_date:%d %b %Y} – {end_date:%d %b %Y} · "
    f"{len(filtered_data):,} transactions match the selected filters"
)

if filtered_data.empty:
    st.info("No transactions match these filters. Try a wider date range or different filters.")
    st.stop()

kpis = analytics.calculate_sales_kpis(filtered_data)
previous_kpis = None
period_days = (pd.Timestamp(end_date) - pd.Timestamp(start_date)).days + 1
previous_start = pd.Timestamp(start_date) - pd.Timedelta(days=period_days)
previous_end = pd.Timestamp(start_date) - pd.Timedelta(days=1)
if previous_start >= first_date:
    previous_data = apply_filters(
        sales_data,
        previous_start,
        previous_end,
        region,
        category,
        payment_method,
    )
    previous_kpis = analytics.calculate_sales_kpis(previous_data)


def metric_delta(key: str) -> dict[str, str]:
    """Return a percentage delta when the previous period has a baseline."""
    if previous_kpis is None or previous_kpis[key] == 0:
        return {}
    change = (kpis[key] - previous_kpis[key]) / abs(previous_kpis[key]) * 100
    return {"delta": f"{change:+.1f}%", "delta_description": "vs previous period"}


with st.container(horizontal=True):
    st.metric(
        ":blue[:material/payments:] Total revenue",
        f"₦{kpis['total_revenue']:,.0f}",
        **metric_delta("total_revenue"),
        border=True,
    )
    st.metric(
        ":green[:material/shopping_cart:] Total orders",
        f"{kpis['total_orders']:,}",
        **metric_delta("total_orders"),
        border=True,
    )
    st.metric(
        ":violet[:material/monitoring:] Total profit",
        f"₦{kpis['total_profit']:,.0f}",
        **metric_delta("total_profit"),
        border=True,
    )
    st.metric(
        ":orange[:material/groups:] Unique customers",
        f"{kpis['unique_customers']:,}",
        **metric_delta("unique_customers"),
        border=True,
    )
st.caption(
    "Revenue and profit include completed orders only; order and customer counts include all statuses. "
    "Percentage changes compare the previous period when the dataset has a matching baseline."
)

trend_col, category_col, region_col = st.columns(3, wrap=True)
with trend_col:
    with st.card(
        "Sales trend",
        icon=":material/trending_up:",
        caption="Monthly revenue and profit from completed orders",
    ):
        st.plotly_chart(
            charts.sales_trend_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            alt="Monthly revenue and profit trend for completed orders in the selected period",
        )
with category_col:
    with st.card(
        "Sales by product category",
        icon=":material/pie_chart:",
        caption="Share of recognised revenue",
    ):
        st.plotly_chart(
            charts.category_revenue_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            alt="Completed-order revenue share across the selected product categories",
        )
with region_col:
    with st.card(
        "Regional performance",
        icon=":material/location_on:",
        caption="Select a bar to filter recent sales",
    ):
        region_event = st.plotly_chart(
            charts.regional_revenue_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            on_select="rerun",
            selection_mode="points",
            key="regional_revenue_selection",
            alt="Highest-revenue Nigerian regions in the selected period",
        )

selected_region = None
if region_event.selection.points:
    selected_region = region_event.selection.points[0].get("y")

products_col, status_col, payment_col = st.columns(3, wrap=True)
with products_col:
    with st.card(
        "Top products",
        icon=":material/emoji_events:",
        caption="Select a bar to filter recent sales",
    ):
        product_event = st.plotly_chart(
            charts.top_products_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            on_select="rerun",
            selection_mode="points",
            key="top_products_selection",
            alt="Five products with the highest completed-order revenue",
        )
selected_product = None
if product_event.selection.points:
    selected_product = product_event.selection.points[0].get("y")

with status_col:
    with st.card(
        "Order status",
        icon=":material/task_alt:",
        caption="All transactions matching the filters",
    ):
        st.plotly_chart(
            charts.order_status_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            alt="Share of completed, pending, and cancelled orders in the selected data",
        )
with payment_col:
    with st.card(
        "Revenue by payment method",
        icon=":material/account_balance_wallet:",
        caption="Completed orders in the selected data",
    ):
        st.plotly_chart(
            charts.payment_method_revenue_chart(filtered_data),
            width="stretch",
            config={"responsive": True},
            alt="Recognised revenue by payment method in the selected data",
        )

recent_col, insights_col = st.columns([1.5, 1], wrap=True)
with recent_col:
    detail_sales = filtered_data
    active_filters = []
    if selected_region:
        detail_sales = detail_sales.loc[detail_sales["Region"].eq(selected_region)]
        active_filters.append(selected_region)
    if selected_product:
        detail_sales = detail_sales.loc[detail_sales["Product"].eq(selected_product)]
        active_filters.append(selected_product)
    recent_caption = (
        "Recent orders · " + " / ".join(active_filters)
        if active_filters
        else "Select a region or product bar to narrow this list"
    )
    with st.card(
        "Recent sales",
        icon=":material/schedule:",
        caption=recent_caption,
    ):
        recent_sales = (
            detail_sales.sort_values("Order Date", ascending=False)
            [["Order Date", "Order ID", "Customer Name", "Product", "Revenue", "Order Status"]]
            .head(6)
        )
        st.dataframe(
            recent_sales,
            hide_index=True,
            height=280,
            column_config={
                "Order Date": st.column_config.DatetimeColumn("Date", format="MMM D, YYYY"),
                "Revenue": st.column_config.NumberColumn(
                    "Recognised revenue (NGN)", format="₦%.2f"
                ),
                "Order Status": st.column_config.TextColumn("Status"),
            },
            alt="Most recent sales transactions, including order status",
        )
with insights_col:
    with st.card(
        "Key insights",
        icon=":material/lightbulb:",
        caption="Based on the current filters",
    ):
        completed = filtered_data.loc[filtered_data["Order Status"].eq("Completed")]
        completion_rate = len(completed) / len(filtered_data) * 100
        st.markdown(
            f"- **{completion_rate:.1f}%** of filtered orders are completed."
        )
        if not completed.empty:
            region_totals = completed.groupby("Region")["Revenue"].sum()
            category_totals = completed.groupby("Category")["Revenue"].sum()
            total_revenue = completed["Revenue"].sum()
            best_region = region_totals.idxmax()
            best_category = category_totals.idxmax()
            st.markdown(
                f"- **{best_region}** leads regions with "
                f"₦{region_totals[best_region]:,.0f} in revenue."
            )
            st.markdown(
                f"- **{best_category}** is the largest category at "
                f"₦{category_totals[best_category]:,.0f}."
            )
            st.markdown(
                f"- Completed orders generated **₦{total_revenue:,.0f}** "
                "in recognised revenue."
            )
        else:
            st.info("There are no completed sales in this selection yet.")

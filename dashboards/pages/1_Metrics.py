import streamlit as st
import requests
import pandas as pd
import altair as alt
from config import BACKEND_URL

order_list = requests.get(f'{BACKEND_URL}/orders').json()
if len(order_list) == 0:
    st.write("## Upload PDF first to use the dashboard")
else:
    orders_df = pd.json_normalize(order_list).drop(columns="items")
    items_df = pd.json_normalize(order_list, record_path="items")

    orders_df['shipped_date'] = pd.to_datetime(orders_df['shipped_date'])
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    total_orders = orders_df['order_id'].nunique()
    total_customers = orders_df['customer_id'].nunique()
    total_countries = orders_df['ship_country'].nunique()
    total_regions = orders_df['ship_region'].nunique()
    total_order_amount = orders_df['total_price'].sum()
    average_order_value = round(total_order_amount / total_orders, 2)
    average_shipping_time = (orders_df['shipped_date'] - orders_df['order_date']).mean()
    product_categories_sold = items_df['product_name'].nunique()


    data = {
        "total_orders": total_orders,
        "product_categories_sold": product_categories_sold,
        "total_customers": total_customers,
        "total_countries": total_countries,
        "total_regions": total_regions,
        "total_order_amount": total_order_amount,
        "average_order_value": average_order_value,
        "average_shipping_time": average_shipping_time.days
    }

    st.title("Operational Metrics")

    st.subheader("Basic Information")
    col1, col2 = st.columns(2)
    col1.metric("Total Orders", data["total_orders"])
    col2.metric("Number of Product Categories Sold", data["product_categories_sold"])

    col3, col4, col5 = st.columns(3)
    col3.metric("Total Customers", data["total_customers"])
    col4.metric("Total Countries", data["total_countries"])
    col5.metric("Total Regions", data["total_regions"])

    st.divider()
    st.subheader("Revenue Information")
    col6, col7 = st.columns(2)
    col6.metric("Total Order Amount", f"${data['total_order_amount']:,.2f}")
    col7.metric("Average Order Value", f"${data['average_order_value']:,.2f}")
    rev_view = st.radio("Select View", ["Per Region", "Per Country", "Per Customer Name"])
    if rev_view == 'Per Region':
        st.write("#### Revenue Distribution (Per Region, Top 10)")
        rev_per_region = orders_df.groupby('ship_region')['total_price'].sum().reset_index().head(10)
        chart = alt.Chart(rev_per_region).mark_bar().encode(
            x='total_price:Q',
            y=alt.Y('ship_region:N').sort('-x')
        )
        st.altair_chart(chart, use_container_width=True)
    elif rev_view == 'Per Country':
        st.write("#### Revenue Distribution (Per Country, Top 10)")
        rev_per_country = orders_df.groupby('ship_country')['total_price'].sum().reset_index().head(10)
        chart = alt.Chart(rev_per_country).mark_bar().encode(
            x='total_price:Q',
            y=alt.Y('ship_country:N').sort('-x')
        )
        st.altair_chart(chart, use_container_width=True)
    elif rev_view == 'Per Customer Name':
        st.write("#### Revenue Distribution (Per Customer, Top 10)")
        rev_per_customer = orders_df.groupby('customer_name')['total_price'].sum().reset_index().head(10)
        chart = alt.Chart(rev_per_customer).mark_bar().encode(
            x='total_price:Q',
            y=alt.Y('customer_name:N').sort('-x')
        )
        st.altair_chart(chart, use_container_width=True)

    st.divider()
    st.subheader("Operational Efficiency")
    st.metric("Average Shipping Time", f"{data['average_shipping_time']} days")

    op_view = st.radio("Select View", ["Per Shipper", "Per Employee"])
    if op_view == "Per Shipper":
        shipper_delay_df = orders_df[['shipper_name', 'order_date', 'shipped_date']].copy()
        shipper_delay_df['delays'] = (orders_df['shipped_date'] - orders_df['order_date']).dt.days
        avg_delay = shipper_delay_df.groupby('shipper_name')['delays'].mean().reset_index()
        st.write("#### Shipment Delay Distribution (Per Shipper)")
        chart = alt.Chart(avg_delay).mark_bar().encode(
            x=alt.X('shipper_name:N').sort('-y'),
            y='delays:Q'
        )
        st.altair_chart(chart, use_container_width=True)
    elif op_view == "Per Employee":
        employee_delay_df = orders_df[['employee_name', 'order_date', 'shipped_date']].copy()
        employee_delay_df['delays'] = (orders_df['shipped_date'] - orders_df['order_date']).dt.days
        avg_delay = employee_delay_df.groupby('employee_name')['delays'].mean().reset_index()
        st.write("#### Shipment Delay Distribution (Per Employee)")
        chart = alt.Chart(avg_delay).mark_bar().encode(
            x=alt.X('employee_name:N').sort('-y'),
            y='delays:Q'
        )
        st.altair_chart(chart, use_container_width=True)

    st.divider()
    st.subheader("All Information")
    st.write("#### Order Records")
    st.write(orders_df)
    st.write("#### Product Records")
    st.write(items_df)
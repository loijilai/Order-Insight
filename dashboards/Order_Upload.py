import streamlit as st
import pandas as pd
import requests

st.title("📄 Order Insight")
uploaded_file = st.file_uploader("Upload Order PDF", type=["pdf"])

if uploaded_file is not None:
    if st.button("Submit to API"):
        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
        response = requests.post("http://localhost:8000/uploadfile/", files=files)

        if response.status_code == 200:
            order = response.json()
            st.success("✅ Order parsed successfully!")

            st.subheader("Order Info")
            st.write(f"**Order ID:** {order['order_id']}")
            st.write(f"**Customer:** {order['customer_name']} ({order['customer_id']})")
            st.write(f"**Ship To:** {order['ship_name']}, {order['ship_address']}, {order['ship_city']}")
            st.write(f"**Order Date:** {order['order_date']} → **Shipped:** {order['shipped_date']}")
            st.write(f"**Total Price:** ${order['total_price']}")

            st.subheader("Order Items")
            items_df = pd.DataFrame(order["items"])
            st.dataframe(items_df)
            st.json(order)
        else:
            st.error(f"❌ Error {response.status_code}: {response.text}")

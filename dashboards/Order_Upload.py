import streamlit as st
import pandas as pd
import requests
from io import BytesIO
import base64
import random
from config import BACKEND_URL, SAMPLE_PDF_URL

def show_result(response):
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

st.title("📄 Order Insight")
st.subheader("Try Example PDF")

col = st.container()

if "show_submit" not in st.session_state:
    st.session_state.show_submit = False
if "submitted" not in st.session_state:
    st.session_state.submitted = False
if "file_bytes" not in st.session_state:
    st.session_state.file_bytes = None
if "filename" not in st.session_state:
    st.session_state.filename = None


if col.button("Get One"):
    st.session_state.show_submit = True
    st.session_state.submitted = False

    order_id = random.randint(10248, 10258)
    filename = f"order_{order_id}.pdf"
    with open(f"{SAMPLE_PDF_URL}/{filename}", "rb") as f:
        st.session_state["file_bytes"] = f.read()
        st.session_state["filename"] = filename
    st.success(f"✅ Example file loaded: **{filename}**")

if st.session_state.show_submit and not st.session_state.submitted:
    base64_pdf = base64.b64encode(st.session_state["file_bytes"]).decode("utf-8")
    st.markdown(f"""
        <iframe src="data:application/pdf;base64,{base64_pdf}"
                width="700" height="500" type="application/pdf"></iframe>
    """, unsafe_allow_html=True)
    submit_clicked = col.button("Submit to API")
    if submit_clicked:
        st.session_state.show_submit = False
        st.session_state.submitted = True
        st.rerun()

if st.session_state.submitted:
    # st.write("submitted")
    files = {
        "file": (st.session_state["filename"],
                BytesIO(st.session_state["file_bytes"]),
                "application/pdf")
    }
    response = requests.post(f'{BACKEND_URL}/uploadfile', files=files)
    show_result(response)
    st.session_state.submitted = False

st.divider()
st.write("""
### 系統操作流程

1. **點擊 `Get One`**
   - 系統會隨機挑選並顯示一份 PDF（來源為資料集中的 Shipping Orders 文件）。
   - 若抽到的 PDF 曾經處理過，後續送出時會回傳「已上傳過」的錯誤訊息。

2. **點擊 `Submit to API`**
   - 系統將該 PDF 傳送至伺服器，進行解析與處理。

3. **檢視結果**
   - 在左側側欄的 **Metrics Page** 可查看所有已提交文件的彙總統計結果。

### 備註

- 資料集來源：[Company Documents Dataset (Kaggle)](https://www.kaggle.com/datasets/ayoubcherguelaine/company-documents-dataset)
- 本流程目前僅使用其中的 **Shipping Orders** 類型文件。
- 錯誤處理：如果上傳重複的pdf，伺服器會回傳錯誤訊息表示已經上傳過
         """)

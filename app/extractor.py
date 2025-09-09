from datetime import datetime
import pdfplumber
import re

def get_value(key: str, kv_list: list[str], required=True):
    for kv in kv_list:
        if key in kv and key != kv:
            return kv.replace(key, "").strip()
    if required:
        raise ValueError(f"Missing required key: {key}")
    return None

def extract_data_from_pdf(path: str):
    pdf = pdfplumber.open(path)
    pdf_text = "\n".join([page.extract_text() for page in pdf.pages])
    text_list = pdf_text.splitlines()

    order_id = int(get_value("Order ID:", text_list))
    ship_name = str(get_value("Ship Name:", text_list))
    ship_address = str(get_value("Ship Address:", text_list))
    ship_city = str(get_value("Ship City:", text_list))
    ship_region = str(get_value("Ship Region:", text_list, required=False))
    ship_postal_code = str(get_value("Ship Postal Code:", text_list, required=False))
    ship_country = str(get_value("Ship Country:", text_list))
    customer_id = str(get_value("Customer ID:", text_list))
    customer_name = str(get_value("Customer Name:", text_list))
    employee_name = str(get_value("Employee Name:", text_list))
    shipper_id = int(get_value("Shipper ID:", text_list))
    shipper_name = str(get_value("Shipper Name:", text_list))
    order_date_str = str(get_value("Order Date:", text_list))
    order_date = datetime.strptime(order_date_str, "%Y-%m-%d").date()
    shipped_date_str = str(get_value("Shipped Date:", text_list))
    shipped_date = datetime.strptime(shipped_date_str, "%Y-%m-%d").date()
    total_price = float(get_value("Total Price:", text_list))

    product_section = pdf_text.split("Products:")[-1]
    products_list = [prod.strip().split("\n") for prod in re.split(r"-{5,}", product_section) if prod.strip() != ""]
    items = []
    for line_no, product_list in enumerate(products_list, start=1):
        product_name = str(get_value("Product:", product_list))
        quantity = int(get_value("Quantity:", product_list))
        unit_price = float(get_value("Unit Price:", product_list))
        items.append({
            "line_no": line_no,
            "product_name": product_name,
            "quantity": quantity,
            "unit_price": unit_price
        })

    data = {
        "order_id": order_id,
        "ship_name": ship_name,
        "ship_address": ship_address,
        "ship_city": ship_city,
        "ship_region": ship_region,
        "ship_postal_code": ship_postal_code,
        "ship_country": ship_country,
        "customer_id": customer_id,
        "customer_name": customer_name,
        "employee_name": employee_name,
        "shipper_id": shipper_id,
        "shipper_name": shipper_name,
        "order_date": order_date,
        "shipped_date": shipped_date,
        "total_price": total_price,
        "items": items
    }
    return data

# if __name__ == "__main__":
#     data = extract_data_from_pdf("/Users/laichenglin/Dev/order-insight/data/samples/order_10248.pdf")
#     print(data)
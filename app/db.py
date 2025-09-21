import time
from sqlalchemy import (
    create_engine, MetaData, Table, Column, Integer, String, Date, ForeignKey, Numeric, Text, Boolean, CheckConstraint)
from sqlalchemy.exc import OperationalError
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=True)

metadata_obj = MetaData()

# order table
orders = Table(
    "orders",
    metadata_obj,
    Column("order_id", Integer, primary_key=True, nullable=False),
    # shipping details
    Column("ship_name", String, nullable=False),
    Column("ship_address", String, nullable=False),
    Column("ship_city", String, nullable=False),
    Column("ship_region", String, nullable=True), # 有些國家沒有region
    Column("ship_postal_code", String, nullable=True), # 有些地方沒郵遞區號
    Column("ship_country", String, nullable=False),

    # customer details
    Column("customer_id", String, nullable=False),
    Column("customer_name", String, nullable=False),

    # employee details
    Column("employee_name", String, nullable=False),

    # shipper details
    Column("shipper_id", Integer, nullable=False),
    Column("shipper_name", String, nullable=False),

    # order details
    Column("order_date", Date, nullable=False),
    Column("shipped_date", Date, nullable=True), # 尚未出貨時允許NULL


    # total price
    Column("total_price", Numeric, nullable=False),

    CheckConstraint("total_price >= 0", name="ck_orders_total_nonneg"),
)

# order item table
order_items = Table(
    "order_items",
    metadata_obj,
    Column("order_id", ForeignKey("orders.order_id"), primary_key=True, nullable=False),
    Column("line_no", Integer, primary_key=True, nullable=False),
    Column("product_name", String, nullable=False),
    Column("quantity", Integer, nullable=False),
    Column("unit_price", Numeric, nullable=False),
    CheckConstraint("line_no > 0", name="ck_items_lno_pos"),
    CheckConstraint("quantity > 0", name="ck_items_qty_pos"),
    CheckConstraint("unit_price >= 0", name="ck_items_price_nonneg"),
)

ingest_sources = Table(
    "ingest_sources",
    metadata_obj,
    Column("source_id", Integer, primary_key=True, autoincrement=True),
    Column("filename", String, nullable=False),
    Column("raw_text", Text),
    Column("parse_json", Text),
    Column("parsed_ok", Boolean, default=None)
)

max_retries = 5
retry_delay = 2
for attempt in range(max_retries):
    try:
        metadata_obj.create_all(engine)
    except OperationalError as e:
        print(f"❌ DB not ready (attempt {attempt+1}/{max_retries}): {e}")
        time.sleep(retry_delay)
    else:
        break
else:
    raise RuntimeError("Database connection failed after retries")
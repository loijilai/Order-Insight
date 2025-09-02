from sqlalchemy import (
    create_engine, MetaData, Table, Column, Integer, String, Date, ForeignKey, Numeric)

engine = create_engine("sqlite+pysqlite:///./order.db", echo=True)

metadata_obj = MetaData()

# order table
orders = Table(
    "orders",
    metadata_obj,
    Column("order_id", Integer, primary_key=True),
    # shipping details
    Column("ship_name", String),
    Column("ship_address", String),
    Column("ship_city", String),
    Column("ship_region", String),
    Column("ship_postal_code", String),
    Column("ship_country", String),

    # customer details
    Column("customer_id", String),
    Column("customer_name", String),

    # employee details
    Column("employee_name", String),

    # shipper details
    Column("shipper_id", Integer),
    Column("shipper_name", String),

    # order details
    Column("order_date", Date),
    Column("shipped_date", Date),

    # total price
    Column("total_price", Numeric)
)

# order item table
order_items = Table(
    "order_items",
    metadata_obj,
    Column("order_id", ForeignKey("orders.order_id"), primary_key=True),
    Column("line_no", Integer, primary_key=True),
    Column("quantity", Integer),
    Column("unit_price", Numeric)
)

# TODO: error table

metadata_obj.create_all(engine)
from db import orders, order_items, engine
from sqlalchemy import insert, select
from models import Order, OrderItem

def store_order_to_db(data: dict) -> Order:
    order = Order.model_validate(data)
    insert_orders = insert(orders).values(
                          order_id=order.order_id,
                          ship_name=order.ship_name,
                          ship_address=order.ship_address,
                          ship_city=order.ship_city,
                          ship_region=order.ship_region,
                          ship_postal_code=order.ship_postal_code,
                          ship_country=order.ship_country,
                          customer_id=order.customer_id,
                          customer_name=order.customer_name,
                          employee_name=order.employee_name,
                          shipper_id=order.shipper_id,
                          shipper_name=order.shipper_name,
                          order_date=order.order_date,
                          shipped_date=order.shipped_date,
                          total_price=order.total_price
                        )
    with engine.connect() as conn:
        conn.execute(insert_orders)
        for item in order.items:
            insert_order_items = insert(order_items).values(
                order_id=order.order_id,
                product_name=item.product_name,
                line_no=item.line_no,
                quantity=item.quantity,
                unit_price=item.unit_price
            )
            conn.execute(insert_order_items)
        conn.commit()
    return order

def get_order_from_db(order_id: int) -> Order:
    with engine.connect() as conn:
        order_stmt = select(orders).where(orders.c.order_id == order_id)
        order_result = conn.execute(order_stmt).fetchone()
        if order_result is None:
            raise("Order not found!")

        order_dict = dict(order_result._mapping)

        items_stmt = select(order_items).where(order_items.c.order_id == order_id)
        items_result = conn.execute(items_stmt).fetchall()
        items = [OrderItem.model_validate(dict(item._mapping)) for item in items_result]

        order_dict["items"] = items
        order_data = Order.model_validate(order_dict)

    return order_data
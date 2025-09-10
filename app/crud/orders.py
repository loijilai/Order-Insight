from sqlalchemy import insert, select
from app.db import orders, order_items, engine
from app.models import Order, OrderItem

def insert_order(data: dict) -> Order:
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

def fetch_order_by_id(order_id: int) -> Order:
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

def fetch_all_orders() -> list[Order]:
    with engine.connect() as conn:
        stmt = select(orders, order_items).join(order_items, onclause=orders.c.order_id==order_items.c.order_id)
        rows = conn.execute(stmt).fetchall()

        order_map: dict[int, dict] = {} # order_id: order_dict
        for row in rows:
            r = dict(row._mapping)
            order_item = OrderItem.model_validate({
                "line_no": r["line_no"],
                "product_name": r["product_name"],
                "quantity": r["quantity"],
                "unit_price": r["unit_price"]
            })

            order_id = r["order_id"]
            if order_id not in order_map:
                order_map[order_id] = {
                    "order_id": order_id,
                    "ship_name": r["ship_name"],
                    "ship_address": r["ship_address"],
                    "ship_city": r["ship_city"],
                    "ship_region": r.get("ship_region", None),
                    "ship_postal_code": r.get("ship_postal_code", None),
                    "ship_country": r["ship_country"],
                    "customer_id": r["customer_id"],
                    "customer_name": r["customer_name"],
                    "employee_name": r["employee_name"],
                    "shipper_id": r["shipper_id"],
                    "shipper_name": r["shipper_name"],
                    "order_date": r["order_date"],
                    "shipped_date": r.get("shipped_date", None),
                    "total_price": float(r["total_price"]),
                    "items": []
                }

            order_map[order_id]["items"].append(order_item)

        return [Order.model_validate(v) for v in order_map.values()]
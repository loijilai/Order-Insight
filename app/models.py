from pydantic import BaseModel, Field
from datetime import date

class OrderItem(BaseModel):
    line_no: int = Field(..., gt=0, description="The line number")
    product_name: str = Field(..., description="Product name")
    quantity: int = Field(..., gt=0, description="The quantity must be > 0")
    unit_price: float = Field(..., ge=0, description="The unit price must be >= 0")

class Order(BaseModel):
    order_id: int = Field(..., description="The order identifier")
    ship_name: str = Field(..., description="The ship name")
    ship_address: str = Field(..., description="The ship address")
    ship_city: str = Field(..., description="The ship city")
    ship_region: str | None = Field(..., description="The ship region")
    ship_postal_code: str | None = Field(..., description="The ship postal code")
    ship_country: str = Field(..., description="The ship country")
    customer_id: str = Field(..., description="The customer identifier")
    customer_name: str = Field(..., description="The customer name")
    employee_name: str = Field(..., description="The employee name")
    shipper_id: int = Field(..., description="The shipper identifier")
    shipper_name: str = Field(..., description="The shipper name")
    order_date: date = Field(..., description="The order date")
    shipped_date: date | None = Field(..., description="The shipped date")
    total_price: float = Field(..., ge=0, description="The total price of the order")

    items: list[OrderItem] = Field(min_length=1, description="List of order items")

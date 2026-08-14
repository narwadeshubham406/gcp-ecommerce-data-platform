import csv
import random
from datetime import date, timedelta
from pathlib import Path


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


# ---------------------------------------------------------
# Sample data
# ---------------------------------------------------------

FIRST_NAMES = [
    "Aarav",
    "Arjun",
    "Rahul",
    "Vikram",
    "Aditya",
    "Rohan",
    "Ananya",
    "Priya",
    "Sneha",
    "Kavya",
]

LAST_NAMES = [
    "Sharma",
    "Patel",
    "Kumar",
    "Reddy",
    "Singh",
    "Gupta",
    "Mehta",
    "Iyer",
]

CITIES = [
    ("Bangalore", "Karnataka"),
    ("Mumbai", "Maharashtra"),
    ("Delhi", "Delhi"),
    ("Hyderabad", "Telangana"),
    ("Chennai", "Tamil Nadu"),
    ("Pune", "Maharashtra"),
    ("Kolkata", "West Bengal"),
]

PRODUCTS = [
    ("Wireless Mouse", "Electronics", "Computer Accessories", "TechPro"),
    ("Mechanical Keyboard", "Electronics", "Computer Accessories", "KeyMaster"),
    ("USB-C Cable", "Electronics", "Accessories", "ConnectX"),
    ("Laptop Stand", "Electronics", "Office", "WorkSpace"),
    ("Water Bottle", "Home", "Kitchen", "AquaLife"),
    ("Backpack", "Fashion", "Bags", "UrbanGear"),
    ("Running Shoes", "Fashion", "Footwear", "SportMax"),
    ("Coffee Mug", "Home", "Kitchen", "HomeComfort"),
]


# ---------------------------------------------------------
# Utility functions
# ---------------------------------------------------------

def random_date(start_date: date, end_date: date) -> date:
    """Return a random date between start_date and end_date."""
    days = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, days))


def write_csv(file_path: Path, rows: list[dict]) -> None:
    """Write a list of dictionaries to a CSV file."""

    if not rows:
        return

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------
# Customer generator
# ---------------------------------------------------------

def generate_customers(count: int = 100) -> list[dict]:
    """Generate customer records."""

    rows = []

    start_date = date(2024, 1, 1)
    end_date = date(2026, 8, 1)

    for i in range(1, count + 1):

        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)

        city, state = random.choice(CITIES)

        customer = {
            "customer_id": f"C{i:05d}",
            "first_name": first_name,
            "last_name": last_name,
            "email": f"{first_name.lower()}.{last_name.lower()}{i}@example.com",
            "gender": random.choice(["M", "F"]),
            "date_of_birth": random_date(
                date(1970, 1, 1),
                date(2005, 12, 31),
            ),
            "city": city,
            "state": state,
            "country": "India",
            "signup_date": random_date(
                start_date,
                end_date,
            ),
        }

        rows.append(customer)

    file_path = RAW_DATA_DIR / "customers.csv"

    write_csv(
        file_path,
        rows,
    )

    print(
        f"Generated {count} customers → {file_path}"
    )

    return rows


# ---------------------------------------------------------
# Product generator
# ---------------------------------------------------------

def generate_products() -> list[dict]:
    """Generate product records."""

    rows = []

    for i, product in enumerate(PRODUCTS, start=1):

        product_name, category, subcategory, brand = product

        unit_price = round(
            random.uniform(200, 5000),
            2,
        )

        cost_price = round(
            unit_price * random.uniform(0.4, 0.8),
            2,
        )

        row = {
            "product_id": f"P{i:05d}",
            "product_name": product_name,
            "category": category,
            "subcategory": subcategory,
            "brand": brand,
            "unit_price": unit_price,
            "cost_price": cost_price,
            "supplier_id": f"SUP{random.randint(1, 5):03d}",
            "created_date": random_date(
                date(2024, 1, 1),
                date(2026, 1, 1),
            ),
            "is_active": random.choice(
                [
                    True,
                    True,
                    True,
                    False,
                ]
            ),
        }

        rows.append(row)

    file_path = RAW_DATA_DIR / "products.csv"

    write_csv(
        file_path,
        rows,
    )

    print(
        f"Generated {len(rows)} products → {file_path}"
    )

    return rows


# ---------------------------------------------------------
# Order generator
# ---------------------------------------------------------

def generate_orders(
    customers: list[dict],
    products: list[dict],
    order_count: int = 500,
) -> tuple[list[dict], list[dict]]:
    """Generate orders and order-item records."""

    orders = []
    order_items = []

    start_date = date(2025, 1, 1)
    end_date = date(2026, 8, 14)

    for i in range(1, order_count + 1):

        order_id = f"O{i:06d}"

        # Select a random customer
        customer = random.choice(customers)

        # Generate order date
        order_date = random_date(
            start_date,
            end_date,
        )

        # Select 1-4 products for this order
        selected_products = random.sample(
            products,
            k=random.randint(
                1,
                min(4, len(products)),
            ),
        )

        order_total = 0

        # -------------------------------------------------
        # Generate order items
        # -------------------------------------------------

        for item_number, product in enumerate(
            selected_products,
            start=1,
        ):

            quantity = random.randint(
                1,
                3,
            )

            unit_price = float(
                product["unit_price"]
            )

            discount_amount = round(
                unit_price
                * quantity
                * random.uniform(
                    0,
                    0.15,
                ),
                2,
            )

            item_total = round(
                (unit_price * quantity)
                - discount_amount,
                2,
            )

            order_item = {
                "order_item_id": (
                    f"OI{i:06d}{item_number:02d}"
                ),
                "order_id": order_id,
                "product_id": product["product_id"],
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_amount": discount_amount,
                "item_total": item_total,
            }

            order_items.append(
                order_item
            )

            order_total += item_total

        # -------------------------------------------------
        # Generate order
        # -------------------------------------------------

        order = {
            "order_id": order_id,
            "customer_id": customer["customer_id"],
            "order_timestamp": (
                f"{order_date} 12:00:00"
            ),
            "order_status": random.choice(
                [
                    "PLACED",
                    "CONFIRMED",
                    "SHIPPED",
                    "DELIVERED",
                    "CANCELLED",
                ]
            ),
            "shipping_address": (
                f"{random.randint(1, 999)} Main Street"
            ),
            "city": customer["city"],
            "state": customer["state"],
            "country": customer["country"],
            "total_amount": round(
                order_total,
                2,
            ),
            "currency": "INR",
        }

        orders.append(order)

    return orders, order_items

# ---------------------------------------------------------
# Payment generator
# ---------------------------------------------------------

def generate_payments(
    orders: list[dict],
) -> list[dict]:
    """Generate one payment record for each order."""

    payments = []

    payment_methods = [
        "UPI",
        "CARD",
        "NET_BANKING",
        "WALLET",
        "COD",
    ]

    for i, order in enumerate(orders, start=1):

        order_status = order["order_status"]

        # Keep payment status logically related to the order.
        if order_status == "CANCELLED":
            payment_status = random.choice(
                ["FAILED", "REFUNDED"]
            )
        else:
            payment_status = random.choices(
                ["SUCCESS", "FAILED", "PENDING"],
                weights=[85, 10, 5],
                k=1,
            )[0]

        payment = {
            "payment_id": f"PAY{i:06d}",
            "order_id": order["order_id"],
            "payment_timestamp": order["order_timestamp"],
            "payment_method": random.choice(payment_methods),
            "payment_status": payment_status,
            "amount": order["total_amount"],
            "currency": order["currency"],
            "transaction_reference": f"TXN{i:08d}",
        }

        payments.append(payment)

    return payments


# ---------------------------------------------------------
# Shipment generator
# ---------------------------------------------------------

def generate_shipments(
    orders: list[dict],
) -> list[dict]:
    """Generate shipment records for eligible orders."""

    shipments = []

    carriers = [
        "BlueDart",
        "Delhivery",
        "DTDC",
        "Ecom Express",
    ]

    shipment_counter = 1

    for order in orders:

        # Cancelled and newly placed orders have not shipped.
        if order["order_status"] in ["CANCELLED", "PLACED"]:
            continue

        order_date = date.fromisoformat(
            order["order_timestamp"][:10]
        )

        shipped_date = order_date + timedelta(
            days=random.randint(1, 3)
        )

        expected_delivery_date = shipped_date + timedelta(
            days=random.randint(2, 6)
        )

        order_status = order["order_status"]

        if order_status == "DELIVERED":

            # Some deliveries are early/on time,
            # while some are intentionally late.
            actual_delivery_date = (
                expected_delivery_date
                + timedelta(days=random.randint(-1, 3))
            )

            shipment_status = "DELIVERED"

        elif order_status == "SHIPPED":

            actual_delivery_date = ""
            shipment_status = random.choice(
                ["SHIPPED", "IN_TRANSIT"]
            )

        else:
            actual_delivery_date = ""
            shipment_status = "PROCESSING"

        shipment = {
            "shipment_id": f"SHP{shipment_counter:06d}",
            "order_id": order["order_id"],
            "carrier": random.choice(carriers),
            "shipped_timestamp": f"{shipped_date} 09:00:00",
            "expected_delivery_date": expected_delivery_date,
            "actual_delivery_date": actual_delivery_date,
            "shipment_status": shipment_status,
        }

        shipments.append(shipment)

        shipment_counter += 1

    return shipments

# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

if __name__ == "__main__":

    random.seed(42)

    customers = generate_customers(100)

    products = generate_products()

    orders, order_items = generate_orders(
        customers,
        products,
        order_count=500,
    )

    payments = generate_payments(
        orders
    )

    shipments = generate_shipments(
        orders
    )

    write_csv(
        RAW_DATA_DIR / "orders.csv",
        orders,
    )

    write_csv(
        RAW_DATA_DIR / "order_items.csv",
        order_items,
    )

    write_csv(
        RAW_DATA_DIR / "payments.csv",
        payments,
    )

    write_csv(
        RAW_DATA_DIR / "shipments.csv",
        shipments,
    )

    print(f"Generated {len(orders)} orders")
    print(f"Generated {len(order_items)} order items")
    print(f"Generated {len(payments)} payments")
    print(f"Generated {len(shipments)} shipments")
import argparse
import csv
from pathlib import Path


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


# ---------------------------------------------------------
# CSV utility
# ---------------------------------------------------------

def read_csv(file_path: Path) -> list[dict]:
    """Read a CSV file and return a list of dictionaries."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    with file_path.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:
        return list(csv.DictReader(file))


# ---------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------

def check_required_columns(
    rows: list[dict],
    required_columns: list[str],
) -> list[str]:
    """Check whether required columns exist."""

    if not rows:
        return ["File contains no records."]

    actual_columns = set(rows[0].keys())

    missing_columns = [
        column
        for column in required_columns
        if column not in actual_columns
    ]

    return missing_columns


def check_duplicate_ids(
    rows: list[dict],
    id_column: str,
) -> list[str]:
    """Return duplicate IDs."""

    seen = set()
    duplicates = set()

    for row in rows:
        record_id = row.get(id_column, "")

        if record_id in seen:
            duplicates.add(record_id)

        seen.add(record_id)

    return sorted(duplicates)


def check_foreign_keys(
    rows: list[dict],
    foreign_key_column: str,
    valid_ids: set[str],
) -> list[str]:
    """Return invalid foreign-key values."""

    invalid_values = set()

    for row in rows:
        value = row.get(foreign_key_column, "")

        if value not in valid_ids:
            invalid_values.add(value)

    return sorted(invalid_values)


# ---------------------------------------------------------
# Customers validation
# ---------------------------------------------------------

def validate_customers(
    customers: list[dict],
) -> bool:

    print("\nCUSTOMERS")
    print("-" * 40)

    errors = []

    required_columns = [
        "customer_id",
        "first_name",
        "last_name",
        "email",
        "gender",
        "date_of_birth",
        "city",
        "state",
        "country",
        "signup_date",
    ]

    missing_columns = check_required_columns(
        customers,
        required_columns,
    )

    if missing_columns:
        errors.append(
            f"Missing columns: {missing_columns}"
        )

    duplicates = check_duplicate_ids(
        customers,
        "customer_id",
    )

    if duplicates:
        errors.append(
            f"Duplicate customer IDs: {duplicates}"
        )

    print(f"Records: {len(customers)}")
    print(f"Duplicate IDs: {len(duplicates)}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Products validation
# ---------------------------------------------------------

def validate_products(
    products: list[dict],
) -> bool:

    print("\nPRODUCTS")
    print("-" * 40)

    errors = []

    required_columns = [
        "product_id",
        "product_name",
        "category",
        "subcategory",
        "brand",
        "unit_price",
        "cost_price",
        "supplier_id",
        "created_date",
        "is_active",
    ]

    missing_columns = check_required_columns(
        products,
        required_columns,
    )

    if missing_columns:
        errors.append(
            f"Missing columns: {missing_columns}"
        )

    duplicates = check_duplicate_ids(
        products,
        "product_id",
    )

    invalid_prices = 0

    for product in products:

        try:
            unit_price = float(
                product["unit_price"]
            )

            cost_price = float(
                product["cost_price"]
            )

            if unit_price <= 0:
                invalid_prices += 1

            if cost_price <= 0:
                invalid_prices += 1

            if cost_price >= unit_price:
                invalid_prices += 1

        except (ValueError, TypeError, KeyError):
            invalid_prices += 1

    if duplicates:
        errors.append(
            f"Duplicate product IDs: {duplicates}"
        )

    if invalid_prices:
        errors.append(
            f"Invalid product prices: {invalid_prices}"
        )

    print(f"Records: {len(products)}")
    print(f"Duplicate IDs: {len(duplicates)}")
    print(f"Invalid prices: {invalid_prices}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Orders validation
# ---------------------------------------------------------

def validate_orders(
    orders: list[dict],
    customer_ids: set[str],
) -> bool:

    print("\nORDERS")
    print("-" * 40)

    errors = []

    required_columns = [
        "order_id",
        "customer_id",
        "order_timestamp",
        "order_status",
        "shipping_address",
        "city",
        "state",
        "country",
        "total_amount",
        "currency",
    ]

    missing_columns = check_required_columns(
        orders,
        required_columns,
    )

    if missing_columns:
        errors.append(
            f"Missing columns: {missing_columns}"
        )

    duplicates = check_duplicate_ids(
        orders,
        "order_id",
    )

    invalid_customers = check_foreign_keys(
        orders,
        "customer_id",
        customer_ids,
    )

    invalid_amounts = 0

    for order in orders:

        try:
            amount = float(
                order["total_amount"]
            )

            if amount < 0:
                invalid_amounts += 1

        except (ValueError, TypeError, KeyError):
            invalid_amounts += 1

    if duplicates:
        errors.append(
            f"Duplicate order IDs: {duplicates}"
        )

    if invalid_customers:
        errors.append(
            f"Invalid customer IDs: {invalid_customers}"
        )

    if invalid_amounts:
        errors.append(
            f"Invalid order amounts: {invalid_amounts}"
        )

    print(f"Records: {len(orders)}")
    print(f"Duplicate IDs: {len(duplicates)}")
    print(f"Invalid customers: {len(invalid_customers)}")
    print(f"Invalid amounts: {invalid_amounts}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Order items validation
# ---------------------------------------------------------

def validate_order_items(
    order_items: list[dict],
    order_ids: set[str],
    product_ids: set[str],
) -> bool:

    print("\nORDER ITEMS")
    print("-" * 40)

    errors = []

    duplicates = check_duplicate_ids(
        order_items,
        "order_item_id",
    )

    invalid_orders = check_foreign_keys(
        order_items,
        "order_id",
        order_ids,
    )

    invalid_products = check_foreign_keys(
        order_items,
        "product_id",
        product_ids,
    )

    invalid_quantities = 0
    invalid_totals = 0

    for item in order_items:

        try:
            quantity = int(
                item["quantity"]
            )

            if quantity <= 0:
                invalid_quantities += 1

        except (ValueError, TypeError, KeyError):
            invalid_quantities += 1

        try:
            item_total = float(
                item["item_total"]
            )

            if item_total < 0:
                invalid_totals += 1

        except (ValueError, TypeError, KeyError):
            invalid_totals += 1

    if duplicates:
        errors.append(
            f"Duplicate order item IDs: {duplicates}"
        )

    if invalid_orders:
        errors.append(
            f"Invalid order IDs: {invalid_orders}"
        )

    if invalid_products:
        errors.append(
            f"Invalid product IDs: {invalid_products}"
        )

    if invalid_quantities:
        errors.append(
            f"Invalid quantities: {invalid_quantities}"
        )

    if invalid_totals:
        errors.append(
            f"Invalid item totals: {invalid_totals}"
        )

    print(f"Records: {len(order_items)}")
    print(f"Duplicate IDs: {len(duplicates)}")
    print(f"Invalid orders: {len(invalid_orders)}")
    print(f"Invalid products: {len(invalid_products)}")
    print(f"Invalid quantities: {invalid_quantities}")
    print(f"Invalid totals: {invalid_totals}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Payments validation
# ---------------------------------------------------------

def validate_payments(
    payments: list[dict],
    order_ids: set[str],
) -> bool:

    print("\nPAYMENTS")
    print("-" * 40)

    errors = []

    duplicates = check_duplicate_ids(
        payments,
        "payment_id",
    )

    invalid_orders = check_foreign_keys(
        payments,
        "order_id",
        order_ids,
    )

    invalid_amounts = 0

    for payment in payments:

        try:
            amount = float(
                payment["amount"]
            )

            if amount < 0:
                invalid_amounts += 1

        except (ValueError, TypeError, KeyError):
            invalid_amounts += 1

    if duplicates:
        errors.append(
            f"Duplicate payment IDs: {duplicates}"
        )

    if invalid_orders:
        errors.append(
            f"Invalid order IDs: {invalid_orders}"
        )

    if invalid_amounts:
        errors.append(
            f"Invalid payment amounts: {invalid_amounts}"
        )

    print(f"Records: {len(payments)}")
    print(f"Duplicate IDs: {len(duplicates)}")
    print(f"Invalid orders: {len(invalid_orders)}")
    print(f"Invalid amounts: {invalid_amounts}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Shipments validation
# ---------------------------------------------------------

def validate_shipments(
    shipments: list[dict],
    order_ids: set[str],
) -> bool:

    print("\nSHIPMENTS")
    print("-" * 40)

    errors = []

    duplicates = check_duplicate_ids(
        shipments,
        "shipment_id",
    )

    invalid_orders = check_foreign_keys(
        shipments,
        "order_id",
        order_ids,
    )

    if duplicates:
        errors.append(
            f"Duplicate shipment IDs: {duplicates}"
        )

    if invalid_orders:
        errors.append(
            f"Invalid order IDs: {invalid_orders}"
        )

    print(f"Records: {len(shipments)}")
    print(f"Duplicate IDs: {len(duplicates)}")
    print(f"Invalid orders: {len(invalid_orders)}")

    if errors:
        print("Status: FAIL")

        for error in errors:
            print(f"  - {error}")

        return False

    print("Status: PASS")

    return True


# ---------------------------------------------------------
# Main validation pipeline
# ---------------------------------------------------------

def main() -> None:

    parser = argparse.ArgumentParser(
        description="Validate ShopSphere CSV data."
    )

    parser.add_argument(
        "--input-dir",
        type=Path,
        default=RAW_DATA_DIR,
        help="Directory containing the CSV files to validate.",
    )

    args = parser.parse_args()

    input_dir = args.input_dir

    print("=" * 60)
    print("SHOPSPHERE DATA QUALITY VALIDATION")
    print("=" * 60)

    print(f"\nInput directory: {input_dir}")

    # ---------------------------------------------
    # Read source data
    # ---------------------------------------------

    customers = read_csv(
        input_dir / "customers.csv"
    )

    products = read_csv(
        input_dir / "products.csv"
    )

    orders = read_csv(
        input_dir / "orders.csv"
    )

    order_items = read_csv(
        input_dir / "order_items.csv"
    )

    payments = read_csv(
        input_dir / "payments.csv"
    )

    shipments = read_csv(
        input_dir / "shipments.csv"
    )

    # ---------------------------------------------
    # Create ID sets
    # ---------------------------------------------

    customer_ids = {
        row["customer_id"]
        for row in customers
    }

    product_ids = {
        row["product_id"]
        for row in products
    }

    order_ids = {
        row["order_id"]
        for row in orders
    }

    # ---------------------------------------------
    # Run validations
    # ---------------------------------------------

    results = []

    results.append(
        validate_customers(
            customers
        )
    )

    results.append(
        validate_products(
            products
        )
    )

    results.append(
        validate_orders(
            orders,
            customer_ids,
        )
    )

    results.append(
        validate_order_items(
            order_items,
            order_ids,
            product_ids,
        )
    )

    results.append(
        validate_payments(
            payments,
            order_ids,
        )
    )

    results.append(
        validate_shipments(
            shipments,
            order_ids,
        )
    )

    # ---------------------------------------------
    # Overall result
    # ---------------------------------------------

    print("\n" + "=" * 60)

    if all(results):
        print("OVERALL STATUS: PASS")
        print("=" * 60)
        return 0

    else:
        print("OVERALL STATUS: FAIL")
        print("=" * 60)
        return 1


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------

if __name__ == "__main__":
    raise SystemExit(main())
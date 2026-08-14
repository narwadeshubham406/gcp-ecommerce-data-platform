import csv
import shutil
from pathlib import Path


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

BAD_DATA_DIR = PROJECT_ROOT / "data" / "test_bad_data"


# ---------------------------------------------------------
# Copy clean data
# ---------------------------------------------------------

def copy_clean_data() -> None:
    """Create a fresh copy of the clean raw data."""

    if BAD_DATA_DIR.exists():
        shutil.rmtree(BAD_DATA_DIR)

    shutil.copytree(
        RAW_DATA_DIR,
        BAD_DATA_DIR,
    )

    print(
        f"Created test dataset: {BAD_DATA_DIR}"
    )


# ---------------------------------------------------------
# Corrupt orders
# ---------------------------------------------------------

def corrupt_orders() -> None:
    """Introduce intentional errors into orders.csv."""

    file_path = BAD_DATA_DIR / "orders.csv"

    with file_path.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:

        reader = csv.DictReader(file)

        rows = list(reader)

        fieldnames = reader.fieldnames

    # ---------------------------------------------
    # Error 1: Invalid customer ID
    # ---------------------------------------------

    rows[0]["customer_id"] = "C99999"

    # ---------------------------------------------
    # Error 2: Negative order amount
    # ---------------------------------------------

    rows[1]["total_amount"] = "-500"

    # ---------------------------------------------
    # Error 3: Duplicate order
    # ---------------------------------------------

    duplicate_order = rows[2].copy()

    rows.append(
        duplicate_order
    )

    # ---------------------------------------------
    # Write corrupted file
    # ---------------------------------------------

    with file_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        writer.writerows(rows)

    print(
        "Corrupted orders.csv with 3 intentional errors."
    )


# ---------------------------------------------------------
# Main
# ---------------------------------------------------------

def main() -> None:

    print("=" * 60)
    print("SHOPSPHERE BAD DATA TEST GENERATOR")
    print("=" * 60)

    copy_clean_data()

    corrupt_orders()

    print("\nBad-data test dataset is ready.")

    print(
        f"Location: {BAD_DATA_DIR}"
    )


if __name__ == "__main__":
    main()
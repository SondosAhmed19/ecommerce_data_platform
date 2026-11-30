import csv
import logging
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent

INPUT_FILE = BASE_DIR / "data" / "orders.csv"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


def extract_data(file_path):

    with open(
        file_path,
        mode="r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        data = list(reader)

    return data


def transform_data(orders):

    clean_orders = []
    rejected_orders = []
    seen_ids = set()

    for order in orders:

        order_id = order["order_id"].strip()
        customer = order["customer"].strip()

        try:

            if not customer:
                raise ValueError("Missing customer name")

            if order_id in seen_ids:
                raise ValueError("Duplicate order ID")

            price = float(order["price"])
            quantity = int(order["quantity"])

            if price <= 0:
                raise ValueError("Invalid price")

            if quantity <= 0:
                raise ValueError("Invalid quantity")

            total_amount = price * quantity

            clean_orders.append({
                "order_id": order_id,
                "customer": customer,
                "price": price,
                "quantity": quantity,
                "total_amount": total_amount
            })

            seen_ids.add(order_id)

        except (ValueError, TypeError) as error:

            rejected_orders.append({
                "order_id": order_id,
                "reason": str(error)
            })

    return clean_orders, rejected_orders



def load_data(data, file_path, fieldnames):

    with open(
        file_path,
        mode="w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(data)


def main():

    try:

        logging.info("Pipeline started")

        # 1. Extract
        orders = extract_data(INPUT_FILE)

        logging.info(
            f"Extracted {len(orders)} records"
        )

        # 2. Transform
        clean_orders, rejected_orders = transform_data(orders)

        logging.info(
            f"Clean records: {len(clean_orders)}"
        )

        logging.info(
            f"Rejected records: {len(rejected_orders)}"
        )

        # 3. Load
        load_data(
            clean_orders,
            OUTPUT_DIR / "clean_orders.csv",
            [
                "order_id",
                "customer",
                "price",
                "quantity",
                "total_amount"
            ]
        )

        load_data(
            rejected_orders,
            OUTPUT_DIR / "rejected_orders.csv",
            [
                "order_id",
                "reason"
            ]
        )

        # 4. Calculate revenue
        total_revenue = sum(
            order["total_amount"]
            for order in clean_orders
        )

        logging.info(
            f"Total revenue: {total_revenue}"
        )

        logging.info("Pipeline completed successfully")

        print("ETL completed successfully!")
        print(f"Clean records: {len(clean_orders)}")
        print(f"Rejected records: {len(rejected_orders)}")
        print(f"Total Revenue: {total_revenue}")

    except Exception:

        logging.exception("Pipeline failed")
        print("Pipeline failed. Check logs.")


if __name__ == "__main__":
    main()
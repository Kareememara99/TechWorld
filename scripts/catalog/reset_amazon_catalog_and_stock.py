"""Keep only the imported Amazon catalog active and generate demo stock levels.

Run from the project folder after importing the Amazon catalog:
    python reset_amazon_catalog_and_stock.py --dry-run
    python reset_amazon_catalog_and_stock.py --apply

The script does not delete products or variants and does not alter carts, orders,
payments, or historical references. Non-Amazon catalog rows are deactivated.
"""
import argparse
import csv
import os
import random
import sys
from pathlib import Path

from dotenv import load_dotenv
from db import get_connection

load_dotenv()
DATA_FILE = Path(__file__).resolve().parent / "data" / "amazon_products_clean.csv"
SEED = 20261219


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Commit changes to SQL Server")
    parser.add_argument("--dry-run", action="store_true", help="Preview only (default)")
    args = parser.parse_args()

    if not DATA_FILE.exists():
        print(f"Missing Amazon product file: {DATA_FILE}")
        return 1

    with DATA_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        names = sorted({(r.get("ProductName") or "").strip() for r in reader if (r.get("ProductName") or "").strip()})
    if not names:
        print("No product names were found in the Amazon catalog file.")
        return 1

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT ProductID, ProductName FROM dbo.Product")
        rows = cursor.fetchall()
        amazon_names = set(names)
        keep_ids = [int(r.ProductID) for r in rows if r.ProductName in amazon_names]
        deactivate_ids = [int(r.ProductID) for r in rows if r.ProductName not in amazon_names]

        if not keep_ids:
            print("No matching Amazon products found. Nothing was changed.")
            return 1

        placeholders = ",".join("?" for _ in keep_ids)
        cursor.execute(f"SELECT VariantID, ProductID, SKU FROM dbo.ProductVariant WHERE ProductID IN ({placeholders}) AND IsActive = 1 ORDER BY VariantID", keep_ids)
        variants = cursor.fetchall()

        rng = random.Random(SEED)
        stock_plan = []
        for i, v in enumerate(variants):
            bucket = i % 10
            if bucket in (0, 1, 2):
                quantity = 0
            elif bucket in (3, 4, 5):
                quantity = rng.randint(1, 3)
            else:
                quantity = rng.randint(4, 12)
            stock_plan.append((quantity, int(v.VariantID)))

        print(f"Amazon product families matched: {len(keep_ids)}")
        print(f"Old/non-Amazon products to deactivate: {len(deactivate_ids)}")
        print(f"Active Amazon variants to assign demo stock: {len(stock_plan)}")
        print(f"Stock distribution: {sum(q == 0 for q, _ in stock_plan)} Out of Stock, "
              f"{sum(1 <= q <= 3 for q, _ in stock_plan)} Low in Stock, "
              f"{sum(q > 3 for q, _ in stock_plan)} In Stock")

        if not args.apply:
            connection.rollback()
            print("\nDRY RUN ONLY: no database changes were made.")
            print("Run: python reset_amazon_catalog_and_stock.py --apply")
            return 0

        cursor.execute("UPDATE dbo.Product SET IsActive = 0, UpdatedAt = SYSDATETIME() WHERE IsActive = 1")
        cursor.execute("UPDATE dbo.ProductVariant SET IsActive = 0 WHERE IsActive = 1")
        cursor.execute(f"UPDATE dbo.Product SET IsActive = 1, UpdatedAt = SYSDATETIME() WHERE ProductID IN ({placeholders})", keep_ids)
        cursor.execute(f"UPDATE dbo.ProductVariant SET IsActive = 1 WHERE ProductID IN ({placeholders})", keep_ids)
        cursor.executemany("UPDATE dbo.ProductVariant SET StockQuantity = ? WHERE VariantID = ?", stock_plan)
        connection.commit()
        print("\nCATALOG CLEANUP AND DEMO STOCK COMPLETED SUCCESSFULLY")
        print("Only Amazon catalog products remain active. Old records were retained but deactivated.")
        print("Demo stock quantities were assigned to active Amazon variants.")
        return 0
    except Exception as exc:
        if connection:
            connection.rollback()
        print(f"\nFAILED. Transaction rolled back: {exc}")
        return 1
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


if __name__ == "__main__":
    sys.exit(main())

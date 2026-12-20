"""Safe, non-destructive Amazon Egypt catalog importer for TechWorldDB.

Default mode is DRY RUN (all SQL changes are rolled back).
Run with --apply to commit inserts/updates. Existing stock quantities are NEVER overwritten.
"""
import argparse
import csv
import json
import os
import sys
from collections import defaultdict, Counter
from pathlib import Path

from dotenv import load_dotenv
import pyodbc

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
PRODUCTS_FILE = DATA_DIR / "amazon_products_clean.csv"
VARIANTS_FILE = DATA_DIR / "amazon_variants_clean.csv"

load_dotenv(BASE / ".env")


def connect():
    driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("DB_SERVER", "localhost")
    database = os.getenv("DB_NAME", "TechWorldDB")
    trusted = os.getenv("DB_TRUSTED_CONNECTION", "yes")
    if trusted.lower() in ("yes", "true", "1"):
        conn_str = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;TrustServerCertificate=yes;"
    else:
        user = os.getenv("DB_USER", "")
        password = os.getenv("DB_PASSWORD", "")
        conn_str = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};UID={user};PWD={password};TrustServerCertificate=yes;"
    return pyodbc.connect(conn_str)


def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing import file: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def clean(v):
    return (v or "").strip()


def main():
    parser = argparse.ArgumentParser(description="Import cleaned Amazon Egypt products into TechWorldDB")
    parser.add_argument("--apply", action="store_true", help="Commit changes. Without this flag, changes are rolled back (dry run).")
    args = parser.parse_args()

    products = read_csv(PRODUCTS_FILE)
    variants = read_csv(VARIANTS_FILE)
    if not products or not variants:
        raise RuntimeError("The cleaned product/variant CSV files are empty.")

    by_parent = defaultdict(list)
    for v in variants:
        by_parent[clean(v.get("ParentASIN"))].append(v)

    conn = connect()
    cur = conn.cursor()
    counts = Counter()
    product_ids = {}
    try:
        # Validate target schema before making any changes.
        cur.execute("""SELECT OBJECT_ID('dbo.Product'), OBJECT_ID('dbo.ProductVariant'),
                             OBJECT_ID('dbo.ProductImage'), OBJECT_ID('dbo.ProductSpecification'),
                             OBJECT_ID('dbo.Category'), OBJECT_ID('dbo.Brand')""")
        if any(x is None for x in cur.fetchone()):
            raise RuntimeError("TechWorldDB is missing one or more required catalog tables. No data was imported.")

        # Categories and brands: insert only missing names.
        for p in products:
            cat = clean(p['CategoryName'])[:100]
            brand = clean(p['BrandName'])[:100] or 'Unbranded'
            cur.execute("SELECT CategoryID FROM dbo.Category WHERE CategoryName = ?", (cat,))
            row = cur.fetchone()
            if row:
                cat_id = row[0]
            else:
                cur.execute("INSERT INTO dbo.Category (CategoryName, [Description], IsActive) OUTPUT INSERTED.CategoryID VALUES (?, ?, 1)", (cat, f"{cat} imported from Amazon Egypt catalog."))
                cat_id = cur.fetchone()[0]
                counts['categories_inserted'] += 1
            cur.execute("SELECT BrandID FROM dbo.Brand WHERE BrandName = ?", (brand,))
            row = cur.fetchone()
            if row:
                brand_id = row[0]
            else:
                cur.execute("INSERT INTO dbo.Brand (BrandName, IsActive) OUTPUT INSERTED.BrandID VALUES (?, 1)", (brand,))
                brand_id = cur.fetchone()[0]
                counts['brands_inserted'] += 1

            name = clean(p['ProductName'])[:200]
            cur.execute("""SELECT TOP 1 ProductID FROM dbo.Product
                           WHERE ProductName = ? AND CategoryID = ? AND BrandID = ?
                           ORDER BY ProductID""", (name, cat_id, brand_id))
            row = cur.fetchone()
            if row:
                product_id = int(row[0])
                counts['products_matched'] += 1
            else:
                cur.execute("""INSERT INTO dbo.Product (CategoryID, BrandID, ProductName, [Description], IsActive)
                               OUTPUT INSERTED.ProductID VALUES (?, ?, ?, ?, 1)""",
                            (cat_id, brand_id, name, clean(p.get('Description'))[:4000]))
                product_id = int(cur.fetchone()[0])
                counts['products_inserted'] += 1
            product_ids[clean(p['ParentASIN'])] = product_id

        # Insert/update variants. Existing stock is deliberately preserved.
        for parent, group in by_parent.items():
            product_id = product_ids.get(parent)
            if not product_id:
                raise RuntimeError(f"No product master row found for parent ASIN {parent}")
            for v in group:
                sku = clean(v['SKU'])[:80]
                cur.execute("SELECT VariantID FROM dbo.ProductVariant WHERE SKU = ?", (sku,))
                found = cur.fetchone()
                price = float(v['Price'])
                color, storage, ram, size = [clean(v.get(k))[:80] or None for k in ('Color','Storage','RAM','Size')]
                if found:
                    variant_id = int(found[0])
                    cur.execute("""UPDATE dbo.ProductVariant
                                   SET ProductID=?, Color=?, Storage=?, RAM=?, Size=?, Price=?, IsActive=1,
                                       UpdatedAt=SYSDATETIME()
                                   WHERE VariantID=?""",
                                (product_id, color, storage, ram, size, price, variant_id))
                    counts['variants_updated'] += 1
                else:
                    cur.execute("""INSERT INTO dbo.ProductVariant
                                   (ProductID, SKU, Color, Storage, RAM, Size, Price, StockQuantity, IsActive)
                                   OUTPUT INSERTED.VariantID VALUES (?, ?, ?, ?, ?, ?, ?, 0, 1)""",
                                (product_id, sku, color, storage, ram, size, price))
                    variant_id = int(cur.fetchone()[0])
                    counts['variants_inserted'] += 1

                image_url = clean(v.get('ImageURL'))[:1000]
                if image_url:
                    cur.execute("SELECT TOP 1 ImageID FROM dbo.ProductImage WHERE VariantID = ? AND ImageURL = ?", (variant_id, image_url))
                    if not cur.fetchone():
                        cur.execute("""INSERT INTO dbo.ProductImage
                                       (ProductID, VariantID, ImageURL, AltText, IsPrimary, DisplayOrder)
                                       VALUES (?, ?, ?, ?, 1, 0)""",
                                    (product_id, variant_id, image_url, clean(v.get('ProductName'))[:250]))
                        counts['images_inserted'] += 1

                # Preserve source-only information in existing ProductSpecification table.
                spec_values = {
                    'Amazon ASIN': clean(v.get('ASIN')),
                    'Amazon Product URL': clean(v.get('AmazonURL')),
                    'Amazon Rating': clean(v.get('Rating')),
                    'Amazon Review Count': clean(v.get('ReviewCount')),
                    'Amazon Original Price (EGP)': clean(v.get('OriginalPrice')),
                    'Amazon Discount Percent': clean(v.get('DiscountPercent')),
                    'Amazon Price Scrape Date': clean(v.get('ScrapeDate')),
                    'Amazon Availability at Scrape': clean(v.get('AvailabilityAtScrape')),
                }
                try:
                    nested = json.loads(v.get('SpecificationsJSON') or '{}')
                except Exception:
                    nested = {}
                # Keep useful, short, flat technical specs; avoid noisy/long Amazon marketing fields.
                for key, value in nested.items():
                    key = clean(key)
                    value = clean(str(value))
                    if key and value and len(key) <= 100 and len(value) <= 500 and key.lower() not in {'best sellers rank','customer reviews'}:
                        spec_values.setdefault(key, value)
                for spec_name, spec_value in spec_values.items():
                    if not spec_value:
                        continue
                    spec_name = spec_name[:100]
                    spec_value = spec_value[:500]
                    cur.execute("""IF NOT EXISTS (SELECT 1 FROM dbo.ProductSpecification WHERE ProductID=? AND SpecificationName=?)
                                   INSERT INTO dbo.ProductSpecification (ProductID, SpecificationName, SpecificationValue, DisplayOrder)
                                   VALUES (?, ?, ?, 90)""",
                                (product_id, spec_name, product_id, spec_name, spec_value))
                    if cur.rowcount:
                        counts['specifications_inserted'] += 1

        # Dry-run rolls back all SQL. --apply is the only way to commit.
        if args.apply:
            conn.commit()
            print("IMPORT COMMITTED")
        else:
            conn.rollback()
            print("DRY RUN COMPLETE — all database changes were rolled back. Re-run with --apply to commit.")
        for k in sorted(counts):
            print(f"{k}: {counts[k]}")
        print(f"product_groups_read: {len(products)}")
        print(f"priced_variants_read: {len(variants)}")
        print("Existing StockQuantity values were never overwritten; newly created variants start at 0 stock.")
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f"IMPORT FAILED: {exc}", file=sys.stderr)
        sys.exit(1)

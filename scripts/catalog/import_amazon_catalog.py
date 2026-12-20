"""Safe, idempotent Amazon catalog importer for the existing TechWorld schema.

Dry-run is the default. Nothing is written unless --apply is supplied.
New variants start with zero TechWorld stock unless --initial-stock is supplied.
Existing variant stock quantities are never overwritten.
"""
import argparse
import csv
import json
import os
from collections import OrderedDict

from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'data', 'amazon_catalog_clean.csv')


def truncate_nvarchar(value, max_units):
    """Truncate to SQL Server NVARCHAR capacity (UTF-16 code units).

    Python counts many emoji/styled Unicode characters as one code point, while
    SQL Server NVARCHAR counts them as two UTF-16 units.
    """
    value = str(value or '')
    encoded = value.encode('utf-16-le')[:max_units * 2]
    # Ignore a possible trailing half-surrogate at the truncation boundary.
    return encoded.decode('utf-16-le', errors='ignore')


def read_rows():
    with open(CSV_PATH, 'r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    required = ['ParentASIN','ProductName','BrandName','CategoryName','VariantSKU','Price','ImageURL']
    for i, row in enumerate(rows, start=2):
        missing = [k for k in required if not (row.get(k) or '').strip()]
        if missing:
            raise ValueError(f'CSV row {i} is missing required fields: {missing}')
        if float(row['Price']) <= 0:
            raise ValueError(f'CSV row {i} has an invalid price')
    return rows


def product_groups(rows):
    groups = OrderedDict()
    for row in rows:
        key = row['ParentASIN']
        groups.setdefault(key, []).append(row)
    return groups


def run_import(apply=False, initial_stock=0):
    rows = read_rows()
    groups = product_groups(rows)
    print(f'Validated {len(rows):,} variants across {len(groups):,} product families.')
    print('Required fields are complete; no source rows with missing price/image/SKU were included.')
    print(f'New variant initial stock: {initial_stock}. Existing SKU stock will be preserved.')
    if not apply:
        print('\nDRY RUN ONLY: no database changes were made.')
        print('Run: python import_amazon_catalog.py --apply')
        return

    from db import get_connection
    connection = get_connection()
    cursor = connection.cursor()
    inserted_products = updated_products = inserted_variants = updated_variants = inserted_images = inserted_specs = sku_conflicts = 0
    try:
        # A single transaction protects the current database from partial imports.
        cursor.execute('SET XACT_ABORT ON;')
        for parent_asin, variants in groups.items():
            first = variants[0]
            brand_name = first['BrandName'][:100]
            category_name = first['CategoryName'][:100]
            product_name = first['ProductName'][:200]
            description = first.get('Description') or None

            cursor.execute('SELECT BrandID FROM dbo.Brand WHERE BrandName = ?', (brand_name,))
            brand = cursor.fetchone()
            if brand:
                brand_id = brand[0]
            else:
                cursor.execute('INSERT INTO dbo.Brand (BrandName, IsActive) OUTPUT INSERTED.BrandID VALUES (?, 1)', (brand_name,))
                brand_id = cursor.fetchone()[0]

            cursor.execute('SELECT CategoryID FROM dbo.Category WHERE CategoryName = ?', (category_name,))
            category = cursor.fetchone()
            if category:
                category_id = category[0]
            else:
                cursor.execute('INSERT INTO dbo.Category (CategoryName, [Description], IsActive) OUTPUT INSERTED.CategoryID VALUES (?, ?, 1)', (category_name, f'Products imported from Amazon Egypt: {category_name}.'))
                category_id = cursor.fetchone()[0]

            product = None
            # Reuse a product already linked to any source SKU before falling back
            # to the exact title. This remains safe after display-name cleanup.
            for source_row in variants:
                cursor.execute('SELECT ProductID FROM dbo.ProductVariant WHERE SKU = ?', (source_row['VariantSKU'][:80],))
                linked = cursor.fetchone()
                if linked:
                    product = linked
                    break
            if not product:
                cursor.execute('''
                    SELECT TOP 1 ProductID FROM dbo.Product
                    WHERE ProductName = ? AND BrandID = ? AND CategoryID = ?
                    ORDER BY ProductID
                ''', (product_name, brand_id, category_id))
                product = cursor.fetchone()
            if product:
                product_id = product[0]
                cursor.execute('UPDATE dbo.Product SET [Description] = COALESCE(NULLIF(?, N\'\'), [Description]), UpdatedAt = SYSDATETIME() WHERE ProductID = ?', (description or '', product_id))
                updated_products += 1
            else:
                cursor.execute('''
                    INSERT INTO dbo.Product (CategoryID, BrandID, ProductName, [Description], IsActive)
                    OUTPUT INSERTED.ProductID VALUES (?, ?, ?, ?, 1)
                ''', (category_id, brand_id, product_name, description))
                product_id = cursor.fetchone()[0]
                inserted_products += 1

            for row in variants:
                sku = row['VariantSKU'][:80]
                color = row.get('Color') or None
                storage = row.get('Storage') or None
                ram = row.get('RAM') or None
                size = row.get('Size') or None
                price = float(row['Price'])
                cursor.execute('SELECT VariantID, ProductID FROM dbo.ProductVariant WHERE SKU = ?', (sku,))
                existing_variant = cursor.fetchone()
                if existing_variant and int(existing_variant[1]) != int(product_id):
                    # Never re-parent an existing SKU: it may already be referenced by carts/orders.
                    sku_conflicts += 1
                    continue
                if existing_variant:
                    variant_id = existing_variant[0]
                    # Do not change ProductID or StockQuantity for existing records.
                    cursor.execute('''
                        UPDATE dbo.ProductVariant
                        SET Color=?, Storage=?, RAM=?, Size=?, Price=?, IsActive=1, UpdatedAt=SYSDATETIME()
                        WHERE VariantID=?
                    ''', (color, storage, ram, size, price, variant_id))
                    updated_variants += 1
                else:
                    cursor.execute('''
                        INSERT INTO dbo.ProductVariant
                            (ProductID, SKU, Color, Storage, RAM, Size, Price, StockQuantity, IsActive)
                        OUTPUT INSERTED.VariantID
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ''', (product_id, sku, color, storage, ram, size, price, initial_stock))
                    variant_id = cursor.fetchone()[0]
                    inserted_variants += 1

                image_url = row['ImageURL'][:1000]
                cursor.execute('''
                    SELECT TOP 1 ImageID FROM dbo.ProductImage
                    WHERE ProductID=? AND VariantID=?
                    ORDER BY ImageID
                ''', (product_id, variant_id))
                image = cursor.fetchone()
                if image:
                    cursor.execute('UPDATE dbo.ProductImage SET ImageURL=?, AltText=?, IsPrimary=1 WHERE ImageID=?', (image_url, (row.get('AltText') or product_name)[:250], image[0]))
                else:
                    cursor.execute('''
                        INSERT INTO dbo.ProductImage (ProductID, VariantID, ImageURL, AltText, IsPrimary, DisplayOrder)
                        VALUES (?, ?, ?, ?, 1, 0)
                    ''', (product_id, variant_id, image_url, (row.get('AltText') or product_name)[:250]))
                    inserted_images += 1

            # ProductSpecification is product-level. Store common source facts only;
            # variant-specific RAM/storage/color remain in ProductVariant columns.
            spec_json = first.get('SpecificationsJSON') or '{}'
            try:
                specs = json.loads(spec_json)
            except Exception:
                specs = {}
            excluded = {'Amazon ASIN','Amazon Product URL','Amazon Rating','Number of Ratings',
                        'Color','Colour','RAM Memory Installed','Memory Storage Capacity'}
            for name, value in specs.items():
                name = truncate_nvarchar(str(name).strip(), 100)
                value = truncate_nvarchar(str(value).strip(), 500)
                if not name or not value or name in excluded:
                    continue
                cursor.execute('SELECT SpecificationID FROM dbo.ProductSpecification WHERE ProductID=? AND SpecificationName=?', (product_id, name))
                if not cursor.fetchone():
                    cursor.execute('''
                        INSERT INTO dbo.ProductSpecification (ProductID, SpecificationName, SpecificationValue, DisplayOrder)
                        VALUES (?, ?, ?, 100)
                    ''', (product_id, name, value))
                    inserted_specs += 1

        connection.commit()
        print('\nIMPORT COMPLETED SUCCESSFULLY')
        print(f'Products inserted: {inserted_products:,}; products reused/updated: {updated_products:,}')
        print(f'Variants inserted: {inserted_variants:,}; variants updated: {updated_variants:,}')
        print(f'Images inserted: {inserted_images:,}; specifications inserted: {inserted_specs:,}')
        print(f'SKUs skipped because they already belong to another product: {sku_conflicts:,}')
    except Exception:
        connection.rollback()
        print('IMPORT FAILED. The transaction was rolled back; no partial import was committed.')
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Import cleaned Amazon Egypt catalog into TechWorldDB.')
    parser.add_argument('--apply', action='store_true', help='Commit changes. Without this flag, runs validation only.')
    parser.add_argument('--initial-stock', type=int, default=0, help='Initial TechWorld stock for newly inserted variants (default: 0). Existing stock is never changed.')
    args = parser.parse_args()
    if args.initial_stock < 0:
        parser.error('--initial-stock cannot be negative')
    run_import(apply=args.apply, initial_stock=args.initial_stock)

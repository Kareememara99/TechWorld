"""Sync Amazon product ratings/review counts into ProductSpecification.

Dry-run by default. Run with --apply to update the TechWorld database.
Only reads the bundled Amazon catalog; does not change stock, prices, variants,
images, carts, or orders.
"""
import argparse
import csv
import os
from collections import OrderedDict
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'data', 'amazon_catalog_clean.csv')


def load_products():
    grouped = OrderedDict()
    with open(CSV_PATH, 'r', encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            key = (row['ProductName'].strip(), row['BrandName'].strip(), row['CategoryName'].strip())
            try:
                rating = float(row.get('Rating') or 0)
                reviews = int(float(row.get('ReviewCount') or 0))
            except (TypeError, ValueError):
                continue
            if rating <= 0:
                continue
            current = grouped.get(key)
            candidate = {'rating': rating, 'reviews': max(0, reviews)}
            # Keep the rating attached to the listing with the largest review base.
            if current is None or candidate['reviews'] > current['reviews']:
                grouped[key] = candidate
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='Commit rating metadata to SQL Server')
    args = parser.parse_args()
    products = load_products()
    print(f'Amazon products with a valid rating: {len(products):,}')
    if not args.apply:
        print('DRY RUN ONLY: no database changes were made.')
        print('Run: python sync_amazon_ratings.py --apply')
        return

    from db import get_connection
    connection = get_connection()
    cursor = connection.cursor()
    updated = inserted = missing = 0
    try:
        cursor.execute('SET XACT_ABORT ON;')
        for (name, brand, category), values in products.items():
            cursor.execute('''
                SELECT TOP 1 p.ProductID
                FROM dbo.Product p
                LEFT JOIN dbo.Brand b ON b.BrandID=p.BrandID
                LEFT JOIN dbo.Category c ON c.CategoryID=p.CategoryID
                WHERE p.ProductName=? AND b.BrandName=? AND c.CategoryName=?
                ORDER BY p.ProductID
            ''', (name, brand, category))
            row = cursor.fetchone()
            if not row:
                missing += 1
                continue
            product_id = row[0]
            for spec_name, spec_value in (
                ('Amazon Rating', str(values['rating'])),
                ('Amazon Review Count', str(values['reviews'])),
            ):
                cursor.execute('''
                    SELECT SpecificationID FROM dbo.ProductSpecification
                    WHERE ProductID=? AND SpecificationName=?
                ''', (product_id, spec_name))
                existing = cursor.fetchone()
                if existing:
                    cursor.execute('''
                        UPDATE dbo.ProductSpecification
                        SET SpecificationValue=?
                        WHERE SpecificationID=?
                    ''', (spec_value, existing[0]))
                    updated += 1
                else:
                    cursor.execute('''
                        INSERT INTO dbo.ProductSpecification
                            (ProductID, SpecificationName, SpecificationValue, DisplayOrder)
                        VALUES (?, ?, ?, 900)
                    ''', (product_id, spec_name, spec_value))
                    inserted += 1
        connection.commit()
        print('RATING SYNC COMPLETED SUCCESSFULLY')
        print(f'Rating fields updated: {updated:,}; inserted: {inserted:,}; products not matched: {missing:,}')
    except Exception:
        connection.rollback()
        print('SYNC FAILED. Transaction rolled back; no partial changes were committed.')
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == '__main__':
    main()

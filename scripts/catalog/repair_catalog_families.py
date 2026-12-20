"""Split S26 and selected Xiaomi phone families safely and refresh demo catalog data.

Dry run by default. Use --apply to commit. This is catalog/demo stock setup,
not a live Amazon price synchronizer. Existing carts/orders keep their VariantIDs.
"""
import argparse
import csv
import os
import re
from collections import defaultdict
from decimal import Decimal
from dotenv import load_dotenv

load_dotenv()
BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE, "data", "amazon_eg_enriched_products.csv")

# Verified Amazon.eg 256GB listing prices checked 19 Dec 2026.
SAMSUNG_PRICES = {
    "Samsung Galaxy S26": {"256": (49999.00, 57700.00)},
    "Samsung Galaxy S26+": {"256": (59999.00, 67800.00)},
    "Samsung Galaxy S26 Ultra": {
        "256": (69999.00, 79300.00),
        "512": (74999.00, 80660.00),
        "1024": (90882.10, 95666.00),
    },
}
STOCK_PATTERN = [5, 2, 0, 4, 1, 0]


def family_for(name, brand):
    s = (name or "").lower()
    b = (brand or "").lower()
    if "samsung" in b or "samsung" in s:
        if "galaxy s26 fe" in s:
            return None
        if "galaxy s26 ultra" in s:
            return "Samsung Galaxy S26 Ultra"
        if "galaxy s26+" in s or "galaxy s26 plus" in s:
            return "Samsung Galaxy S26+"
        if "galaxy s26" in s:
            return "Samsung Galaxy S26"
    if "xiaomi" in b or "xiaomi" in s or "redmi" in s:
        if "power bank" in s or "powerbank" in s:
            return None
        if "redmi note 15 pro+" in s or "redmi note 15 pro plus" in s:
            return "Xiaomi Redmi Note 15 Pro+ 5G"
        if "redmi note 15 pro" in s:
            return "Xiaomi Redmi Note 15 Pro 5G"
        if "redmi note 15 5g" in s:
            return "Xiaomi Redmi Note 15 5G"
        if "redmi note 15" in s:
            return "Xiaomi Redmi Note 15"
        if "redmi 17 5g" in s:
            return "Xiaomi Redmi 17 5G"
        if "redmi 17" in s:
            return "Xiaomi Redmi 17"
        if "xiaomi 17t pro" in s:
            return "Xiaomi 17T Pro 5G"
        if "xiaomi 17t" in s:
            return "Xiaomi 17T 5G"
    return None


def parse_memory(row):
    text = str(row.get("variant_size") or "")
    m = re.search(r"(\d+)\s*\+\s*(\d+)\s*GB", text, re.I)
    if m:
        return f"{m.group(2)}GB", f"{m.group(1)}GB"
    m = re.search(r"(\d+)\s*GB\s*RAM\s*\|\s*(\d+)\s*GB\s*ROM", text, re.I)
    if m:
        return f"{m.group(2)}GB", f"{m.group(1)}GB"
    name = row.get("name") or ""
    storage = re.search(r"(\d+)\s*GB\s*(?:Storage|ROM)", name, re.I)
    ram = re.search(r"(\d+)\s*GB\s*RAM", name, re.I)
    return (f"{storage.group(1)}GB" if storage else None,
            f"{ram.group(1)}GB" if ram else None)


def read_catalog():
    with open(SOURCE, encoding="utf-8-sig", newline="") as f:
        source = list(csv.DictReader(f))
    groups = defaultdict(dict)
    for row in source:
        if (row.get("category") or "").strip().lower() != "mobile phones":
            continue
        brand = (row.get("name") or "")
        family = family_for(brand, row.get("source"))
        # The feed's source field is the marketplace name, so infer brand from title.
        if family is None:
            family = family_for(brand, "")
        if not family:
            continue
        asin = (row.get("asin") or "").strip()
        image_url = (row.get("image_link") or "").strip()
        if not asin or not image_url.startswith("https://"):
            continue
        groups[family][asin] = row

    # Keep families that have complete, priced variants; missing price variants
    # can use a same-family/same-storage fallback below.
    output = {}
    for family, items in groups.items():
        rows = list(items.values())
        if family.startswith("Samsung Galaxy S26"):
            brand_name = "Samsung"
        else:
            brand_name = "Xiaomi"
        priced_by_storage = defaultdict(list)
        for r in rows:
            storage, _ = parse_memory(r)
            price = r.get("price_after_discount")
            if storage and price not in (None, ""):
                try:
                    value = float(price)
                    if value > 0:
                        priced_by_storage[storage.replace("GB", "")].append(value)
                except (TypeError, ValueError):
                    pass
        clean = []
        for r in rows:
            storage, ram = parse_memory(r)
            if not storage:
                continue
            price = None
            original = None
            if family in SAMSUNG_PRICES:
                pair = SAMSUNG_PRICES[family].get(storage.replace("GB", ""))
                if pair:
                    price, original = pair
            if price is None:
                try:
                    price = float(r.get("price_after_discount") or 0)
                except (TypeError, ValueError):
                    price = 0
                if price <= 0:
                    options = priced_by_storage.get(storage.replace("GB", ""), [])
                    price = min(options) if options else 0
                try:
                    original = float(r.get("original_price") or 0)
                except (TypeError, ValueError):
                    original = 0
                if original <= 0:
                    original = price
            if price <= 0:
                continue
            try:
                discount = max(0, round((original - price) * 100 / original)) if original > price else 0
            except ZeroDivisionError:
                discount = 0
            clean.append({
                "asin": r["asin"], "sku": r["asin"][:80], "legacy_sku": ("AMZ-" + r["asin"])[:80],
                "family": family, "brand": brand_name,
                "color": (r.get("color") or "").strip() or None,
                "storage": storage, "ram": ram,
                "price": round(price, 2), "original": round(original, 2),
                "discount": discount, "image": r["image_link"].strip(),
                "rating": r.get("rate") or "", "reviews": r.get("number_of_rates") or "",
                "source_name": r.get("name") or "",
            })
        if clean:
            output[family] = clean
    return output


def run(apply=False):
    groups = read_catalog()
    print("Catalog families prepared:")
    total = 0
    for family, rows in sorted(groups.items()):
        total += len(rows)
        print(f" - {family}: {len(rows)} variants")
    print(f"Total variants: {total}")
    if not apply:
        print("DRY RUN ONLY. Run python repair_catalog_families.py --apply to apply.")
        return

    from db import get_connection
    cn = get_connection()
    cur = cn.cursor()
    created_products = moved_variants = inserted_variants = updated_variants = image_count = stock_updates = 0
    claimed_product_ids = set()
    candidate_product_ids = set()
    try:
        cur.execute("SET XACT_ABORT ON;")
        cur.execute("SELECT CategoryID FROM dbo.Category WHERE CategoryName=N'Smartphones'")
        row = cur.fetchone()
        if row:
            category_id = int(row[0])
        else:
            cur.execute("INSERT INTO dbo.Category (CategoryName,[Description],IsActive) OUTPUT INSERTED.CategoryID VALUES (N'Smartphones',N'Smartphones',1)")
            category_id = int(cur.fetchone()[0])

        brand_ids = {}
        for brand in ("Samsung", "Xiaomi"):
            cur.execute("SELECT BrandID FROM dbo.Brand WHERE BrandName=?", (brand,))
            found = cur.fetchone()
            if found:
                brand_ids[brand] = int(found[0])
            else:
                cur.execute("INSERT INTO dbo.Brand (BrandName,IsActive) OUTPUT INSERTED.BrandID VALUES (?,1)", (brand,))
                brand_ids[brand] = int(cur.fetchone()[0])

        cur.execute("SELECT TOP 1 UserID FROM dbo.[User] WHERE LOWER(Role)='admin' AND IsActive=1 ORDER BY UserID")
        admin_row = cur.fetchone()
        admin_id = int(admin_row[0]) if admin_row else None

        for family, rows in sorted(groups.items()):
            brand_id = brand_ids[rows[0]["brand"]]
            cur.execute("SELECT ProductID FROM dbo.Product WHERE ProductName=? AND BrandID=? AND CategoryID=?", (family, brand_id, category_id))
            product_row = cur.fetchone()
            product_id = int(product_row[0]) if product_row else None
            if product_id is not None and product_id in claimed_product_ids:
                product_id = None

            # Reuse an existing product from a source SKU only if no other family
            # has claimed that product in this repair run.
            if product_id is None:
                for item in rows:
                    cur.execute("SELECT ProductID FROM dbo.ProductVariant WHERE SKU IN (?,?) ORDER BY CASE WHEN SKU=? THEN 0 ELSE 1 END",
                                (item["sku"], item["legacy_sku"], item["sku"]))
                    found = cur.fetchone()
                    if found and int(found[0]) not in claimed_product_ids:
                        product_id = int(found[0])
                        break
            if product_id is None:
                description = f"{family} smartphone. Product variants and catalog images sourced from Amazon Egypt listings."
                cur.execute("INSERT INTO dbo.Product (CategoryID,BrandID,ProductName,[Description],IsActive) OUTPUT INSERTED.ProductID VALUES (?,?,?,?,1)",
                            (category_id, brand_id, family, description))
                product_id = int(cur.fetchone()[0])
                created_products += 1
            else:
                cur.execute("UPDATE dbo.Product SET CategoryID=?,BrandID=?,ProductName=?,IsActive=1,UpdatedAt=SYSDATETIME() WHERE ProductID=?",
                            (category_id, brand_id, family, product_id))
            claimed_product_ids.add(product_id)

            # Stable ordering gives an intentional mix of in-stock, low-stock and out-of-stock demo options.
            rows = sorted(rows, key=lambda x: (x["storage"], x["color"] or "", x["asin"]))
            rating_values = []
            review_values = []
            for index, item in enumerate(rows):
                sku = item["sku"]
                demo_stock = STOCK_PATTERN[index % len(STOCK_PATTERN)]
                cur.execute("SELECT VariantID,ProductID,StockQuantity,SKU FROM dbo.ProductVariant WHERE SKU IN (?,?) ORDER BY CASE WHEN SKU=? THEN 0 ELSE 1 END",
                            (sku, item["legacy_sku"], sku))
                existing_rows = cur.fetchall()
                existing = existing_rows[0] if existing_rows else None
                if existing:
                    for old_row in existing_rows:
                        candidate_product_ids.add(int(old_row[1]))
                    variant_id, old_product_id, old_stock = int(existing[0]), int(existing[1]), int(existing[2] or 0)
                    # If an earlier catalog repair created an AMZ-prefixed duplicate,
                    # keep its historical OrderItem references but retire it from the storefront.
                    for duplicate in existing_rows[1:]:
                        duplicate_id = int(duplicate[0])
                        cur.execute("SELECT CartItemID,CartID,Quantity FROM dbo.CartItem WHERE VariantID=?", (duplicate_id,))
                        for cart_item in cur.fetchall():
                            cur.execute("SELECT CartItemID,Quantity FROM dbo.CartItem WHERE CartID=? AND VariantID=?",
                                        (int(cart_item.CartID), variant_id))
                            same_cart = cur.fetchone()
                            if same_cart:
                                cur.execute("UPDATE dbo.CartItem SET Quantity=Quantity+? WHERE CartItemID=?",
                                            (int(cart_item.Quantity), int(same_cart.CartItemID)))
                                cur.execute("DELETE FROM dbo.CartItem WHERE CartItemID=?", (int(cart_item.CartItemID),))
                            else:
                                cur.execute("UPDATE dbo.CartItem SET VariantID=? WHERE CartItemID=?",
                                            (variant_id, int(cart_item.CartItemID)))
                        cur.execute("UPDATE dbo.ProductVariant SET IsActive=0,UpdatedAt=SYSDATETIME() WHERE VariantID=?", (duplicate_id,))
                    cur.execute("UPDATE dbo.ProductVariant SET ProductID=?,Color=?,Storage=?,RAM=?,Size=NULL,Price=?,StockQuantity=?,IsActive=1,UpdatedAt=SYSDATETIME() WHERE VariantID=?",
                                (product_id, item["color"], item["storage"], item["ram"], item["price"], demo_stock, variant_id))
                    if old_product_id != product_id:
                        moved_variants += 1
                    updated_variants += 1
                    if old_stock != demo_stock:
                        cur.execute("INSERT INTO dbo.InventoryTransaction (VariantID,AdminUserID,TransactionType,QuantityChange,PreviousQuantity,NewQuantity,Notes) VALUES (?,?,N'Adjustment',?,?,?,N'Demo catalog stock distribution for S26/Xiaomi showcase')",
                                    (variant_id, admin_id, demo_stock - old_stock, old_stock, demo_stock))
                        stock_updates += 1
                else:
                    cur.execute("INSERT INTO dbo.ProductVariant (ProductID,SKU,Color,Storage,RAM,Size,Price,StockQuantity,IsActive) OUTPUT INSERTED.VariantID VALUES (?,?,?,?,?,NULL,?,?,1)",
                                (product_id, sku, item["color"], item["storage"], item["ram"], item["price"], demo_stock))
                    variant_id = int(cur.fetchone()[0])
                    inserted_variants += 1

                cur.execute("SELECT TOP 1 ImageID FROM dbo.ProductImage WHERE VariantID=? ORDER BY ImageID", (variant_id,))
                image_row = cur.fetchone()
                alt = f"{family} {item['color'] or ''} {item['storage']}".strip()[:250]
                if image_row:
                    cur.execute("UPDATE dbo.ProductImage SET ProductID=?,ImageURL=?,AltText=?,IsPrimary=1,DisplayOrder=0 WHERE ImageID=?",
                                (product_id, item["image"][:1000], alt, int(image_row[0])))
                else:
                    cur.execute("INSERT INTO dbo.ProductImage (ProductID,VariantID,ImageURL,AltText,IsPrimary,DisplayOrder) VALUES (?,?,?,?,1,0)",
                                (product_id, variant_id, item["image"][:1000], alt))
                    image_count += 1

                try:
                    if item["rating"] not in (None, ""):
                        rating_values.append(float(item["rating"]))
                    if item["reviews"] not in (None, ""):
                        review_values.append(int(float(item["reviews"])))
                except (ValueError, TypeError):
                    pass

            # Product-level source/offer metadata drives the home-page deal badges.
            min_price = min(x["price"] for x in rows)
            matching = min(rows, key=lambda x: x["price"])
            specs = {
                "Amazon Original Price": f"{matching['original']:.2f}",
                "Amazon Discount Percent": str(matching["discount"]),
                "Amazon Rating": f"{max(rating_values):.1f}" if rating_values else "",
                "Amazon Review Count": str(max(review_values)) if review_values else "",
                "Catalog Source": "Amazon Egypt",
            }
            for name, value in specs.items():
                if not value:
                    continue
                cur.execute("SELECT SpecificationID FROM dbo.ProductSpecification WHERE ProductID=? AND SpecificationName=?", (product_id, name))
                spec_row = cur.fetchone()
                if spec_row:
                    cur.execute("UPDATE dbo.ProductSpecification SET SpecificationValue=? WHERE SpecificationID=?", (value[:500], int(spec_row[0])))
                else:
                    cur.execute("INSERT INTO dbo.ProductSpecification (ProductID,SpecificationName,SpecificationValue,DisplayOrder) VALUES (?,?,?,0)",
                                (product_id, name, value[:500]))

        # Hide legacy product shells left empty after their variants are split into families.
        for old_product_id in candidate_product_ids - claimed_product_ids:
            cur.execute("SELECT COUNT(*) FROM dbo.ProductVariant WHERE ProductID=? AND IsActive=1", (old_product_id,))
            if int(cur.fetchone()[0]) == 0:
                cur.execute("UPDATE dbo.Product SET IsActive=0,UpdatedAt=SYSDATETIME() WHERE ProductID=?", (old_product_id,))

        cn.commit()
        print("CATALOG FAMILY REPAIR COMPLETED")
        print(f"Products created: {created_products}; variants inserted: {inserted_variants}; variants updated: {updated_variants}; variants moved between families: {moved_variants}; images inserted: {image_count}; demo stock adjustments logged: {stock_updates}")
        print("S26 and selected Xiaomi variants now have mixed stock levels. Existing carts/orders retain their VariantIDs.")
    except Exception:
        cn.rollback()
        print("FAILED: transaction rolled back; no partial changes were committed.")
        raise
    finally:
        cur.close()
        cn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    run(parser.parse_args().apply)

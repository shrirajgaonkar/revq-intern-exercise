import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "revq.sqlite"
DEFAULT_BRAND = "Yogabar"


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY,
  brand TEXT NOT NULL,
  canonical_name TEXT NOT NULL,
  normalized_name TEXT NOT NULL,
  unit_grams INTEGER,
  pack_size INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (brand, normalized_name)
);

CREATE TABLE IF NOT EXISTS platforms (
  id INTEGER PRIMARY KEY,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS platform_products (
  id INTEGER PRIMARY KEY,
  product_id INTEGER NOT NULL,
  platform_id INTEGER NOT NULL,
  platform_product_id TEXT NOT NULL,
  platform_name TEXT NOT NULL,
  raw_unit_text TEXT,
  image_url TEXT,
  category TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id),
  FOREIGN KEY (platform_id) REFERENCES platforms(id),
  UNIQUE (platform_id, platform_product_id)
);

CREATE TABLE IF NOT EXISTS price_snapshots (
  id INTEGER PRIMARY KEY,
  platform_product_id INTEGER NOT NULL,
  scraped_at TEXT NOT NULL,
  mrp INTEGER NOT NULL,
  selling_price INTEGER NOT NULL,
  discount_percent REAL,
  currency TEXT NOT NULL DEFAULT 'INR',
  FOREIGN KEY (platform_product_id) REFERENCES platform_products(id),
  UNIQUE (platform_product_id, scraped_at)
);

CREATE TABLE IF NOT EXISTS availability_snapshots (
  id INTEGER PRIMARY KEY,
  platform_product_id INTEGER NOT NULL,
  pincode TEXT NOT NULL,
  scraped_at TEXT NOT NULL,
  is_available INTEGER NOT NULL CHECK (is_available IN (0, 1)),
  available_qty INTEGER,
  FOREIGN KEY (platform_product_id) REFERENCES platform_products(id),
  UNIQUE (platform_product_id, pincode, scraped_at)
);

CREATE INDEX IF NOT EXISTS idx_platform_products_product
ON platform_products (product_id, platform_id);

CREATE INDEX IF NOT EXISTS idx_price_snapshots_lookup
ON price_snapshots (platform_product_id, scraped_at DESC);

CREATE INDEX IF NOT EXISTS idx_availability_snapshots_product_time
ON availability_snapshots (platform_product_id, scraped_at DESC);

CREATE INDEX IF NOT EXISTS idx_availability_lookup
ON availability_snapshots (platform_product_id, is_available, scraped_at DESC, pincode);
"""


def ensure_schema(conn):
    conn.executescript(SCHEMA_SQL)


def normalize_name(name):
    return " ".join(str(name or "").lower().strip().split())


def now_utc_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def discount_percent(mrp, price):
    if not mrp:
        return None
    return round(((mrp - price) / mrp) * 100, 2)


def get_or_create_platform(conn, platform_name):
    platform_names = {
        "blinkit": "Blinkit",
        "zepto": "Zepto",
        "instamart": "Swiggy Instamart",
    }
    code = normalize_name(platform_name)
    display_name = platform_names.get(code, platform_name.strip())

    conn.execute(
        """
        INSERT OR IGNORE INTO platforms (code, name)
        VALUES (?, ?)
        """,
        (code, display_name),
    )

    row = conn.execute(
        "SELECT id FROM platforms WHERE code = ?",
        (code,),
    ).fetchone()
    return row["id"]


def get_or_create_product(conn, product_name, brand):
    normalized = normalize_name(product_name)
    clean_name = str(product_name or "").strip()
    clean_brand = str(brand or DEFAULT_BRAND).strip()

    if not clean_name:
        raise ValueError("Product name is required")

    row = conn.execute(
        """
        SELECT id
        FROM products
        WHERE normalized_name = ? AND lower(brand) = lower(?)
        """,
        (normalized, clean_brand),
    ).fetchone()

    if row:
        return row["id"]

    cursor = conn.execute(
        """
        INSERT INTO products (brand, canonical_name, normalized_name)
        VALUES (?, ?, ?)
        """,
        (clean_brand, clean_name, normalized),
    )
    return cursor.lastrowid


def get_or_create_platform_product(
    conn,
    product_id,
    platform_id,
    platform_product_id,
    raw_name,
    image_url=None,
    category=None,
):
    clean_platform_product_id = str(platform_product_id or "").strip()
    clean_raw_name = str(raw_name or "").strip()

    if not clean_platform_product_id:
        raise ValueError("Platform product ID is required")
    if not clean_raw_name:
        raise ValueError("Platform product name is required")

    row = conn.execute(
        """
        SELECT id
        FROM platform_products
        WHERE platform_id = ? AND platform_product_id = ?
        """,
        (platform_id, clean_platform_product_id),
    ).fetchone()

    if row:
        conn.execute(
            """
            UPDATE platform_products
            SET
                product_id = ?,
                platform_name = ?,
                image_url = COALESCE(?, image_url),
                category = COALESCE(?, category)
            WHERE id = ?
            """,
            (
                product_id,
                clean_raw_name,
                image_url,
                category,
                row["id"],
            ),
        )
        return row["id"]

    cursor = conn.execute(
        """
        INSERT INTO platform_products (
            product_id,
            platform_id,
            platform_product_id,
            platform_name,
            image_url,
            category
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            product_id,
            platform_id,
            clean_platform_product_id,
            clean_raw_name,
            image_url,
            category,
        ),
    )
    return cursor.lastrowid


def insert_price_snapshot(conn, platform_product_id, mrp, price, scraped_at):
    conn.execute(
        """
        INSERT OR REPLACE INTO price_snapshots (
            platform_product_id,
            scraped_at,
            mrp,
            selling_price,
            discount_percent
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            platform_product_id,
            scraped_at,
            mrp,
            price,
            discount_percent(mrp, price),
        ),
    )


def insert_availability_snapshot(
    conn,
    platform_product_id,
    pincode,
    is_available,
    scraped_at,
    available_qty=None,
):
    conn.execute(
        """
        INSERT OR REPLACE INTO availability_snapshots (
            platform_product_id,
            pincode,
            scraped_at,
            is_available,
            available_qty
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            platform_product_id,
            str(pincode),
            scraped_at,
            1 if is_available else 0,
            available_qty,
        ),
    )


def iter_blinkit_products(payload):
    brand = payload.get("brand") or DEFAULT_BRAND

    for product in payload.get("products", []):
        yield {
            "brand": brand,
            "external_id": product["blinkit_id"],
            "name": product["name"],
            "category": product.get("category"),
            "image_url": product.get("image_url"),
            "mrp": product["mrp"],
            "price": product["selling_price"],
            "availability": [
                {
                    "pincode": row["pincode"],
                    "is_available": bool(row["in_stock"]),
                    "available_qty": None,
                }
                for row in product.get("availability", [])
            ],
        }


def iter_zepto_products(payload):
    for item in payload.get("items", []):
        category_path = item.get("category_path") or []
        stock_by_pincode = item.get("stock_by_pincode") or {}

        yield {
            "brand": DEFAULT_BRAND,
            "external_id": item["sku_code"],
            "name": item["title"],
            "category": " > ".join(category_path) if category_path else None,
            "image_url": item.get("image"),
            "mrp": item["price"]["mrp"],
            "price": item["price"]["final"],
            "availability": [
                {
                    "pincode": pincode,
                    "is_available": status == "available",
                    "available_qty": None,
                }
                for pincode, status in stock_by_pincode.items()
            ],
        }


def iter_instamart_products(payload):
    for item in payload.get("results", []):
        yield {
            "brand": DEFAULT_BRAND,
            "external_id": item["product_id"],
            "name": item["display_name"],
            "category": None,
            "image_url": item.get("image"),
            "mrp": item["store_mrp"],
            "price": item["store_selling_price"],
            "availability": [
                {
                    "pincode": row["pin"],
                    "is_available": row.get("available_qty", 0) > 0,
                    "available_qty": row.get("available_qty"),
                }
                for row in item.get("store_availability", [])
            ],
        }


def iter_products(payload, platform):
    parsers = {
        "blinkit": iter_blinkit_products,
        "zepto": iter_zepto_products,
        "instamart": iter_instamart_products,
    }

    if platform not in parsers:
        allowed = ", ".join(sorted(parsers))
        raise ValueError(f"Unsupported platform '{platform}'. Expected one of: {allowed}")

    return parsers[platform](payload)


def ingest_file(conn, json_path, platform):
    with open(json_path, "r", encoding="utf-8") as file:
        payload = json.load(file)

    scraped_at = now_utc_iso()
    platform_id = get_or_create_platform(conn, platform)
    count = 0

    with conn:
        for product in iter_products(payload, platform):
            product_id = get_or_create_product(
                conn,
                product_name=product["name"],
                brand=product["brand"],
            )
            platform_product_id = get_or_create_platform_product(
                conn,
                product_id=product_id,
                platform_id=platform_id,
                platform_product_id=product["external_id"],
                raw_name=product["name"],
                image_url=product["image_url"],
                category=product["category"],
            )

            insert_price_snapshot(
                conn,
                platform_product_id=platform_product_id,
                mrp=product["mrp"],
                price=product["price"],
                scraped_at=scraped_at,
            )

            for availability in product["availability"]:
                insert_availability_snapshot(
                    conn,
                    platform_product_id=platform_product_id,
                    pincode=availability["pincode"],
                    is_available=availability["is_available"],
                    scraped_at=scraped_at,
                    available_qty=availability["available_qty"],
                )

            count += 1

    return count, scraped_at


def parse_args():
    parser = argparse.ArgumentParser(
        description="Ingest a Blinkit, Zepto, or Instamart JSON scrape into SQLite."
    )
    parser.add_argument("json_file", help="Path to sample JSON file")
    parser.add_argument("platform", choices=["blinkit", "zepto", "instamart"])
    parser.add_argument(
        "--db",
        default=str(DEFAULT_DB_PATH),
        help=f"SQLite database path. Defaults to {DEFAULT_DB_PATH}",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    db_path = Path(args.db)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    ensure_schema(conn)

    try:
        count, scraped_at = ingest_file(conn, args.json_file, args.platform)
    finally:
        conn.close()

    print(f"Ingested {count} {args.platform} products into {db_path}")
    print(f"Snapshot timestamp: {scraped_at}")


if __name__ == "__main__":
    main()

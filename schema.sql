PRAGMA foreign_keys = ON;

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

CREATE INDEX IF NOT EXISTS idx_price_snapshots_product_time
ON price_snapshots (platform_product_id, scraped_at DESC);

CREATE INDEX IF NOT EXISTS idx_availability_snapshots_product_time
ON availability_snapshots (platform_product_id, scraped_at DESC);

CREATE INDEX IF NOT EXISTS idx_availability_snapshots_oos
ON availability_snapshots (platform_product_id, is_available, scraped_at DESC, pincode);

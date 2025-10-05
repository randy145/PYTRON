# db_init.py
from pathlib import Path
import sqlite3
from typing import Iterable

DB_PATH = Path("data/pos.db")

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    # Critical PRAGMAs for a desktop POS
    conn.execute("PRAGMA journal_mode=WAL;")       # better concurrency + crash safety
    conn.execute("PRAGMA synchronous=NORMAL;")     # faster than FULL, safe enough
    conn.execute("PRAGMA foreign_keys=ON;")        # enforce FK constraints
    conn.execute("PRAGMA busy_timeout=5000;")      # wait 5s if DB is busy
    return conn

DDL = """
CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS products (
    id               INTEGER PRIMARY KEY,
    category_id      INTEGER NOT NULL REFERENCES categories(id),
    sku              TEXT NOT NULL UNIQUE,
    name             TEXT NOT NULL,
    description      TEXT,  -- Changed from 'desc' (reserved keyword)
    price_cents      INTEGER NOT NULL CHECK(price_cents >= 0),
    stock_quantity   INTEGER NOT NULL DEFAULT 0,  -- Added stock tracking
    active           INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS technicians (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL UNIQUE,
    active  INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS service_tickets (
    id            INTEGER PRIMARY KEY,
    cust_name     TEXT NOT NULL,
    device        TEXT,
    issue         TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued','diagnosing','repairing','ready','closed')),
    technician_id INTEGER REFERENCES technicians(id),
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME
);

-- Auto-update 'updated_at' whenever a ticket row changes
CREATE TRIGGER IF NOT EXISTS trg_service_tickets_updated
AFTER UPDATE ON service_tickets
FOR EACH ROW
BEGIN
    UPDATE service_tickets SET updated_at=CURRENT_TIMESTAMP WHERE id=NEW.id;
END;

CREATE TABLE IF NOT EXISTS invoices (
    id           INTEGER PRIMARY KEY,
    number       TEXT NOT NULL UNIQUE,
    total_cents  INTEGER NOT NULL CHECK(total_cents >= 0),
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS invoice_items (
    id                 INTEGER PRIMARY KEY,
    invoice_id         INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
    kind               TEXT NOT NULL CHECK (kind IN ('product','service')),
    product_id         INTEGER REFERENCES products(id),
    service_id         INTEGER REFERENCES service_tickets(id),
    description        TEXT NOT NULL,
    qty                INTEGER NOT NULL CHECK(qty > 0),
    unit_price_cents   INTEGER NOT NULL CHECK(unit_price_cents >= 0),
    line_total_cents   INTEGER NOT NULL CHECK(line_total_cents >= 0)
);

CREATE TABLE IF NOT EXISTS stock_moves (
    id          INTEGER PRIMARY KEY,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    qty         INTEGER NOT NULL,  -- +in, -out
    reason      TEXT NOT NULL,     -- sale, receive, adjust, service_use
    ref         TEXT,              -- invoice number, ticket id, etc.
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Helpful indexes
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);
CREATE INDEX IF NOT EXISTS idx_products_name ON products(name);
CREATE INDEX IF NOT EXISTS idx_invoice_items_invoice ON invoice_items(invoice_id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON service_tickets(status);
CREATE INDEX IF NOT EXISTS idx_stock_moves_product ON stock_moves(product_id);
"""

def exec_many(conn: sqlite3.Connection, sql: str, rows: Iterable[tuple]):
    conn.executemany(sql, rows)

def init_schema():
    with get_conn() as con:
        con.executescript(DDL)

def seed_data():
    with get_conn() as con:
        cur = con.cursor()
        cur.execute("BEGIN")
        try:
            # Categories
            categories = ["RAM", "Motherboard", "GPU", "Storage", "Peripherals", "Services"]
            for name in categories:
                cur.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (name,))

            # Look up category ids
            def cat_id(name: str) -> int:
                row = cur.execute("SELECT id FROM categories WHERE name=?", (name,)).fetchone()
                return row[0] if row else None

            # Products (prices in cents)
            products = [
                # RAM
                (cat_id("RAM"), "CMH16GX4M2E3200C16W", "Corsair Vengeance RGB Pro SL", "16GB (2x8GB) DDR4-3200MHz", 120_000, 25, 1),
                (cat_id("RAM"), "F5-6000J3636F16GX2-TZ5RK", "G.Skill Trident Z5 RGB", "32GB (2x16GB) DDR5-6000MHz", 185_000, 15, 1),
                (cat_id("RAM"), "KF560C32RWK2-64", "Kingston Fury Renegade DDR5", "64GB (2x32GB) DDR5-6000MHz", 350_000, 8, 1),
                (cat_id("RAM"), "BLS8G4D26BFSCK", "Crucial Ballistix Sport LT", "8GB DDR4-2666MHz (Single Stick)", 55_000, 30, 1),
                (cat_id("RAM"), "MD32GK2D4320016XRGB", "PNY XLR8 Gaming EPIC-X RGB", "32GB (2x16GB) DDR4-3200MHz", 135_000, 12, 1),

                # Motherboard
                (cat_id("Motherboard"), "MB-B460", "Intel B460 Motherboard", "Intel B460 Chipset, Budget/Mid-range", 350_000, 10, 1),
                (cat_id("Motherboard"), "ROG MAXIMUS Z790 EXTREME", "ASUS ROG Maximus Z790 Extreme", "Intel Z790 Chipset, EATX, High-End", 1_250_000, 3, 1),
                (cat_id("Motherboard"), "Z790 AORUS MASTER", "Gigabyte Z790 AORUS Master", "Intel Z790 Chipset, EATX, Enthusiast", 950_000, 5, 1),
                (cat_id("Motherboard"), "MAGB650TOMAHAWK", "MSI MAG B650 Tomahawk WiFi", "AMD B650 Chipset, ATX, Mid-Range", 420_000, 8, 1),
                (cat_id("Motherboard"), "MBB650ETAICHI", "ASRock B650E Taichi", "AMD B650E Chipset, EATX, Enthusiast", 880_000, 4, 1),
                (cat_id("Motherboard"), "TUFX670E-PLUS/W", "ASUS TUF Gaming X670E-Plus WiFi", "AMD X670E Chipset, ATX, High-Performance", 710_000, 6, 1),

                # GPU
                (cat_id("GPU"), "900-1G136-2530-000", "NVIDIA GeForce RTX 4090 FE", "24GB GDDR6X, Flagship Performance", 3_500_000, 2, 1),
                (cat_id("GPU"), "21322-01-20G", "Sapphire RX 7900 XTX Pulse", "24GB GDDR6, High-End AMD", 2_200_000, 4, 1),
                (cat_id("GPU"), "900-1G141-2534-000", "NVIDIA GeForce RTX 4070 SUPER FE", "12GB GDDR6X, 1440p Gaming", 1_100_000, 7, 1),
                (cat_id("GPU"), "GV-N406TGAMING OC-16GD", "Gigabyte RTX 4060 Ti Gaming OC", "16GB GDDR6, Mid-Range", 750_000, 10, 1),

                # Storage
                (cat_id("Storage"), "SSD240", "240GB SATA SSD", "Budget 2.5-inch SATA III SSD", 150_000, 20, 1),
                (cat_id("Storage"), "MZ-V9P1T0BW", "Samsung 990 Pro SSD", "1TB NVMe PCIe 4.0, M.2 2280", 220_000, 15, 1),
                (cat_id("Storage"), "CT2000P5PSSD8", "Crucial P5 Plus SSD", "2TB NVMe PCIe 4.0, M.2 2280", 380_000, 12, 1),
                (cat_id("Storage"), "WDS400T2XHE", "WD Black SN850X", "4TB NVMe PCIe 4.0 w/ Heatsink", 650_000, 6, 1),
                (cat_id("Storage"), "ST16000NE000", "Seagate IronWolf Pro HDD", "16TB SATA 7200 RPM, NAS Drive", 790_000, 4, 1),
                (cat_id("Storage"), "MZ-77E1T0B/AM", "Samsung 870 EVO SSD", "1TB SATA III 2.5-inch SSD", 170_000, 18, 1),

                # Peripherals
                (cat_id("Peripherals"), "910-006556", "Logitech MX Master 3S Mouse", "Wireless Ergonomic Mouse, Black", 110_000, 25, 1),
                (cat_id("Peripherals"), "RZ03-04681900-R3U1", "Razer BlackWidow V4 Pro", "Mechanical Gaming Keyboard, Yellow Switch", 190_000, 15, 1),
                (cat_id("Peripherals"), "61520", "SteelSeries Arctis Nova Pro Wireless", "Multi-System Gaming Headset", 250_000, 10, 1),
                (cat_id("Peripherals"), "U2723QE", "Dell UltraSharp U2723QE", "27-inch 4K UHD USB-C Hub Monitor", 850_000, 5, 1),
                (cat_id("Peripherals"), "960-001257", "Logitech C920S HD Pro Webcam", "1080p Full HD Webcam w/ Shutter", 45_000, 30, 1),
            ]
            exec_many(con, """
                INSERT OR IGNORE INTO products(category_id, sku, name, description, price_cents, stock_quantity, active)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, products)

            # Technicians
            exec_many(con, "INSERT OR IGNORE INTO technicians(name, active) VALUES (?, ?)",
                    [("Alex", 1), ("Blake", 1)])

            con.commit()
        except Exception as e:
            con.rollback()
            print(f"Error seeding data: {e}")
            raise

if __name__ == "__main__":
    init_schema()
    seed_data()
    with get_conn() as con:
        cats = con.execute("SELECT id, name FROM categories ORDER BY name").fetchall()
        prods = con.execute("SELECT sku, name, description, price_cents, stock_quantity FROM products ORDER BY sku").fetchall()
        techs = con.execute("SELECT name FROM technicians ORDER BY name").fetchall()
    print(f"DB ready at {DB_PATH.resolve()}")
    print("Categories:", [dict(r) for r in cats])
    print("Products sample:", [dict(r) for r in prods[:3]])  # Show first 3 products    
    print("Technicians:", [dict(r) for r in techs])
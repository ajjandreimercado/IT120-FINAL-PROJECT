-- Runs once, the first time the PostgreSQL container starts with an empty volume.
CREATE TABLE IF NOT EXISTS products (
    id            SERIAL PRIMARY KEY,
    name          VARCHAR(120) NOT NULL,
    sku           VARCHAR(40)  NOT NULL UNIQUE,
    category      VARCHAR(60)  NOT NULL DEFAULT '',
    price         NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (price >= 0),
    quantity      INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    reorder_level INTEGER NOT NULL DEFAULT 5 CHECK (reorder_level >= 0),
    created_at    TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS stock_transactions (
    id         SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    change     INTEGER NOT NULL,
    note       VARCHAR(200) NOT NULL DEFAULT '',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO products (name, sku, category, price, quantity, reorder_level) VALUES
    ('Wireless Mouse',        'ACC-001', 'Accessories',  450.00, 35, 10),
    ('Mechanical Keyboard',   'ACC-002', 'Accessories', 2499.00,  4,  5),
    ('27" IPS Monitor',       'DSP-001', 'Displays',    9800.00, 12,  3),
    ('USB-C Hub 7-in-1',      'ACC-003', 'Accessories', 1250.00,  2,  5),
    ('1TB NVMe SSD',          'STO-001', 'Storage',     3650.00, 20,  6),
    ('Cat6 Ethernet Cable 3m','NET-001', 'Networking',   120.00, 80, 20);

"""Repository Pattern: the only place that knows how products are stored.

Controllers (routes.py) depend on the abstract ProductRepository, never on SQL.
Swapping PostgreSQL for another store means writing one new class, nothing else.
"""
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

import psycopg2
import psycopg2.errors

FIELDS = ("name", "sku", "category", "price", "quantity", "reorder_level")


class ProductRepository(ABC):
    """Contract every storage backend must fulfil."""

    @abstractmethod
    def list_all(self, search=""): ...

    @abstractmethod
    def get(self, product_id): ...

    @abstractmethod
    def add(self, data): ...

    @abstractmethod
    def update(self, product_id, data): ...

    @abstractmethod
    def delete(self, product_id): ...

    @abstractmethod
    def adjust_stock(self, product_id, change, note=""):
        """Add (change > 0) or remove (change < 0) stock and log a transaction.
        Raises ValueError if stock would go below zero."""

    @abstractmethod
    def list_transactions(self, limit=50): ...


class PostgresProductRepository(ProductRepository):
    """Production backend: talks to the PostgreSQL container."""

    def __init__(self, get_connection):
        self._get_conn = get_connection  # callable, so each request gets its own connection

    def _query(self, sql, params=(), fetch="all"):
        conn = self._get_conn()
        with conn, conn.cursor() as cur:  # `with conn` commits, or rolls back on error
            cur.execute(sql, params)
            if fetch == "all":
                return cur.fetchall()
            if fetch == "one":
                return cur.fetchone()
            return None

    def list_all(self, search=""):
        like = f"%{search}%"
        return self._query(
            "SELECT * FROM products WHERE name ILIKE %s OR sku ILIKE %s OR category ILIKE %s ORDER BY name",
            (like, like, like),
        )

    def get(self, product_id):
        return self._query("SELECT * FROM products WHERE id = %s", (product_id,), "one")

    def add(self, data):
        try:
            row = self._query(
                "INSERT INTO products (name, sku, category, price, quantity, reorder_level) "
                "VALUES (%s, %s, %s, %s, %s, %s) RETURNING id",
                tuple(data[f] for f in FIELDS), "one",
            )
        except psycopg2.errors.UniqueViolation:
            raise ValueError(f"SKU '{data['sku']}' already exists")
        return row["id"]

    def update(self, product_id, data):
        try:
            self._query(
                "UPDATE products SET name=%s, sku=%s, category=%s, price=%s, quantity=%s, reorder_level=%s "
                "WHERE id=%s",
                tuple(data[f] for f in FIELDS) + (product_id,), None,
            )
        except psycopg2.errors.UniqueViolation:
            raise ValueError(f"SKU '{data['sku']}' already exists")

    def delete(self, product_id):
        self._query("DELETE FROM products WHERE id = %s", (product_id,), None)

    def adjust_stock(self, product_id, change, note=""):
        conn = self._get_conn()
        with conn, conn.cursor() as cur:  # one DB transaction: both statements or neither
            cur.execute(
                "UPDATE products SET quantity = quantity + %s WHERE id = %s AND quantity + %s >= 0 RETURNING id",
                (change, product_id, change),
            )
            if cur.fetchone() is None:
                raise ValueError("Not enough stock for this transaction")
            cur.execute(
                "INSERT INTO stock_transactions (product_id, change, note) VALUES (%s, %s, %s)",
                (product_id, change, note),
            )

    def list_transactions(self, limit=50):
        return self._query(
            "SELECT t.*, p.name, p.sku FROM stock_transactions t "
            "JOIN products p ON p.id = t.product_id ORDER BY t.created_at DESC LIMIT %s",
            (limit,),
        )


class InMemoryProductRepository(ProductRepository):
    """Test backend: same contract, plain Python dicts, no database needed."""

    def __init__(self):
        self._products, self._transactions, self._next_id = {}, [], 1

    def list_all(self, search=""):
        s = search.lower()
        rows = [p for p in self._products.values()
                if s in p["name"].lower() or s in p["sku"].lower() or s in p["category"].lower()]
        return sorted((dict(p) for p in rows), key=lambda p: p["name"])

    def get(self, product_id):
        p = self._products.get(product_id)
        return dict(p) if p else None

    def _check_sku(self, sku, exclude_id=None):
        if any(p["sku"] == sku and pid != exclude_id for pid, p in self._products.items()):
            raise ValueError(f"SKU '{sku}' already exists")

    def add(self, data):
        self._check_sku(data["sku"])
        pid, self._next_id = self._next_id, self._next_id + 1
        self._products[pid] = {"id": pid, **{f: data[f] for f in FIELDS}}
        return pid

    def update(self, product_id, data):
        self._check_sku(data["sku"], product_id)
        self._products[product_id].update({f: data[f] for f in FIELDS})

    def delete(self, product_id):
        self._products.pop(product_id, None)
        self._transactions = [t for t in self._transactions if t["product_id"] != product_id]

    def adjust_stock(self, product_id, change, note=""):
        p = self._products.get(product_id)
        if p is None or p["quantity"] + change < 0:
            raise ValueError("Not enough stock for this transaction")
        p["quantity"] += change
        self._transactions.append({"product_id": product_id, "change": change, "note": note,
                                   "created_at": datetime.now(), "name": p["name"], "sku": p["sku"]})

    def list_transactions(self, limit=50):
        return list(reversed(self._transactions))[:limit]


def parse_product_form(form):
    """Validate user input from the product form. Raises ValueError with a readable message."""
    data = {f: (form.get(f) or "").strip() for f in FIELDS}
    if not data["name"] or not data["sku"]:
        raise ValueError("Name and SKU are required")
    try:
        data["price"] = Decimal(data["price"] or "0")
        data["quantity"] = int(data["quantity"] or 0)
        data["reorder_level"] = int(data["reorder_level"] or 0)
    except Exception:
        raise ValueError("Price, quantity and reorder level must be numbers")
    if data["price"] < 0 or data["quantity"] < 0 or data["reorder_level"] < 0:
        raise ValueError("Numbers cannot be negative")
    return data

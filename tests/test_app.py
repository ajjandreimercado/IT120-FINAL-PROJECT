"""Runs against InMemoryProductRepository: no database needed.
This works only because routes depend on the repository interface (Repository Pattern).

Run:  python -m unittest discover -s tests -v
"""
import unittest

from app import create_app
from app.repositories import InMemoryProductRepository

PRODUCT = {"name": "Mouse", "sku": "M-1", "category": "Acc", "price": "100", "quantity": "5", "reorder_level": "2"}


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryProductRepository()
        self.client = create_app(self.repo).test_client()

    def test_create_list_edit_delete(self):
        self.client.post("/products/new", data=PRODUCT)
        self.assertIn(b"Mouse", self.client.get("/").data)
        self.client.post("/products/1/edit", data={**PRODUCT, "name": "Gaming Mouse"})
        self.assertEqual(self.repo.get(1)["name"], "Gaming Mouse")
        self.client.post("/products/1/delete")
        self.assertIsNone(self.repo.get(1))

    def test_duplicate_sku_rejected(self):
        self.client.post("/products/new", data=PRODUCT)
        r = self.client.post("/products/new", data=PRODUCT)
        self.assertIn(b"already exists", r.data)
        self.assertEqual(len(self.repo.list_all()), 1)

    def test_invalid_input_rejected(self):
        r = self.client.post("/products/new", data={**PRODUCT, "price": "abc"})
        self.assertIn(b"must be numbers", r.data)
        self.assertEqual(self.repo.list_all(), [])

    def test_stock_in_out_and_no_negative(self):
        self.client.post("/products/new", data=PRODUCT)
        self.client.post("/products/1/stock", data={"type": "in", "qty": "3"})
        self.client.post("/products/1/stock", data={"type": "out", "qty": "6"})
        self.assertEqual(self.repo.get(1)["quantity"], 2)
        r = self.client.post("/products/1/stock", data={"type": "out", "qty": "99"}, follow_redirects=True)
        self.assertIn(b"Not enough stock", r.data)
        self.assertEqual(self.repo.get(1)["quantity"], 2)
        self.assertEqual(len(self.repo.list_transactions()), 2)

    def test_health(self):
        self.assertEqual(self.client.get("/health").json["database"], "connected")


if __name__ == "__main__":
    unittest.main()

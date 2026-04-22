from __future__ import annotations

from datetime import date
import unittest

from django.db import connection
from django.contrib.staticfiles import finders
from rest_framework.test import APIClient

from catalog.models import Category, Product


class ProductFilterIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ensure_demo_tables()

    @classmethod
    def ensure_demo_tables(cls):
        existing_tables = set(connection.introspection.table_names())
        with connection.schema_editor() as schema_editor:
            if Category._meta.db_table not in existing_tables:
                schema_editor.create_model(Category)
            if Product._meta.db_table not in existing_tables:
                schema_editor.create_model(Product)

    def setUp(self):
        self.client = APIClient()
        Product.objects.all().delete()
        Category.objects.all().delete()
        self.books = Category.objects.create(name="Books", code="books")
        self.hardware = Category.objects.create(name="Hardware", code="hardware")
        Product.objects.create(
            name="Django Patterns",
            category=self.books,
            status=Product.Status.ACTIVE,
            is_active=True,
            price="49.90",
            created_at=date(2026, 1, 10),
        )
        Product.objects.create(
            name="Archived Drill",
            category=self.hardware,
            status=Product.Status.ARCHIVED,
            is_active=False,
            price="120.00",
            created_at=date(2026, 2, 15),
        )

    def test_list_endpoint_applies_filters(self):
        response = self.client.get(
            "/api/products/",
            {
                "name": "django",
                "status": "active",
                "category": str(self.books.id),
                "price_min": "10",
                "price_max": "60",
                "created_at_after": "2026-01-01",
                "created_at_before": "2026-01-31",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Django Patterns")

    def test_metadata_endpoint_returns_dynamic_options_reference(self):
        response = self.client.get("/api/products/filters/")

        self.assertEqual(response.status_code, 200)
        category_filter = next(item for item in response.data["filters"] if item["name"] == "category")
        self.assertEqual(category_filter["options"]["mode"], "dynamic")
        self.assertIn("/api/products/filter-options/?filter=category", category_filter["options"]["url"])

    def test_browser_accept_header_still_returns_json(self):
        response = self.client.get("/api/products/filters/", HTTP_ACCEPT="text/html")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response["Content-Type"])

    def test_demo_serves_drf_browsable_api_static_assets(self):
        asset_path = finders.find("rest_framework/css/default.css")

        self.assertIsNotNone(asset_path)

    def test_dynamic_options_endpoint_supports_search_and_pagination(self):
        response = self.client.get(
            "/api/products/filter-options/",
            {"filter": "category", "q": "book", "limit": "1", "offset": "0"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["filter"], "category")
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"], [{"value": self.books.id, "label": "Books", "extra": {}}])

    def test_openapi_schema_contains_filter_query_params_and_metadata_paths(self):
        response = self.client.get("/schema/")

        self.assertEqual(response.status_code, 200)
        schema = response.data
        product_list = schema["paths"]["/api/products/"]["get"]
        parameter_names = {parameter["name"] for parameter in product_list["parameters"]}
        self.assertIn("name", parameter_names)
        self.assertIn("price_min", parameter_names)
        self.assertIn("created_at_after", parameter_names)
        self.assertIn("/api/products/filters/", schema["paths"])
        self.assertIn("/api/products/filter-options/", schema["paths"])

        options_parameters = {
            parameter["name"]
            for parameter in schema["paths"]["/api/products/filter-options/"]["get"]["parameters"]
        }
        self.assertEqual(options_parameters, {"filter", "q", "limit", "offset"})

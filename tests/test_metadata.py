from __future__ import annotations

from django.test import SimpleTestCase

from catalog.filters import ProductFilterSet


class MetadataSchemaTests(SimpleTestCase):
    def test_metadata_schema_is_frontend_agnostic(self):
        schema = ProductFilterSet.metadata_schema(options_url="/api/products/filter-options/")

        self.assertEqual(schema["schema_version"], "1.0")
        self.assertIn("filters", schema)

        name_filter = self.filter_by_name(schema, "name")
        self.assertEqual(name_filter["type"], "text")
        self.assertEqual(name_filter["operators"][0]["lookup_expr"], "icontains")
        self.assertNotIn("component", name_filter)

        status_filter = self.filter_by_name(schema, "status")
        self.assertEqual(status_filter["type"], "select")
        self.assertEqual(status_filter["options"]["mode"], "static")
        self.assertEqual(
            status_filter["options"]["choices"],
            [
                {"value": "draft", "label": "Draft", "extra": {}},
                {"value": "active", "label": "Active", "extra": {}},
                {"value": "archived", "label": "Archived", "extra": {}},
            ],
        )

        category_filter = self.filter_by_name(schema, "category")
        self.assertEqual(category_filter["type"], "multiselect")
        self.assertTrue(category_filter["multiple"])
        self.assertEqual(category_filter["options"]["mode"], "dynamic")
        self.assertEqual(
            category_filter["options"]["url"],
            "/api/products/filter-options/?filter=category",
        )

    def test_filter_query_parameters_include_range_suffixes(self):
        parameters = ProductFilterSet.get_filter_query_parameters()
        names = [parameter["name"] for parameter in parameters]

        self.assertIn("name", names)
        self.assertIn("category", names)
        self.assertIn("price_min", names)
        self.assertIn("price_max", names)
        self.assertIn("created_at_after", names)
        self.assertIn("created_at_before", names)

    def filter_by_name(self, schema, name):
        return next(filter_schema for filter_schema in schema["filters"] if filter_schema["name"] == name)

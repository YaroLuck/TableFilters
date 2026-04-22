# django-tablefilters

Reusable Django 5+ / DRF library for backend-driven filter metadata, built on top of `django-filter`.

The backend remains the source of truth for:

- queryset filtering;
- frontend-agnostic filter metadata;
- Swagger/OpenAPI query parameters;
- static and dynamic options for choice-like filters.

## Installation

```bash
pip install django-tablefilters
```

```python
INSTALLED_APPS = [
    "rest_framework",
    "django_filters",
    "drf_spectacular",
    "tablefilters",
]

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_FILTER_BACKENDS": ["tablefilters.rest_framework.TableFilterBackend"],
}
```

## Public API

```python
from tablefilters import (
    BooleanFilter,
    DateRangeFilter,
    FilterSet,
    MultiSelectFilter,
    NumberRangeFilter,
    QuerySetOptionsProvider,
    SelectFilter,
    TextFilter,
)


class ProductFilterSet(FilterSet):
    name = TextFilter(label="Name", field_name="name")
    status = SelectFilter(
        label="Status",
        field_name="status",
        choices=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("archived", "Archived"),
        ],
    )
    category = MultiSelectFilter(
        label="Category",
        field_name="category_id",
        options_provider=QuerySetOptionsProvider(
            lambda: Category.objects.all(),
            value_field="id",
            label_field="name",
            search_fields=["name", "code"],
        ),
    )
    is_active = BooleanFilter(label="Active", field_name="is_active")
    price = NumberRangeFilter(label="Price", field_name="price")
    created_at = DateRangeFilter(label="Created at", field_name="created_at")

    class Meta:
        model = Product
        fields = []
```

Use it as a normal django-filter FilterSet:

```python
from rest_framework.viewsets import ReadOnlyModelViewSet
from tablefilters import TableFilterBackend


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [TableFilterBackend]
    filterset_class = ProductFilterSet
```

## Metadata endpoint

```python
from django.urls import path
from tablefilters import FilterMetadataAPIView, FilterOptionsAPIView


urlpatterns = [
    path(
        "products/filters/",
        FilterMetadataAPIView.as_view(
            filterset_class=ProductFilterSet,
            options_url_name="product-filter-options",
        ),
        name="product-filter-metadata",
    ),
    path(
        "products/filter-options/",
        FilterOptionsAPIView.as_view(filterset_class=ProductFilterSet),
        name="product-filter-options",
    ),
]
```

Metadata response:

```json
{
  "schema_version": "1.0",
  "filters": [
    {
      "name": "name",
      "label": "Name",
      "type": "text",
      "required": false,
      "multiple": false,
      "nullable": false,
      "help_text": "",
      "field_name": "name",
      "operators": [
        {
          "operator": "icontains",
          "lookup_expr": "icontains",
          "param": "name",
          "label": "Contains"
        }
      ],
      "options": null,
      "dependencies": [],
      "extensions": {}
    },
    {
      "name": "category",
      "label": "Category",
      "type": "multiselect",
      "required": false,
      "multiple": true,
      "nullable": false,
      "help_text": "",
      "field_name": "category_id",
      "operators": [
        {
          "operator": "in",
          "lookup_expr": "in",
          "param": "category",
          "label": "In"
        }
      ],
      "options": {
        "mode": "dynamic",
        "filter": "category",
        "supports_search": true,
        "supports_pagination": true,
        "url": "http://localhost:8000/api/products/filter-options/?filter=category"
      },
      "dependencies": [],
      "extensions": {}
    }
  ],
  "extensions": {
    "supports": {
      "filter_dependencies": false,
      "ordering": false,
      "search": false
    }
  }
}
```

The contract is intentionally frontend-agnostic. `type` describes semantic behavior, not a concrete UI component.

## Dynamic options endpoint

Request:

```text
GET /api/products/filter-options/?filter=category&q=book&limit=20&offset=0
```

Response:

```json
{
  "filter": "category",
  "query": "book",
  "limit": 20,
  "offset": 0,
  "count": 1,
  "next_offset": null,
  "previous_offset": null,
  "results": [
    {"value": 1, "label": "Books", "extra": {}}
  ]
}
```

Custom options providers implement `get_options(...)` and return `OptionsPage`.

## Query params

Examples:

```text
?name=django
?status=active
?category=1,2,3
?is_active=true
?price_min=10&price_max=100
?created_at_after=2026-01-01&created_at_before=2026-01-31
```

## Swagger/OpenAPI

`TableFilterBackend` exposes filter query parameters through DRF schema hooks. When `drf_spectacular` is installed and `tablefilters` is in `INSTALLED_APPS`, the package registers a `OpenApiFilterExtension` for the backend.

The metadata and dynamic options endpoints are annotated with `extend_schema`, so they also appear in Swagger UI.

## Demo project

The repository contains a Django demo project in `demo/` and a React frontend in `demo-frontend/`.

```bash
cd demo
python manage.py migrate --run-syncdb
python manage.py seed_demo
python manage.py runserver
```

Useful URLs:

- `/api/products/`
- `/api/products/filters/`
- `/api/products/filter-options/?filter=category`
- `/swagger/`

Frontend:

```bash
cd demo-frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173/`.

GitHub Pages demo deployment is configured in `.github/workflows/pages.yml`. It builds the React demo in static mock mode because GitHub Pages cannot run Django:

```text
https://yaroluck.github.io/TableFilters/
```

## Tests

```bash
python -m unittest discover
```

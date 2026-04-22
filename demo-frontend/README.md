# TableFilters Demo Frontend

React + Vite demo for backend-driven filters.

The frontend does not know product filters ahead of time. It loads filter metadata from the Django demo backend and renders controls from the returned contract.

## Run

Start the backend:

```bash
cd ../demo
python manage.py migrate --run-syncdb
python manage.py seed_demo
python manage.py runserver
```

Start the frontend:

```bash
cd ../demo-frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173/
```

Vite proxies `/api/*` to `http://127.0.0.1:8000`. To use another backend:

```bash
VITE_API_PROXY_TARGET=http://127.0.0.1:9000 npm run dev
```

## Structure

```text
src/api/          HTTP client and backend calls
src/hooks/        filter state, URL sync, dynamic options loading
src/components/   renderer, fields, results, applied filters
src/types/        metadata and product contracts
```

## Metadata Example

The app requests:

```text
GET /api/products/filters/
```

Example filter metadata:

```json
{
  "name": "category",
  "label": "Category",
  "type": "multiselect",
  "required": false,
  "multiple": true,
  "nullable": false,
  "help_text": "One or more category ids.",
  "field_name": "category_id",
  "operators": [
    {"operator": "in", "lookup_expr": "in", "param": "category", "label": "In"}
  ],
  "options": {
    "mode": "dynamic",
    "filter": "category",
    "supports_search": true,
    "supports_pagination": true,
    "url": "http://127.0.0.1:8000/api/products/filter-options/?filter=category"
  },
  "dependencies": [],
  "extensions": {}
}
```

## Query Example

When filters are applied, query params are built from metadata operators:

```text
GET /api/products/?name=django&status=active&category=1,2&price_min=10&price_max=100
```

## Dynamic Options

For dynamic choice-like filters:

```text
GET /api/products/filter-options/?filter=category&q=book&limit=20&offset=0
```

The demo supports debounced search and a simple Load more button.

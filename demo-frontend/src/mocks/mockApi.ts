import type {
  DynamicOptionsResponse,
  FilterChoice,
  FilterSchema,
} from "../types/filters";
import type { Product } from "../types/products";

const categories: FilterChoice[] = [
  { value: 1, label: "Books", extra: { code: "books" } },
  { value: 2, label: "Hardware", extra: { code: "hardware" } },
  { value: 3, label: "Software", extra: { code: "software" } },
  { value: 4, label: "Training", extra: { code: "training" } },
];

const products: Product[] = [
  {
    id: 1,
    name: "Django Patterns",
    category: { id: 1, name: "Books", code: "books" },
    status: "active",
    is_active: true,
    price: "49.90",
    created_at: "2026-01-10",
  },
  {
    id: 2,
    name: "REST API Handbook",
    category: { id: 1, name: "Books", code: "books" },
    status: "draft",
    is_active: true,
    price: "29.00",
    created_at: "2026-01-20",
  },
  {
    id: 3,
    name: "Archived Drill",
    category: { id: 2, name: "Hardware", code: "hardware" },
    status: "archived",
    is_active: false,
    price: "120.00",
    created_at: "2026-02-15",
  },
  {
    id: 4,
    name: "Filter Builder License",
    category: { id: 3, name: "Software", code: "software" },
    status: "active",
    is_active: true,
    price: "199.00",
    created_at: "2026-03-05",
  },
  {
    id: 5,
    name: "Backend Driven UI Workshop",
    category: { id: 4, name: "Training", code: "training" },
    status: "active",
    is_active: true,
    price: "349.00",
    created_at: "2026-04-02",
  },
];

export const mockFilterSchema: FilterSchema = {
  schema_version: "1.0",
  filters: [
    {
      name: "name",
      label: "Name",
      type: "text",
      required: false,
      multiple: false,
      nullable: false,
      help_text: "Case-insensitive match by product name.",
      field_name: "name",
      operators: [{ operator: "icontains", lookup_expr: "icontains", param: "name", label: "Contains" }],
      options: null,
      dependencies: [],
      extensions: {},
    },
    {
      name: "status",
      label: "Status",
      type: "select",
      required: false,
      multiple: false,
      nullable: false,
      help_text: "",
      field_name: "status",
      operators: [{ operator: "exact", lookup_expr: "exact", param: "status", label: "Equals" }],
      options: {
        mode: "static",
        choices: [
          { value: "draft", label: "Draft", extra: {} },
          { value: "active", label: "Active", extra: {} },
          { value: "archived", label: "Archived", extra: {} },
        ],
      },
      dependencies: [],
      extensions: {},
    },
    {
      name: "category",
      label: "Category",
      type: "multiselect",
      required: false,
      multiple: true,
      nullable: false,
      help_text: "One or more category ids.",
      field_name: "category_id",
      operators: [{ operator: "in", lookup_expr: "in", param: "category", label: "In" }],
      options: {
        mode: "dynamic",
        filter: "category",
        supports_search: true,
        supports_pagination: true,
        url: "/api/products/filter-options/?filter=category",
      },
      dependencies: [],
      extensions: {},
    },
    {
      name: "is_active",
      label: "Active",
      type: "boolean",
      required: false,
      multiple: false,
      nullable: false,
      help_text: "",
      field_name: "is_active",
      operators: [{ operator: "exact", lookup_expr: "exact", param: "is_active", label: "Equals" }],
      options: null,
      dependencies: [],
      extensions: {},
    },
    {
      name: "price",
      label: "Price",
      type: "number_range",
      required: false,
      multiple: false,
      nullable: false,
      help_text: "",
      field_name: "price",
      operators: [
        { operator: "gte", lookup_expr: "gte", param: "price_min", label: "Greater than or equal" },
        { operator: "lte", lookup_expr: "lte", param: "price_max", label: "Less than or equal" },
      ],
      options: null,
      dependencies: [],
      extensions: {},
    },
    {
      name: "created_at",
      label: "Created at",
      type: "date_range",
      required: false,
      multiple: false,
      nullable: false,
      help_text: "",
      field_name: "created_at",
      operators: [
        { operator: "gte", lookup_expr: "gte", param: "created_at_after", label: "Greater than or equal" },
        { operator: "lte", lookup_expr: "lte", param: "created_at_before", label: "Less than or equal" },
      ],
      options: null,
      dependencies: [],
      extensions: {},
    },
  ],
  extensions: {
    supports: {
      filter_dependencies: false,
      ordering: false,
      search: false,
    },
  },
};

export async function fetchMockFilterSchema(): Promise<FilterSchema> {
  return delay(mockFilterSchema);
}

export async function fetchMockProducts(queryString = ""): Promise<Product[]> {
  const params = new URLSearchParams(queryString);
  let result = [...products];

  const name = params.get("name");
  if (name) {
    result = result.filter((product) => product.name.toLowerCase().includes(name.toLowerCase()));
  }

  const status = params.get("status");
  if (status) {
    result = result.filter((product) => product.status === status);
  }

  const category = params.get("category");
  if (category) {
    const ids = new Set(category.split(",").map(Number));
    result = result.filter((product) => ids.has(product.category.id));
  }

  const isActive = params.get("is_active");
  if (isActive) {
    result = result.filter((product) => product.is_active === (isActive === "true"));
  }

  const priceMin = numberParam(params, "price_min");
  if (priceMin !== null) {
    result = result.filter((product) => Number(product.price) >= priceMin);
  }

  const priceMax = numberParam(params, "price_max");
  if (priceMax !== null) {
    result = result.filter((product) => Number(product.price) <= priceMax);
  }

  const createdAfter = params.get("created_at_after");
  if (createdAfter) {
    result = result.filter((product) => product.created_at >= createdAfter);
  }

  const createdBefore = params.get("created_at_before");
  if (createdBefore) {
    result = result.filter((product) => product.created_at <= createdBefore);
  }

  return delay(result);
}

export async function fetchMockDynamicOptions(query: {
  filter: string;
  q?: string;
  limit?: number;
  offset?: number;
}): Promise<DynamicOptionsResponse> {
  if (query.filter !== "category") {
    return delay({
      filter: query.filter,
      query: query.q || "",
      limit: query.limit || 20,
      offset: query.offset || 0,
      count: 0,
      next_offset: null,
      previous_offset: null,
      results: [],
    });
  }

  const search = (query.q || "").toLowerCase();
  const limit = query.limit || 20;
  const offset = query.offset || 0;
  const filtered = categories.filter((option) => option.label.toLowerCase().includes(search));
  const nextOffset = offset + limit < filtered.length ? offset + limit : null;
  const previousOffset = offset > 0 ? Math.max(offset - limit, 0) : null;

  return delay({
    filter: query.filter,
    query: query.q || "",
    limit,
    offset,
    count: filtered.length,
    next_offset: nextOffset,
    previous_offset: previousOffset,
    results: filtered.slice(offset, offset + limit),
  });
}

function numberParam(params: URLSearchParams, name: string): number | null {
  const value = params.get(name);
  if (!value) {
    return null;
  }
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function delay<T>(value: T): Promise<T> {
  return new Promise((resolve) => {
    window.setTimeout(() => resolve(value), 180);
  });
}

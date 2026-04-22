import { requestJson } from "./client";
import type { DynamicOptionsResponse, FilterSchema } from "../types/filters";
import type { Product } from "../types/products";

export const FILTER_SCHEMA_URL = "/api/products/filters/";
export const PRODUCTS_URL = "/api/products/";

export interface OptionsQuery {
  filter: string;
  q?: string;
  limit?: number;
  offset?: number;
}

export async function fetchFilterSchema(): Promise<FilterSchema> {
  return requestJson<FilterSchema>(FILTER_SCHEMA_URL);
}

export async function fetchProducts(queryString = ""): Promise<Product[]> {
  const url = queryString ? `${PRODUCTS_URL}?${queryString}` : PRODUCTS_URL;
  return requestJson<Product[]>(url);
}

export async function fetchDynamicOptions(
  url: string,
  query: OptionsQuery,
): Promise<DynamicOptionsResponse> {
  const baseUrl = normalizeLocalUrl(url);
  const [path, existingQuery = ""] = baseUrl.split("?");
  const params = new URLSearchParams(existingQuery);
  params.set("filter", query.filter);
  if (query.q) {
    params.set("q", query.q);
  } else {
    params.delete("q");
  }
  if (query.limit !== undefined) {
    params.set("limit", String(query.limit));
  }
  if (query.offset !== undefined) {
    params.set("offset", String(query.offset));
  }

  return requestJson<DynamicOptionsResponse>(`${path}?${params.toString()}`);
}

function normalizeLocalUrl(url: string): string {
  if (url.startsWith(window.location.origin)) {
    return url.slice(window.location.origin.length);
  }

  try {
    const parsed = new URL(url);
    return `${parsed.pathname}${parsed.search}`;
  } catch {
    return url;
  }
}

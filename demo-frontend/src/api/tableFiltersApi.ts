import { requestJson } from "./client";
import {
  fetchMockDynamicOptions,
  fetchMockFilterSchema,
  fetchMockProducts,
} from "../mocks/mockApi";
import type { DynamicOptionsResponse, FilterSchema } from "../types/filters";
import type { Product } from "../types/products";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";
const USE_MOCKS = import.meta.env.VITE_USE_MOCKS === "true";

export const FILTER_SCHEMA_URL = "/api/products/filters/";
export const PRODUCTS_URL = "/api/products/";

export interface OptionsQuery {
  filter: string;
  q?: string;
  limit?: number;
  offset?: number;
}

export async function fetchFilterSchema(): Promise<FilterSchema> {
  if (USE_MOCKS) {
    return fetchMockFilterSchema();
  }
  return requestJson<FilterSchema>(apiUrl(FILTER_SCHEMA_URL));
}

export async function fetchProducts(queryString = ""): Promise<Product[]> {
  const url = queryString ? `${PRODUCTS_URL}?${queryString}` : PRODUCTS_URL;
  if (USE_MOCKS) {
    return fetchMockProducts(queryString);
  }
  return requestJson<Product[]>(apiUrl(url));
}

export async function fetchDynamicOptions(
  url: string,
  query: OptionsQuery,
): Promise<DynamicOptionsResponse> {
  if (USE_MOCKS) {
    return fetchMockDynamicOptions(query);
  }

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
    return apiUrl(url);
  }
}

function apiUrl(path: string): string {
  if (!API_BASE_URL) {
    return path;
  }

  if (/^https?:\/\//.test(path)) {
    return path;
  }

  return `${API_BASE_URL.replace(/\/$/, "")}/${path.replace(/^\//, "")}`;
}

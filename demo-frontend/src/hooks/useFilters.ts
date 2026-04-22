import { useCallback, useEffect, useMemo, useState } from "react";

import { fetchFilterSchema, fetchProducts } from "../api/tableFiltersApi";
import type {
  FilterMetadata,
  FilterSchema,
  FilterValue,
  FilterValues,
  MultiFilterValue,
  RangeFilterValue,
} from "../types/filters";
import type { Product } from "../types/products";

interface UseFiltersState {
  schema: FilterSchema | null;
  values: FilterValues;
  products: Product[];
  appliedQuery: string;
  loadingSchema: boolean;
  loadingProducts: boolean;
  error: string | null;
  setFilterValue: (name: string, value: FilterValue) => void;
  applyFilters: () => Promise<void>;
  resetFilters: () => Promise<void>;
}

export function useFilters(autoApply = false): UseFiltersState {
  const [schema, setSchema] = useState<FilterSchema | null>(null);
  const [values, setValues] = useState<FilterValues>({});
  const [products, setProducts] = useState<Product[]>([]);
  const [appliedQuery, setAppliedQuery] = useState("");
  const [loadingSchema, setLoadingSchema] = useState(true);
  const [loadingProducts, setLoadingProducts] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function loadInitialData() {
      setLoadingSchema(true);
      setError(null);
      try {
        const loadedSchema = await fetchFilterSchema();
        if (cancelled) {
          return;
        }
        const initialValues = valuesFromUrl(loadedSchema.filters);
        const initialQuery = buildQueryString(loadedSchema.filters, initialValues);
        setSchema(loadedSchema);
        setValues(initialValues);
        setAppliedQuery(initialQuery);
        await loadProducts(initialQuery);
      } catch (cause) {
        if (!cancelled) {
          setError(errorMessage(cause));
        }
      } finally {
        if (!cancelled) {
          setLoadingSchema(false);
        }
      }
    }

    loadInitialData();
    return () => {
      cancelled = true;
    };
  }, []);

  const setFilterValue = useCallback((name: string, value: FilterValue) => {
    setValues((previous) => ({
      ...previous,
      [name]: value,
    }));
  }, []);

  const applyFilters = useCallback(async () => {
    if (!schema) {
      return;
    }
    const queryString = buildQueryString(schema.filters, values);
    syncUrl(queryString);
    setAppliedQuery(queryString);
    await loadProducts(queryString);
  }, [schema, values]);

  const resetFilters = useCallback(async () => {
    const emptyValues: FilterValues = {};
    setValues(emptyValues);
    syncUrl("");
    setAppliedQuery("");
    await loadProducts("");
  }, []);

  useEffect(() => {
    if (!autoApply || !schema) {
      return;
    }
    const timeout = window.setTimeout(() => {
      void applyFilters();
    }, 250);
    return () => window.clearTimeout(timeout);
  }, [autoApply, applyFilters, schema, values]);

  const loadProducts = useCallback(async (queryString: string) => {
    setLoadingProducts(true);
    setError(null);
    try {
      setProducts(await fetchProducts(queryString));
    } catch (cause) {
      setError(errorMessage(cause));
    } finally {
      setLoadingProducts(false);
    }
  }, []);

  return useMemo(
    () => ({
      schema,
      values,
      products,
      appliedQuery,
      loadingSchema,
      loadingProducts,
      error,
      setFilterValue,
      applyFilters,
      resetFilters,
    }),
    [
      schema,
      values,
      products,
      appliedQuery,
      loadingSchema,
      loadingProducts,
      error,
      setFilterValue,
      applyFilters,
      resetFilters,
    ],
  );
}

export function buildQueryString(filters: FilterMetadata[], values: FilterValues): string {
  const params = new URLSearchParams();

  for (const filter of filters) {
    const value = values[filter.name];
    if (isEmptyValue(value)) {
      continue;
    }

    if (filter.type === "number_range" || filter.type === "date_range") {
      appendRangeValue(params, filter, value as RangeFilterValue);
      continue;
    }

    const param = filter.operators[0]?.param || filter.name;
    if (Array.isArray(value)) {
      if (value.length > 0) {
        params.set(param, value.map(String).join(","));
      }
      continue;
    }

    params.set(param, String(value));
  }

  return params.toString();
}

function appendRangeValue(params: URLSearchParams, filter: FilterMetadata, value: RangeFilterValue) {
  const [minOperator, maxOperator] = filter.operators;
  if (value.min) {
    params.set(minOperator?.param || `${filter.name}_min`, value.min);
  }
  if (value.max) {
    params.set(maxOperator?.param || `${filter.name}_max`, value.max);
  }
}

function valuesFromUrl(filters: FilterMetadata[]): FilterValues {
  const params = new URLSearchParams(window.location.search);
  const values: FilterValues = {};

  for (const filter of filters) {
    if (filter.type === "number_range" || filter.type === "date_range") {
      const [minOperator, maxOperator] = filter.operators;
      const min = params.get(minOperator?.param || `${filter.name}_min`) || undefined;
      const max = params.get(maxOperator?.param || `${filter.name}_max`) || undefined;
      if (min || max) {
        values[filter.name] = { min, max };
      }
      continue;
    }

    const param = filter.operators[0]?.param || filter.name;
    const rawValue = params.get(param);
    if (!rawValue) {
      continue;
    }
    if (filter.multiple) {
      values[filter.name] = rawValue.split(",").filter(Boolean) as MultiFilterValue;
    } else if (filter.type === "boolean") {
      values[filter.name] = rawValue === "true";
    } else {
      values[filter.name] = rawValue;
    }
  }

  return values;
}

function syncUrl(queryString: string) {
  const nextUrl = queryString ? `${window.location.pathname}?${queryString}` : window.location.pathname;
  window.history.replaceState(null, "", nextUrl);
}

function isEmptyValue(value: FilterValue): boolean {
  if (value === undefined || value === "") {
    return true;
  }
  if (Array.isArray(value)) {
    return value.length === 0;
  }
  if (typeof value === "object") {
    return !value.min && !value.max;
  }
  return false;
}

function errorMessage(cause: unknown): string {
  if (cause instanceof Error) {
    return cause.message;
  }
  return "Unexpected error";
}

import { useEffect, useMemo, useState } from "react";

import { fetchDynamicOptions } from "../api/tableFiltersApi";
import type { DynamicOptionsMetadata, FilterChoice } from "../types/filters";
import { useDebouncedValue } from "../utils/debounce";

interface UseDynamicOptionsState {
  options: FilterChoice[];
  search: string;
  loading: boolean;
  error: string | null;
  hasMore: boolean;
  setSearch: (value: string) => void;
  loadMore: () => void;
}

const PAGE_SIZE = 20;

export function useDynamicOptions(metadata: DynamicOptionsMetadata): UseDynamicOptionsState {
  const [options, setOptions] = useState<FilterChoice[]>([]);
  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [nextOffset, setNextOffset] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const debouncedSearch = useDebouncedValue(search, 300);

  useEffect(() => {
    setOffset(0);
  }, [debouncedSearch, metadata.filter]);

  useEffect(() => {
    let cancelled = false;

    async function loadOptions() {
      if (!metadata.url) {
        setError("Dynamic options endpoint is missing in filter metadata.");
        return;
      }

      setLoading(true);
      setError(null);
      try {
        const response = await fetchDynamicOptions(metadata.url, {
          filter: metadata.filter,
          q: debouncedSearch,
          limit: PAGE_SIZE,
          offset,
        });
        if (cancelled) {
          return;
        }
        setNextOffset(response.next_offset);
        setOptions((previous) => (offset === 0 ? response.results : mergeOptions(previous, response.results)));
      } catch (cause) {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : "Failed to load options.");
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadOptions();
    return () => {
      cancelled = true;
    };
  }, [metadata.filter, metadata.url, debouncedSearch, offset]);

  return useMemo(
    () => ({
      options,
      search,
      loading,
      error,
      hasMore: nextOffset !== null,
      setSearch,
      loadMore: () => {
        if (nextOffset !== null) {
          setOffset(nextOffset);
        }
      },
    }),
    [options, search, loading, error, nextOffset],
  );
}

function mergeOptions(current: FilterChoice[], incoming: FilterChoice[]): FilterChoice[] {
  const seen = new Set(current.map((option) => String(option.value)));
  return [
    ...current,
    ...incoming.filter((option) => {
      const key = String(option.value);
      if (seen.has(key)) {
        return false;
      }
      seen.add(key);
      return true;
    }),
  ];
}

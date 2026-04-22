import { useMemo } from "react";

import { useDynamicOptions } from "../hooks/useDynamicOptions";
import type { DynamicOptionsMetadata, FilterValue, MultiFilterValue } from "../types/filters";

interface DynamicOptionsSelectProps {
  metadata: DynamicOptionsMetadata;
  multiple: boolean;
  value: FilterValue;
  disabled: boolean;
  onChange: (value: FilterValue) => void;
}

export function DynamicOptionsSelect({
  metadata,
  multiple,
  value,
  disabled,
  onChange,
}: DynamicOptionsSelectProps) {
  const { options, search, loading, error, hasMore, setSearch, loadMore } = useDynamicOptions(metadata);
  const selectedSet = useMemo(
    () => new Set(((Array.isArray(value) ? value : []) as MultiFilterValue).map(String)),
    [value],
  );

  return (
    <div className="dynamic-options">
      {metadata.supports_search ? (
        <input
          type="search"
          value={search}
          disabled={disabled}
          placeholder="Search options"
          onChange={(event) => setSearch(event.target.value)}
        />
      ) : null}

      {multiple ? (
        <select
          multiple
          value={[...selectedSet]}
          disabled={disabled}
          onChange={(event) => onChange(Array.from(event.currentTarget.selectedOptions).map((option) => option.value))}
        >
          {options.map((option) => (
            <option key={String(option.value)} value={String(option.value)}>
              {option.label}
            </option>
          ))}
        </select>
      ) : (
        <select
          value={value === undefined ? "" : String(value)}
          disabled={disabled}
          onChange={(event) => onChange(event.target.value || undefined)}
        >
          <option value="">Any</option>
          {options.map((option) => (
            <option key={String(option.value)} value={String(option.value)}>
              {option.label}
            </option>
          ))}
        </select>
      )}

      <div className="options-footer">
        {loading ? <span>Loading options...</span> : null}
        {error ? <span className="inline-error">{error}</span> : null}
        {hasMore ? (
          <button type="button" className="link-button" disabled={disabled || loading} onClick={loadMore}>
            Load more
          </button>
        ) : null}
      </div>
    </div>
  );
}

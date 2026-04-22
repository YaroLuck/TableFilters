import type { FilterMetadata, FilterValues, RangeFilterValue } from "../types/filters";

interface AppliedFiltersProps {
  filters: FilterMetadata[];
  values: FilterValues;
  queryString: string;
}

export function AppliedFilters({ filters, values, queryString }: AppliedFiltersProps) {
  const applied = filters
    .map((filter) => ({ filter, value: values[filter.name] }))
    .filter(({ value }) => value !== undefined && value !== "" && (!Array.isArray(value) || value.length > 0));

  return (
    <div className="applied-panel">
      <div>
        <span className="section-kicker">Applied query</span>
        <code>{queryString || "No query params"}</code>
      </div>

      {applied.length > 0 ? (
        <div className="chips">
          {applied.map(({ filter, value }) => (
            <span className="chip" key={filter.name}>
              {filter.label}: {formatValue(value)}
            </span>
          ))}
        </div>
      ) : (
        <p className="muted">No filters applied.</p>
      )}
    </div>
  );
}

function formatValue(value: unknown): string {
  if (Array.isArray(value)) {
    return value.join(", ");
  }
  if (typeof value === "object" && value !== null) {
    const range = value as RangeFilterValue;
    return `${range.min || "any"} to ${range.max || "any"}`;
  }
  return String(value);
}

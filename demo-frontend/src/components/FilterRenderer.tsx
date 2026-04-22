import type { FilterMetadata, FilterValue, FilterValues } from "../types/filters";
import { FilterField } from "./FilterField";

interface FilterRendererProps {
  filters: FilterMetadata[];
  values: FilterValues;
  disabled?: boolean;
  onChange: (name: string, value: FilterValue) => void;
}

export function FilterRenderer({ filters, values, disabled = false, onChange }: FilterRendererProps) {
  return (
    <div className="filters-grid" aria-busy={disabled}>
      {filters.map((filter) => (
        <FilterField
          key={filter.name}
          filter={filter}
          value={values[filter.name]}
          disabled={disabled}
          onChange={(value) => onChange(filter.name, value)}
        />
      ))}
    </div>
  );
}

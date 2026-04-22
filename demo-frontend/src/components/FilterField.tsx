import type {
  DynamicOptionsMetadata,
  FilterChoice,
  FilterMetadata,
  FilterValue,
  MultiFilterValue,
  RangeFilterValue,
} from "../types/filters";
import { DynamicOptionsSelect } from "./DynamicOptionsSelect";

interface FilterFieldProps {
  filter: FilterMetadata;
  value: FilterValue;
  disabled: boolean;
  onChange: (value: FilterValue) => void;
}

export function FilterField({ filter, value, disabled, onChange }: FilterFieldProps) {
  return (
    <label className="filter-field">
      <span className="filter-label">
        {filter.label}
        {filter.required ? <span className="required-mark">*</span> : null}
      </span>
      {renderInput(filter, value, disabled, onChange)}
      {filter.help_text ? <span className="help-text">{filter.help_text}</span> : null}
    </label>
  );
}

function renderInput(
  filter: FilterMetadata,
  value: FilterValue,
  disabled: boolean,
  onChange: (value: FilterValue) => void,
) {
  if (filter.type === "text") {
    return (
      <input
        type="text"
        value={(value as string | undefined) || ""}
        disabled={disabled}
        placeholder={placeholderFor(filter)}
        onChange={(event) => onChange(event.target.value)}
      />
    );
  }

  if (filter.type === "boolean") {
    return (
      <span className="checkbox-row">
        <input
          type="checkbox"
          checked={value === true}
          disabled={disabled}
          onChange={(event) => onChange(event.target.checked ? true : undefined)}
        />
        <span>Enabled</span>
      </span>
    );
  }

  if (filter.type === "select" || filter.type === "multiselect") {
    const options = filter.options;
    if (options?.mode === "dynamic") {
      return (
        <DynamicOptionsSelect
          metadata={options as DynamicOptionsMetadata}
          multiple={filter.multiple}
          value={value}
          disabled={disabled}
          onChange={onChange}
        />
      );
    }

    return (
      <StaticOptionsSelect
        choices={options?.mode === "static" ? options.choices : []}
        multiple={filter.multiple}
        value={value}
        disabled={disabled}
        onChange={onChange}
      />
    );
  }

  if (filter.type === "number_range" || filter.type === "date_range") {
    return (
      <RangeInputs
        type={filter.type === "date_range" ? "date" : "number"}
        value={(value as RangeFilterValue | undefined) || {}}
        disabled={disabled}
        onChange={onChange}
      />
    );
  }

  return (
    <input
      type="text"
      value={(value as string | undefined) || ""}
      disabled={disabled}
      onChange={(event) => onChange(event.target.value)}
    />
  );
}

function StaticOptionsSelect({
  choices,
  multiple,
  value,
  disabled,
  onChange,
}: {
  choices: FilterChoice[];
  multiple: boolean;
  value: FilterValue;
  disabled: boolean;
  onChange: (value: FilterValue) => void;
}) {
  if (multiple) {
    const selected = new Set(((value as MultiFilterValue | undefined) || []).map(String));
    return (
      <select
        multiple
        value={[...selected]}
        disabled={disabled}
        onChange={(event) => onChange(selectedValues(event.currentTarget))}
      >
        {choices.map((choice) => (
          <option key={String(choice.value)} value={String(choice.value)}>
            {choice.label}
          </option>
        ))}
      </select>
    );
  }

  return (
    <select
      value={value === undefined ? "" : String(value)}
      disabled={disabled}
      onChange={(event) => onChange(event.target.value || undefined)}
    >
      <option value="">Any</option>
      {choices.map((choice) => (
        <option key={String(choice.value)} value={String(choice.value)}>
          {choice.label}
        </option>
      ))}
    </select>
  );
}

function RangeInputs({
  type,
  value,
  disabled,
  onChange,
}: {
  type: "number" | "date";
  value: RangeFilterValue;
  disabled: boolean;
  onChange: (value: FilterValue) => void;
}) {
  return (
    <div className="range-row">
      <input
        type={type}
        value={value.min || ""}
        disabled={disabled}
        aria-label="Minimum"
        onChange={(event) => onChange({ ...value, min: event.target.value || undefined })}
      />
      <span className="range-separator">to</span>
      <input
        type={type}
        value={value.max || ""}
        disabled={disabled}
        aria-label="Maximum"
        onChange={(event) => onChange({ ...value, max: event.target.value || undefined })}
      />
    </div>
  );
}

function selectedValues(select: HTMLSelectElement): MultiFilterValue {
  return Array.from(select.selectedOptions).map((option) => option.value);
}

function placeholderFor(filter: FilterMetadata): string {
  return filter.operators[0]?.label ? `${filter.operators[0].label}...` : "";
}

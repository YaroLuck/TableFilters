export type FilterType =
  | "text"
  | "boolean"
  | "select"
  | "multiselect"
  | "number_range"
  | "date_range"
  | string;

export interface FilterOperator {
  operator: string;
  lookup_expr: string;
  param: string;
  label: string;
}

export interface FilterChoice {
  value: string | number | boolean | null;
  label: string;
  extra?: Record<string, unknown>;
}

export interface StaticOptionsMetadata {
  mode: "static";
  choices: FilterChoice[];
}

export interface DynamicOptionsMetadata {
  mode: "dynamic";
  filter: string;
  url?: string;
  supports_search?: boolean;
  supports_pagination?: boolean;
}

export type FilterOptionsMetadata = StaticOptionsMetadata | DynamicOptionsMetadata;

export interface FilterMetadata {
  name: string;
  label: string;
  type: FilterType;
  required: boolean;
  multiple: boolean;
  nullable: boolean;
  help_text: string;
  field_name?: string;
  operators: FilterOperator[];
  options?: FilterOptionsMetadata | null;
  dependencies?: Array<Record<string, unknown>>;
  extensions?: Record<string, unknown>;
  extra?: Record<string, unknown>;
}

export interface FilterSchema {
  schema_version: string;
  filters: FilterMetadata[];
  extensions?: Record<string, unknown>;
}

export interface DynamicOptionsResponse {
  filter: string;
  query: string;
  limit: number;
  offset: number;
  count: number | null;
  next_offset: number | null;
  previous_offset: number | null;
  results: FilterChoice[];
}

export type ScalarFilterValue = string | number | boolean;
export type RangeFilterValue = { min?: string; max?: string };
export type MultiFilterValue = Array<string | number | boolean>;
export type FilterValue = ScalarFilterValue | RangeFilterValue | MultiFilterValue | undefined;
export type FilterValues = Record<string, FilterValue>;

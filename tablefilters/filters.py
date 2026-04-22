from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

import django_filters

from .metadata import FilterMetadata
from .options import OptionsProvider, StaticOptionsProvider, normalize_choices


LOOKUP_LABELS = {
    "exact": "Equals",
    "iexact": "Equals",
    "contains": "Contains",
    "icontains": "Contains",
    "startswith": "Starts with",
    "istartswith": "Starts with",
    "endswith": "Ends with",
    "iendswith": "Ends with",
    "gt": "Greater than",
    "gte": "Greater than or equal",
    "lt": "Less than",
    "lte": "Less than or equal",
    "in": "In",
    "isnull": "Is null",
    "range": "Between",
}


class MetadataFilterMixin:
    filter_type = "text"
    multiple = False
    nullable = False
    default_lookup_expr = "exact"
    openapi_type = "string"
    openapi_format: str | None = None

    def __init__(
        self,
        *args: Any,
        help_text: str | None = None,
        metadata: Mapping[str, Any] | None = None,
        extensions: Mapping[str, Any] | None = None,
        dependencies: Iterable[Mapping[str, Any]] | None = None,
        nullable: bool | None = None,
        operators: Iterable[Mapping[str, Any]] | None = None,
        **kwargs: Any,
    ) -> None:
        if help_text is not None:
            kwargs.setdefault("help_text", help_text)

        self.metadata_extra = dict(metadata or {})
        self.extensions = dict(extensions or {})
        self.dependencies = list(dependencies or [])
        self.metadata_nullable = self.nullable if nullable is None else nullable
        self.metadata_operators = list(operators) if operators is not None else None
        self.metadata_help_text = help_text
        super().__init__(*args, **kwargs)

    def get_metadata(self, name: str, context: Mapping[str, Any] | None = None) -> dict[str, Any]:
        context = context or {}
        metadata = FilterMetadata(
            name=name,
            label=self.label or name.replace("_", " ").title(),
            type=self.filter_type,
            required=bool(self.extra.get("required", False)),
            multiple=self.multiple,
            nullable=self.metadata_nullable,
            help_text=self.get_help_text(),
            field_name=self.field_name,
            operators=self.get_metadata_operators(name),
            options=self.get_options_metadata(name, context),
            dependencies=self.dependencies,
            extensions=self.extensions,
            extra=self.metadata_extra,
        )
        return metadata.as_dict()

    def get_help_text(self) -> str:
        return str(self.metadata_help_text or self.extra.get("help_text") or "")

    def get_metadata_operators(self, name: str) -> list[dict[str, Any]]:
        if self.metadata_operators is not None:
            return [dict(operator) for operator in self.metadata_operators]

        lookup_expr = getattr(self, "lookup_expr", self.default_lookup_expr) or self.default_lookup_expr
        return [
            {
                "operator": lookup_expr,
                "lookup_expr": lookup_expr,
                "param": name,
                "label": LOOKUP_LABELS.get(lookup_expr, lookup_expr.replace("_", " ").title()),
            }
        ]

    def get_options_metadata(self, name: str, context: Mapping[str, Any]) -> dict[str, Any] | None:
        return None

    def get_query_parameters(self, name: str) -> list[dict[str, Any]]:
        return [
            {
                "name": name,
                "required": bool(self.extra.get("required", False)),
                "description": self.get_openapi_description(),
                "schema": self.get_openapi_schema(),
                "style": "form",
                "explode": False if self.multiple else None,
            }
        ]

    def get_openapi_description(self) -> str:
        help_text = self.get_help_text()
        if help_text:
            return help_text
        return self.label or ""

    def get_openapi_schema(self) -> dict[str, Any]:
        schema: dict[str, Any] = {"type": self.openapi_type}
        if self.openapi_format:
            schema["format"] = self.openapi_format
        if self.metadata_nullable:
            schema["nullable"] = True
        if self.multiple:
            return {"type": "array", "items": schema}
        return schema


class ChoiceMetadataMixin(MetadataFilterMixin):
    filter_type = "select"

    def __init__(
        self,
        *args: Any,
        choices: Mapping[Any, str] | Iterable[tuple[Any, str]] | None = None,
        options_provider: OptionsProvider | None = None,
        **kwargs: Any,
    ) -> None:
        self.static_choices = normalize_choices(choices or [])
        self.options_provider = options_provider
        super().__init__(*args, **kwargs)

    def get_options_provider(self) -> OptionsProvider | None:
        if self.options_provider is not None:
            return self.options_provider
        if self.static_choices:
            return StaticOptionsProvider(self.static_choices)
        return None

    def get_options_metadata(self, name: str, context: Mapping[str, Any]) -> dict[str, Any] | None:
        options_url = context.get("options_url")
        provider = self.get_options_provider()

        if self.options_provider is not None:
            metadata: dict[str, Any] = {
                "mode": "dynamic",
                "filter": name,
                "supports_search": provider.supports_search if provider else False,
                "supports_pagination": provider.supports_pagination if provider else False,
            }
            if options_url:
                separator = "&" if "?" in str(options_url) else "?"
                metadata["url"] = f"{options_url}{separator}filter={name}"
            return metadata

        if self.static_choices:
            return {
                "mode": "static",
                "choices": [
                    {"value": choice.value, "label": choice.label, "extra": choice.extra}
                    for choice in self.static_choices
                ],
            }
        return None

    def get_openapi_schema(self) -> dict[str, Any]:
        schema = super().get_openapi_schema()
        if self.static_choices and not self.multiple:
            schema["enum"] = [choice.value for choice in self.static_choices]
        if self.static_choices and self.multiple:
            schema["items"]["enum"] = [choice.value for choice in self.static_choices]
        return schema


class TextFilter(MetadataFilterMixin, django_filters.CharFilter):
    filter_type = "text"
    default_lookup_expr = "icontains"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("lookup_expr", self.default_lookup_expr)
        super().__init__(*args, **kwargs)


class SelectFilter(ChoiceMetadataMixin, django_filters.CharFilter):
    filter_type = "select"
    multiple = False

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("lookup_expr", "exact")
        super().__init__(*args, **kwargs)


class MultiSelectFilter(ChoiceMetadataMixin, django_filters.BaseInFilter, django_filters.CharFilter):
    filter_type = "multiselect"
    multiple = True

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault("lookup_expr", "in")
        super().__init__(*args, **kwargs)


class BooleanFilter(MetadataFilterMixin, django_filters.BooleanFilter):
    filter_type = "boolean"
    openapi_type = "boolean"


class NumberRangeFilter(MetadataFilterMixin, django_filters.RangeFilter):
    filter_type = "number_range"
    openapi_type = "number"

    def get_metadata_operators(self, name: str) -> list[dict[str, Any]]:
        min_param, max_param = self.get_range_parameter_names(name)
        return [
            {"operator": "gte", "lookup_expr": "gte", "param": min_param, "label": "Greater than or equal"},
            {"operator": "lte", "lookup_expr": "lte", "param": max_param, "label": "Less than or equal"},
        ]

    def get_query_parameters(self, name: str) -> list[dict[str, Any]]:
        return [
            {
                "name": param,
                "required": False,
                "description": f"{self.label or name} {label}",
                "schema": self.get_openapi_schema(),
                "style": "form",
                "explode": None,
            }
            for param, label in zip(self.get_range_parameter_names(name), ("minimum", "maximum"), strict=True)
        ]

    def get_range_parameter_names(self, name: str) -> tuple[str, str]:
        suffixes = getattr(self.field.widget, "suffixes", ["min", "max"])
        return f"{name}_{suffixes[0]}", f"{name}_{suffixes[1]}"


class DateRangeFilter(MetadataFilterMixin, django_filters.DateFromToRangeFilter):
    filter_type = "date_range"
    openapi_type = "string"
    openapi_format = "date"

    def get_metadata_operators(self, name: str) -> list[dict[str, Any]]:
        start_param, end_param = self.get_range_parameter_names(name)
        return [
            {"operator": "gte", "lookup_expr": "gte", "param": start_param, "label": "Greater than or equal"},
            {"operator": "lte", "lookup_expr": "lte", "param": end_param, "label": "Less than or equal"},
        ]

    def get_query_parameters(self, name: str) -> list[dict[str, Any]]:
        return [
            {
                "name": param,
                "required": False,
                "description": f"{self.label or name} {label}",
                "schema": self.get_openapi_schema(),
                "style": "form",
                "explode": None,
            }
            for param, label in zip(self.get_range_parameter_names(name), ("start", "end"), strict=True)
        ]

    def get_range_parameter_names(self, name: str) -> tuple[str, str]:
        suffixes = getattr(self.field.widget, "suffixes", ["after", "before"])
        return f"{name}_{suffixes[0]}", f"{name}_{suffixes[1]}"

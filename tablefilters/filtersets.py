from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import django_filters
from django_filters import rest_framework as filters

from .options import OptionsProvider


SCHEMA_VERSION = "1.0"


class FilterSet(filters.FilterSet):
    metadata_schema_version = SCHEMA_VERSION

    @classmethod
    def metadata_schema(
        cls,
        *,
        request: Any | None = None,
        view: Any | None = None,
        options_url: str | None = None,
        extra_context: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        context = cls.get_filter_metadata_context(
            request=request,
            view=view,
            options_url=options_url,
            extra_context=extra_context,
        )
        return {
            "schema_version": cls.metadata_schema_version,
            "filters": [
                cls.build_filter_metadata(name, filter_obj, context)
                for name, filter_obj in cls.base_filters.items()
            ],
            "extensions": cls.get_schema_extensions(context),
        }

    @classmethod
    def get_filter_metadata_context(
        cls,
        *,
        request: Any | None = None,
        view: Any | None = None,
        options_url: str | None = None,
        extra_context: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        context = {
            "request": request,
            "view": view,
            "options_url": options_url,
        }
        context.update(extra_context or {})
        return context

    @classmethod
    def get_schema_extensions(cls, context: Mapping[str, Any]) -> dict[str, Any]:
        return {
            "supports": {
                "filter_dependencies": False,
                "ordering": False,
                "search": False,
            }
        }

    @classmethod
    def build_filter_metadata(
        cls,
        name: str,
        filter_obj: django_filters.Filter,
        context: Mapping[str, Any],
    ) -> dict[str, Any]:
        if hasattr(filter_obj, "get_metadata"):
            return filter_obj.get_metadata(name, context)  # type: ignore[no-any-return, attr-defined]
        return cls.build_default_filter_metadata(name, filter_obj)

    @classmethod
    def build_default_filter_metadata(
        cls,
        name: str,
        filter_obj: django_filters.Filter,
    ) -> dict[str, Any]:
        lookup_expr = getattr(filter_obj, "lookup_expr", "exact")
        return {
            "name": name,
            "label": filter_obj.label or name.replace("_", " ").title(),
            "type": "text",
            "required": bool(filter_obj.extra.get("required", False)),
            "multiple": False,
            "nullable": False,
            "help_text": str(filter_obj.extra.get("help_text") or ""),
            "field_name": filter_obj.field_name,
            "operators": [
                {
                    "operator": lookup_expr,
                    "lookup_expr": lookup_expr,
                    "param": name,
                    "label": str(lookup_expr).replace("_", " ").title(),
                }
            ],
            "options": None,
            "dependencies": [],
            "extensions": {},
        }

    @classmethod
    def get_filter_query_parameters(cls) -> list[dict[str, Any]]:
        parameters: list[dict[str, Any]] = []
        for name, filter_obj in cls.base_filters.items():
            if hasattr(filter_obj, "get_query_parameters"):
                parameters.extend(filter_obj.get_query_parameters(name))  # type: ignore[attr-defined]
            else:
                parameters.append(cls.build_default_query_parameter(name, filter_obj))
        return parameters

    @classmethod
    def build_default_query_parameter(
        cls,
        name: str,
        filter_obj: django_filters.Filter,
    ) -> dict[str, Any]:
        return {
            "name": name,
            "required": bool(filter_obj.extra.get("required", False)),
            "description": str(filter_obj.extra.get("help_text") or filter_obj.label or ""),
            "schema": {"type": "string"},
            "style": "form",
            "explode": None,
        }

    @classmethod
    def get_options_provider(cls, filter_name: str) -> OptionsProvider | None:
        filter_obj = cls.base_filters.get(filter_name)
        if filter_obj is None or not hasattr(filter_obj, "get_options_provider"):
            return None
        return filter_obj.get_options_provider()  # type: ignore[no-any-return, attr-defined]

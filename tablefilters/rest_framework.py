from __future__ import annotations

from typing import Any

from django.urls import NoReverseMatch, reverse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import NotFound, ParseError
from rest_framework.response import Response
from rest_framework import serializers
from rest_framework.views import APIView


class TableFilterBackend(DjangoFilterBackend):
    metadata_filterset_attribute_names = ("filterset_class", "table_filterset_class")

    def get_filterset_class(self, view: Any, queryset: Any | None = None) -> type | None:
        for attr_name in self.metadata_filterset_attribute_names:
            filterset_class = getattr(view, attr_name, None)
            if filterset_class is not None:
                return filterset_class
        return super().get_filterset_class(view, queryset)

    def get_metadata_schema(
        self,
        *,
        request: Any | None = None,
        queryset: Any | None = None,
        view: Any | None = None,
        options_url: str | None = None,
    ) -> dict[str, Any] | None:
        filterset_class = self.get_filterset_class(view, queryset)
        if filterset_class is None or not hasattr(filterset_class, "metadata_schema"):
            return None
        return filterset_class.metadata_schema(
            request=request,
            view=view,
            options_url=options_url,
        )

    def get_schema_operation_parameters(self, view: Any) -> list[dict[str, Any]]:
        filterset_class = self.get_filterset_class(view, getattr(view, "queryset", None))
        if filterset_class is None or not hasattr(filterset_class, "get_filter_query_parameters"):
            return super().get_schema_operation_parameters(view)
        return [
            self.openapi_parameter_from_metadata(parameter)
            for parameter in filterset_class.get_filter_query_parameters()
        ]

    def openapi_parameter_from_metadata(self, parameter: dict[str, Any]) -> dict[str, Any]:
        data = {
            "name": parameter["name"],
            "in": "query",
            "required": parameter.get("required", False),
            "description": parameter.get("description", ""),
            "schema": parameter.get("schema", {"type": "string"}),
        }
        if parameter.get("style"):
            data["style"] = parameter["style"]
        if parameter.get("explode") is not None:
            data["explode"] = parameter["explode"]
        return data


class FilterMetadataResponseSerializer(serializers.Serializer):
    schema_version = serializers.CharField()
    filters = serializers.ListField(child=serializers.DictField())
    extensions = serializers.DictField(required=False)


class FilterOptionSerializer(serializers.Serializer):
    value = serializers.JSONField()
    label = serializers.CharField()
    extra = serializers.DictField(required=False)


class FilterOptionsResponseSerializer(serializers.Serializer):
    filter = serializers.CharField()
    query = serializers.CharField(required=False, allow_blank=True)
    limit = serializers.IntegerField()
    offset = serializers.IntegerField()
    count = serializers.IntegerField(allow_null=True)
    next_offset = serializers.IntegerField(allow_null=True)
    previous_offset = serializers.IntegerField(allow_null=True)
    results = FilterOptionSerializer(many=True)


class FilterMetadataAPIView(APIView):
    filterset_class = None
    options_url_name: str | None = None
    options_url: str | None = None
    serializer_class = FilterMetadataResponseSerializer

    def get_filterset_class(self) -> type:
        if self.filterset_class is None:
            raise RuntimeError("FilterMetadataAPIView requires filterset_class.")
        return self.filterset_class

    def get_options_url(self) -> str | None:
        if self.options_url:
            return self.options_url
        if not self.options_url_name:
            return None
        try:
            return self.request.build_absolute_uri(reverse(self.options_url_name))
        except NoReverseMatch:
            return None

    def get(self, request: Any, *args: Any, **kwargs: Any) -> Response:
        return Response(
            self.get_filterset_class().metadata_schema(
                request=request,
                view=self,
                options_url=self.get_options_url(),
            )
        )


class FilterOptionsAPIView(APIView):
    filterset_class = None
    default_limit = 50
    max_limit = 100
    serializer_class = FilterOptionsResponseSerializer

    def get_filterset_class(self) -> type:
        if self.filterset_class is None:
            raise RuntimeError("FilterOptionsAPIView requires filterset_class.")
        return self.filterset_class

    def get(self, request: Any, *args: Any, **kwargs: Any) -> Response:
        filter_name = request.query_params.get("filter")
        if not filter_name:
            raise ParseError({"filter": "This query parameter is required."})

        limit = self.parse_positive_int("limit", self.default_limit)
        offset = self.parse_positive_int("offset", 0)
        limit = min(limit, self.max_limit)
        query = request.query_params.get("q", "")

        filterset_class = self.get_filterset_class()
        provider = filterset_class.get_options_provider(filter_name)
        if provider is None:
            raise NotFound({"filter": f"Filter '{filter_name}' does not expose options."})

        page = provider.get_options(
            request=request,
            query=query,
            limit=limit,
            offset=offset,
            filter_name=filter_name,
        )
        return Response(page.as_dict(filter_name=filter_name, query=query))

    def parse_positive_int(self, name: str, default: int) -> int:
        raw_value = self.request.query_params.get(name)
        if raw_value in (None, ""):
            return default
        try:
            value = int(raw_value)
        except (TypeError, ValueError) as exc:
            raise ParseError({name: "Enter a valid integer."}) from exc
        if value < 0:
            raise ParseError({name: "Ensure this value is greater than or equal to 0."})
        return value

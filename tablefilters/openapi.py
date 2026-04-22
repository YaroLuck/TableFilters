from __future__ import annotations

try:
    from drf_spectacular.extensions import OpenApiFilterExtension, OpenApiViewExtension
except ImportError:  # pragma: no cover - drf-spectacular is optional at import time.
    OpenApiFilterExtension = None
    OpenApiViewExtension = None


if OpenApiFilterExtension is not None:

    class TableFilterBackendExtension(OpenApiFilterExtension):
        target_class = "tablefilters.rest_framework.TableFilterBackend"
        match_subclasses = True

        def get_schema_operation_parameters(self, auto_schema, *args, **kwargs):
            return self.target.get_schema_operation_parameters(auto_schema.view)


if OpenApiViewExtension is not None:

    class FilterMetadataAPIViewExtension(OpenApiViewExtension):
        target_class = "tablefilters.rest_framework.FilterMetadataAPIView"
        match_subclasses = True

        def view_replacement(self):
            from drf_spectacular.utils import extend_schema

            from tablefilters.rest_framework import FilterMetadataResponseSerializer

            class Fixed(self.target_class):
                @extend_schema(
                    summary="Filter metadata",
                    responses=FilterMetadataResponseSerializer,
                )
                def get(self, request, *args, **kwargs):
                    pass

            return Fixed

    class FilterOptionsAPIViewExtension(OpenApiViewExtension):
        target_class = "tablefilters.rest_framework.FilterOptionsAPIView"
        match_subclasses = True

        def view_replacement(self):
            from drf_spectacular.types import OpenApiTypes
            from drf_spectacular.utils import OpenApiParameter, extend_schema

            from tablefilters.rest_framework import FilterOptionsResponseSerializer

            class Fixed(self.target_class):
                @extend_schema(
                    summary="Filter dynamic options",
                    parameters=[
                        OpenApiParameter("filter", OpenApiTypes.STR, OpenApiParameter.QUERY, required=True),
                        OpenApiParameter("q", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
                        OpenApiParameter("limit", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
                        OpenApiParameter("offset", OpenApiTypes.INT, OpenApiParameter.QUERY, required=False),
                    ],
                    responses=FilterOptionsResponseSerializer,
                )
                def get(self, request, *args, **kwargs):
                    pass

            return Fixed

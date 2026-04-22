from .filtersets import FilterSet
from .filters import (
    BooleanFilter,
    DateRangeFilter,
    MultiSelectFilter,
    NumberRangeFilter,
    SelectFilter,
    TextFilter,
)
from .options import Option, OptionsPage, QuerySetOptionsProvider, StaticOptionsProvider

__all__ = [
    "BooleanFilter",
    "DateRangeFilter",
    "FilterMetadataAPIView",
    "FilterOptionsAPIView",
    "FilterSet",
    "MultiSelectFilter",
    "NumberRangeFilter",
    "Option",
    "OptionsPage",
    "QuerySetOptionsProvider",
    "SelectFilter",
    "StaticOptionsProvider",
    "TableFilterBackend",
    "TextFilter",
]


def __getattr__(name: str):
    if name in {"FilterMetadataAPIView", "FilterOptionsAPIView", "TableFilterBackend"}:
        from . import rest_framework

        return getattr(rest_framework, name)
    raise AttributeError(f"module 'tablefilters' has no attribute {name!r}")

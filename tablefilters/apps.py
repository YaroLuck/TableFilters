from __future__ import annotations

from django.apps import AppConfig


class TableFiltersConfig(AppConfig):
    name = "tablefilters"
    verbose_name = "Table Filters"

    def ready(self) -> None:
        try:
            import tablefilters.openapi  # noqa: F401
        except ImportError:
            pass

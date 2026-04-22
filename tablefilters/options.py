from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class Option:
    value: Any
    label: str
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class OptionsPage:
    results: list[Option]
    count: int | None
    limit: int
    offset: int

    @property
    def next_offset(self) -> int | None:
        if self.count is None:
            return None
        next_offset = self.offset + self.limit
        return next_offset if next_offset < self.count else None

    @property
    def previous_offset(self) -> int | None:
        if self.offset <= 0:
            return None
        return max(self.offset - self.limit, 0)

    def as_dict(self, *, filter_name: str, query: str = "") -> dict[str, Any]:
        return {
            "filter": filter_name,
            "query": query,
            "limit": self.limit,
            "offset": self.offset,
            "count": self.count,
            "next_offset": self.next_offset,
            "previous_offset": self.previous_offset,
            "results": [
                {"value": option.value, "label": option.label, "extra": option.extra}
                for option in self.results
            ],
        }


class OptionsProvider(Protocol):
    supports_search: bool
    supports_pagination: bool

    def get_options(
        self,
        *,
        request: Any | None = None,
        query: str = "",
        limit: int = 50,
        offset: int = 0,
        filterset: Any | None = None,
        filter_name: str | None = None,
    ) -> OptionsPage:
        ...


def normalize_choices(choices: Mapping[Any, str] | Iterable[tuple[Any, str]]) -> list[Option]:
    items = choices.items() if isinstance(choices, Mapping) else choices
    return [
        choice if isinstance(choice, Option) else Option(value=choice[0], label=str(choice[1]))
        for choice in items
    ]


class StaticOptionsProvider:
    supports_search = True
    supports_pagination = True

    def __init__(self, choices: Mapping[Any, str] | Iterable[tuple[Any, str] | Option]) -> None:
        self.choices = [
            choice if isinstance(choice, Option) else Option(value=choice[0], label=str(choice[1]))
            for choice in (choices.items() if isinstance(choices, Mapping) else choices)
        ]

    def get_options(
        self,
        *,
        request: Any | None = None,
        query: str = "",
        limit: int = 50,
        offset: int = 0,
        filterset: Any | None = None,
        filter_name: str | None = None,
    ) -> OptionsPage:
        normalized_query = query.casefold()
        results = [
            option for option in self.choices
            if not normalized_query or normalized_query in option.label.casefold()
        ]
        count = len(results)
        return OptionsPage(
            results=results[offset:offset + limit],
            count=count,
            limit=limit,
            offset=offset,
        )


class QuerySetOptionsProvider:
    supports_search = True
    supports_pagination = True

    def __init__(
        self,
        queryset: Any | Callable[[], Any],
        *,
        value_field: str = "pk",
        label_field: str | Callable[[Any], str] = "__str__",
        search_fields: Sequence[str] = (),
        ordering: Sequence[str] | str | None = None,
        extra: Callable[[Any], dict[str, Any]] | None = None,
    ) -> None:
        self.queryset = queryset
        self.value_field = value_field
        self.label_field = label_field
        self.search_fields = tuple(search_fields)
        self.ordering = ordering
        self.extra = extra

    def get_queryset(self, request: Any | None = None, filterset: Any | None = None) -> Any:
        queryset = self.queryset() if callable(self.queryset) else self.queryset
        if self.ordering:
            ordering = [self.ordering] if isinstance(self.ordering, str) else list(self.ordering)
            queryset = queryset.order_by(*ordering)
        return queryset

    def get_options(
        self,
        *,
        request: Any | None = None,
        query: str = "",
        limit: int = 50,
        offset: int = 0,
        filterset: Any | None = None,
        filter_name: str | None = None,
    ) -> OptionsPage:
        from django.db.models import Q

        queryset = self.get_queryset(request=request, filterset=filterset)
        if query and self.search_fields:
            condition = Q()
            for field_name in self.search_fields:
                condition |= Q(**{f"{field_name}__icontains": query})
            queryset = queryset.filter(condition)

        count = queryset.count()
        objects = list(queryset[offset:offset + limit])
        return OptionsPage(
            results=[self.serialize(obj) for obj in objects],
            count=count,
            limit=limit,
            offset=offset,
        )

    def serialize(self, obj: Any) -> Option:
        return Option(
            value=self.resolve_attr(obj, self.value_field),
            label=self.get_label(obj),
            extra=self.extra(obj) if self.extra else {},
        )

    def get_label(self, obj: Any) -> str:
        if callable(self.label_field):
            return str(self.label_field(obj))
        if self.label_field == "__str__":
            return str(obj)
        return str(self.resolve_attr(obj, self.label_field))

    def resolve_attr(self, obj: Any, path: str) -> Any:
        value = obj
        for part in path.replace("__", ".").split("."):
            value = getattr(value, part)
        return value

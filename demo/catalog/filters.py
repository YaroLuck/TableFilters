from __future__ import annotations

from tablefilters import (
    BooleanFilter,
    DateRangeFilter,
    FilterSet,
    MultiSelectFilter,
    NumberRangeFilter,
    QuerySetOptionsProvider,
    SelectFilter,
    TextFilter,
)

from .models import Category, Product


class ProductFilterSet(FilterSet):
    name = TextFilter(
        label="Name",
        field_name="name",
        help_text="Case-insensitive match by product name.",
    )
    status = SelectFilter(
        label="Status",
        field_name="status",
        choices=Product.Status.choices,
    )
    category = MultiSelectFilter(
        label="Category",
        field_name="category_id",
        options_provider=QuerySetOptionsProvider(
            lambda: Category.objects.all(),
            value_field="id",
            label_field="name",
            search_fields=["name", "code"],
            ordering=["name"],
        ),
        help_text="One or more category ids.",
    )
    is_active = BooleanFilter(label="Active", field_name="is_active")
    price = NumberRangeFilter(label="Price", field_name="price")
    created_at = DateRangeFilter(label="Created at", field_name="created_at")

    class Meta:
        model = Product
        fields: list[str] = []

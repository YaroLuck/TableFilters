from __future__ import annotations

from rest_framework.viewsets import ReadOnlyModelViewSet

from tablefilters import FilterMetadataAPIView, FilterOptionsAPIView, TableFilterBackend

from .filters import ProductFilterSet
from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.select_related("category").all()
    serializer_class = ProductSerializer
    filter_backends = [TableFilterBackend]
    filterset_class = ProductFilterSet


class ProductFilterMetadataAPIView(FilterMetadataAPIView):
    filterset_class = ProductFilterSet
    options_url_name = "product-filter-options"


class ProductFilterOptionsAPIView(FilterOptionsAPIView):
    filterset_class = ProductFilterSet

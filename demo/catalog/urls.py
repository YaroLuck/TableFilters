from __future__ import annotations

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ProductFilterMetadataAPIView, ProductFilterOptionsAPIView, ProductViewSet


router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("products/filters/", ProductFilterMetadataAPIView.as_view(), name="product-filter-metadata"),
    path("products/filter-options/", ProductFilterOptionsAPIView.as_view(), name="product-filter-options"),
    path("", include(router.urls)),
]

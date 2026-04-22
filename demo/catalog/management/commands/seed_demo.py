from __future__ import annotations

from datetime import date

from django.core.management.base import BaseCommand

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Create demo categories and products for the TableFilters frontend."

    def handle(self, *args, **options):
        books, _ = Category.objects.get_or_create(name="Books", code="books")
        hardware, _ = Category.objects.get_or_create(name="Hardware", code="hardware")
        software, _ = Category.objects.get_or_create(name="Software", code="software")

        products = [
            {
                "name": "Django Patterns",
                "category": books,
                "status": Product.Status.ACTIVE,
                "is_active": True,
                "price": "49.90",
                "created_at": date(2026, 1, 10),
            },
            {
                "name": "REST API Handbook",
                "category": books,
                "status": Product.Status.DRAFT,
                "is_active": True,
                "price": "29.00",
                "created_at": date(2026, 1, 20),
            },
            {
                "name": "Archived Drill",
                "category": hardware,
                "status": Product.Status.ARCHIVED,
                "is_active": False,
                "price": "120.00",
                "created_at": date(2026, 2, 15),
            },
            {
                "name": "Filter Builder License",
                "category": software,
                "status": Product.Status.ACTIVE,
                "is_active": True,
                "price": "199.00",
                "created_at": date(2026, 3, 5),
            },
        ]

        for product in products:
            Product.objects.update_or_create(
                name=product["name"],
                defaults=product,
            )

        self.stdout.write(self.style.SUCCESS("Demo data is ready."))

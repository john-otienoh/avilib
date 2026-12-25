from typing import ClassVar

from django.contrib import admin

from .models import Article, AviationOccurrence, Publication


@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "owner", "created_at")
    search_fields = ("name", "description", "owner__username")
    prepopulated_fields: ClassVar[dict[str, tuple[str, ...]]] = {"slug": ("name",)}
    raw_id_fields = ("owner",)
    ordering = ("name",)
    show_facets = admin.ShowFacets.ALWAYS


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "publication",
        "author",
        "category",
        "status",
        "published_at",
    )
    list_filter = ("status", "category", "publication", "published_at")
    search_fields = ("title", "summary", "body", "publication__name", "author__username")
    prepopulated_fields: ClassVar[dict[str, tuple[str, ...]]] = {"slug": ("title",)}
    raw_id_fields = ("author",)
    date_hierarchy = "published_at"
    ordering = ("status", "-published_at")
    show_facets = admin.ShowFacets.ALWAYS


@admin.register(AviationOccurrence)
class AviationOccurrenceAdmin(admin.ModelAdmin):
    list_display = (
        "source_agency",
        "source_reference",
        "aircraft_type",
        "flight_phase",
        "occurred_on",
    )
    list_filter = ("flight_phase", "source_agency", "occurred_on")
    search_fields = ("source_agency", "source_reference", "aircraft_type")
    date_hierarchy = "occurred_on"
    ordering = ("-occurred_on",)
    show_facets = admin.ShowFacets.ALWAYS

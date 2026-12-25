from typing import ClassVar

from django.contrib import admin

from .models import Post, SourceReport

# Register your models here.

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "author", "publish", "status")
    list_filter = ("status", "created", "publish", "author")
    search_fields = ("title", "body")
    prepopulated_fields: ClassVar[dict[str, tuple[str, ...]]] = {"slug": ("title",)}
    raw_id_fields = ("author",)
    date_hierarchy = "publish"
    ordering = ("status", "publish")
    show_facets = admin.ShowFacets.ALWAYS

@admin.register(SourceReport)
class SourceReportAdmin(admin.ModelAdmin):
    list_display = ("agency", "reference", "aircraft_type", "flight_phase", "occurrence_date")
    list_filter = ("flight_phase", "agency", "occurrence_date")
    search_fields = ("agency", "reference", "aircraft_type")
    date_hierarchy = "occurrence_date"
    ordering = ("-occurrence_date",)
    show_facets = admin.ShowFacets.ALWAYS
    

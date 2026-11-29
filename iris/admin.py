from django.contrib import admin
from .models import ImportBatch, IrisSample


@admin.register(ImportBatch)
class ImportBatchAdmin(admin.ModelAdmin):
    list_display = ("file_name", "imported_at", "source", "record_count")
    search_fields = ("file_name", "notes")
    list_filter = ("source", "imported_at")


@admin.register(IrisSample)
class IrisSampleAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "species",
        "sepal_length_cm",
        "sepal_width_cm",
        "petal_length_cm",
        "petal_width_cm",
        "import_batch",
    )
    list_filter = ("species", "import_batch")
    search_fields = ("species",)
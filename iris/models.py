from django.db import models


class ImportBatch(models.Model):
    file_name = models.CharField(max_length=255)
    imported_at = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=100, default="CSV")
    record_count = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.file_name


class IrisSample(models.Model):
    class Species(models.TextChoices):
        SETOSA = "Iris-setosa", "Iris setosa"
        VERSICOLOR = "Iris-versicolor", "Iris versicolor"
        VIRGINICA = "Iris-virginica", "Iris virginica"

    sepal_length_cm = models.DecimalField(max_digits=5, decimal_places=2)
    sepal_width_cm = models.DecimalField(max_digits=5, decimal_places=2)
    petal_length_cm = models.DecimalField(max_digits=5, decimal_places=2)
    petal_width_cm = models.DecimalField(max_digits=5, decimal_places=2)
    species = models.CharField(max_length=20, choices=Species.choices)

    import_batch = models.ForeignKey(
        ImportBatch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="samples",
    )

    def __str__(self):
        return f"{self.get_species_display()} (#{self.pk})"
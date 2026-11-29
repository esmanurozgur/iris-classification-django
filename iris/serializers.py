from rest_framework import serializers

from .models import IrisSample


class IrisSampleSerializer(serializers.ModelSerializer):
    class Meta:
        model = IrisSample
        fields = [
            "id",
            "sepal_length_cm",
            "sepal_width_cm",
            "petal_length_cm",
            "petal_width_cm",
            "species",
            "import_batch",
            
        ]
        read_only_fields = ["id"]
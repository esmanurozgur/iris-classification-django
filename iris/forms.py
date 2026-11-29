from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import IrisSample


class IrisSampleForm(forms.ModelForm):
    class Meta:
        model = IrisSample
        fields = [
            "sepal_length_cm",
            "sepal_width_cm",
            "petal_length_cm",
            "petal_width_cm",
            "species",
            "import_batch",
        ]
class IrisSearchForm(forms.Form):
    sepal_length_cm = forms.DecimalField(
        required=False,
        max_digits=5,
        decimal_places=2,
        label="Çanak yaprağı uzunluğu (cm)",
    )
    sepal_width_cm = forms.DecimalField(
        required=False,
        max_digits=5,
        decimal_places=2,
        label="Çanak yaprağı genişliği (cm)",
    )
    petal_length_cm = forms.DecimalField(
        required=False,
        max_digits=5,
        decimal_places=2,
        label="Taç yaprağı uzunluğu (cm)",
    )
    petal_width_cm = forms.DecimalField(
        required=False,
        max_digits=5,
        decimal_places=2,
        label="Taç yaprağı genişliği (cm)",
    )
    species = forms.ChoiceField(
        required=False,
        choices=[("", "Tüm türler"), *IrisSample.Species.choices],
        label="Tür",
    )

class CsvImportForm(forms.Form):
    file = forms.FileField(label="CSV dosyasını seç")

class IrisPredictionForm(forms.Form):
    ALGORITHM_CHOICES = [
        ("logistic_regression", "Logistic Regression"),
        ("knn", "K-Nearest Neighbors"),
        ("decision_tree", "Decision Tree"),
    ]

    algorithm = forms.ChoiceField(
        choices=ALGORITHM_CHOICES,
        label="Tahmin algoritması",
    )
    sepal_length_cm = forms.FloatField(
        min_value=0,
        max_value=10,
        label="Çanak yaprağı uzunluğu (cm)",
    )
    sepal_width_cm = forms.FloatField(
        min_value=0,
        max_value=10,
        label="Çanak yaprağı genişliği (cm)",
    )
    petal_length_cm = forms.FloatField(
        min_value=0,
        max_value=10,
        label="Taç yaprağı uzunluğu (cm)",
    )
    petal_width_cm = forms.FloatField(
        min_value=0,
        max_value=10,
        label="Taç yaprağı genişliği (cm)",
    )

class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="E-posta")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")
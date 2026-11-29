import csv
import io
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import transaction
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import ImportBatch, IrisSample
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.shortcuts import redirect, render
from django.contrib.auth.decorators import permission_required
from .forms import (
    CsvImportForm,
    IrisSampleForm,
    IrisSearchForm,
    IrisPredictionForm
)
from .predictor import predict_species
from django.http import HttpResponse


@login_required
def home(request):
    return render(
        request,
        "iris/home.html",
        {
            "sample_count": IrisSample.objects.count(),
            "batch_count": ImportBatch.objects.count(),
        },
    )

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            reader_group, _ = Group.objects.get_or_create(name="Reader")
            user.groups.add(reader_group)
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})

@permission_required("iris.view_irissample", raise_exception=True)
def sample_list(request):
    search_form = IrisSearchForm(request.GET or None)
    samples = IrisSample.objects.select_related("import_batch").all()

    if search_form.is_valid():
        for field, value in search_form.cleaned_data.items():
            if value is not None and value != "":
                samples = samples.filter(**{field: value})

    return render(
        request,
        "iris/sample_list.html",
        {
            "samples": samples,
            "search_form": search_form,
        },
    )
    

@permission_required("iris.add_irissample", raise_exception=True)
def sample_create(request):
    if request.method == "POST":
        form = IrisSampleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("sample_list")
    else:
        form = IrisSampleForm()

    return render(
        request,
        "iris/sample_form.html",
        {"form": form, "title": "Yeni Iris kaydı"},
    )

@permission_required("iris.change_irissample", raise_exception=True)
def sample_update(request, pk):
    sample = get_object_or_404(IrisSample, pk=pk)

    if request.method == "POST":
        form = IrisSampleForm(request.POST, instance=sample)
        if form.is_valid():
            form.save()
            return redirect("sample_list")
    else:
        form = IrisSampleForm(instance=sample)

    return render(
        request,
        "iris/sample_form.html",
        {"form": form, "title": "Iris kaydını düzenle"},
    )

@permission_required("iris.delete_irissample", raise_exception=True)
def sample_delete(request, pk):
    sample = get_object_or_404(IrisSample, pk=pk)

    if request.method == "POST":
        sample.delete()
        return redirect("sample_list")

    return render(
        request,
        "iris/sample_confirm_delete.html",
        {"sample": sample},
    )
@permission_required("iris.view_irissample", raise_exception=True)
def sample_export(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="iris_samples.csv"'
    response.write("\ufeff")

    writer = csv.writer(response)
    writer.writerow([
        "Id",
        "SepalLengthCm",
        "SepalWidthCm",
        "PetalLengthCm",
        "PetalWidthCm",
        "Species",
    ])

    for sample in IrisSample.objects.all().order_by("id"):
        writer.writerow([
            sample.id,
            sample.sepal_length_cm,
            sample.sepal_width_cm,
            sample.petal_length_cm,
            sample.petal_width_cm,
            sample.species,
        ])

    return response

@permission_required("iris.add_irissample", raise_exception=True)
def sample_import(request):
    if request.method == "POST":
        form = CsvImportForm(request.POST, request.FILES)

        if form.is_valid():
            uploaded_file = form.cleaned_data["file"]

            try:
                content = uploaded_file.read().decode("utf-8-sig")
                rows = list(csv.reader(io.StringIO(content)))

                has_header = bool(
                    rows
                    and rows[0]
                    and rows[0][0].strip().lower()
                    in {"id", "sepallengthcm", "sepal_length", "sepal_length_cm"}
                )

                if has_header:
                    rows = rows[1:]

                species_values = {
                    label.lower().replace("iris ", ""): value
                    for value, label in IrisSample.Species.choices
                }

                samples = []

                for line_number, row in enumerate(
                    rows, start=2 if has_header else 1
                ):
                    if not row or not any(cell.strip() for cell in row):
                        continue

                    values = row[1:] if len(row) == 6 else row

                    if len(values) != 5:
                        raise ValueError(
                            f"{line_number}. satırda 5 veri sütunu bulunmalı."
                        )

                    species_name = (
                        values[4]
                        .strip()
                        .lower()
                        .replace("iris-", "")
                        .replace("iris ", "")
                    )

                    sample = IrisSample(
                        sepal_length_cm=Decimal(values[0].strip()),
                        sepal_width_cm=Decimal(values[1].strip()),
                        petal_length_cm=Decimal(values[2].strip()),
                        petal_width_cm=Decimal(values[3].strip()),
                        species=species_values[species_name],
                    )
                    sample.full_clean()
                    samples.append(sample)

                if not samples:
                    raise ValueError("CSV dosyasında aktarılacak kayıt bulunamadı.")

            except (
                UnicodeDecodeError,
                csv.Error,
                ValueError,
                InvalidOperation,
                ValidationError,
                KeyError,
            ) as error:
                form.add_error("file", f"CSV okunamadı: {error}")
            else:
                with transaction.atomic():
                    batch = ImportBatch.objects.create(
                        file_name=uploaded_file.name,
                        source="CSV",
                        record_count=len(samples),
                    )

                    for sample in samples:
                        sample.import_batch = batch
                        sample.save()

                return redirect("sample_list")
    else:
        form = CsvImportForm()

    return render(
        request,
        "iris/sample_import.html",
        {"form": form},
    )

@permission_required("iris.view_irissample", raise_exception=True)
def predict_iris(request):
    prediction = None
    algorithm_name = None

    if request.method == "POST":
        form = IrisPredictionForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data

            measurements = [
                data["sepal_length_cm"],
                data["sepal_width_cm"],
                data["petal_length_cm"],
                data["petal_width_cm"],
            ]

            prediction = predict_species(
                measurements,
                data["algorithm"],
            )
            algorithm_name = dict(IrisPredictionForm.ALGORITHM_CHOICES)[
                data["algorithm"]
            ]
    else:
        form = IrisPredictionForm()

    return render(
        request,
        "iris/predict.html",
        {
            "form": form,
            "prediction": prediction,
            "algorithm_name": algorithm_name,
        },
    )
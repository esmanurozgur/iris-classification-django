from rest_framework.routers import DefaultRouter
from .api_views import IrisSampleViewSet
from django.urls import include, path

from . import views

router = DefaultRouter()
router.register(r"samples", IrisSampleViewSet)

urlpatterns = [
    path("", views.home, name="home"),
    path("accounts/signup/", views.signup, name="signup"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("samples/", views.sample_list, name="sample_list"),
    path("samples/add/", views.sample_create, name="sample_create"),
    path("samples/<int:pk>/edit/", views.sample_update, name="sample_update"),
    path("samples/<int:pk>/delete/", views.sample_delete, name="sample_delete"),
    path("samples/export/", views.sample_export, name="sample_export"),
    path("samples/import/", views.sample_import, name="sample_import"),
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls", namespace="rest_framework")),
    path("predict/", views.predict_iris, name="predict_iris"),
]
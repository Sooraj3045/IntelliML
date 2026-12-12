from django.urls import path
from . import views
urlpatterns = [
    path("health/", views.health),
    path("datasets/", views.datasets),
    path("datasets/<int:dataset_id>/preview/", views.dataset_preview),
    path("algorithms/", views.algorithms),
    path("experiments/", views.experiments),
]

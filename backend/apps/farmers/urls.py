from django.urls import path

from .views import FarmDetailView, FarmListCreateView

urlpatterns = [
    path("", FarmListCreateView.as_view(), name="farm-list-create"),
    path("<int:pk>/", FarmDetailView.as_view(), name="farm-detail"),
]
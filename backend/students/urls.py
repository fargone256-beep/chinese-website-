from django.urls import path
from .views import progress, register

urlpatterns = [
    path('students/register/', register),
    path('students/<uuid:internal_id>/progress/', progress),
]

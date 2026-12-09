from django.urls import path
from .views import start_attempt, submit_attempt, attempt_detail

urlpatterns = [
    path('attempts/start/', start_attempt),
    path('attempts/<int:attempt_id>/submit/', submit_attempt),
    path('attempts/<int:attempt_id>/', attempt_detail),
]

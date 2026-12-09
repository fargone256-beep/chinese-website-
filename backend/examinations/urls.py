from django.urls import path
from .views import active_attempt, attempt_detail, save_answers, start_attempt, submit_attempt

urlpatterns = [
    path('attempts/start/', start_attempt),
    path('attempts/active/', active_attempt),
    path('attempts/<int:attempt_id>/answers/', save_answers),
    path('attempts/<int:attempt_id>/submit/', submit_attempt),
    path('attempts/<int:attempt_id>/', attempt_detail),
]

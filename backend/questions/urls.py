from django.urls import path
from .views import grade_answers, question_list

urlpatterns = [
    path('questions/', question_list),
    path('questions/grade/', grade_answers),
]

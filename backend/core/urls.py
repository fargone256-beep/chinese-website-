"""
URL configuration for core project.
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def home(request):
    return JsonResponse({"status": "ok", "service": "HSK Masterclass API"})


urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/', include('students.urls')),
    path('api/', include('questions.urls')),
    path('api/', include('examinations.urls')),
]
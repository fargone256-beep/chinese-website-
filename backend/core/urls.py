"""
URL configuration for core project.
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path, re_path
from django.views.generic import TemplateView


def health(request):
    return JsonResponse({"status": "ok", "service": "HSK Masterclass API"})


urlpatterns = [
    path('api/health/', health),
    path('admin/', admin.site.urls),
    path('api/', include('students.urls')),
    path('api/', include('questions.urls')),
    path('api/', include('examinations.urls')),
    re_path(r'^(?!api/|admin/|static/).*$', TemplateView.as_view(template_name='index.html')),
]
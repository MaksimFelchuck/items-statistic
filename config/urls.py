"""
URL configuration for items-statistic project.
"""
from django.urls import path, include

urlpatterns = [
    path('api/', include('items.urls')),
]


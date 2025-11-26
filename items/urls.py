"""
URL configuration for items application.
"""
from django.urls import path
from .views import ItemListView, AvgPriceByCategoryView

app_name = 'items'

urlpatterns = [
    path('items/', ItemListView.as_view(), name='item-list'),
    path('stats/avg-price-by-category/', AvgPriceByCategoryView.as_view(), name='avg-price-by-category'),
]


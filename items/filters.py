"""
Filters for items application.
"""
import django_filters
from .models import Item


class ItemFilter(django_filters.FilterSet):
    """Filter for Item model supporting category and price range."""
    
    category = django_filters.CharFilter(field_name='category', lookup_expr='iexact')
    price_min = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    price_max = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    
    class Meta:
        model = Item
        fields = ['category', 'price_min', 'price_max']


"""
Views for items application.
"""
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.cache import cache
from django.db.models import Avg, Count
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter

from .models import Item
from .serializers import ItemSerializer, AvgPriceByCategorySerializer
from .filters import ItemFilter


class ItemListView(generics.ListAPIView):
    """
    GET /api/items
    List items with filtering by category and price range.
    Supports pagination.
    """
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ItemFilter
    ordering_fields = ['price', 'updated_at', 'name']
    ordering = ['-updated_at']


class AvgPriceByCategoryView(APIView):
    """
    GET /api/stats/avg-price-by-category
    Returns average price by category with caching.
    """
    
    CACHE_KEY = 'avg_price_by_category'
    CACHE_TIMEOUT = 300  # 5 minutes
    
    def get(self, request):
        # Try to get from cache
        cached_data = cache.get(self.CACHE_KEY)
        if cached_data is not None:
            return Response({
                'cached': True,
                'data': cached_data
            })
        
        # Calculate statistics
        stats = Item.objects.values('category').annotate(
            avg_price=Avg('price'),
            count=Count('id')
        ).order_by('category')
        
        serializer = AvgPriceByCategorySerializer(stats, many=True)
        data = serializer.data
        
        # Cache the result
        cache.set(self.CACHE_KEY, data, self.CACHE_TIMEOUT)
        
        return Response({
            'cached': False,
            'data': data
        })


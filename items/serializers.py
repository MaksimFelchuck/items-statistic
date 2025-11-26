"""
Serializers for items application.
"""
from rest_framework import serializers
from .models import Item


class ItemSerializer(serializers.ModelSerializer):
    """Serializer for Item model."""
    
    class Meta:
        model = Item
        fields = ['id', 'name', 'category', 'price', 'updated_at', 'created_at']
        read_only_fields = ['id', 'created_at']


class AvgPriceByCategorySerializer(serializers.Serializer):
    """Serializer for average price by category statistics."""
    category = serializers.CharField()
    avg_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    count = serializers.IntegerField()


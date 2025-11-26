"""
Models for items application.
"""
from django.db import models


class Item(models.Model):
    """
    Item model representing a product with its statistics.
    """
    name = models.CharField(max_length=255, db_index=True)
    category = models.CharField(max_length=100, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, db_index=True)
    updated_at = models.DateTimeField()
    
    # Technical fields
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'items'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['category', 'price']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.category})"


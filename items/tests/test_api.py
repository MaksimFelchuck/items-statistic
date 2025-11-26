"""
Tests for API endpoints.
"""
import pytest
from decimal import Decimal
from django.utils import timezone
from rest_framework.test import APIClient
from items.models import Item


@pytest.fixture
def api_client():
    """Fixture for API client."""
    return APIClient()


@pytest.fixture
def sample_items(db):
    """Fixture to create sample items in the database."""
    items = [
        Item(name='Laptop', category='Electronics', price=Decimal('1000.00'), updated_at=timezone.now()),
        Item(name='Mouse', category='Electronics', price=Decimal('50.00'), updated_at=timezone.now()),
        Item(name='Python Book', category='Books', price=Decimal('30.00'), updated_at=timezone.now()),
        Item(name='Django Book', category='Books', price=Decimal('40.00'), updated_at=timezone.now()),
        Item(name='Desk', category='Furniture', price=Decimal('300.00'), updated_at=timezone.now()),
    ]
    Item.objects.bulk_create(items)
    return items


@pytest.mark.django_db
class TestItemListAPI:
    """Test filtering in /api/items endpoint."""
    
    def test_get_all_items(self, api_client, sample_items):
        """Test retrieving all items without filters."""
        response = api_client.get('/api/items/')
        
        assert response.status_code == 200
        assert 'results' in response.data or isinstance(response.data, list)
        
        # Check we have items
        results = response.data.get('results', response.data)
        assert len(results) >= 5
    
    def test_filter_by_category(self, api_client, sample_items):
        """Test filtering items by category."""
        response = api_client.get('/api/items/', {'category': 'Books'})
        
        assert response.status_code == 200
        results = response.data.get('results', response.data)
        
        # Should get 2 books
        assert len(results) == 2
        for item in results:
            assert item['category'].lower() == 'books'
    
    def test_filter_by_price_min(self, api_client, sample_items):
        """Test filtering items by minimum price."""
        response = api_client.get('/api/items/', {'price_min': 100})
        
        assert response.status_code == 200
        results = response.data.get('results', response.data)
        
        # Should get items with price >= 100 (Laptop and Desk)
        assert len(results) >= 2
        for item in results:
            assert Decimal(item['price']) >= Decimal('100.00')
    
    def test_filter_by_price_max(self, api_client, sample_items):
        """Test filtering items by maximum price."""
        response = api_client.get('/api/items/', {'price_max': 50})
        
        assert response.status_code == 200
        results = response.data.get('results', response.data)
        
        # Should get items with price <= 50 (Mouse and Books)
        assert len(results) >= 3
        for item in results:
            assert Decimal(item['price']) <= Decimal('50.00')
    
    def test_filter_by_price_range(self, api_client, sample_items):
        """Test filtering items by price range."""
        response = api_client.get('/api/items/', {'price_min': 30, 'price_max': 100})
        
        assert response.status_code == 200
        results = response.data.get('results', response.data)
        
        # Should get items with 30 <= price <= 100 (Mouse and both Books)
        assert len(results) >= 3
        for item in results:
            price = Decimal(item['price'])
            assert Decimal('30.00') <= price <= Decimal('100.00')
    
    def test_filter_combined(self, api_client, sample_items):
        """Test combined filtering by category and price."""
        response = api_client.get('/api/items/', {
            'category': 'Electronics',
            'price_min': 100
        })
        
        assert response.status_code == 200
        results = response.data.get('results', response.data)
        
        # Should get only Laptop
        assert len(results) == 1
        assert results[0]['name'] == 'Laptop'


@pytest.mark.django_db
class TestStatsAPI:
    """Test statistics endpoint."""
    
    def test_avg_price_by_category(self, api_client, sample_items):
        """Test average price by category endpoint."""
        response = api_client.get('/api/stats/avg-price-by-category/')
        
        assert response.status_code == 200
        assert 'data' in response.data
        
        data = response.data['data']
        assert len(data) == 3  # Electronics, Books, Furniture
        
        # Find Electronics category
        electronics = next(item for item in data if item['category'] == 'Electronics')
        assert Decimal(electronics['avg_price']) == Decimal('525.00')  # (1000 + 50) / 2
        
        # Find Books category
        books = next(item for item in data if item['category'] == 'Books')
        assert Decimal(books['avg_price']) == Decimal('35.00')  # (30 + 40) / 2
    
    def test_avg_price_caching(self, api_client, sample_items):
        """Test that statistics are cached."""
        from django.core.cache import cache
        
        # Clear cache before test
        cache.clear()
        
        # First request - not cached
        response1 = api_client.get('/api/stats/avg-price-by-category/')
        assert response1.status_code == 200
        assert response1.data['cached'] is False
        
        # Second request - should be cached
        response2 = api_client.get('/api/stats/avg-price-by-category/')
        assert response2.status_code == 200
        assert response2.data['cached'] is True
        
        # Data should be the same
        assert response1.data['data'] == response2.data['data']


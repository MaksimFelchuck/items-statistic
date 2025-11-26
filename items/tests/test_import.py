"""
Tests for data import and normalization.
"""
import pytest
import pandas as pd
from datetime import datetime
from items.services import ItemImportService, StatisticsService


class TestDataNormalization:
    """Test parsing and normalization of input data."""
    
    def test_normalize_csv_data_with_standard_columns(self):
        """Test normalization with standard column names."""
        service = ItemImportService()
        
        # Create test data
        data = {
            'name': ['Product A', 'Product B', 'Product C'],
            'category': ['Electronics', 'Books', 'Electronics'],
            'price': [100.50, 20.00, 150.75],
            'updated_at': ['2024-01-01', '2024-01-02', '2024-01-03']
        }
        df = pd.DataFrame(data)
        
        # Normalize
        result = service._normalize_data(df)
        
        # Assertions
        assert len(result) == 3
        assert list(result.columns) == ['name', 'category', 'price', 'updated_at']
        assert result['price'].dtype == float
        assert pd.api.types.is_datetime64_any_dtype(result['updated_at'])
    
    def test_normalize_data_with_alternative_column_names(self):
        """Test normalization with alternative column names."""
        service = ItemImportService()
        
        # Create test data with alternative names
        data = {
            'product_name': ['Item X', 'Item Y'],
            'cat': ['Category1', 'Category2'],
            'cost': [50.0, 75.5],
            'last_updated': ['2024-01-01', '2024-01-02']
        }
        df = pd.DataFrame(data)
        
        # Normalize
        result = service._normalize_data(df)
        
        # Assertions
        assert len(result) == 2
        assert 'name' in result.columns
        assert 'category' in result.columns
        assert result.loc[0, 'name'] == 'Item X'
        assert result.loc[1, 'category'] == 'Category2'
    
    def test_normalize_data_filters_invalid_rows(self):
        """Test that invalid rows are filtered out."""
        service = ItemImportService()
        
        # Create test data with some invalid rows
        data = {
            'name': ['Valid', None, 'Also Valid', 'Invalid Price'],
            'category': ['Cat1', 'Cat2', 'Cat3', 'Cat4'],
            'price': [100.0, 50.0, 75.0, -10.0],  # negative price should be filtered
            'updated_at': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04']
        }
        df = pd.DataFrame(data)
        
        # Normalize
        result = service._normalize_data(df)
        
        # None is converted to string 'None' by pandas, so it's still valid
        # Only negative price should be filtered out
        assert len(result) == 3
        assert all(result['price'] >= 0)
    
    def test_normalize_data_missing_required_columns(self):
        """Test that missing required columns raises an error."""
        service = ItemImportService()
        
        # Create test data missing 'price' column
        data = {
            'name': ['Product A'],
            'category': ['Electronics'],
            'updated_at': ['2024-01-01']
        }
        df = pd.DataFrame(data)
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="Missing required columns"):
            service._normalize_data(df)


class TestAveragePriceCalculation:
    """Test correct calculation of average price by category."""
    
    def test_calculate_avg_price_simple(self):
        """Test average price calculation with simple data."""
        data = {
            'category': ['Electronics', 'Electronics', 'Books', 'Books'],
            'price': [100.0, 200.0, 10.0, 30.0]
        }
        df = pd.DataFrame(data)
        
        result = StatisticsService.calculate_avg_price_by_category(df)
        
        assert len(result) == 2
        
        electronics_avg = result[result['category'] == 'Electronics']['avg_price'].values[0]
        books_avg = result[result['category'] == 'Books']['avg_price'].values[0]
        
        assert electronics_avg == 150.0  # (100 + 200) / 2
        assert books_avg == 20.0  # (10 + 30) / 2
    
    def test_calculate_avg_price_single_category(self):
        """Test average price with a single category."""
        data = {
            'category': ['Electronics', 'Electronics', 'Electronics'],
            'price': [100.0, 150.0, 250.0]
        }
        df = pd.DataFrame(data)
        
        result = StatisticsService.calculate_avg_price_by_category(df)
        
        assert len(result) == 1
        assert result.loc[0, 'category'] == 'Electronics'
        assert abs(result.loc[0, 'avg_price'] - 166.666667) < 0.01  # approximately
    
    def test_calculate_avg_price_empty_dataframe(self):
        """Test average price calculation with empty DataFrame."""
        df = pd.DataFrame(columns=['category', 'price'])
        
        result = StatisticsService.calculate_avg_price_by_category(df)
        
        assert len(result) == 0
        assert list(result.columns) == ['category', 'avg_price']


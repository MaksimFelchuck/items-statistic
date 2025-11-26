"""
Services for importing and processing item data.
"""
import logging
import requests
import pandas as pd
from datetime import datetime
from django.utils import timezone
from django.db import transaction
from django.core.cache import cache

from .models import Item

logger = logging.getLogger('items')


class ItemImportService:
    """
    Service for importing items from external sources.
    Handles CSV and JSON formats using Pandas.
    """
    
    def __init__(self, source_url=None):
        from django.conf import settings
        self.source_url = source_url or settings.DATA_SOURCE_URL
    
    def import_from_source(self):
        """
        Main import method - idempotent.
        Returns: dict with import statistics
        """
        logger.info(f"Starting import from: {self.source_url}")
        
        try:
            # Download data
            df = self._load_data()
            
            # Normalize data
            df = self._normalize_data(df)
            
            # Import to database
            stats = self._import_to_db(df)
            
            # Invalidate cache
            self._invalidate_cache()
            
            logger.info(f"Import completed: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Import failed: {str(e)}", exc_info=True)
            raise
    
    def _load_data(self):
        """Load data from URL or local file (CSV or JSON)."""
        # Handle local file
        if self.source_url.startswith('file://'):
            file_path = self.source_url.replace('file://', '')
            if file_path.endswith('.json'):
                df = pd.read_json(file_path)
            else:
                df = pd.read_csv(file_path)
        else:
            # Load from URL
            response = requests.get(self.source_url, timeout=30)
            response.raise_for_status()
            
            content_type = response.headers.get('content-type', '')
            
            if 'json' in content_type.lower():
                df = pd.read_json(response.content)
            else:
                # Assume CSV
                from io import StringIO
                df = pd.read_csv(StringIO(response.text))
        
        logger.info(f"Loaded {len(df)} rows from source")
        return df
    
    def _normalize_data(self, df):
        """
        Normalize data to required schema:
        name, category, price, updated_at
        """
        # Create a copy
        df = df.copy()
        
        # Map common column names to our schema
        column_mapping = {
            'product_name': 'name',
            'product': 'name',
            'item_name': 'name',
            'cat': 'category',
            'category_name': 'category',
            'cost': 'price',
            'amount': 'price',
            'update_date': 'updated_at',
            'last_updated': 'updated_at',
            'date': 'updated_at',
        }
        
        # Rename columns if needed
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns and new_name not in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)
        
        # Verify required columns
        required_columns = ['name', 'category', 'price', 'updated_at']
        missing = [col for col in required_columns if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        
        # Clean and convert data types
        df['name'] = df['name'].astype(str).str.strip()
        df['category'] = df['category'].astype(str).str.strip()
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        
        # Convert updated_at to datetime with timezone awareness
        df['updated_at'] = pd.to_datetime(df['updated_at'], errors='coerce', utc=True)
        
        # Drop rows with invalid data
        df = df.dropna(subset=['name', 'category', 'price', 'updated_at'])
        
        # Filter out negative prices
        df = df[df['price'] >= 0]
        
        logger.info(f"Normalized data: {len(df)} valid rows")
        return df[required_columns]
    
    def _import_to_db(self, df):
        """
        Import data to database in an idempotent way.
        Uses name+category as natural key for upsert.
        """
        created_count = 0
        updated_count = 0
        
        with transaction.atomic():
            for _, row in df.iterrows():
                obj, created = Item.objects.update_or_create(
                    name=row['name'],
                    category=row['category'],
                    defaults={
                        'price': row['price'],
                        'updated_at': row['updated_at'],
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    updated_count += 1
        
        return {
            'created': created_count,
            'updated': updated_count,
            'total': created_count + updated_count,
        }
    
    def _invalidate_cache(self):
        """Invalidate cached statistics."""
        cache.delete('avg_price_by_category')
        logger.info("Cache invalidated")


class StatisticsService:
    """Service for calculating item statistics."""
    
    @staticmethod
    def calculate_avg_price_by_category(df):
        """
        Calculate average price by category using Pandas.
        
        Args:
            df: DataFrame with 'category' and 'price' columns
            
        Returns:
            DataFrame with category and avg_price
        """
        if df.empty:
            return pd.DataFrame(columns=['category', 'avg_price'])
        
        result = df.groupby('category')['price'].mean().reset_index()
        result.columns = ['category', 'avg_price']
        return result


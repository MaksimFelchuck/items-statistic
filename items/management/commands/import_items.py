"""
Management command to import items from external source.
"""
from django.core.management.base import BaseCommand
from items.services import ItemImportService


class Command(BaseCommand):
    help = 'Import items from external data source'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            default='file:///app/data/sample_items.csv',
            help='URL or file path of the data source (CSV or JSON). Default: local sample CSV',
        )
    
    def handle(self, *args, **options):
        source_url = options.get('source')
        
        self.stdout.write(self.style.WARNING('Starting import...'))
        
        try:
            service = ItemImportService(source_url=source_url)
            stats = service.import_from_source()
            
            self.stdout.write(self.style.SUCCESS(
                f'Import completed successfully!\n'
                f'Created: {stats["created"]}\n'
                f'Updated: {stats["updated"]}\n'
                f'Total: {stats["total"]}'
            ))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Import failed: {str(e)}'))
            raise


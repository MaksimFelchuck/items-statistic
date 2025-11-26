"""
Celery configuration for items-statistic project.
"""
import os
from celery import Celery
from celery.schedules import crontab
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# Configure periodic tasks
@app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    from django.conf import settings
    
    # Schedule import every N minutes
    sender.add_periodic_task(
        settings.IMPORT_SCHEDULE_MINUTES * 60.0,
        import_items_task.s(),
        name='import-items-periodically'
    )

@app.task
def import_items_task():
    """Periodic task to import items."""
    from items.services import ItemImportService
    service = ItemImportService()
    return service.import_from_source()


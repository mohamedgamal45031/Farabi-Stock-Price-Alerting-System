import os
from celery import Celery
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_alerting_system.settings')

app = Celery('stock_alerting_system')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat schedule for periodic tasks
app.conf.beat_schedule = {
    'fetch-stock-data': {
        'task': 'stocks.tasks.fetch_all_stock_data',
        'schedule': 300.0,  # Run every 5 minutes
    },
    'check-alerts': {
        'task': 'alerts.tasks.check_all_alerts',
        'schedule': 60.0,  # Run every minute
    },
    'cleanup-old-data': {
        'task': 'alerts.tasks.cleanup_old_data',
        'schedule': 86400.0,  # Run daily
    },
}

app.conf.timezone = 'UTC'


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')

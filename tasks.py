import os
from celery import Celery

# 1. Initialize the app
app = Celery('symplichain', broker='redis://localhost:6379/0')

# 2. Performance & Fairness Settings
app.conf.worker_prefetch_multiplier = 1
app.conf.task_acks_late = True

# 3. Define the dedicated queue
app.conf.task_routes = {
    'tasks.process_external_api_request': {'queue': 'api_gateway'},
}

# 4. CRITICAL CHANGE: Explicitly include your tasks file
# This replaces autodiscover_tasks() for a standalone folder setup
app.conf.imports = ('tasks',)

# Optional: keep this if you plan to move to Django later
app.autodiscover_tasks()
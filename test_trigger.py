import random
import logging
from celery_app import app

logger = logging.getLogger(__name__)


@app.task(
    bind=True,
    name='tasks.process_external_api_request',
    # --- Part 1.3: Enforce the Global Rate Limit (3 requests per second) ---
    rate_limit='3/s',
    max_retries=5
)
def process_external_api_request(self, customer_id, payload):
    """
    Processes external API requests with strict rate limiting
    and exponential backoff for resilience.
    """
    try:
        # --- Conceptual API Logic ---
        # In a real-world scenario, you would use: requests.post(url, json=payload)
        logger.info(f"Processing request for Customer: {customer_id}")

        # Simulate a successful response
        return {"status": "success", "customer": customer_id}

    except Exception as exc:
        # --- Part 1.5: Handle Failures with Exponential Backoff + Jitter ---
        # Calculation: 2^retries + random jitter (prevents thundering herd)
        jitter = random.uniform(0, 1.5)
        delay = (2 ** self.request.retries) + jitter

        logger.warning(f"API Failed. Retrying for {customer_id} in {delay:.2f}s...")

        raise self.retry(exc=exc, countdown=delay)
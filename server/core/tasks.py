import logging

from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task()
def say_hello_task(message):
    logger.info(message)

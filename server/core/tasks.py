import logging

from django_tasks import task

logger = logging.getLogger(__name__)


@task()
def say_hello_task(message):
    logger.info(message)

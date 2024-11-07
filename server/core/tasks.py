import gzip
import logging

from core.models import Import
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone
from django_tasks import task
from tablib import Dataset

from example.resources import BookResource

logger = logging.getLogger(__name__)


@task()
def say_hello_task(message):
    logger.info(message)


@task()
def import_task(import_id):
    logger.debug("running import task (id='%s')", import_id)
    with transaction.atomic():
        imp = Import.objects.get(id=import_id)
        imp.status = Import.PROCESSING
        imp.save()
        dataset = _load_dataset(imp)
        import_resource = BookResource()
        try:
            result = import_resource.import_data(
                dataset,
                use_transactions=False,
                collect_failed_rows=True,
                raise_errors=True,
                dry_run=False,
            )
            imp.message = result.totals
            imp.status = Import.COMPLETED
        except Exception as e:
            logger.exception(str(e))
            imp.status = Import.FAILED
        imp.save()


def _load_dataset(log):
    logger.debug("reading contents of file '%s'", log.file.name)
    start = timezone.now()
    if log.file.name.endswith(".gz"):
        logger.debug("reading gzipped bytes")
        with gzip.open(default_storage.open(log.file.name, "rb")) as f:
            file_contents = f.read()
            dataset = Dataset().load(file_contents.decode(), format="csv")
    else:
        dataset = Dataset().load(
            default_storage.open(log.file.name, "rb").read().decode(), format="csv"
        )
    logger.debug("read %s lines in %s", len(dataset), str(timezone.now() - start))
    return dataset

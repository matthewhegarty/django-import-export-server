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
def import_task(import_id, **kwargs):
    dry_run = kwargs.get("dry_run", False)
    logger.info("running import task (id='%s') (dry_run=%s)", import_id, dry_run)
    with transaction.atomic():
        # there's a risk that another process has changed status before we got here
        # so only load object in SUBMITTED state
        imp = Import.objects.get(id=import_id, status=Import.SUBMITTED)
        imp.status = Import.PROCESSING
        imp.save()
        dataset = _load_dataset(imp)
        import_resource = BookResource()
        try:
            result = import_resource.import_data(
                dataset,
                use_transactions=False,
                collect_failed_rows=True,
                raise_errors=False,
                dry_run=dry_run,
            )
            from prettytable import PrettyTable

            x = PrettyTable()
            x.field_names = ["Message"]
            for err_row in result.error_rows:
                cols = []
                for col in err_row.errors:
                    cols.append([repr(col)])
                x.add_row(cols)

            imp.message = result.totals
            imp.extra = x.get_html_string(
                attributes={"name": "table", "class": "table-sm"}
            )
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

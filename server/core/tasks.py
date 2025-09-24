import gzip
import logging

from core.models import Import
from django.core.files.storage import default_storage
from django.db import transaction
from django.utils import timezone
from django_tasks import task
from prettytable import PrettyTable
from tablib import Dataset

from example.resources import AuthorResource, BookResource

logger = logging.getLogger(__name__)


@task()
def say_hello_task(message):
    logger.info(message)


@task()
def import_task(import_id, **kwargs):
    dry_run = kwargs.get("dry_run", False)
    logger.info("running import task (id='%s') (dry_run=%s)", import_id, dry_run)

    # there's a risk that another process has changed status before we got here
    # so only load object in SUBMITTED state
    try:
        imp = Import.objects.get(id=import_id, status=Import.SUBMITTED)
        logger.debug("read import object with id=%s", imp.id)
        imp.status = Import.PROCESSING
        imp.started = timezone.now()
        imp.save()
        dataset = _load_dataset(imp)
        import_resource = _get_resource_class(imp.filename)()
    except Exception as e:
        logger.exception("import failed during initialization")
        # Try to get the import object to mark it as failed
        try:
            imp = Import.objects.get(id=import_id)
            imp.message = f"Failed during initialization: {str(e)}"
            imp.status = Import.FAILED
            imp.completed = timezone.now()
            if imp.started:
                imp.duration = imp.completed - imp.started
            imp.save()
        except Exception:
            logger.exception("Could not mark import as failed")
        _submit_next_job()
        return

    try:
        logger.debug(
            "%s: starting import (status=%s)", imp.id, imp.get_status_display()
        )
        result = import_resource.import_data(
            dataset,
            use_transactions=False,
            collect_failed_rows=True,
            raise_errors=False,
            dry_run=dry_run,
        )
        logger.debug(
            "%s: completed import (status=%s)", imp.id, imp.get_status_display()
        )
        imp.message = result.totals
        imp.invalid_text = _get_invalid_text(result.invalid_rows)
        imp.error_text = _get_error_text(result.error_rows)
        imp.status = Import.COMPLETED
    except Exception as e:
        logger.exception("import failed during processing")
        imp.message = str(e)
        imp.status = Import.FAILED

    imp.completed = timezone.now()
    imp.duration = imp.completed - imp.started
    imp.save()

    _submit_next_job()


def _get_invalid_text(invalid_rows):
    t = PrettyTable()
    t.field_names = ["Message"]
    for err_row in invalid_rows:
        cols = []
        s = f"row {err_row.number}: "
        for field, msg in err_row.error.error_dict.items():
            s += f"{field}: {msg} ({err_row.values})"
            cols.append([s])
        t.add_row(cols)

    return t.get_html_string(attributes={"name": "table", "class": "table-sm"})


def _get_error_text(error_rows):
    t = PrettyTable()
    t.field_names = ["Message"]
    for err_row in error_rows:
        cols = []
        for col in err_row.errors:
            cols.append([repr(col)])
        t.add_row(cols)

    return t.get_html_string(attributes={"name": "table", "class": "table-sm"})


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


def _submit_next_job():
    logger.debug("looking for next uploaded job to submit")
    imports = (
        Import.objects.select_for_update()
        .filter(status=Import.UPLOADED)
        .order_by("created")
    )
    with transaction.atomic():
        imp = imports.first()
        logger.info("read active imports with id=%s", imp.id)
        try:
            logger.debug("(%s): submitting import job via celery", imp.id)
            imp.status = Import.SUBMITTED
            imp.save()
            import_task.enqueue(imp.id)
        except Exception:
            logger.exception("failed to enqueue job")
            imp.status = Import.FAILED
            imp.save()


def _get_resource_class(filename):
    if filename.startswith("book"):
        return BookResource
    if filename.startswith("author"):
        return AuthorResource
    return None

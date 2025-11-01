# django-import-export-server

This is a toy project to demonstrate drag-and-drop / batch processing of imports using [django-tasks](https://github.com/RealOrangeOne/django-tasks).

The test application is from [django-import-export](https://django-import-export.readthedocs.io/en/latest/installation.html#example-app).
Test data is available [here](https://github.com/django-import-export/django-import-export/tree/main/tests/core/exports).
- use author.csv and books.csv

### Development

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements/base.txt
```

### Docker

```
docker compose up --build
docker compose exec server bash
./manage.py createsuperuser
```

### Import

- Batch upload interface http://localhost:8000/import/
- Admin site http://localhost:8000/admin/

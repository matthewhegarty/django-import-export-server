# django-import-export-server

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

http://localhost:8000/import/

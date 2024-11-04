#!/usr/bin/env bash
set -e
echo "entrypoint.sh"

./manage.py migrate --settings=${DJANGO_SETTINGS_MODULE}

if [[ ${DJANGO_SETTINGS_MODULE} = "config.settings.base" ]]; then
    echo "starting local server..."
    gunicorn --workers=1 \
        --threads=1 \
        --worker-class=gthread \
        --log-file=- \
        --bind 0.0.0.0:8000 \
        --limit-request-line 8000 \
        config.wsgi:application
fi

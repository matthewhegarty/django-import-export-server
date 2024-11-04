#!/bin/bash

# Starts a celery worker process

set -o errexit

echo "starting local celery worker..."
# running >1 with concurrency can cause memory issues
celery --workdir /home/app/server/ --app=server.core.celeryapp:app worker --loglevel=INFO \
  --without-mingle --concurrency 1 --pool=solo

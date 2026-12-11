#!/bin/sh
# Roda a cada início do container: atualiza o banco e sobe o gunicorn na porta 80.
set -e

python manage.py migrate --no-input
python manage.py createcachetable

exec gunicorn sistemapotimaker.wsgi:application \
  --bind 0.0.0.0:80 \
  --workers 2 --threads 2 \
  --timeout 60 \
  --access-logfile - --error-logfile -

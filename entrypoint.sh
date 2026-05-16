#!/bin/sh
set -e

echo "==> Running migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput

echo "==> Initializing draw data..."
python manage.py init_draw || true

echo "==> Starting gunicorn..."
exec gunicorn lotto_project.wsgi:application --bind 0.0.0.0:8000

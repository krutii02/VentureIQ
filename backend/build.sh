#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate

# Seed demo accounts, startups, and investors only on a fresh empty database
python manage.py shell -c "from django.contrib.auth.models import User; from django.core.management import call_command; call_command('setup_production') if not User.objects.exists() else print('Database already seeded; skipping setup_production.')"

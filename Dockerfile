FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 DJANGO_SETTINGS_MODULE=config.production
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN DATABASE_URL=sqlite:///:memory: DJANGO_SECRET_KEY=collectstatic-only python manage.py collectstatic --noinput
CMD ["sh", "-c", "python manage.py migrate --noinput && python bootstrap_admin.py && exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-10000}"]

FROM python:3.13-slim
ENV PYTHONUNBUFFERED 1
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-prod.txt /app/requirements-prod.txt
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY . /app

# Create logs directory
RUN mkdir -p /app/logs && chmod 777 /app/logs

# Remove .env file if present (secrets should be injected)
RUN rm -f /app/.env

EXPOSE 8000

CMD ["gunicorn", "college_management_system.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]

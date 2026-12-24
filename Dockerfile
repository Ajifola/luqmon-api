
# Python base image
FROM python:3.12-slim

# Python runtime settings
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Working directory
WORKDIR /app

# Copy and install dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Create non-root application user
RUN useradd --create-home --shell /usr/sbin/nologin appuser

# Copy all application modules
COPY --chown=appuser:appuser app.py config.py db.py auth_utils.py extensions.py ./
COPY --chown=appuser:appuser routes/ ./routes/

# Run as non-root user
USER appuser

# API port
EXPOSE 3003

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3003/health')"

# Start application
CMD ["gunicorn", "--bind", "0.0.0.0:3003", "--workers", "2", "app:app"]

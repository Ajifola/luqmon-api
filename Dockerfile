
# Use Python 3.12 as the base image
FROM python:3.12-slim

# Set the working directory
WORKDIR /app

# Copy dependency list
COPY requirements.txt .

# Install Python dependencies
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir --upgrade pip setuptools \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir --upgrade setuptools

# Create a non-root user
RUN useradd --create-home --shell /usr/sbin/nologin appuser

# Copy application files
COPY app.py db.py ./

# Run as a non-root user
USER appuser

# Expose the API port
EXPOSE 3003

# Check application health
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:3003/health')"

# Start Luqmon API
CMD ["gunicorn", "--bind", "0.0.0.0:3003", "--workers", "2", "app:app"]

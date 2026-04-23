# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY main.py .
COPY routes.py .
COPY config.py .
COPY database.py .

# Copy static files and templates
COPY static/ static/
COPY templates/ templates/

# Set environment variables with defaults
ENV APP_NAME="Banking Frontend Application"
ENV HOST=0.0.0.0
ENV PORT=8000
ENV DEBUG=True
ENV STATIC_DIR=static
ENV TEMPLATES_DIR=templates
ENV DATABASE_URL=""

# Expose port 8000
EXPOSE 8000

# Run uvicorn server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

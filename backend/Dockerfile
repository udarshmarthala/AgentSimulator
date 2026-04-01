FROM python:3.11-slim

WORKDIR /app

# WeasyPrint system dependencies
RUN apt-get update && apt-get install -y \
    fonts-liberation \
    libpango-1.0-0 \
    libcairo2 \
    libgdk-pixbuf2.0-0 \
    libffi-dev \
    shared-mime-info \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

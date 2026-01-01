FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

# Upgrade pip and install dependencies
RUN pip install --upgrade pip && \
    pip install \
      --default-timeout=300 \
      --retries 10 \
      --no-cache-dir \
      -r requirements.txt

COPY . .

RUN mkdir -p /app/data/input /app/data/output /app/logs /app/models

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app
ENV OPENCV_VIDEOIO_PRIORITY_MSMF=0

EXPOSE 8000

CMD ["python", "-m", "src.main"]

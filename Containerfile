FROM python:3.12-slim

WORKDIR /app

# Install dependencies first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY setup_db.py train_model.py predict.py scheduler.py ./

# DATA_DIR will be volume-mounted at runtime
ENV DATA_DIR=/app/data

# Create the data directory (will be overridden by volume)
RUN mkdir -p /app/data

CMD ["python", "-u", "scheduler.py"]

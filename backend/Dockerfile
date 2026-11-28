
FROM python:3.11-slim

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Install Chromium and its required system dependencies
RUN python -m playwright install --with-deps chromium

# Copy backend application
COPY . .

# Create screenshots directory
RUN mkdir -p screenshots

# Start FastAPI server
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]

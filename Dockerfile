FROM python:3.15-slim

# tzdata so that RUN_AT is interpreted in the TZ timezone (set in docker-compose.yml)
RUN apt-get update && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY Requests_functions.py storage.py routine.py extract.py ./

CMD ["python", "routine.py"]

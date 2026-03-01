FROM python:3.11-slim

WORKDIR /app

COPY api_gateway/app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY api_gateway/app/ .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

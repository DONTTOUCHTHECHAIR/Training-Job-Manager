#This Dockerfile is used for development only. DO NOT use during prod.

FROM python:3.11-slim

WORKDIR /backend

RUN apt-get update && apt-get install -y git

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

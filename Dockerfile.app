FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . /app
CMD ["uvicorn", "ingestion_app:app", "--host", "0.0.0.0", "--port", "8000"]

# Since i am submitting the assignment, When running different services in containers you will override CMD accordingly.
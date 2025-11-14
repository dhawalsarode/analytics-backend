# Website Analytics Backend

A clean and modular backend system designed to collect website analytics efficiently using a fast ingestion service, a background processor, and a reporting API.

## Overview

This project is built around three components:

### 1. **Ingestion Service (FastAPI)**
- Receives analytics events via `POST /event`
- Validates input
- Pushes events to a Redis queue
- Returns immediately (HTTP 202) without waiting for DB writes

### 2. **Background Processor**
- Listens to Redis queue using `BLPOP`
- Parses events and writes them into PostgreSQL
- Decouples ingestion from heavy I/O operations

### 3. **Reporting Service (FastAPI)**
- Exposes `GET /stats`
- Aggregates data per site and optional date
- Returns total views, unique users, and top paths

---

## Architecture Diagram

                        ┌──────────────────────┐
                        │  Client Websites     │
                        │ (send /event calls)  │
                        └──────────┬───────────┘
                                   │
                                   ▼
                      ┌──────────────────────────┐
                      │ Ingestion API (FastAPI)  │
                      │ POST /event              │
                      │ - Validates request      │
                      │ - Pushes to Redis queue  │
                      └──────────┬───────────────┘
                                 │ (RPUSH)
                                 ▼
                       ┌────────────────────┐
                       │ Redis Queue        │
                       │ events_queue       │
                       └──────────┬─────────┘
                                  │ (BLPOP)
                                  ▼
                     ┌────────────────────────────┐
                     │ Background Processor        │
                     │ - Consumes events           │
                     │ - Stores them in Postgres   │
                     └──────────┬──────────────────┘
                                │
                                ▼
                    ┌───────────────────────────┐
                    │ PostgreSQL Database        │
                    │ events table               │
                    └──────────┬────────────────┘
                               │
                               ▼
                   ┌─────────────────────────────┐
                   │ Reporting API (FastAPI)      │
                   │ GET /stats                   │
                   │ - Aggregates data            │
                   │ - Returns summaries          │
                   └──────────────────────────────┘

---

## Tech Stack

- **Python 3.11**
- **FastAPI**
- **Redis** (queue)
- **PostgreSQL**
- **SQLAlchemy**
- **Docker + Docker Compose**

---

## Running Locally (Without Docker)

1. Create virtual environment:
```
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```
pip install -r requirements.txt
```

3. Start services:
```
uvicorn ingestion_app:app --port 8000
uvicorn reporting_app:app --port 8001
python processor.py
```

Ensure Redis and Postgres are running locally.

---

## Running with Docker (Recommended)

```
docker-compose up --build
```

This will start:
- Postgres
- Redis
- Ingestion Service
- Reporting Service
- Processor Worker

---

## Testing

### Send an Event
```
curl -X POST http://localhost:8000/event   -H "Content-Type: application/json"   -d '{"site_id":"site-abc","event_type":"page_view","path":"/","user_id":"u1","timestamp":"2025-11-12T19:30:01Z"}'
```

### Get Stats
```
curl "http://localhost:8001/stats?site_id=site-abc"
```

---

## Database Schema

Table: **events**
- id (PK)
- site_id
- event_type
- path
- user_id
- timestamp
- raw (full JSON)

---

## Notes

- Designed for simplicity and fast ingestion.
- Can scale by horizontally scaling ingestion services or adding more processor workers.
- Can be extended with:
  - Redis Streams / Kafka
  - Daily aggregated tables
  - API authentication

---

## Author Name and Notes
 *Dhawal Sarode*
This codebase is intentionally straightforward and modular, mirroring how a real backend engineer would structure a 4–6 hour assignment. It is clean, production-friendly, and easy to extend.


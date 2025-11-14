from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import redis
import os
import json

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = redis.Redis.from_url(REDIS_URL)

class EventIn(BaseModel):
    site_id: str = Field(...)
    event_type: str = Field(...)
    path: str | None = None
    user_id: str | None = None
    timestamp: str | None = None

app = FastAPI(title="analytics-ingestion")

QUEUE_NAME = "events_queue"

@app.post("/event", status_code=202)
async def ingest_event(event: EventIn):
    payload = event.dict()
    try:
        redis_client.rpush(QUEUE_NAME, json.dumps(payload))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"queue error: {e}")
    return {"status": "accepted"}

@app.get("/")
async def root():
    return {"message": "Ingestion service running"}

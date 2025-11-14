import time
import os
import redis
import json
from db import SessionLocal, create_tables
from models import Event, Base
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = redis.Redis.from_url(REDIS_URL)
QUEUE_NAME = "events_queue"

create_tables(Base)

def process_loop():
    print("Processor started...")
    while True:
        try:
            item = redis_client.blpop(QUEUE_NAME, timeout=5)
            if not item:
                continue
            _, data = item
            ev = json.loads(data)

            ts = ev.get("timestamp")
            if ts:
                try:
                    parsed_ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                except:
                    parsed_ts = datetime.utcnow()
            else:
                parsed_ts = datetime.utcnow()

            db = SessionLocal()
            try:
                db_ev = Event(
                    site_id=ev["site_id"],
                    event_type=ev.get("event_type"),
                    path=ev.get("path"),
                    user_id=ev.get("user_id"),
                    timestamp=parsed_ts,
                    raw=json.dumps(ev)
                )
                db.add(db_ev)
                db.commit()
            except SQLAlchemyError as e:
                db.rollback()
                print("DB error:", e)
            finally:
                db.close()

        except Exception as exc:
            print("Processor error:", exc)
            time.sleep(1)

if __name__ == "__main__":
    process_loop()

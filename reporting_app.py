from fastapi import FastAPI, HTTPException
from typing import Optional
from db import SessionLocal, create_tables
from models import Base, Event
from sqlalchemy import func
from datetime import datetime

create_tables(Base)
app = FastAPI(title="analytics-reporting")

@app.get("/stats")
async def stats(site_id: str, date: Optional[str] = None):
    db = SessionLocal()
    try:
        if date:
            try:
                date_obj = datetime.fromisoformat(date).date()
            except:
                raise HTTPException(status_code=400, detail="Invalid date format")
            start = datetime.combine(date_obj, datetime.min.time())
            end = datetime.combine(date_obj, datetime.max.time())
            filters = [Event.site_id == site_id, Event.timestamp >= start, Event.timestamp <= end]
        else:
            filters = [Event.site_id == site_id]

        total_views = db.query(func.count()).select_from(Event).filter(*filters).scalar() or 0
        unique_users = db.query(func.count(func.distinct(Event.user_id))).filter(*filters).scalar() or 0
        top_rows = db.query(Event.path, func.count().label("views")).filter(*filters).group_by(Event.path).order_by(func.count().desc()).limit(10)

        top_paths = [{"path": r[0] or "<unknown>", "views": int(r[1])} for r in top_rows]

        return {
            "site_id": site_id,
            "date": date or None,
            "total_views": int(total_views),
            "unique_users": int(unique_users),
            "top_paths": top_paths,
        }
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "Reporting service running"}

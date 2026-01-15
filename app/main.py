from fastapi import FastAPI, Request, Header, HTTPException, Query
from fastapi import Response

from pydantic import BaseModel, Field
from typing import Optional
import hmac
import hashlib
import re
import sqlite3

from app.config import WEBHOOK_SECRET
from app.models import init_db, get_db_path
from app.storage import insert_message
from app.logger import setup_logger

logger = setup_logger()


app = FastAPI()

# Just time starting
@app.on_event("startup")
def startup():
    init_db()

# check health status 
@app.get("/health/live")
def health_live():
    return {"status": "live"}

@app.get("/health/ready")
def health_ready():
    return {"status": "ready"}

# Webhook model create
class WebhookMessage(BaseModel):
    message_id: str = Field(..., min_length=1)
    from_: str = Field(..., alias="from")
    to: str
    ts: str
    text: Optional[str] = Field(None, max_length=4096)

    def validate_numbers(self):
        pattern = r"^\+\d+$"
        if not re.match(pattern, self.from_):
            raise ValueError("Invalid from number")
        if not re.match(pattern, self.to):
            raise ValueError("Invalid to number")

# Webhook endpoint created
@app.post("/webhook")
async def webhook(
    request: Request,
    x_signature: str = Header(None)
):
    body = await request.body()
    logger.info("webhook received")
   

    if not x_signature:
        raise HTTPException(status_code=401, detail="invalid signature")

    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, x_signature):
        raise HTTPException(status_code=401, detail="invalid signature")

    try:
        payload = await request.json()
        msg = WebhookMessage(**payload)
        msg.validate_numbers()
    except Exception:
        raise HTTPException(status_code=422, detail="validation error")

    insert_message({
        "message_id": msg.message_id,
        "from": msg.from_,
        "to": msg.to,
        "ts": msg.ts,
        "text": msg.text
    })
    logger.info(f"message stored: {payload.message_id}")

    return {"status": "ok"}

#Get the message endpoint
@app.get("/messages")
def get_messages(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    from_: str | None = Query(None, alias="from"),
    to: str | None = None,
    q: str | None = None,
):
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    conditions = []
    params = []

    if from_:
        conditions.append("from_msisdn = ?")
        params.append(from_)

    if to:
        conditions.append("to_msisdn = ?")
        params.append(to)

    if q:
        conditions.append("text LIKE ?")
        params.append(f"%{q}%")

    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)

    # Count total messages after filtering
    count_query = f"SELECT COUNT(*) FROM messages {where_clause}"
    cursor.execute(count_query, params)
    total = cursor.fetchone()[0]

    # fetch paginated data
    data_query = f"""
        SELECT message_id, from_msisdn, to_msisdn, ts, text, created_at
        FROM messages
        {where_clause}
        ORDER BY created_at ASC
        LIMIT ? OFFSET ?
    """
    cursor.execute(data_query, params + [limit, offset])
    rows = cursor.fetchall()

    messages = [dict(row) for row in rows]

    conn.close()

    return {
        "total": total,
        "messages": messages
    }


# metrics endpoint creating
@app.get("/metrics")
def metrics():
    from app.storage import get_stats

    stats = get_stats()

    metrics_text = (
        f"messages_total {stats['total_messages']}\n"
        f"unique_senders_total {stats['unique_senders']}\n"
    )

    return Response(
        content=metrics_text,
        media_type="text/plain"
    )

    from app.storage import get_stats

    stats = get_stats()

    output = []
    output.append(f"messages_total {stats['total_messages']}")
    output.append(f"unique_senders_total {stats['unique_senders']}")

    return "\n".join(output)


# Get Stats
@app.get("/stats")
def get_stats():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Total messages
    cursor.execute("SELECT COUNT(*) FROM messages")
    total_messages = cursor.fetchone()[0]

    # Unique senders
    cursor.execute("SELECT COUNT(DISTINCT from_msisdn) FROM messages")
    unique_senders = cursor.fetchone()[0]

    # First timestamp
    cursor.execute("SELECT ts FROM messages ORDER BY ts ASC LIMIT 1")
    row = cursor.fetchone()
    first_ts = row["ts"] if row else None

    # Last timestamp
    cursor.execute("SELECT ts FROM messages ORDER BY ts DESC LIMIT 1")
    row = cursor.fetchone()
    last_ts = row["ts"] if row else None

    conn.close()

    return {
        "total_messages": total_messages,
        "unique_senders": unique_senders,
        "first_ts": first_ts,
        "last_ts": last_ts
    }





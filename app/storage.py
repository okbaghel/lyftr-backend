import sqlite3
from datetime import datetime
from app.models import get_db_path

def insert_message(message):
    """
    Insert message into SQLite DB.
    Returns "created" if new, "duplicate" if already exists.
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO messages
            (message_id, from_msisdn, to_msisdn, ts, text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            message["message_id"],
            message["from"],
            message["to"],
            message["ts"],
            message.get("text"),
            datetime.utcnow().isoformat() + "Z"
        ))

        conn.commit()
        return "created"

    except sqlite3.IntegrityError:
        return "duplicate"

    finally:
        conn.close()


def get_stats():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM messages")
    total_messages = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT from_msisdn) FROM messages")
    unique_senders = cursor.fetchone()[0]

    conn.close()

    return {
        "total_messages": total_messages,
        "unique_senders": unique_senders
    }

# Authored by ChatGPT for user kalhar108
import os, sqlite3
DATA_DIR = os.path.join(os.getcwd(), "data")
DB_PATH = os.path.join(DATA_DIR, "events.db")
os.makedirs(DATA_DIR, exist_ok=True)

def _get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def init_db():
    with _get_conn() as c:
        c.execute(
            '''CREATE TABLE IF NOT EXISTS events (
                delivery_id TEXT NOT NULL,
                event TEXT NOT NULL,
                action TEXT NOT NULL,
                issue_number INTEGER,
                ts TEXT NOT NULL,
                PRIMARY KEY (delivery_id, action)
            )'''
        )

def save_event(delivery_id, event, action, issue_number, ts):
    with _get_conn() as c:
        try:
            c.execute("INSERT INTO events (delivery_id,event,action,issue_number,ts) VALUES (?,?,?,?,?)",
                      (delivery_id,event,action,issue_number,ts))
            return True
        except sqlite3.IntegrityError:
            return False

def list_events(limit=20):
    with _get_conn() as c:
        rows = c.execute("SELECT delivery_id,event,action,issue_number,ts FROM events ORDER BY ts DESC LIMIT ?", (limit,)).fetchall()
    return [
        {"id": r[0], "event": r[1], "action": r[2], "issue_number": r[3], "timestamp": r[4]}
        for r in rows
    ]

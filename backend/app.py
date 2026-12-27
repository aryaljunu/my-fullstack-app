import os
import time
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_db():
    for _ in range(10):
        try:
            return psycopg2.connect(
                host=os.environ.get("DB_HOST", "db"),
                database=os.environ.get("DB_NAME", "appdb"),
                user=os.environ.get("DB_USER", "junu"),
                password=os.environ.get("DB_PASS", "secret123")
            )
        except Exception:
            time.sleep(2)
    raise Exception("Database connection failed")

# Create messages table on startup
conn = get_db()
cur = conn.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id SERIAL PRIMARY KEY,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT NOW()
    );
""")
conn.commit()
cur.close()
conn.close()

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "database": "postgresql-connected"})

@app.route("/messages", methods=["GET", "POST"])
def messages():
    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        data = request.get_json() or {}
        content = (data.get("content") or "").strip()
        if content:
            cur.execute("INSERT INTO messages (content) VALUES (%s);", (content,))
            conn.commit()

    cur.execute("SELECT id, content, TO_CHAR(created_at, 'HH24:MI:SS') FROM messages ORDER BY id DESC LIMIT 10;")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return jsonify([{"id": r[0], "content": r[1], "time": r[2]} for r in rows])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

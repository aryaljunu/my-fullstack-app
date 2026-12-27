import os
import time
import psycopg2
from flask import Flask, jsonify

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

# Create table on startup
conn = get_db()
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS api_logs (id SERIAL PRIMARY KEY, checked_at TIMESTAMP DEFAULT NOW());")
conn.commit()
cur.close()
conn.close()

@app.route("/health", methods=["GET"])
def health():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO api_logs DEFAULT VALUES;")
    conn.commit()
    cur.execute("SELECT COUNT(*) FROM api_logs;")
    total_calls = cur.fetchone()[0]
    cur.close()
    conn.close()
    return jsonify({
        "status": "ok",
        "service": "python-backend",
        "database": "postgresql-connected",
        "total_calls_saved": total_calls
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

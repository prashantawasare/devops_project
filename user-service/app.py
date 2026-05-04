from flask import Flask, request, jsonify
import psycopg2
import os
import hashlib

app = Flask(__name__)

def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "postgres"),
        database=os.environ.get("DB_NAME", "taskmanager"),
        user=os.environ.get("DB_USER", "admin"),
        password=os.environ.get("DB_PASSWORD", "admin123"),
        port=os.environ.get("DB_PORT", "5432")
    )

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            email VARCHAR(200) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "user-service"}), 200

@app.route("/users/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "username, email, password required"}), 400

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
            (username, email, password_hash)
        )
        user_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "User registered", "user_id": user_id}), 201
    except psycopg2.errors.UniqueViolation:
        return jsonify({"error": "Username or email already exists"}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/users/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username and password required"}), 400

    password_hash = hashlib.sha256(password.encode()).hexdigest()

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, username, email FROM users WHERE username=%s AND password_hash=%s",
            (username, password_hash)
        )
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            return jsonify({"message": "Login successful", "user_id": user[0], "username": user[1]}), 200
        return jsonify({"error": "Invalid credentials"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/users", methods=["GET"])
def list_users():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT id, username, email, created_at FROM users")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        users = [{"id": r[0], "username": r[1], "email": r[2], "created_at": str(r[3])} for r in rows]
        return jsonify({"users": users, "count": len(users)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def start():
    import time
    for attempt in range(10):
        try:
            init_db()
            print("Database initialized successfully")
            return
        except Exception as e:
            print(f"DB not ready (attempt {attempt+1}/10): {e}")
            time.sleep(3)
    raise RuntimeError("Could not connect to database after 10 attempts")

start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)

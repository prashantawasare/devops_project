from flask import Flask, request, jsonify
import psycopg2
import os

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
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            title VARCHAR(200) NOT NULL,
            description TEXT,
            status VARCHAR(50) DEFAULT 'pending',
            assigned_to VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "service": "task-service"}), 200

@app.route("/tasks", methods=["GET"])
def list_tasks():
    status_filter = request.args.get("status")
    try:
        conn = get_db()
        cur = conn.cursor()
        if status_filter:
            cur.execute(
                "SELECT id, title, description, status, assigned_to, created_at FROM tasks WHERE status=%s ORDER BY created_at DESC",
                (status_filter,)
            )
        else:
            cur.execute("SELECT id, title, description, status, assigned_to, created_at FROM tasks ORDER BY created_at DESC")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        tasks = [
            {"id": r[0], "title": r[1], "description": r[2], "status": r[3], "assigned_to": r[4], "created_at": str(r[5])}
            for r in rows
        ]
        return jsonify({"tasks": tasks, "count": len(tasks)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    title = data.get("title")
    description = data.get("description", "")
    assigned_to = data.get("assigned_to", "")

    if not title:
        return jsonify({"error": "title is required"}), 400

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO tasks (title, description, assigned_to) VALUES (%s, %s, %s) RETURNING id",
            (title, description, assigned_to)
        )
        task_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"message": "Task created", "task_id": task_id}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json()
    status = data.get("status")
    title = data.get("title")
    description = data.get("description")

    allowed_statuses = ["pending", "in-progress", "completed", "cancelled"]
    if status and status not in allowed_statuses:
        return jsonify({"error": f"status must be one of {allowed_statuses}"}), 400

    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """UPDATE tasks SET
                title = COALESCE(%s, title),
                description = COALESCE(%s, description),
                status = COALESCE(%s, status),
                updated_at = CURRENT_TIMESTAMP
               WHERE id = %s RETURNING id""",
            (title, description, status, task_id)
        )
        updated = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if updated:
            return jsonify({"message": "Task updated", "task_id": task_id}), 200
        return jsonify({"error": "Task not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM tasks WHERE id=%s RETURNING id", (task_id,))
        deleted = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if deleted:
            return jsonify({"message": "Task deleted"}), 200
        return jsonify({"error": "Task not found"}), 404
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
    app.run(host="0.0.0.0", port=5002, debug=False)

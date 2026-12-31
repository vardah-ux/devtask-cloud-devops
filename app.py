
import os
import sqlite3
from pathlib import Path
from datetime import date

from flask import Flask, jsonify, request, render_template
from database import get_db, init_db, init_app


PRIORITIES = ("Low", "Medium", "High")
STATUSES = ("Pending", "In Progress", "Completed")


def validate_task(data):

    if not isinstance(data, dict):
        return None, "A JSON object is required"

    title = data.get("title", "")
    description = data.get("description", "")
    priority = data.get("priority", "Medium")
    status = data.get("status", "Pending")
    deadline = data.get("deadline")

    if not isinstance(title, str) or not title.strip():
        return None, "Task title is required"

    title = title.strip()

    if len(title) > 200:
        return None, "Title must not exceed 200 characters"

    if not isinstance(description, str):
        return None, "Description must be text"

    if priority not in PRIORITIES:
        return None, "Invalid priority"

    if status not in STATUSES:
        return None, "Invalid status"

    if deadline == "":
        deadline = None

    if deadline is not None:
        try:
            if not isinstance(deadline, str):
                raise ValueError

            parsed_date = date.fromisoformat(deadline)

            if parsed_date.isoformat() != deadline:
                raise ValueError

        except ValueError:
            return None, "Deadline must use YYYY-MM-DD format"

    return {
        "title": title,
        "description": description,
        "priority": priority,
        "status": status,
        "deadline": deadline
    }, None


def create_app(test_config=None):

    app = Flask(__name__)

    app.config.from_mapping(
        DATABASE=os.environ.get(
            "DATABASE_PATH",
            str(Path(app.instance_path) / "devtask.db")
        )
    )

    if test_config is not None:
        app.config.update(test_config)

    Path(app.config["DATABASE"]).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    init_app(app)

    with app.app_context():
        init_db()

    # Homepage
    @app.route("/")
    def home():
        return render_template("index.html")

    # Application health check
    @app.route("/health")
    def health():

        try:
            get_db().execute(
                "SELECT 1 FROM tasks LIMIT 1"
            ).fetchone()

            return jsonify({
                "application": "DevTask",
                "status": "healthy",
                "database": "connected"
            }), 200

        except sqlite3.Error:

            app.logger.exception("Database health check failed")

            return jsonify({
                "application": "DevTask",
                "status": "unhealthy",
                "database": "unavailable"
            }), 503

    # Retrieve all tasks
    @app.route("/api/tasks", methods=["GET"])
    def get_tasks():

        tasks = get_db().execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

        return jsonify([
            dict(task) for task in tasks
        ]), 200

    # Create a task
    @app.route("/api/tasks", methods=["POST"])
    def create_task():

        data, error = validate_task(
            request.get_json(silent=True)
        )

        if error:
            return jsonify({"error": error}), 400

        db = get_db()

        cursor = db.execute(
            """
            INSERT INTO tasks
            (title, description, priority, status, deadline)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                data["title"],
                data["description"],
                data["priority"],
                data["status"],
                data["deadline"]
            )
        )

        db.commit()

        task = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

        return jsonify(dict(task)), 201

    # Retrieve an individual task
    @app.route("/api/tasks/<int:task_id>", methods=["GET"])
    def get_task(task_id):

        task = get_db().execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        if task is None:
            return jsonify({
                "error": "Task not found"
            }), 404

        return jsonify(dict(task)), 200

    # Edit an existing task
    @app.route("/api/tasks/<int:task_id>", methods=["PUT"])
    def update_task(task_id):

        data, error = validate_task(
            request.get_json(silent=True)
        )

        if error:
            return jsonify({"error": error}), 400

        db = get_db()

        cursor = db.execute(
            """
            UPDATE tasks
            SET title = ?,
                description = ?,
                priority = ?,
                status = ?,
                deadline = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data["title"],
                data["description"],
                data["priority"],
                data["status"],
                data["deadline"],
                task_id
            )
        )

        if cursor.rowcount == 0:
            db.rollback()
            return jsonify({
                "error": "Task not found"
            }), 404

        db.commit()

        task = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return jsonify(dict(task)), 200

    # Update task status
    @app.route(
        "/api/tasks/<int:task_id>/status",
        methods=["PATCH"]
    )
    def update_status(task_id):

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "error": "A JSON object is required"
            }), 400

        status = data.get("status")

        if status not in STATUSES:
            return jsonify({
                "error": "Invalid status"
            }), 400

        db = get_db()

        cursor = db.execute(
            """
            UPDATE tasks
            SET status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, task_id)
        )

        if cursor.rowcount == 0:
            db.rollback()
            return jsonify({
                "error": "Task not found"
            }), 404

        db.commit()

        task = db.execute(
            "SELECT * FROM tasks WHERE id = ?",
            (task_id,)
        ).fetchone()

        return jsonify(dict(task)), 200

    # Delete a task
    @app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
    def delete_task(task_id):

        db = get_db()

        cursor = db.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0:
            db.rollback()
            return jsonify({
                "error": "Task not found"
            }), 404

        db.commit()

        return jsonify({
            "message": "Task deleted successfully"
        }), 200

    # Dashboard statistics
    @app.route("/api/stats", methods=["GET"])
    def get_stats():

        db = get_db()

        rows = db.execute(
            """
            SELECT status, COUNT(*) AS count
            FROM tasks
            GROUP BY status
            """
        ).fetchall()

        counts = {
            row["status"]: row["count"]
            for row in rows
        }

        pending = counts.get("Pending", 0)
        in_progress = counts.get("In Progress", 0)
        completed = counts.get("Completed", 0)

        total = pending + in_progress + completed

        completion_percentage = (
            round((completed / total) * 100, 2)
            if total > 0 else 0
        )

        return jsonify({
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "completed": completed,
            "completion_percentage": completion_percentage
        }), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000)

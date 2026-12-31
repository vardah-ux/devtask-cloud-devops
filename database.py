
import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    """Create or retrieve the current database connection."""

    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"],
            timeout=10
        )

        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(error=None):
    """Close the database connection after a request."""

    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """Initialize the database using schema.sql."""

    db = get_db()

    schema_path = Path(__file__).resolve().parent / "schema.sql"

    with open(schema_path, "r", encoding="utf-8") as file:
        db.executescript(file.read())

    db.commit()


def init_app(app):
    """Register database cleanup with Flask."""

    app.teardown_appcontext(close_db)

import psycopg2
import psycopg2.extras
from flask import current_app, g


def get_connection():
    """One PostgreSQL connection per request, settings come from environment variables."""
    if "db" not in g:
        c = current_app.config
        g.db = psycopg2.connect(
            host=c["DB_HOST"], port=c["DB_PORT"], dbname=c["DB_NAME"],
            user=c["DB_USER"], password=c["DB_PASSWORD"],
            cursor_factory=psycopg2.extras.RealDictCursor,
        )
    return g.db


def close_connection(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

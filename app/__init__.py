import os

from flask import Flask

from .db import close_connection, get_connection
from .repositories import PostgresProductRepository


def create_app(repository=None):
    app = Flask(__name__)
    # All configuration comes from environment variables (set by Docker Compose from .env).
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-key"),
        DB_HOST=os.environ.get("DB_HOST", "localhost"),
        DB_PORT=int(os.environ.get("DB_PORT", "5432")),
        DB_NAME=os.environ.get("DB_NAME", "inventory"),
        DB_USER=os.environ.get("DB_USER", "inventory"),
        DB_PASSWORD=os.environ.get("DB_PASSWORD", ""),
    )
    # The controller only ever sees the abstract repository; tests inject an in-memory one.
    app.repo = repository or PostgresProductRepository(get_connection)
    app.teardown_appcontext(close_connection)

    from .routes import bp
    app.register_blueprint(bp)
    return app

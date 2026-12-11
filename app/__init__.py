import os
from pathlib import Path

from flask import Flask

from .db import close_db, init_db
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["DATABASE_PATH"] = os.environ.get("DATABASE_PATH", "data/transfers.db")
    if test_config:
        app.config.update(test_config)

    # build the database from the SQL files.
    if not Path(app.config["DATABASE_PATH"]).exists():
        init_db(app.config["DATABASE_PATH"])

    app.teardown_appcontext(close_db)
    app.register_blueprint(bp)
    return app
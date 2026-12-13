import os
from pathlib import Path
from uuid import uuid4

import pytest
import sqlalchemy as sa
from flask import Flask

from app import create_app
from app import db as _db
from app.config import TestingConfig

from .make_test_data import insert_test_data

ALEMBIC = Path(__file__).resolve().parent.parent.joinpath("alembic.ini").resolve()


@pytest.fixture(scope="session")
def app():
    # Use a private PostgreSQL schema for both migrations and endpoint calls.
    # This keeps test fixtures and cleanup away from other tables in the DB.
    url = sa.engine.make_url(os.getenv("TEST_DATABASE_URI", TestingConfig.TEST_DATABASE_URI))
    schema = f"ics_test_{uuid4().hex}"
    admin = sa.create_engine(url)
    with admin.begin() as conn:
        conn.execute(sa.schema.CreateSchema(schema))
    try:
        test_url = url.update_query_dict({"options": f"-csearch_path={schema}"})
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(TestingConfig, "SQLALCHEMY_DATABASE_URI", test_url)
            application = create_app("testing")
            with application.app_context():
                yield application
                _db.session.remove()
                _db.engine.dispose()
    finally:
        with admin.begin() as conn:
            conn.execute(sa.schema.DropSchema(schema, cascade=True))
        admin.dispose()


@pytest.fixture(scope="session")
def database(app: Flask):
    from alembic import command
    from alembic.config import Config

    config = Config(str(ALEMBIC))
    url = _db.engine.url.render_as_string(hide_password=False)
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    command.upgrade(config, "head")
    # Keep Flask-SQLAlchemy's request-scoped session, including Query.paginate.
    insert_test_data(_db.session)
    return _db


@pytest.fixture
def session(database):
    yield database.session
    database.session.remove()

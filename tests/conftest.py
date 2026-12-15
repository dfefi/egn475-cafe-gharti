import pytest
from werkzeug.security import generate_password_hash

import db
from app import app as flask_app


@pytest.fixture
def app(tmp_path):
    original_config = {
        key: flask_app.config[key]
        for key in ("DATABASE", "SECRET_KEY", "TESTING")
    }
    flask_app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret",
        DATABASE=str(tmp_path / "test.sqlite"),
    )

    with flask_app.app_context():
        db.init_db()
        connection = db.get_db()
        connection.execute(
            "INSERT INTO users (username, password_hash, role) "
            "VALUES (?, ?, 'customer')",
            ("ana", generate_password_hash("test-pass")),
        )
        connection.commit()

    yield flask_app

    flask_app.config.update(original_config)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login():
    def _login(client, username, password="test-pass"):
        return client.post(
            "/login",
            data={"username": username, "password": password},
        )

    return _login

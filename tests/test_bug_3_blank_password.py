import db


def test_registration_rejects_whitespace_only_password(app, client):
    response = client.post(
        "/register",
        data={"username": "space-password", "password": " " * 8},
    )

    assert response.status_code == 200
    assert b"cannot be blank" in response.data
    with app.app_context():
        user = db.get_db().execute(
            "SELECT id FROM users WHERE username = ?",
            ("space-password",),
        ).fetchone()
    assert user is None

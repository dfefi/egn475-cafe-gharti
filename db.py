import sqlite3

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    connection = get_db()
    with current_app.open_resource("schema.sql") as schema_file:
        connection.executescript(schema_file.read().decode("utf8"))
    connection.execute(
        "INSERT INTO users (username, password_hash, role) "
        "VALUES (?, ?, 'staff')",
        ("staff", generate_password_hash("staff1234")),
    )
    staff_id = connection.execute(
        "SELECT id FROM users WHERE username = ?",
        ("staff",),
    ).fetchone()["id"]
    connection.execute(
        "UPDATE orders SET user_id = ? WHERE user_id IS NULL",
        (staff_id,),
    )
    connection.commit()


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Initialized the database.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

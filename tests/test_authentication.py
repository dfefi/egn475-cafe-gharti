import os
import tempfile
import unittest

import db
from app import app
from werkzeug.security import check_password_hash


class AuthenticationTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_database = app.config["DATABASE"]
        self.original_secret_key = app.config["SECRET_KEY"]
        self.original_testing = app.config.get("TESTING", False)
        app.config.update(
            DATABASE=os.path.join(self.temp_dir.name, "test.sqlite"),
            SECRET_KEY="test-secret",
            TESTING=True,
        )
        with app.app_context():
            db.init_db()
        self.client = app.test_client()

    def tearDown(self):
        app.config.update(
            DATABASE=self.original_database,
            SECRET_KEY=self.original_secret_key,
            TESTING=self.original_testing,
        )
        self.temp_dir.cleanup()

    def register(self, client, username, password="password123"):
        return client.post(
            "/register",
            data={"username": username, "password": password},
        )

    def login(self, client, username, password):
        return client.post(
            "/login",
            data={"username": username, "password": password},
        )

    def test_registration_hashes_password_and_handles_invalid_or_duplicate(self):
        short_password = self.register(self.client, "customer", "short")
        self.assertIn(
            "at least 8 characters",
            short_password.get_data(as_text=True),
        )

        registered = self.register(self.client, "customer")
        self.assertEqual(registered.status_code, 302)
        with app.app_context():
            user = db.get_db().execute(
                "SELECT password_hash, role FROM users WHERE username = ?",
                ("customer",),
            ).fetchone()
        self.assertTrue(user["password_hash"].startswith("scrypt:"))
        self.assertTrue(check_password_hash(user["password_hash"], "password123"))
        self.assertEqual(user["role"], "customer")

        duplicate = self.register(self.client, "customer")
        self.assertIn(
            "That username is taken.",
            duplicate.get_data(as_text=True),
        )

    def test_bad_credentials_share_one_message_and_guests_are_redirected(self):
        wrong_password = self.login(self.client, "staff", "incorrect")
        unknown_user = self.login(self.client, "missing", "incorrect")
        message = "Incorrect username or password."
        self.assertIn(message, wrong_password.get_data(as_text=True))
        self.assertIn(message, unknown_user.get_data(as_text=True))

        for path in (
            "/order/new",
            "/orders",
            "/status",
            "/kitchen",
            "/order-history",
            "/menu-admin",
            "/admin/menu/new",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(response.headers["Location"], "/login")

    def test_customer_cannot_access_staff_tools_and_navigation_is_role_based(self):
        self.register(self.client, "customer")
        self.login(self.client, "customer", "password123")
        home = self.client.get("/").get_data(as_text=True)
        self.assertIn("My orders", home)
        self.assertNotIn("Kitchen board", home)
        self.assertNotIn("Manage menu", home)

        staff_pages = (
            ("GET", "/kitchen"),
            ("GET", "/order-history"),
            ("GET", "/menu-admin"),
            ("GET", "/admin/menu/new"),
            ("GET", "/admin/menu/1/edit"),
            ("POST", "/admin/menu/1/delete"),
            ("POST", "/orders/1/status"),
        )
        for method, path in staff_pages:
            with self.subTest(path=path, method=method):
                response = self.client.open(path, method=method)
                self.assertEqual(response.status_code, 403)

        self.client.get("/logout")
        self.login(self.client, "staff", "staff1234")
        staff_home = self.client.get("/").get_data(as_text=True)
        self.assertIn("Kitchen board", staff_home)
        self.assertIn("Manage menu", staff_home)

    def test_orders_and_confirmation_are_limited_to_the_owner(self):
        self.register(self.client, "customer-a")
        self.login(self.client, "customer-a", "password123")
        placed = self.client.post(
            "/order/new",
            data={
                "customer-name": "Customer A",
                "item": "1",
                "quantity": "1",
                "notes": "",
            },
        )
        self.assertEqual(placed.status_code, 302)
        confirmation_path = placed.headers["Location"]
        order_id = confirmation_path.rsplit("/", 1)[1]
        with app.app_context():
            saved = db.get_db().execute(
                "SELECT orders.user_id, users.id AS expected_user_id "
                "FROM orders JOIN users ON users.username = ? "
                "WHERE orders.id = ?",
                ("customer-a", order_id),
            ).fetchone()
        self.assertEqual(saved["user_id"], saved["expected_user_id"])

        self.register(self.client, "customer-b")
        self.client.get("/logout")
        self.login(self.client, "customer-b", "password123")
        self.assertEqual(self.client.get(confirmation_path).status_code, 404)
        self.assertNotIn(
            f"#{order_id}",
            self.client.get("/orders").get_data(as_text=True),
        )

        self.client.get("/logout")
        self.login(self.client, "customer-a", "password123")
        self.assertIn(
            f"#{order_id}",
            self.client.get("/orders").get_data(as_text=True),
        )

    def test_logout_clears_session_and_unknown_page_uses_custom_404(self):
        self.login(self.client, "staff", "staff1234")
        self.client.get("/logout")
        response = self.client.get("/orders")
        self.assertEqual(response.status_code, 302)
        missing = self.client.get("/does-not-exist")
        self.assertEqual(missing.status_code, 404)
        self.assertIn(
            "We couldn't find the page you requested.",
            missing.get_data(as_text=True),
        )


if __name__ == "__main__":
    unittest.main()

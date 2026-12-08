import os
import tempfile
import unittest

import db
from app import app


class WeekFiveRoutesTest(unittest.TestCase):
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
        self.client.post(
            "/login",
            data={"username": "staff", "password": "staff1234"},
        )

    def tearDown(self):
        app.config.update(
            DATABASE=self.original_database,
            SECRET_KEY=self.original_secret_key,
            TESTING=self.original_testing,
        )
        self.temp_dir.cleanup()

    def test_create_validation_preserves_input_and_redirects_after_success(self):
        invalid_response = self.client.post(
            "/admin/menu/new",
            data={
                "name": "",
                "category": "Bakery",
                "description": "Keep this text",
                "price": "abc",
                "available": "1",
            },
        )
        self.assertEqual(invalid_response.status_code, 200)
        invalid_html = invalid_response.get_data(as_text=True)
        self.assertIn("Enter a name for the menu item.", invalid_html)
        self.assertIn("Enter a valid price.", invalid_html)
        self.assertIn("Keep this text", invalid_html)
        self.assertIn('value="abc"', invalid_html)

        for price in ("0", "51", "NaN", "0.001"):
            with self.subTest(price=price):
                response = self.client.post(
                    "/admin/menu/new",
                    data={
                        "name": "Test pastry",
                        "category": "Bakery",
                        "description": "",
                        "price": price,
                    },
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    "role=\"alert\"",
                    response.get_data(as_text=True),
                )

        invalid_category = self.client.post(
            "/admin/menu/new",
            data={
                "name": "Test pastry",
                "category": "Dessert",
                "description": "",
                "price": "2.50",
            },
        )
        self.assertIn(
            "Choose a valid category.",
            invalid_category.get_data(as_text=True),
        )

        too_long_name = self.client.post(
            "/admin/menu/new",
            data={
                "name": "x" * 81,
                "category": "Bakery",
                "description": "",
                "price": "2.50",
            },
        )
        self.assertIn(
            "80 characters or fewer",
            too_long_name.get_data(as_text=True),
        )

        response = self.client.post(
            "/admin/menu/new",
            data={
                "name": "Test pastry",
                "category": "Bakery",
                "description": "Freshly baked",
                "price": "50.00",
                "available": "1",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/menu-admin")
        redirected = self.client.get(response.headers["Location"])
        self.assertIn("Menu item added.", redirected.get_data(as_text=True))
        refreshed = self.client.get("/menu-admin")
        self.assertNotIn("Menu item added.", refreshed.get_data(as_text=True))

    def test_edit_prefills_values_validates_and_updates(self):
        response = self.client.get("/admin/menu/1/edit")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn('value="Cafe con leche"', html)
        self.assertIn('value="3.50"', html)

        invalid_response = self.client.post(
            "/admin/menu/1/edit",
            data={
                "name": "",
                "category": "Hot drinks",
                "description": "Typed description",
                "price": "0",
                "available": "1",
            },
        )
        invalid_html = invalid_response.get_data(as_text=True)
        self.assertIn("Enter a name for the menu item.", invalid_html)
        self.assertIn("Typed description", invalid_html)
        self.assertIn("Price must be greater than $0", invalid_html)

        response = self.client.post(
            "/admin/menu/1/edit",
            data={
                "name": "Updated coffee",
                "category": "Hot drinks",
                "description": "Updated description",
                "price": "4.25",
                "available": "1",
            },
        )
        self.assertEqual(response.status_code, 302)
        edited_page = self.client.get(response.headers["Location"])
        self.assertIn("Menu item updated.", edited_page.get_data(as_text=True))
        refreshed_page = self.client.get(response.headers["Location"])
        self.assertNotIn("Menu item updated.", refreshed_page.get_data(as_text=True))
        with app.app_context():
            item = db.get_db().execute(
                "SELECT name, description, price_cents, available "
                "FROM menu_items WHERE id = ?",
                (1,),
            ).fetchone()
        self.assertEqual(item["name"], "Updated coffee")
        self.assertEqual(item["description"], "Updated description")
        self.assertEqual(item["price_cents"], 425)
        self.assertEqual(item["available"], 1)

    def test_missing_edit_and_delete_targets_return_404(self):
        self.assertEqual(self.client.get("/admin/menu/999/edit").status_code, 404)
        self.assertEqual(
            self.client.post("/admin/menu/999/delete").status_code,
            404,
        )

    def test_availability_toggle_explains_customer_visibility(self):
        for path in ("/admin/menu/new", "/admin/menu/1/edit"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertIn(
                    "Customers can order this item while it is available.",
                    response.get_data(as_text=True),
                )
                self.assertIn(
                    "Clear the box to hide it without deleting it.",
                    response.get_data(as_text=True),
                )

    def test_kitchen_board_distinguishes_sample_and_saved_orders(self):
        response = self.client.get("/kitchen")
        html = response.get_data(as_text=True)
        self.assertIn("This database starts with sample orders.", html)
        self.assertIn(
            "Customer submissions and staff status changes are saved;",
            html,
        )
        self.assertIn("refresh the board to see updates.", html)

    def test_primary_navigation_uses_clear_menu_management_label(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)
        self.assertIn('href="/menu-admin">Manage menu</a>', html)
        self.assertNotIn(">Menu administration</a>", html)

    def test_add_to_order_preserves_the_selected_menu_item(self):
        menu = self.client.get("/menu").get_data(as_text=True)
        detail = self.client.get("/menu/2").get_data(as_text=True)
        self.assertIn('href="/order/new?item=2"', menu)
        self.assertIn('href="/order/new?item=2"', detail)

        order = self.client.get("/order/new?item=2").get_data(as_text=True)
        self.assertRegex(order, r'<option value="2" selected>Guava iced tea')

    def test_menu_footer_label_matches_its_order_form_destination(self):
        menu = self.client.get("/menu").get_data(as_text=True)
        self.assertIn('href="/order/new" role="button">Place an order</a>', menu)
        self.assertNotIn(">View your order</a>", menu)

    def test_order_quantity_validation_and_post_redirect_get(self):
        for quantity in ("0", "21", "abc"):
            with self.subTest(quantity=quantity):
                response = self.client.post(
                    "/order/new",
                    data={
                        "customer-name": "Taylor",
                        "item": "1",
                        "quantity": quantity,
                        "notes": "",
                    },
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    "Quantity must be a whole number from 1 to 20.",
                    response.get_data(as_text=True),
                )
                if quantity == "21":
                    self.assertIn(
                        'value="21"',
                        response.get_data(as_text=True),
                    )

        with app.app_context():
            count = db.get_db().execute(
                "SELECT COUNT(*) FROM orders"
            ).fetchone()[0]
        self.assertEqual(count, 3)

        response = self.client.post(
            "/order/new",
            data={
                "customer-name": "Taylor",
                "item": "1",
                "quantity": "3",
                "notes": "No sugar",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertRegex(response.headers["Location"], r"^/confirmation/\d+$")
        confirmation = self.client.get(
            response.headers["Location"],
        )
        confirmation_html = confirmation.get_data(as_text=True)
        self.assertIn("Order placed successfully.", confirmation_html)
        self.assertIn("Taylor", confirmation_html)
        self.assertIn("3 × Cafe con leche", confirmation_html)
        self.assertNotIn(
            "Order placed successfully.",
            self.client.get(response.headers["Location"]).get_data(as_text=True),
        )

        with app.app_context():
            saved = db.get_db().execute(
                "SELECT orders.customer_name, orders.notes, order_items.quantity "
                "FROM orders JOIN order_items ON orders.id = order_items.order_id "
                "WHERE orders.customer_name = ?",
                ("Taylor",),
            ).fetchone()
        self.assertEqual(saved["customer_name"], "Taylor")
        self.assertEqual(saved["notes"], "No sugar")
        self.assertEqual(saved["quantity"], 3)

        for quantity in ("1", "20"):
            with self.subTest(valid_quantity=quantity):
                boundary = self.client.post(
                    "/order/new",
                    data={
                        "customer-name": "Boundary",
                        "item": "1",
                        "quantity": quantity,
                        "notes": "",
                    },
                )
                self.assertEqual(boundary.status_code, 302)

    def test_order_status_lookup_reports_unknown_number(self):
        invalid = self.client.get("/status?order-number=not-a-number")
        self.assertIn(
            "Enter a valid order number.",
            invalid.get_data(as_text=True),
        )
        missing = self.client.get("/status?order-number=999")
        self.assertIn(
            "No order was found with that number.",
            missing.get_data(as_text=True),
        )
        found = self.client.get("/status?order-number=1")
        self.assertIn("Maya R.", found.get_data(as_text=True))
        self.assertIn("Received", found.get_data(as_text=True))

    def test_delete_is_post_only_and_preserves_order_history(self):
        self.assertEqual(self.client.get("/admin/menu/4/delete").status_code, 405)
        admin_page = self.client.get("/menu-admin").get_data(as_text=True)
        self.assertIn('method="post"', admin_page)
        self.assertIn("return confirm(", admin_page)

        history_response = self.client.post("/admin/menu/1/delete")
        self.assertEqual(history_response.status_code, 302)
        with app.app_context():
            connection = db.get_db()
            item = connection.execute(
                "SELECT available FROM menu_items WHERE id = ?",
                (1,),
            ).fetchone()
            self.assertEqual(item["available"], 0)

            connection.execute(
                "INSERT INTO menu_items "
                "(name, category, description, price_cents, available) "
                "VALUES (?, ?, ?, ?, ?)",
                ("Unreferenced pastry", "Bakery", "", 250, 1),
            )
            unreferenced_id = connection.execute(
                "SELECT id FROM menu_items WHERE name = ?",
                ("Unreferenced pastry",),
            ).fetchone()["id"]
            connection.commit()

        delete_response = self.client.post(
            f"/admin/menu/{unreferenced_id}/delete"
        )
        self.assertEqual(delete_response.status_code, 302)
        with app.app_context():
            deleted = db.get_db().execute(
                "SELECT id FROM menu_items WHERE id = ?",
                (unreferenced_id,),
            ).fetchone()
        self.assertIsNone(deleted)

    def test_order_status_allows_only_the_next_transition(self):
        invalid = self.client.post(
            "/orders/1/status",
            data={"status": "ready"},
            follow_redirects=True,
        )
        self.assertIn(
            "That order status change is not allowed.",
            invalid.get_data(as_text=True),
        )
        with app.app_context():
            status = db.get_db().execute(
                "SELECT status FROM orders WHERE id = ?",
                (1,),
            ).fetchone()["status"]
        self.assertEqual(status, "received")

        for next_status in ("preparing", "ready", "picked up"):
            response = self.client.post(
                "/orders/1/status",
                data={"status": next_status},
            )
            self.assertEqual(response.status_code, 302)

        board = self.client.get("/kitchen").get_data(as_text=True)
        self.assertIn("Picked Up", board)
        self.assertNotIn('action="/orders/1/status"', board)
        history = self.client.get("/orders").get_data(as_text=True)
        self.assertIn("#1", history)
        self.assertIn("Maya R.", history)
        self.assertIn("1 × Cuban toast breakfast", history)

        stale = self.client.post(
            "/orders/1/status",
            data={"status": "preparing"},
            follow_redirects=True,
        )
        self.assertIn(
            "That order status change is not allowed.",
            stale.get_data(as_text=True),
        )
        with app.app_context():
            status = db.get_db().execute(
                "SELECT status FROM orders WHERE id = ?",
                (1,),
            ).fetchone()["status"]
        self.assertEqual(status, "picked up")


if __name__ == "__main__":
    unittest.main()

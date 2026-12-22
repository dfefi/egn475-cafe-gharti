import db


def test_menu_page_returns_available_items(client):
    response = client.get("/menu")

    assert response.status_code == 200
    assert b"Cafe con leche" in response.data
    assert b"Guava and cheese pastry" in response.data
    assert b"Ham croqueta" not in response.data


def test_order_form_shows_live_summary_and_subtotal(client, login):
    login(client, "ana")

    response = client.get("/order/new")

    assert response.status_code == 200
    assert b"Order summary" in response.data
    assert b"Estimated subtotal:" in response.data
    assert b"data-price-cents=" in response.data


def test_customer_can_order_multiple_available_items(app, client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "quantity-1": "2",
            "quantity-3": "1",
            "notes": "Oat milk",
        },
    )

    assert response.status_code == 302
    confirmation = client.get(response.headers["Location"])
    assert b"2 \xc3\x97 Cafe con leche" in confirmation.data
    assert b"1 \xc3\x97 Guava and cheese pastry" in confirmation.data

    with app.app_context():
        saved = db.get_db().execute(
            "SELECT menu_item_id, quantity FROM order_items "
            "JOIN orders ON orders.id = order_items.order_id "
            "WHERE orders.customer_name = ? ORDER BY menu_item_id",
            ("Ana",),
        ).fetchall()

    assert [(row["menu_item_id"], row["quantity"]) for row in saved] == [
        (1, 2),
        (3, 1),
    ]


def test_customer_must_select_at_least_one_item(client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={"customer-name": "Ana", "quantity-1": "0"},
    )

    assert response.status_code == 200
    assert b"Choose at least one menu item." in response.data


def test_customer_cannot_order_unavailable_item(app, client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={"customer-name": "Ana", "quantity-4": "1"},
    )

    assert response.status_code == 200
    assert b"Choose at least one menu item." in response.data
    with app.app_context():
        count = db.get_db().execute(
            "SELECT COUNT(*) FROM orders WHERE customer_name = ?",
            ("Ana",),
        ).fetchone()[0]
    assert count == 0


def test_customer_can_place_order_and_order_is_saved(app, client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "quantity-1": "2",
            "notes": "Oat milk",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].startswith("/confirmation/")

    with app.app_context():
        saved = db.get_db().execute(
            "SELECT orders.customer_name, orders.notes, order_items.quantity "
            "FROM orders JOIN order_items ON orders.id = order_items.order_id "
            "WHERE orders.customer_name = ?",
            ("Ana",),
        ).fetchone()

    assert saved["customer_name"] == "Ana"
    assert saved["notes"] == "Oat milk"
    assert saved["quantity"] == 2


def test_staff_can_open_kitchen_board(client, login):
    login(client, "staff", "staff1234")

    response = client.get("/kitchen")

    assert response.status_code == 200
    assert b"Kitchen board" in response.data


def test_staff_order_history_shows_all_orders_but_is_staff_only(client, login):
    login(client, "ana")
    client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "quantity-1": "2",
            "notes": "",
        },
    )
    client.get("/logout")
    login(client, "staff", "staff1234")

    response = client.get("/order-history")

    assert response.status_code == 200
    assert b"Recent order history" in response.data
    assert b"Maya R." in response.data
    assert b"Jordan" in response.data
    assert b"Ana" in response.data

    client.get("/logout")
    login(client, "ana")
    assert client.get("/order-history").status_code == 403


# EDGE CASE (mine): whitespace is not a meaningful customer name.
def test_order_rejects_customer_name_containing_only_spaces(app, client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={
            "customer-name": "   ",
            "item": "1",
            "quantity": "1",
            "notes": "",
        },
    )

    assert response.status_code == 200
    assert b"Enter a name for the order." in response.data
    with app.app_context():
        count = db.get_db().execute(
            "SELECT COUNT(*) FROM orders WHERE customer_name = ?",
            ("",),
        ).fetchone()[0]
    assert count == 0


# EDGE CASE (mine): quantity zero is outside the permitted 1-to-20 range.
def test_order_rejects_quantity_zero(app, client, login):
    login(client, "ana")

    response = client.post(
        "/order/new",
        data={
            "customer-name": "Ana",
            "item": "1",
            "quantity": "0",
            "notes": "",
        },
    )

    assert response.status_code == 200
    assert b"Quantity must be a whole number from 1 to 20." in response.data
    with app.app_context():
        count = db.get_db().execute(
            "SELECT COUNT(*) FROM orders WHERE customer_name = ?",
            ("Ana",),
        ).fetchone()[0]
    assert count == 0


# EDGE CASE (mine): customers must not access the staff-only kitchen board.
def test_customer_cannot_open_kitchen_board(client, login):
    login(client, "ana")

    response = client.get("/kitchen")

    assert response.status_code == 403


# EDGE CASE (mine): an order cannot skip directly from received to ready.
def test_staff_cannot_skip_order_status_transition(app, client, login):
    login(client, "staff", "staff1234")

    response = client.post(
        "/orders/1/status",
        data={"status": "ready"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"That order status change is not allowed." in response.data
    with app.app_context():
        status = db.get_db().execute(
            "SELECT status FROM orders WHERE id = ?",
            (1,),
        ).fetchone()["status"]
    assert status == "received"

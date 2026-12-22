import functools
import os
import sqlite3
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import db


app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.instance_path, "cafe.sqlite")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev")
os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)


MENU_CATEGORIES = ("Hot drinks", "Bakery", "Breakfast")
NEXT_STATUS = {
    "received": "preparing",
    "preparing": "ready",
    "ready": "picked up",
}
KITCHEN_STATUSES = (*NEXT_STATUS.keys(), "picked up")
STATUS_ACTIONS = {
    "received": "Start preparing",
    "preparing": "Mark ready",
    "ready": "Mark picked up",
}


def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user is None:
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


def staff_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if g.user["role"] != "staff":
            abort(403)
        return view(**kwargs)

    return wrapped_view


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = db.get_db().execute(
            "SELECT id, username, role FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()


@app.after_request
def prevent_authenticated_page_caching(response):
    if g.user is not None:
        response.headers["Cache-Control"] = "no-store"
    return response


def validate_menu_item(form):
    errors = []
    name = form.get("name", "").strip()
    category = form.get("category", "").strip()
    price_text = form.get("price", "").strip()

    if not name:
        errors.append("Enter a name for the menu item.")
    elif len(name) > 80:
        errors.append("The menu item name must be 80 characters or fewer.")

    if category not in MENU_CATEGORIES:
        errors.append("Choose a valid category.")

    try:
        price = Decimal(price_text)
    except (InvalidOperation, ValueError):
        errors.append("Enter a valid price.")
    else:
        if not price.is_finite():
            errors.append("Enter a valid price.")
        elif price <= 0 or price > Decimal("50"):
            errors.append("Price must be greater than $0 and no more than $50.")
        else:
            price_cents = int(
                (price * 100).quantize(
                    Decimal("1"), rounding=ROUND_HALF_UP
                )
            )
            if price_cents < 1:
                errors.append("Price must be at least $0.01.")

    return errors


def menu_item_price_cents(form):
    price = Decimal(form.get("price", "").strip())
    return int(
        (price * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    )


def get_order_line_items(connection, order_id):
    return connection.execute(
        "SELECT order_items.quantity, menu_items.name "
        "FROM order_items JOIN menu_items "
        "ON order_items.menu_item_id = menu_items.id "
        "WHERE order_items.order_id = ? ORDER BY order_items.id",
        (order_id,),
    ).fetchall()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        errors = []

        if not username:
            errors.append("Enter a username.")
        elif len(username) > 80:
            errors.append("Username must be 80 characters or fewer.")
        if not password.strip() or len(password) < 8:
            errors.append(
                "Password must be at least 8 characters and cannot be blank."
            )

        if not errors:
            connection = db.get_db()
            try:
                connection.execute(
                    "INSERT INTO users (username, password_hash, role) "
                    "VALUES (?, ?, 'customer')",
                    (username, generate_password_hash(password)),
                )
                connection.commit()
            except sqlite3.IntegrityError:
                errors.append("That username is taken.")
            else:
                flash("Registration successful. Please log in.", "success")
                return redirect(url_for("login"))

        return render_template(
            "register.html",
            username=username,
            errors=errors,
        )

    return render_template("register.html", username="", errors=[])


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.get_db().execute(
            "SELECT id, username, password_hash, role FROM users "
            "WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            flash("Incorrect username or password.", "error")
            return render_template("login.html", username=username)

        session.clear()
        session["user_id"] = user["id"]
        return redirect(url_for("home"))

    return render_template("login.html", username="")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/menu")
def menu():
    items = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items WHERE available = 1 ORDER BY name"
    ).fetchall()
    return render_template("menu.html", items=items)


@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    item = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()
    if item is None:
        abort(404)
    return render_template("item.html", item=item)


@app.route("/order/new", methods=["GET", "POST"])
@login_required
def place_order():
    connection = db.get_db()
    items = connection.execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items WHERE available = 1 ORDER BY name"
    ).fetchall()
    form = request.form if request.method == "POST" else request.args
    errors = []

    if request.method == "POST":
        customer_name = form.get("customer-name", "").strip()
        notes = form.get("notes", "").strip()
        selected_items = []

        if not customer_name:
            errors.append("Enter a name for the order.")
        elif len(customer_name) > 80:
            errors.append("The customer name must be 80 characters or fewer.")

        if len(notes) > 500:
            errors.append("Special notes must be 500 characters or fewer.")

        if any(key.startswith("quantity-") for key in form):
            for item in items:
                raw_quantity = form.get(f"quantity-{item['id']}", "").strip()
                if raw_quantity in ("", "0"):
                    continue
                try:
                    quantity = int(raw_quantity)
                except ValueError:
                    errors.append(
                        "Quantity must be a whole number from 1 to 20."
                    )
                    continue
                if not 1 <= quantity <= 20:
                    errors.append(
                        "Quantity must be a whole number from 1 to 20."
                    )
                    continue
                selected_items.append((item["id"], quantity))
        else:
            item_id = form.get("item", type=int)
            quantity = form.get("quantity", type=int)
            if quantity is None or not 1 <= quantity <= 20:
                errors.append("Quantity must be a whole number from 1 to 20.")

            item = None
            if item_id is not None:
                item = connection.execute(
                    "SELECT id FROM menu_items "
                    "WHERE id = ? AND available = 1",
                    (item_id,),
                ).fetchone()
            if item is None:
                errors.append("Choose an available menu item.")
            elif quantity is not None and 1 <= quantity <= 20:
                selected_items.append((item_id, quantity))

        if not selected_items and not errors:
            errors.append("Choose at least one menu item.")

        if not errors:
            cursor = connection.execute(
                "INSERT INTO orders (user_id, customer_name, status, notes) "
                "VALUES (?, ?, 'received', ?)",
                (g.user["id"], customer_name, notes),
            )
            order_id = cursor.lastrowid
            connection.executemany(
                "INSERT INTO order_items (order_id, menu_item_id, quantity) "
                "VALUES (?, ?, ?)",
                [
                    (order_id, item_id, quantity)
                    for item_id, quantity in selected_items
                ],
            )
            connection.commit()
            flash("Order placed successfully.", "success")
            return redirect(url_for("confirmation", order_id=order_id))

    return render_template(
        "order.html",
        items=items,
        form=form,
        errors=errors,
    )


@app.route("/kitchen")
@login_required
@staff_required
def kitchen():
    connection = db.get_db()
    rows = connection.execute(
        "SELECT id, customer_name AS customer, notes, status, "
        "strftime('%H:%M', created_at) AS time "
        "FROM orders ORDER BY created_at DESC, id DESC"
    ).fetchall()
    orders = []
    for row in rows:
        order = dict(row)
        line_items = get_order_line_items(connection, row["id"])
        order["line_items"] = [
            f"{item['quantity']} × {item['name']}" for item in line_items
        ]
        orders.append(order)
    return render_template(
        "kitchen.html",
        orders=orders,
        statuses=KITCHEN_STATUSES,
        next_status=NEXT_STATUS,
        status_actions=STATUS_ACTIONS,
    )


@app.route("/orders")
@login_required
def orders():
    connection = db.get_db()
    rows = connection.execute(
        "SELECT id, customer_name AS customer, status "
        "FROM orders WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (g.user["id"],),
    ).fetchall()
    history = []
    for row in rows:
        line_items = get_order_line_items(connection, row["id"])
        history.append(
            {
                "id": row["id"],
                "customer": row["customer"],
                "line_items": ", ".join(
                    f"{item['quantity']} × {item['name']}"
                    for item in line_items
                ),
                "status": row["status"].title(),
            }
        )
    return render_template("orders.html", orders=history)


@app.route("/order-history")
@login_required
@staff_required
def order_history():
    connection = db.get_db()
    rows = connection.execute(
        "SELECT id, customer_name AS customer, status "
        "FROM orders ORDER BY created_at DESC, id DESC"
    ).fetchall()
    history = []
    for row in rows:
        line_items = get_order_line_items(connection, row["id"])
        history.append(
            {
                "id": row["id"],
                "customer": row["customer"],
                "line_items": ", ".join(
                    f"{item['quantity']} × {item['name']}"
                    for item in line_items
                ),
                "status": row["status"].title(),
            }
        )
    return render_template("order_history.html", orders=history)


@app.route("/confirmation")
@login_required
def confirmation_redirect():
    return redirect(url_for("place_order"))


@app.route("/confirmation/<int:order_id>")
@login_required
def confirmation(order_id):
    connection = db.get_db()
    order = connection.execute(
        "SELECT id, customer_name, status, notes FROM orders "
        "WHERE id = ? AND user_id = ?",
        (order_id, g.user["id"]),
    ).fetchone()
    if order is None:
        abort(404)
    return render_template(
        "confirmation.html",
        order=order,
        items=get_order_line_items(connection, order_id),
    )


@app.route("/status")
@login_required
def order_status():
    connection = db.get_db()
    order_number = request.args.get("order-number", "")
    errors = []
    order = None
    items = []
    status_index = None

    if "order-number" in request.args:
        order_id = request.args.get("order-number", type=int)
        if order_id is None or order_id < 1:
            errors.append("Enter a valid order number.")
        else:
            order = connection.execute(
                "SELECT id, customer_name, status FROM orders "
                "WHERE id = ? AND user_id = ?",
                (order_id, g.user["id"]),
            ).fetchone()
            if order is None:
                errors.append("No order was found with that number.")
            else:
                items = get_order_line_items(connection, order_id)
                if order["status"] in KITCHEN_STATUSES:
                    status_index = KITCHEN_STATUSES.index(order["status"])

    return render_template(
        "status.html",
        order=order,
        order_number=order_number,
        errors=errors,
        items=items,
        statuses=KITCHEN_STATUSES,
        status_index=status_index,
    )


@app.route("/menu-admin")
@login_required
@staff_required
def menu_admin():
    items = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items ORDER BY name"
    ).fetchall()
    return render_template("menu_admin.html", items=items)


@app.route("/admin/menu/new", methods=["GET", "POST"])
@login_required
@staff_required
def new_menu_item():
    form = request.form if request.method == "POST" else {"available": "1"}
    errors = []

    if request.method == "POST":
        errors = validate_menu_item(form)
        if not errors:
            connection = db.get_db()
            connection.execute(
                "INSERT INTO menu_items "
                "(name, category, description, price_cents, available) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    form.get("name", "").strip(),
                    form.get("category", "").strip(),
                    form.get("description", "").strip(),
                    menu_item_price_cents(form),
                    1 if form.get("available") else 0,
                ),
            )
            connection.commit()
            flash("Menu item added.", "success")
            return redirect(url_for("menu_admin"))

    return render_template(
        "new_menu_item.html",
        errors=errors,
        form=form,
        categories=MENU_CATEGORIES,
        page_title="Add a menu item",
        page_description="Create a menu item that will be saved for future visits.",
        form_action=url_for("new_menu_item"),
        submit_label="Save menu item",
    )


@app.route("/admin/menu/<int:item_id>/edit", methods=["GET", "POST"])
@login_required
@staff_required
def edit_menu_item(item_id):
    connection = db.get_db()
    item = connection.execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()
    if item is None:
        abort(404)

    if request.method == "POST":
        form = request.form
        errors = validate_menu_item(form)
        if not errors:
            connection.execute(
                "UPDATE menu_items "
                "SET name = ?, category = ?, description = ?, "
                "price_cents = ?, available = ? WHERE id = ?",
                (
                    form.get("name", "").strip(),
                    form.get("category", "").strip(),
                    form.get("description", "").strip(),
                    menu_item_price_cents(form),
                    1 if form.get("available") else 0,
                    item_id,
                ),
            )
            connection.commit()
            flash("Menu item updated.", "success")
            return redirect(url_for("menu_admin"))
    else:
        form = {
            "name": item["name"],
            "category": item["category"],
            "description": item["description"],
            "price": f"{item['price_cents'] / 100:.2f}",
            "available": "1" if item["available"] else "",
        }
        errors = []

    return render_template(
        "new_menu_item.html",
        errors=errors,
        form=form,
        categories=MENU_CATEGORIES,
        page_title="Edit menu item",
        page_description="Update the menu item details.",
        form_action=url_for("edit_menu_item", item_id=item_id),
        submit_label="Save changes",
    )


@app.route("/admin/menu/<int:item_id>/delete", methods=["POST"])
@login_required
@staff_required
def delete_menu_item(item_id):
    connection = db.get_db()
    item = connection.execute(
        "SELECT id FROM menu_items WHERE id = ?",
        (item_id,),
    ).fetchone()
    if item is None:
        abort(404)

    has_order_history = connection.execute(
        "SELECT 1 FROM order_items WHERE menu_item_id = ? LIMIT 1",
        (item_id,),
    ).fetchone()
    if has_order_history:
        connection.execute(
            "UPDATE menu_items SET available = 0 WHERE id = ?",
            (item_id,),
        )
        flash(
            "This item has order history, so it was marked unavailable instead.",
            "success",
        )
    else:
        connection.execute(
            "DELETE FROM menu_items WHERE id = ?",
            (item_id,),
        )
        flash("Menu item deleted.", "success")
    connection.commit()
    return redirect(url_for("menu_admin"))


@app.route("/orders/<int:order_id>/status", methods=["POST"])
@login_required
@staff_required
def update_order_status(order_id):
    connection = db.get_db()
    order = connection.execute(
        "SELECT status FROM orders WHERE id = ?",
        (order_id,),
    ).fetchone()
    if order is None:
        abort(404)

    current_status = order["status"]
    requested_status = request.form.get("status", "")
    if NEXT_STATUS.get(current_status) != requested_status:
        flash("That order status change is not allowed.", "error")
        return redirect(url_for("kitchen"))

    result = connection.execute(
        "UPDATE orders SET status = ? WHERE id = ? AND status = ?",
        (requested_status, order_id, current_status),
    )
    if result.rowcount != 1:
        connection.rollback()
        flash("The order changed in another session. Refresh and try again.", "error")
        return redirect(url_for("kitchen"))

    connection.commit()
    flash(f"Order #{order_id} moved to {requested_status}.", "success")
    return redirect(url_for("kitchen"))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(403)
def forbidden(error):
    return render_template("403.html"), 403

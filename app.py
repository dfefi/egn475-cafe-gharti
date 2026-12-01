import os
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from flask import Flask, abort, redirect, render_template, request, url_for

import db


app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.instance_path, "cafe.sqlite")
os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)


SAMPLE_KITCHEN_ORDERS = [
    {
        "id": 1043,
        "customer": "Maya R.",
        "time": "10:17 AM",
        "status": "received",
        "line_items": ["1 × Cuban toast breakfast", "1 × Cafe con leche"],
    },
    {
        "id": 1042,
        "customer": "Maya",
        "time": "10:12 AM",
        "status": "preparing",
        "line_items": ["1 × Cafe con leche", "1 × Guava and cheese pastry"],
    },
    {
        "id": 1041,
        "customer": "Jordan",
        "time": "10:05 AM",
        "status": "ready",
        "line_items": ["2 × Guava iced tea"],
    },
]

SAMPLE_HISTORY = [
    {
        "id": 1040,
        "customer": "Rosa",
        "items": "1 × Cuban toast breakfast",
        "completed": "9:54 AM",
        "status": "Picked up",
    },
    {
        "id": 1039,
        "customer": "Devon",
        "items": "2 × Cafe con leche",
        "completed": "9:48 AM",
        "status": "Picked up",
    },
    {
        "id": 1038,
        "customer": "Alex",
        "items": "1 × Guava and cheese pastry",
        "completed": "9:31 AM",
        "status": "Picked up",
    },
]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/menu")
def menu():
    items = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items ORDER BY name"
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


@app.route("/order/new")
def place_order():
    items = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items ORDER BY name"
    ).fetchall()
    return render_template("order.html", items=items)


@app.route("/kitchen")
def kitchen():
    statuses = ("received", "preparing", "ready")
    return render_template(
        "kitchen.html",
        orders=SAMPLE_KITCHEN_ORDERS,
        statuses=statuses,
    )


@app.route("/orders")
def orders():
    return render_template("orders.html", orders=SAMPLE_HISTORY)


@app.route("/confirmation")
def confirmation():
    return render_template("confirmation.html")


@app.route("/status")
def order_status():
    return render_template("status.html")


@app.route("/menu-admin")
def menu_admin():
    items = db.get_db().execute(
        "SELECT id, name, category, description, price_cents, available "
        "FROM menu_items ORDER BY name"
    ).fetchall()
    return render_template("menu_admin.html", items=items)


@app.route("/admin/menu/new", methods=["GET", "POST"])
def new_menu_item():
    error = None
    form = request.form if request.method == "POST" else {"available": "1"}

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        price_text = request.form.get("price", "").strip()

        if not name:
            error = "Enter a name for the menu item."
        elif category not in ("Hot drinks", "Bakery", "Breakfast"):
            error = "Choose a valid category."
        else:
            try:
                price = Decimal(price_text)
                if not price.is_finite():
                    raise InvalidOperation
                price_cents = int(
                    (price * 100).quantize(
                        Decimal("1"), rounding=ROUND_HALF_UP
                    )
                )
            except InvalidOperation:
                error = "Enter a valid price."
            else:
                if price < 0:
                    error = "Price cannot be negative."
                elif price_cents > 9223372036854775807:
                    error = "Price is too large."
                else:
                    connection = db.get_db()
                    connection.execute(
                        "INSERT INTO menu_items "
                        "(name, category, description, price_cents, available) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            name,
                            category,
                            description,
                            price_cents,
                            1 if request.form.get("available") else 0,
                        ),
                    )
                    connection.commit()
                    return redirect(url_for("menu"))

    return render_template("new_menu_item.html", error=error, form=form)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

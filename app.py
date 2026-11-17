from flask import Flask, abort, render_template


app = Flask(__name__)


SAMPLE_ITEMS = [
    {
        "id": 1,
        "name": "Cafe con leche",
        "category": "Hot drinks",
        "description": "Espresso with steamed milk and a little sugar.",
        "price_cents": 350,
        "available": True,
    },
    {
        "id": 2,
        "name": "Guava iced tea",
        "category": "Hot drinks",
        "description": "Black tea poured over ice with guava and lime.",
        "price_cents": 300,
        "available": True,
    },
    {
        "id": 3,
        "name": "Guava and cheese pastry",
        "category": "Bakery",
        "description": "Flaky pastry filled with guava paste and cream cheese.",
        "price_cents": 425,
        "available": True,
    },
    {
        "id": 4,
        "name": "Ham croqueta",
        "category": "Bakery",
        "description": "Crisp ham croquettes with a creamy center.",
        "price_cents": 275,
        "available": False,
    },
    {
        "id": 5,
        "name": "Cuban toast breakfast",
        "category": "Breakfast",
        "description": "Pressed Cuban toast, eggs, and seasonal fruit.",
        "price_cents": 850,
        "available": True,
    },
    {
        "id": 6,
        "name": "Tamal cubano",
        "category": "Breakfast",
        "description": "Warm Cuban-style corn tamal served with coffee.",
        "price_cents": 650,
        "available": True,
    },
]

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
    return render_template("menu.html", items=SAMPLE_ITEMS)


@app.route("/menu/<int:item_id>")
def item_detail(item_id):
    item = next((record for record in SAMPLE_ITEMS if record["id"] == item_id), None)
    if item is None:
        abort(404)
    return render_template("item.html", item=item)


@app.route("/order/new")
def place_order():
    return render_template("order.html", items=SAMPLE_ITEMS)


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
    return render_template("menu_admin.html", items=SAMPLE_ITEMS)


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

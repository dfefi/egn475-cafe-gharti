DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menu_items;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('customer', 'staff'))
);

CREATE TABLE menu_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    available INTEGER NOT NULL DEFAULT 1 CHECK (available IN (0, 1))
);

CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    customer_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'received',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    menu_item_id INTEGER NOT NULL REFERENCES menu_items(id),
    quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0)
);

INSERT INTO menu_items (name, category, description, price_cents, available) VALUES
    ('Cafe con leche', 'Hot drinks', 'Espresso with steamed milk and a little sugar.', 350, 1),
    ('Guava iced tea', 'Hot drinks', 'Black tea poured over ice with guava and lime.', 300, 1),
    ('Guava and cheese pastry', 'Bakery', 'Flaky pastry filled with guava paste and cream cheese.', 425, 1),
    ('Ham croqueta', 'Bakery', 'Crisp ham croquettes with a creamy center.', 275, 0),
    ('Cuban toast breakfast', 'Breakfast', 'Pressed Cuban toast, eggs, and seasonal fruit.', 850, 1),
    ('Tamal cubano', 'Breakfast', 'Warm Cuban-style corn tamal served with coffee.', 650, 1);

INSERT INTO orders (customer_name, status, notes) VALUES
    ('Maya R.', 'received', 'Please call when ready.'),
    ('Maya', 'preparing', ''),
    ('Jordan', 'ready', '');

INSERT INTO order_items (order_id, menu_item_id, quantity) VALUES
    (1, 5, 1),
    (1, 1, 1),
    (2, 1, 1),
    (2, 3, 1),
    (3, 2, 2);

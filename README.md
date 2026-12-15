# Cafe Gharti

Cafe Gharti is a Flask café-ordering prototype where customers place orders and kitchen staff track them from received through picked up.

## Live demo

https://lalgharti.pythonanywhere.com/

## Option and target users

This is **Option A: Café order board**. It is designed for café customers who
want to order and follow their order status, and kitchen staff who need a
shared board for preparing and completing orders.

## Features

- Browse available café menu items and prices.
- Register and sign in as a customer; place orders with quantity and special
  notes.
- View personal orders, order status, and confirmation details.
- Let staff move orders through the allowed kitchen workflow.
- Let staff add, edit, and remove menu items.
- Validate form input and protect staff-only routes.
- Persist menu items, users, and orders in SQLite.

## Screenshots

| Menu | Place an order |
|---|---|
| ![Cafe Gharti menu](submission-assets/01-menu-list.png) | ![Order form](submission-assets/03-filled-form.png) |

| Customer order history | Staff kitchen board |
|---|---|
| ![Customer order history](submission-assets/w6-customer-my-orders.png) | ![Staff kitchen board](submission-assets/w6-staff-kitchen.png) |

| Live order confirmation | Staff menu administration |
|---|---|
| ![Live order confirmation](submission-assets/w8-customer-confirmation.png) | ![Staff menu administration](submission-assets/w8-menu-admin.png) |

## Run locally

From PowerShell, clone the repository, create and activate a virtual
environment, install dependencies, initialize a fresh database, and start
Flask:

```powershell
git clone https://github.com/dfefi/egn475-cafe-gharti.git
cd egn475-cafe-gharti
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

Open `http://127.0.0.1:5000/`. `init-db` rebuilds the database and replaces its
contents, so run it only when setting up a fresh database. To run the test
suite, use `python -m pytest -v`.

The database is stored at `instance/cafe.sqlite`. The app creates its instance
directory automatically. For local use, Flask has a development-only
`SECRET_KEY` fallback; set the `SECRET_KEY` environment variable when running
outside local development, and never commit a production secret.

## Demo accounts

- **Staff:** username `staff`, password `staff1234` (seeded by `init-db`;
  demonstration use only).
- **Customer:** register a customer account at `/register`. For a demo, use
  username `maya` and a test-only password such as `CafeTest1234!`. Do not
  reuse this password on any other service.

The customer account is registered through the app; the database seed creates
the staff account and sample menu/orders.

## How Copilot was used

Copilot was used to draft parts of the Flask routes, Jinja templates, and
pytest coverage. Generated code was reviewed against the app's actual routes,
database fields, role checks, and edge cases; tests and bug fixes were checked
locally before being kept. The course-specific AI logs below record examples
and decisions.

## PythonAnywhere deployment

The live app uses PythonAnywhere's manual Flask/WSGI configuration with Python
3.12. Its source and working directory are
`/home/lalgharti/egn475-cafe-gharti`, and its virtualenv is
`/home/lalgharti/.virtualenvs/egn475-venv`. The `/static/` URL maps to the
repository's `static` directory.

The web server loads the app through its server-only WSGI file. A random
production `SECRET_KEY` is stored in the ignored `instance/.secret_key` file
on the server and loaded into the environment; no production secret is in
this repository. The hosted SQLite database is initialized with
`flask --app app init-db`, which creates the starter menu and sample orders.
The app and test suite were verified on PythonAnywhere after deployment.

PythonAnywhere's current free-site dashboard requires a monthly renewal click
to keep the site active. Check the Web tab's displayed date and renew before
the site is disabled.

## Known limitations and next steps

- This is a learning prototype, not a production ordering system. It has no
  payment processing, inventory management, email/SMS notifications, or
  delivery workflow.
- Demo credentials are intentionally simple and must not be used for real
  accounts. Replace or remove them before any non-classroom use.
- The menu and sample orders are static seed data; `init-db` resets the
  database. A production version should use a managed persistent database and
  safe migrations.
- Next steps: test on a physical phone and with an outside-class tester, then
  consider a managed database and safe migrations before any real business
  use. The mobile check for this assignment used a 390px responsive browser
  viewport, not a physical phone.

## Project choice

I chose the cafe ordering application option because I understand the customer
experience of ordering food and the need for kitchen staff to track orders.
Cafe Gharti is a good setting for a prototype because a simple digital order
flow can reduce waiting and make order status easier to see.

## Problem statement

Cafe Gharti currently handles customer orders at the counter and tracks their
progress through informal communication between the counter and kitchen staff.
This causes long waits and uncertainty for customers, and makes it harder for
staff to keep orders organized during busy periods. Our prototype will display
the menu, accept customer orders, and let kitchen staff move each order through
received, preparing, ready, and picked up so that customers get clearer status
updates and staff can work from one shared order list.

## Target users

### Maya, a morning customer

- **Role:** Customer who stops for coffee and breakfast before work
- **Main goals:** Choose an item quickly, place an accurate order, and know when
  it is ready
- **Frustrations today:** Waiting in line and having to ask whether an order is
  ready
- **Comfort with technology:** Comfortable using websites and mobile ordering
- **Quote:** “I want to order quickly and get back to work without guessing
  when my coffee is ready.”

### Luis, a kitchen staff member

- **Role:** Staff member who prepares and updates customer orders
- **Main goals:** See new orders clearly, work through them in priority order,
  and mark completed orders
- **Frustrations today:** Verbal requests can be missed, and staff may not know
  which orders are already being prepared
- **Comfort with technology:** Comfortable with a simple tablet or computer
  interface
- **Quote:** “I need one clear list that shows what is new, what I am making,
  and what is ready.”

## Prototype scope

### Must-have features

1. A menu page showing available items, descriptions, and prices
2. An order form for selecting menu items and entering a customer name
3. Order confirmation after an order is submitted
4. A kitchen board showing received, preparing, ready, and picked-up orders
5. Controls for staff to move an order to its next status
6. An order history view for recently completed orders
7. A simple menu administration view for adding or updating items

### Not in this prototype

- Online payments or storing credit-card information
- SMS, email, or push-notification reminders
- A native iOS or Android mobile app
- Loyalty points, coupons, or customer accounts
- Delivery routing or third-party delivery integration
- Inventory tracking and automatic ingredient purchasing

## Questions

### 1. Why is a “not in this prototype” list useful?

The list keeps the prototype focused on the most important ordering and kitchen
workflow instead of allowing the project to grow without limits. It also gives
the client a clear explanation of what is not being promised yet, which helps
set expectations and makes future features easier to prioritize.

### 2. Which persona matters most to the business owner, and why?

Luis, the kitchen staff member, matters most to the business owner for the
first prototype because the kitchen workflow determines whether orders are
prepared accurately and on time. Improving that workflow can reduce mistakes
and waiting, which directly affects both operating efficiency and customer
satisfaction.

## AI log

| Prompt given to Copilot | What Copilot produced | Kept, changed, or rejected | Why |
|---|---|---|---|
| Ask me five questions a product designer would ask before building an ordering app for a small Cuban café. | Questions about the current ordering process, customer types, kitchen workflow, order status, and prototype priorities. | Kept | The questions helped identify the users, current problems, and most important workflow. |
| Help me organize a café ordering prototype into must-have and out-of-scope features. | A list covering the menu, ordering, kitchen status, payments, notifications, and loyalty features. | Changed | I kept the ordering and kitchen workflow features and moved payments, notifications, and loyalty features out of scope to keep the prototype manageable. |
| Build the Flask sample data and routes for the Café Calle Ocho prototype. | A Flask app with menu, detail, order, kitchen, history, confirmation, status, and administration routes. | Changed | I reviewed the generated fields and routes, kept the required sample records and integer detail converter, and corrected the 404 and Jinja variable handling. |
| Convert the static menu mockup into a Jinja template that loops over menu items. | A template that grouped items and showed hard-coded prices in a few places. | Changed | I kept the category layout and loops, but changed prices to use `price_cents / 100` with two-decimal formatting and links generated through `url_for()`. |
| Convert the kitchen board into a shared-layout Jinja page with grouped status columns. | A board with status sections and order loops. | Changed | I kept the board structure, but renamed the order item field so Jinja could iterate it instead of resolving `items` as a dictionary method. |

## Running the Flask prototype

```powershell
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
.\\.venv\\Scripts\\python.exe -m flask --app app run --debug
```

Open `http://127.0.0.1:5000/`. Required routes include `/menu`, `/menu/<int:item_id>`,
`/order/new`, `/kitchen`, and `/orders`.

The app uses `SECRET_KEY` for session signing, with the development-only value
`dev` as a local fallback. Set a strong environment variable before deploying;
never commit a production secret. Running `init-db` creates a development
staff account (`staff` / `staff1234`) with a hashed password. New registrations
receive the customer role.

Run the route, authentication, and validation tests with pytest. Each pytest
fixture uses a fresh SQLite database in a temporary directory:

```powershell
.\\.venv\\Scripts\\python.exe -m pytest -v
```

Menu create/edit share server-side validation and are staff-only. Customers
must log in to place orders, and order history, confirmation, and status
lookups are restricted to the signed-in user's orders. The kitchen board and
order status changes are staff-only. Staff see only their own rows on My
orders; the kitchen board is the staff view of all orders. Order submission
validates quantity and uses POST/redirect/GET, while kitchen status changes
are accepted only through the next allowed POST transition.

## Week 3 answers

**Detail-route 404 flow:** The browser requests `/menu/<id>`, where Flask's
`<int:item_id>` converter validates and passes the integer to `item_detail()`.
The view looks up the row in SQLite using a `?` placeholder. If no row matches,
it calls `abort(404)` and the custom 404 handler renders `404.html` with a
404 status. Otherwise it renders `item.html` with the matching row.

**Why `url_for()`:** `url_for()` generates links from Flask view function names
instead of duplicating URL strings. It avoids broken navigation if routes
change and keeps template links tied to the application's route definitions.

**One Copilot correction:** Copilot-style conversion used a generic `order.items`
name in the kitchen template. Jinja interpreted `items` as a dictionary method,
so it could not iterate the order's item list. I renamed the sample-data field
to `line_items` and updated the loop.

**Hardest screen:** The kitchen board was hardest because it combines grouping,
an empty state, repeated orders, and status-specific call-to-action labels.
It also needed loops and conditionals to render only orders in each status
column while keeping the four-column wireframe layout.

## Week 3 AI code review

### Piece 1: detail view

In `app.py`, `item_detail(item_id)` uses the integer supplied by
`<int:item_id>`, searches `SAMPLE_ITEMS` for a matching dictionary, calls
`abort(404)` when there is no match, and passes the matching item to
`item.html`. I kept this implementation because it correctly separates route
validation from template rendering and uses a custom 404 page.

I changed the original AI-style loop to `next(...)` with `None` as the
fallback. I rejected generated code that used a typed `/menu/` URL inside
templates or that omitted the missing-record check. The remaining risk is that
an invalid string detail route does not match Flask's integer converter, so
Flask may serve a generic 404 rather than route through this view.

### Piece 2: kitchen board template

In `templates/kitchen.html`, Jinja loops over `statuses`, filters `orders`
for each status, prints order metadata and line items, and chooses the button
label from a conditional. I kept the loops and status-specific labels, but
renamed the line-item field from `items` to `line_items` after reviewing the
data passed by `kitchen()`. I rejected a hard-coded list of fake status links
and an extra picked-up section that was unrelated to active kitchen work.

The main weakness is that the action links all return to the kitchen page
instead of changing database-backed status. That is acceptable for this
prototype, but not for a live workflow. The template also assumes every order
has `line_items`; the data contract is currently implicit.

### Piece 3: shared layout and sample data

`templates/base.html` defines the document shell and primary navigation.
Each child template extends it and replaces the title and content blocks.
Every navigation target is generated with `url_for()`, so route names rather
than URL strings control links. I kept the Pico CSS CDN and viewport metadata.
I rejected repeating `<nav>` markup in every screen and rejected storing menu
prices as decimal values.

The menu table stores prices in integer cents, while templates divide by 100
and format to two decimals. This is consistent and avoids binary floating-point
arithmetic for currency. Category names, such as `"Hot drinks"` and `"Bakery"`,
are repeated across the database seed and templates.

## Week 3 AI code-review reflection

Copilot saved time by creating Flask route scaffolding and converting repeated
HTML into Jinja loops. It was especially useful for a first draft of the
sample dictionaries and status-column layout. It cost time when I had to trace
field names across `app.py` and templates. The kitchen template's `items`
field collided with Jinja dictionary behavior, and several repeated navigation
links could have drifted if paths changed. Next week, I will specify the exact
view variables, route names, field names, price units, and 404 behavior in each
prompt. I will also ask for the smallest code change first, test its links and
rendered variables, and review the diff before keeping it. This makes AI output
faster to verify and keeps me responsible for every line.

## Week 4: SQLite persistence

The database schema is in `schema.sql`; `db.py` provides request-scoped SQLite
connections and the `init-db` Flask command. The database is stored at
`instance/cafe.sqlite`, which is ignored by Git. Run
`.\\.venv\\Scripts\\python.exe -m flask --app app init-db` from the project
folder to rebuild it with the starter menu and orders.

The menu, menu detail, order selection, and menu administration views read
menu items from SQLite. Staff can add items at `/admin/menu/new`; the form
stores prices as integer cents and commits each insert. Existing kitchen and
order-history screens remain sample views for now.

### Questions

1. **What does the `?` placeholder protect the app from?** It keeps submitted
   values as data rather than executable SQL, preventing SQL injection. For
   example, a name such as `' OR 1=1 --` can alter an f-string-built query,
   while a parameterized query treats it as an ordinary name.
2. **Why store prices as cents?** Integer cents avoid binary floating-point
   rounding errors when storing and calculating money.
3. **What happens without `db.commit()`?** SQLite keeps the insert in the
   connection's uncommitted transaction. Closing the connection without a
   commit rolls it back, so the record does not appear on the next request.
4. **Which schema part changed after review?** I made `orders.user_id` nullable
   because the seeded orders are guest orders and do not have user accounts
   yet. The foreign key still validates user IDs when a user is provided.

### Copilot AI log

| Prompt (or what I was typing) | What Copilot produced | Kept, changed, or rejected | Why |
|---|---|---|---|
| Add SQLite database persistence for the cafe menu: schema, Flask connection helper and init command, database-backed list/detail pages, and a create form. | A SQLite schema and seed rows, request-scoped connection helper, initialization command, parameterized menu queries, and a staff form that inserts menu items. | Changed | I aligned the schema and routes with the existing Cafe Gharti menu fields, kept guest orders possible with a nullable user link, and left the unrelated order-board mock data unchanged. |

## Assignment 3.2 Copilot AI log

| Prompt (or what I was typing) | What Copilot produced | Kept, changed, or rejected | Why |
|---|---|---|---|
| Build Flask sample data and route functions for a cafe prototype. | Menu, detail, order, kitchen, history, confirmation, status, and admin routes. | Changed | Kept the required routes and integer detail converter; corrected 404 handling and passed variables explicitly. |
| Convert the static menu page into a Jinja template over `items`. | A loop with menu cards and price formatting. | Changed | Kept the loop and layout; kept cents in data and formatted `price_cents / 100` with two decimals. |
| Convert the kitchen board into Jinja. | Status-column loops and order cards. | Changed | Kept the grouped board and status conditions; renamed `items` to `line_items` and reviewed the view variables. |

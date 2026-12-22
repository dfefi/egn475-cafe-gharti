# Cafe Gharti

Cafe Gharti is a Flask café-ordering prototype. Customers can browse the menu,
place orders, and track their own orders. Staff can manage menu items and move
orders through the kitchen workflow.

## Project links

- **Live demo:** https://lalgharti.pythonanywhere.com/
- **Repository:** https://github.com/dfefi/egn475-cafe-gharti

## Current features

- Browse only available menu items, with prices and descriptions.
- Register and sign in as a customer; place orders with one or more items,
  per-item quantities, a live subtotal, and optional notes.
- View personal order history, confirmation details, and order status.
- Use a staff-only kitchen board to move orders from received to preparing,
  ready, and picked up.
- Review recent orders from all customer accounts in the staff-only order
  history.
- Add, edit, and remove menu items through staff-only menu administration.
- Validate submitted data and restrict customer order views to their owners.
- Store users, menu items, and orders in SQLite.
- Use responsive layouts for mobile and desktop screens.

## Screenshots

| Menu | Place an order |
|---|---|
| ![Cafe Gharti menu](submission-assets/01-menu-list.png) | ![Order form](submission-assets/03-filled-form.png) |

| Customer orders | Staff kitchen board |
|---|---|
| ![Customer order history](submission-assets/w8-customer-my-orders.png) | ![Staff kitchen board](submission-assets/w8-staff-kitchen-complete.png) |

| Order confirmation | Menu administration |
|---|---|
| ![Order confirmation](submission-assets/w8-customer-confirmation.png) | ![Menu administration](submission-assets/w8-menu-admin.png) |

| Mobile order form |
|---|
| ![Mobile order form](submission-assets/w8-mobile-order-form.png) |

## Run locally

From PowerShell, clone the repository, create and activate a virtual
environment, install dependencies, initialize the database, and start Flask:

```powershell
git clone https://github.com/dfefi/egn475-cafe-gharti.git
cd egn475-cafe-gharti
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

Open http://127.0.0.1:5000/. The database is stored at
`instance/cafe.sqlite`. The `init-db` command recreates the database and
replaces its contents; use it only when setting up or intentionally resetting
a database.

## Tests

Run the test suite with:

```powershell
python -m pytest -v
```

## Demo accounts and configuration

- **Staff:** username `staff`, password `staff1234` (created by `init-db`;
  demonstration use only).
- **Customer:** register an account at `/register`.

The app falls back to the development-only `SECRET_KEY` value `dev`. Set a
strong `SECRET_KEY` environment variable when running outside local
development, and never commit a production secret.

## Deployment

The app is deployed on PythonAnywhere and uses Python 3.12 with a WSGI entry
point and SQLite database. The live site's availability may depend on the
hosting account's renewal requirements.

## Scope

This is a learning prototype, not a production ordering system. It does not
include payment processing, inventory management, notifications, or delivery.
See [USER_STORIES.md](USER_STORIES.md) for the project backlog and
[WIREFRAMES_AND_REVIEW.md](WIREFRAMES_AND_REVIEW.md) for the screen flow and
design review.

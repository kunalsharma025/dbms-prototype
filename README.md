# IEM Store + Database Access Governance

A Streamlit application connected to a real MySQL database (`iems_store`:
22 brands, 50 in-ear monitors, 3 customers, 4 orders). One sign-in page
serves two sides of the same system:

- **Customer storefront** — catalogue with search, brand/category filters,
  sorting and pagination; product details with brand origin, driver type,
  tier and rating source; cart, checkout, saved items and order history.
  Orders are written to MySQL and stock is decremented.
- **Staff access-governance console** — who can access what, and who
  approved it. Access requests, Manager-only approvals, permanent and
  temporary grants (Active / Expired / Revoked), permissions by person and
  by table, high-risk access, break-glass emergency access,
  joiners/movers/leavers, a searchable audit log with export, and periodic
  access review.

The person who requests access is never the person who grants it: only the
Manager (`meera_manager`) can approve, reject or revoke. Every sign-in,
request, decision, order and review action is recorded in the audit log.

## Technology

- Python + Streamlit
- MySQL (`iems_store`), via `mysql-connector-python`
- Governance records are maintained in the application; it does not execute
  real MySQL `GRANT` / `REVOKE` commands. Temporary-access expiry is checked
  manually through the application (Approvals → Run Manual Expiry Check).

## Setup

1. Import the database in MySQL Workbench (or the MySQL client):

   ```sql
   SOURCE sql/iems_store_50.sql;
   ```

   This creates the `iems_store` database, its tables, the catalogue data,
   and the demo staff accounts with least-privilege grants.

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:

   ```bash
   python -m streamlit run app.py
   ```

4. Sign in. The MySQL password is typed into the app and used only to
   connect during the session — it is never stored in code or in this
   repository. When hosted, database details are read from Streamlit
   secrets instead.

## Sign-in accounts

| Username | Role | Access |
|---|---|---|
| `rahul_dev` | Developer | Read, create, update `iems` — no delete |
| `anaya_support` | Support | Read-only `iems`, `customers` |
| `vikram_analyst` | Analyst | Read-only `iems`, `orders` |
| `meera_manager` | Manager | Read/update `iems`; approves access requests |
| `old_service` | Retired service account | Full access incl. DELETE — blocked at sign-in; the high-risk case the console exists to find |

Customers sign in with their username or email (for example `aarav` or
`aarav@gmail.com`), or create an account, which is inserted into the
`customers` table.

## Project structure

```
app.py                  Entry point
images.py               Product photography (one photo per model)
requirements.txt        Dependencies
sql/iems_store_50.sql   Database creation, data and demo grants
store/
  data.py               Staff, departments, tables, permission definitions
  db.py                 MySQL connection and cached data loading
  state.py              Session state, orders, audit, expiry check
  style.py              Dark studio styling, themes, ambient frost
  auth.py               Sign-in, registration, header
  shop.py               Customer storefront
  staff.py              Access-governance console
```

## Notes

- Requests, grants, audit entries and cart state are session-based demo
  records; catalogue, customers and orders are live MySQL data.
- Six colour themes are available from the Theme button on every page.

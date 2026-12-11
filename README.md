# IEM Store + Database Access Governance

This is a website made with Python and MySQL.

It has one sign-in page and two sides:

- **Shop side (for customers)** — See 50 earphones (IEMs) from 22 brands.
  Search, filter, sort, add to cart, buy, and see your past orders.
  Buying writes a real order into MySQL and reduces the stock.
- **Staff side (for access control)** — See who can access which table,
  who approved it, and when the access ends.

The main rule of this project is simple:

> The person who asks for access can never approve their own request.
> Only the Manager can approve.

## Screenshots

**Sign-in page** — one page for customers and staff.

![Sign-in page](docs/screenshots/sign-in.jpg)

**Customer shop** — search, filters, sorting, 9 products per page.

![Customer shop](docs/screenshots/shop.jpg)

**Staff Overview** — counts, your own access, databases, people and departments.

![Staff Overview](docs/screenshots/overview.jpg)

**Approvals** — only the Manager sees Approve and Reject.

![Approvals](docs/screenshots/approvals.jpg)

## What the staff side can do

- **Overview** — Total counts, pending requests, access ending soon,
  databases, people and departments, and your own access.
- **Access Requests** — Ask for access to one table for 1 to 30 days.
- **Approvals** — Only the Manager can approve, reject, or revoke.
  Also shows all grants: permanent and temporary, Active / Expired / Revoked.
- **Permissions** — Check access by person, or by table.
- **Risk & Emergency Access** — Shows the risky old account
  (`old_service`, full access, no owner) and lets the Manager take
  emergency access for 4 hours.
- **Joiners, Movers & Leavers** — Add a new person with read-only access,
  remove old access when a person changes role, remove all access when a
  person leaves.
- **Audit Log** — Every sign-in, request, approval, order and review is
  written here with the date. You can search it and download it.
- **Access Review** — The Manager checks every account and confirms or
  revokes its access.

## How to run it

**Step 1 — Make the database.** Open MySQL Workbench and run this file:

```sql
SOURCE sql/iems_store_50.sql;
```

This creates the database `iems_store`, its 4 tables, all the data, and
the demo staff accounts.

**Step 2 — Install the Python packages.**

```bash
pip install -r requirements.txt
```

**Step 3 — Start the app.**

```bash
python -m streamlit run app.py
```

**Step 4 — Sign in.** Type your MySQL password in the app. The password is
used only to connect. It is never saved in the code or in this repo.

## Sign-in accounts

| Username | Job | What they can access |
|---|---|---|
| `rahul_dev` | Developer | Read, add, change `iems`. No delete. |
| `anaya_support` | Support | Read only: `iems`, `customers` |
| `vikram_analyst` | Analyst | Read only: `iems`, `orders` |
| `meera_manager` | Manager | Read and change `iems`. Approves requests. |
| `old_service` | Old service account | Full access, even delete. Blocked at sign-in. This is the risky account the project must find. |

Customers sign in with a username or email, for example `aarav` or
`aarav@gmail.com`. New customers can also create an account. The new
account is saved in the `customers` table.

## How it is built

```mermaid
flowchart LR
    U[Browser] --> APP[Streamlit app<br/>app.py]
    APP --> AUTH[store/auth.py<br/>sign-in]
    APP --> SHOP[store/shop.py<br/>shop]
    APP --> STAFF[store/staff.py<br/>staff console]
    AUTH --> DB[(MySQL<br/>iems_store)]
    SHOP --> DB
    STAFF --> STATE[store/state.py<br/>requests, grants, audit log]
    DB --> TABLES[brands, iems<br/>customers, orders]
```

Shop data (products, customers, orders) is live MySQL data.
Governance data (requests, grants, audit log) is kept in the app session.
The app does not run real MySQL `GRANT` or `REVOKE` commands. Temporary
access expiry is checked by hand in the app: **Approvals → Run Manual
Expiry Check**. This is the scope of the assignment.

## Database tables

```mermaid
erDiagram
    BRANDS ||--o{ IEMS : "brand_id"
    CUSTOMERS ||--o{ ORDERS : "customer_id"
    IEMS ||--o{ ORDERS : "iem_id"
    BRANDS {
        int brand_id PK
        string brand_name
        string country
    }
    IEMS {
        int iem_id PK
        string model
        int brand_id FK
        string driver_type
        int price_inr
        int stock
        string category
        string tier
        decimal score
    }
    CUSTOMERS {
        int customer_id PK
        string name
        string email UK
        string phone UK
    }
    ORDERS {
        int order_id PK
        int customer_id FK
        int iem_id FK
        int quantity
        date order_date
    }
```

## Files in this project

```
app.py                  Start file
images.py               One photo for each earphone
requirements.txt        Python packages needed
sql/iems_store_50.sql   Makes the database and fills the data
store/
  data.py               Staff, departments, who can access what
  db.py                 Talks to MySQL
  state.py              Requests, grants, audit log, orders
  style.py              Dark look, themes, frost on sign-in page
  auth.py               Sign-in and new account
  shop.py               Customer shop
  staff.py              Staff access console
tests/test_app.py       Tests (no database needed)
docs/PROJECT-EXPLAINED.md   Full explanation of every file
```

## Tests

```bash
python tests/test_app.py
```

The tests run the real app with a fake MySQL, so no database is needed.
They check the sign-in page, staff sign-in, every staff section, Manager
sign-in, and the shop.

## Good to know

- If MySQL is off, or the database is missing, or the password is wrong,
  the app says exactly which problem it is. It does not crash.
- All SQL uses safe parameters, so typed text cannot break the database.
- There are 6 colour themes. Use the Theme button on any page.

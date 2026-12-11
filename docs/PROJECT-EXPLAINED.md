# Project Explained — IEM Store + Database Access Governance

How every module works, in plain language. Written so the project can be
explained confidently in a viva or interview.

## The one idea

One sign-in page, two sides. Customers see a shop. Staff see a governance
console that answers: **who can access what, who approved it, and when does
it expire?** The person who requests access is never the person who grants
it — only the Manager approves. That separation is the whole point of
access governance.

## Module by module

### `app.py` — entry point
Applies styling, initialises session state, then routes: no user → sign-in
page; customer → shop; staff → governance console. If the database cannot
be reached after sign-in, it shows a clear connection-failed page with
checks, instead of crashing.

### `store/data.py` — definitions
The governance model as data: the four tables, the five staff accounts with
roles and departments, each account's permanent permissions per table
(`SELECT / INSERT / UPDATE / DELETE`, or `-` for no access), plain-language
labels (Read / Create / Update / Delete), and a note explaining why each
table is sensitive. `old_service` is deliberately included: a retired
service account with full DELETE access and no owner — the risky-access
case the console exists to find.

### `store/db.py` — MySQL layer
Three jobs. `db_secrets()` reads hosted database details from Streamlit
secrets when deployed. `try_db_password()` tests the typed password against
the limited `iem_app` user first, then `root`, and reports exactly what is
wrong: server down, database missing, or wrong password (MySQL error codes
2003 / 1049 / 1045). `load_data()` loads iems (joined with brands),
brands, customers and orders, cached for 60 seconds. The password is typed
in the app and kept only in session memory — never in code, never in git.
All connections have a 5-second timeout so failures are fast and clear.
All SQL uses parameterised queries (`%s`), so user input cannot inject SQL.

### `store/state.py` — session records and business logic
Requests, grants, audit entries, cart, saved items and joiners live in
Streamlit session state, seeded with a realistic audit history. Key
functions: `eff()` computes a person's effective access after revokes and
old-service removal; `explain()` writes the approval summary the Manager
reads before deciding; `run_manual_expiry_check()` marks temporary grants
expired (manual, per project scope); `place_order()` checks stock, inserts
the order, decrements stock, commits, and writes an audit entry. Every new
audit entry is stamped with today's date.

### `store/auth.py` — sign-in and registration
Customers sign in with username or email; staff with their account ID.
`old_service` is blocked at sign-in. New customers are inserted into the
real `customers` table. Failed sign-ins are written to the audit log with
the reason. The header shows who is signed in; the Manager also sees the
pending-approval count.

### `store/shop.py` — customer storefront
Top-rated spotlight, search, brand/category filters, sorting, and
pagination (9 products per page; changing a filter returns to page 1).
Product cards and a detail view show price, tier, rating, driver, brand
origin and rating source. Cart with checkout, buy-now, saved wishlist and
order history — orders and stock changes go to MySQL.

### `store/staff.py` — governance console
Eight sections. **Overview**: counts, pending and expiring alerts, databases,
people and departments, and your own access. **Access Requests**: submit a
request (person, table, 1–30 days); duplicate pending requests are refused.
**Approvals**: Manager-only approve/reject/revoke, manual expiry check,
decision history with days remaining, and the full grants list — permanent
and temporary, Active / Expired / Revoked. **Permissions**: inspect by
person or by table. **Risk & Emergency Access**: the `old_service` risk and
4-hour break-glass access for the Manager. **Joiners, Movers & Leavers**:
read-only joiner provisioning, legacy-access removal on role change, leaver
revocation. **Audit Log**: searchable, exportable. **Access Review**:
Manager confirms or revokes each account, joiners included.

### `store/style.py` — look and feel
Dark studio theme over the stone IEM photograph, six accent themes, frost
drifting on the sign-in page only (decoration stays off the working pages),
and a smooth page-change sweep. Notice boxes are custom-built so errors,
warnings and confirmations stay readable on the dark background.

### `images.py` — photography
One real product photo per model (50), plus the background and hero images.

## Error handling

- Database down, database missing, and wrong password each produce a
  specific message — never a raw traceback.
- Empty or invalid inputs are refused with a message: missing username,
  invalid email, duplicate account email, duplicate pending request,
  duplicate joiner, insufficient stock.
- Quantities and request durations are bounded by the input widgets.
- Orders are parameterised SQL with a stock check before insert.

## Honest limits

- Governance records are session-based demo data; catalogue, customers and
  orders are live MySQL. Approving a grant records it — it does not execute
  real `GRANT` / `REVOKE`, by design and by the assignment scope.
- Sign-in is a demo login: the MySQL password proves database access, and
  the username selects the role. A production system would store per-user
  password hashes.
- Checkout inserts cart lines one by one; if a later line fails, earlier
  orders remain and the message reports each result.

## Likely viva questions

- **Why can Rahul not approve his own request?** Separation of duties —
  requester and approver must differ, otherwise governance is meaningless.
- **What is least privilege here?** Each account has only the access its
  job needs: Support reads customers, Analyst reads orders, nobody except
  the retired account can DELETE.
- **Why is `old_service` dangerous?** Full access, no owner, inactive —
  exactly the account an attacker or a mistake abuses. The console surfaces
  it and can remove it.
- **Permanent vs temporary grants?** Permanent grants are the standing
  permissions; temporary grants come from approved requests and expire.
- **Where is the password stored?** Nowhere. Typed at sign-in, held in
  session memory; hosted, it comes from Streamlit secrets.

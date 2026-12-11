"""Smoke tests for the IEM Store app.

Runs the real Streamlit app against a fake MySQL connector, so no database
is needed:  python tests/test_app.py
Covers the sign-in page, staff sign-in with every governance section,
Manager sign-in, and the customer storefront.
"""
import os
import sys
import types

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

IEMS = [{"iem_id": i, "model": f"Model {i}", "brand_name": b, "country": c,
         "driver_type": d, "price_inr": 1000 * i, "stock": 10, "category": cat,
         "tier": "A", "score": 9.0 - i / 10, "reddit_positive": 90,
         "reddit_users": 100, "source": "Expert"}
        for i, (b, c, d, cat) in enumerate(
            [("Sennheiser", "Germany", "Dynamic", "Premium"),
             ("Moondrop", "China", "Hybrid", "Mid"),
             ("Final", "Japan", "BA", "Budget")] * 4, start=1)]
BRANDS = [{"brand_id": 1, "brand_name": "Sennheiser", "country": "Germany"},
          {"brand_id": 2, "brand_name": "Moondrop", "country": "China"},
          {"brand_id": 3, "brand_name": "Final", "country": "Japan"}]
CUSTOMERS = [{"customer_id": 1, "name": "Aarav Sharma", "email": "aarav@gmail.com", "phone": "1"},
             {"customer_id": 2, "name": "Priya Nair", "email": "priya@gmail.com", "phone": "2"}]
ORDERS = [{"order_id": 1, "customer_id": 1, "iem_id": 1, "quantity": 1,
           "order_date": "2026-11-28", "model": "Model 1",
           "brand_name": "Sennheiser", "price_inr": 1000}]


class FakeError(Exception):
    errno = None


class FakeCursor:
    """Answers the app's queries with fixed rows. Specific queries are
    matched before generic ones so lookups are never swallowed."""

    def __init__(self, dictionary=False):
        self.dictionary = dictionary
        self._rows = []

    def execute(self, sql, params=None):
        q = " ".join(sql.lower().split())
        if "select stock from iems" in q:
            self._rows = [(10,)]
        elif "coalesce(max(order_id)" in q:
            self._rows = [(4,)]
        elif "select name from customers" in q:
            self._rows = [("Aarav Sharma",)]
        elif "select i.model, b.brand_name from iems" in q:
            self._rows = [("Model 1", "Sennheiser")]
        elif "from iems i join brands" in q:
            self._rows = IEMS
        elif "from orders o" in q:
            self._rows = ORDERS
        elif "from brands" in q:
            self._rows = BRANDS
        elif "from customers" in q:
            self._rows = CUSTOMERS
        else:
            self._rows = []

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def close(self):
        pass


class FakeConn:
    def cursor(self, dictionary=False):
        return FakeCursor(dictionary)

    def commit(self):
        pass

    def close(self):
        pass


mysql_mod = types.ModuleType("mysql")
connector_mod = types.ModuleType("mysql.connector")
connector_mod.connect = lambda **kw: FakeConn()
connector_mod.Error = FakeError
mysql_mod.connector = connector_mod
sys.modules["mysql"] = mysql_mod
sys.modules["mysql.connector"] = connector_mod

from streamlit.testing.v1 import AppTest  # noqa: E402

FAILURES = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        FAILURES.append(name)


def fresh(user=None):
    at = AppTest.from_file(os.path.join(APP_DIR, "app.py"))
    at.run()
    if user:
        at.session_state["user"] = user
        at.session_state["db_user"] = "iem_app"
        at.session_state["db_password"] = "test"
        at.run()
    return at


def main():
    at = fresh()
    check("sign-in page renders", not at.exception)

    at = fresh({"kind": "staff", "name": "rahul_dev", "id": None})
    check("staff sign-in (rahul_dev)", not at.exception)
    md = " ".join(m.value for m in at.markdown)
    check("overview shows signed-in access", "Your access" in md)
    nav = next((r for r in at.radio if "Overview" in list(r.options)), None)
    check("governance menu present", nav is not None)
    for section in list(nav.options):
        nav.set_value(section).run()
        check(f"staff section: {section}", not at.exception)
        nav = next((r for r in at.radio if "Overview" in list(r.options)), nav)

    at = fresh({"kind": "staff", "name": "meera_manager", "id": None})
    check("manager sign-in (meera_manager)", not at.exception)

    at = fresh({"kind": "customer", "name": "Aarav Sharma", "id": 1})
    check("customer storefront", not at.exception)
    md = " ".join(m.value for m in at.markdown)
    check("storefront lists products", "Model" in md)
    check("no stray None rendered", "`None`" not in md)

    print("FAILURES:", FAILURES if FAILURES else "none")
    sys.exit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()

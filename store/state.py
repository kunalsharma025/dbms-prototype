# state.py — session state, orders & governance helpers.
import datetime

import streamlit as st

from store.data import PERMS, display_name, plain
from store.db import db_connect, load_data


# ====================================================================
# 4. SESSION STATE, ORDERS & GOVERNANCE HELPERS
# ====================================================================

FAKE_AUDIT = [
    "2026-11-10 · System initialised · 5 staff accounts loaded",
    "2026-11-10 · Risk identified: old_service · unrestricted DELETE access · inactive account",
    "2026-11-12 · Signed in: rahul_dev",
    "2026-11-12 · Inventory updated: rahul_dev · KZ ZS10 Pro X · +10 units",
    "2026-11-15 · Orders report accessed: vikram_analyst",
    "2026-11-18 · Price updated: meera_manager · Sennheiser IE 600 · ₹54,999",
    "2026-11-20 · Customer support case handled: anaya_support · Aarav Sharma order",
    "2026-11-25 · Access approved: meera_manager · rahul_dev · orders · 7 days",
    "2026-11-28 · Order placed: aarav@gmail.com · TRUTHEAR Hexa",
    "2026-12-02 · Authentication failed: incorrect MySQL password · rahul_dev",
    "2026-12-05 · Access approved: meera_manager · anaya_support · customers · 7 days",
    "2026-12-09 · Risk review: old_service inactive for four months · no assigned owner · access retained",
]

def init_state():
    defaults = {
        "user": None,
        "db_user": "",
        "db_password": "",
        "login_error": "",
        "login_kind": "Customer",
        "theme": "Abyss",
        "saved": [],
        "show_wave": False,
        "requests": [],
        "old_removed": False,
        "emergency_until": None,
        "detail_id": None,
        "cart": [],
        "revoked": [],
        "joiners": [],
        "order_msg": "",
        "flash": "",
        "buy_msg": "",
        "shop_page": 1,
        "audit": list(FAKE_AUDIT),
    }
    for k, v in defaults.items():
        st.session_state.setdefault(k, v)

def pending():
    return [r for r in st.session_state.requests if r["status"] == "pending"]

def audit(text):
    stamp = datetime.date.today().isoformat()
    st.session_state.audit.append(f"{stamp} · {text}")

def eff(name, t):
    if name in st.session_state.revoked or (name == "old_service" and st.session_state.old_removed):
        return "-"
    if name in PERMS:
        return PERMS[name][t]
    for j in st.session_state.joiners:  # joiners start read-only on the catalogue
        if j["name"] == name:
            return "SELECT" if t == "iems" else "-"
    return "-"

def run_manual_expiry_check():
    """Manually scans temporary grants and marks expired ones per project scope."""
    today = datetime.date.today()
    expired_count = 0
    for r in st.session_state.requests:
        if r["status"] == "approved" and r.get("expires"):
            if datetime.date.fromisoformat(r["expires"]) < today:
                r["status"] = "expired"
                expired_count += 1
                audit(f"Temporary access expired (manual check): {r['who']} · {r['table']}")
    return expired_count

def place_order(cid, iem_id, qty):
    try:
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("SELECT stock FROM iems WHERE iem_id=%s", (iem_id,))
        row = cur.fetchone()
        if not row or row[0] < qty:
            cur.close()
            conn.close()
            return False, "Insufficient stock."
        cur.execute("SELECT COALESCE(MAX(order_id),0) FROM orders")
        nid = cur.fetchone()[0] + 1
        cur.execute("INSERT INTO orders VALUES (%s,%s,%s,%s,%s)",
                    (nid, cid, iem_id, qty, datetime.date.today()))
        cur.execute("UPDATE iems SET stock=stock-%s WHERE iem_id=%s", (qty, iem_id))
        conn.commit()
        try:
            cur.execute("SELECT name FROM customers WHERE customer_id=%s", (cid,))
            crow = cur.fetchone()
            cur.execute("""
                SELECT i.model, b.brand_name FROM iems i
                JOIN brands b ON b.brand_id = i.brand_id WHERE i.iem_id=%s
            """, (iem_id,))
            irow = cur.fetchone()
        except Exception:
            crow, irow = None, None
        cur.close()
        conn.close()
        load_data.clear()
        who = crow[0] if crow else f"customer {cid}"
        what = f"{irow[1]} {irow[0]}" if irow else f"IEM {iem_id}"
        audit(f"Order placed: {who} · {what} · Quantity {qty} · Order #{nid}")
        return True, f"Order #{nid} confirmed."
    except Exception as e:
        return False, f"Order could not be completed: {e}"

def place_orders(cid, cart):
    """Check out the whole cart in one transaction: either every order is
    placed and stock updated, or nothing changes."""
    try:
        conn = db_connect()
        cur = conn.cursor()
        for line in cart:  # check all stock before writing anything
            cur.execute("SELECT stock FROM iems WHERE iem_id=%s", (line["iem_id"],))
            row = cur.fetchone()
            if not row or row[0] < line["qty"]:
                cur.close(); conn.close()
                return False, f"Insufficient stock for {line['brand']} {line['model']}."
        cur.execute("SELECT COALESCE(MAX(order_id),0) FROM orders")
        nid = cur.fetchone()[0]
        placed = []
        for line in cart:
            nid += 1
            cur.execute("INSERT INTO orders VALUES (%s,%s,%s,%s,%s)",
                        (nid, cid, line["iem_id"], line["qty"], datetime.date.today()))
            cur.execute("UPDATE iems SET stock=stock-%s WHERE iem_id=%s",
                        (line["qty"], line["iem_id"]))
            placed.append(nid)
        conn.commit()
        cur.close(); conn.close(); load_data.clear()
        audit(f"Checkout complete: customer {cid} · {len(placed)} order(s) · "
              + ", ".join(f"#{n}" for n in placed))
        return True, "Checkout complete. Order(s): " + ", ".join(f"#{n}" for n in placed) + "."
    except Exception as e:
        return False, f"Checkout could not be completed: {e}"

def add_cart(item, qty):
    for line in st.session_state.cart:
        if line["iem_id"] == item["iem_id"]:
            line["qty"] = min(5, line["qty"] + qty)
            return
    st.session_state.cart.append({
        "iem_id": item["iem_id"],
        "qty": qty,
        "model": item["model"],
        "brand": item["brand_name"],
        "price": item["price_inr"],
    })

def explain(who, table):
    p = PERMS.get(who, {}).get(table, "-")
    can = plain(p) if p != "-" else "Read"
    if "," in can:
        can = " and".join(can.rsplit(",", 1))
    delete_note = "Delete access is included." if "DELETE" in p else "Delete access is not included."
    return (f"Approval grants {display_name(who)} {can} access to {table} for the requested period. "
            f"{delete_note} Access to all other tables remains unchanged.")

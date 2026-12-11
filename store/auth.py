# auth.py — authentication & top header.
import streamlit as st

from images import IMAGES
from store.data import FEATURED, STAFF, country_flag, display_name, inr
from store.db import db_cfg, db_connect, db_secrets, load_data, try_db_password
from store.state import audit, pending
from store.style import (current_theme, error_box, hero_banner, info_box,
                         render_ambient_atmosphere, theme_popover)


# ====================================================================
# 6. AUTHENTICATION & TOP HEADER
# ====================================================================

def resolve_user(name, customers, kind):
    name = (name or "").strip()
    if not name:
        return None, "Enter your username."
    if kind == "Staff":
        if name == "old_service":
            return None, "Access blocked: old_service is a retired service account and cannot sign in."
        if name in STAFF:
            return {"kind": "staff", "name": name, "id": None}, ""
        return None, f"Staff account not recognised: {name}. Use rahul_dev, anaya_support, vikram_analyst or meera_manager."
    for c in customers:
        email = c["email"].lower()
        if name.lower() in (email, email.split("@")[0], c["name"].lower()):
            return {"kind": "customer", "name": c["name"], "id": c["customer_id"]}, ""
    return None, f"Customer account not recognised: {name}. Enter a registered username or email address."

def _connect_or_error(password, secrets):
    if secrets is not None:
        return secrets, ""
    if not password:
        return None, "Enter your MySQL password."
    user, problem = try_db_password(password)
    if problem == "down":
        return None, "MySQL is unavailable. Confirm that the MySQL service is running, then try again."
    if problem == "nodb":
        return None, "Database iems_store was not found. Import sql/iems_store_50.sql, then try again."
    if not user:
        return None, "Incorrect MySQL password."
    st.session_state.db_user = user
    st.session_state.db_password = password
    st.cache_data.clear()
    return db_cfg(), ""

def do_login(name, password, secrets, kind):
    st.session_state.login_error = ""
    cfg, err = _connect_or_error(password, secrets)
    if err:
        if "Incorrect" in err:
            audit(f"Authentication failed: incorrect MySQL password · {name or 'no username'}")
        elif "unavailable" in err:
            audit("Authentication failed: MySQL unavailable")
        elif "not found" in err:
            audit("Authentication failed: database iems_store not found")
        st.session_state.login_error = err
        st.rerun()
    try:
        _, _, customers, _ = load_data(cfg["host"], cfg["port"], cfg["user"], cfg["password"])
    except Exception as e:
        st.session_state.login_error = f"Database connected, but data could not be loaded. MySQL: {e}"
        st.rerun()
    person, err = resolve_user(name, customers, kind)
    if err:
        if name == "old_service":
            audit("Authentication failed: blocked account old_service")
        elif name:
            audit(f"Authentication failed: unknown account {name}")
        st.session_state.login_error = err
        st.rerun()
    st.session_state.user = person
    st.session_state.login_error = ""
    st.session_state.show_wave = True
    audit(f"Signed in: {person['name']}")
    st.rerun()

def signup_customer(name, email, password, secrets):
    st.session_state.login_error = ""
    name, email = (name or "").strip(), (email or "").strip()
    if not name:
        st.session_state.login_error = "Enter your full name."
        st.rerun()
    if "@" not in email or "." not in email:
        st.session_state.login_error = "Enter a valid email address."
        st.rerun()
    cfg, err = _connect_or_error(password, secrets)
    if err:
        st.session_state.login_error = err
        st.rerun()
    try:
        _, _, customers, _ = load_data(cfg["host"], cfg["port"], cfg["user"], cfg["password"])
    except Exception as e:
        st.session_state.login_error = f"Database connected, but data could not be loaded. MySQL: {e}"
        st.rerun()
    if any(c["email"].lower() == email.lower() for c in customers):
        st.session_state.login_error = "An account already exists for this email address. Sign in to continue."
        st.rerun()
    try:
        nid = max([c["customer_id"] for c in customers], default=0) + 1
        conn = db_connect()
        cur = conn.cursor()
        cur.execute("INSERT INTO customers (customer_id, name, email, phone) VALUES (%s,%s,%s,%s)",
                    (nid, name, email, None))  # NULL phone: UNIQUE allows many NULLs, not many "" 
        conn.commit()
        cur.close()
        conn.close()
        load_data.clear()
    except Exception as e:
        st.session_state.login_error = f"Account could not be created. MySQL: {e}"
        st.rerun()
    st.session_state.user = {"kind": "customer", "name": name, "id": nid}
    st.session_state.login_error = ""
    st.session_state.show_wave = True
    audit(f"Account created: {name} · Customer")
    st.rerun()

def _set_kind(k):
    st.session_state.login_kind = k
    st.session_state.login_error = ""

def login_page():
    top_l, top_r = st.columns([5, 1.3])
    with top_l:
        st.markdown("### IEM Store")
    with top_r:
        theme_popover()

    hero_banner("IEM Store", "Precision sound, considered design — 50 curated monitors across 22 brands.")

    kind = st.session_state.get("login_kind", "Customer")
    k1, k2 = st.columns(2)
    k1.button("Customer Storefront", key="kind_customer", use_container_width=True,
              type="primary" if kind == "Customer" else "secondary",
              on_click=_set_kind, args=("Customer",))
    k2.button("Staff & Access Governance", key="kind_staff", use_container_width=True,
              type="primary" if kind == "Staff" else "secondary",
              on_click=_set_kind, args=("Staff",))

    left, right = st.columns([1.2, 1])
    with left:
        st.subheader("Featured Collection")
        if st.session_state.get("buy_msg"):
            info_box(st.session_state.buy_msg)
            st.session_state.buy_msg = ""
        for iem_id, fname, price, country in FEATURED:
            with st.container(border=True):
                c1, c2 = st.columns([1, 2.2])
                c1.image(IMAGES[iem_id], use_container_width=True)
                c2.markdown(f"**{fname}** &nbsp; <span class='meta-tag'>{country_flag(country)}</span>", unsafe_allow_html=True)
                c2.markdown(f"<span class='price'>{inr(price)}</span>", unsafe_allow_html=True)
                if c2.button("Sign In to Purchase", key=f"buy_{iem_id}", type="secondary"):
                    st.session_state.buy_msg = f"Sign in as a customer to purchase the {fname}."
                    st.rerun()
        m1, m2, m3 = st.columns(3)
        m1.metric("In-Ear Monitors", 50)
        m2.metric("Brands", 22)
        m3.metric("Starting At", "₹1,499")

    with right:
        with st.container(border=True):
            secrets = db_secrets()
            if kind == "Staff":
                st.subheader("Staff Governance Sign In")
                st.caption("Authorized personnel: rahul_dev, anaya_support, vikram_analyst, meera_manager")
                name = st.text_input("Staff Username", placeholder="rahul_dev", key="login_user")
                pw = None
                if secrets is None:
                    pw = st.text_input("MySQL Password", type="password", key="login_pw")
                if st.button("Sign In to Governance Console", use_container_width=True):
                    do_login(name, pw, secrets, "Staff")
                if st.session_state.get("login_error"):
                    error_box(st.session_state.login_error)
            else:
                tab_in, tab_up = st.tabs(["Sign In", "Create Account"])
                with tab_in:
                    name = st.text_input("Username or Email", placeholder="aarav or aarav@gmail.com", key="login_user")
                    pw = None
                    if secrets is None:
                        pw = st.text_input("MySQL Password", type="password", key="login_pw")
                    if st.button("Sign In", use_container_width=True):
                        do_login(name, pw, secrets, "Customer")
                    if st.session_state.get("login_error"):
                        error_box(st.session_state.login_error)
                with tab_up:
                    new_name = st.text_input("Full Name", placeholder="Priya Nair", key="signup_name")
                    new_email = st.text_input("Email Address", placeholder="priya@gmail.com", key="signup_email")
                    st.caption("Your login username is the prefix before @.")
                    new_pw = None
                    if secrets is None:
                        new_pw = st.text_input("MySQL Password", type="password", key="signup_pw")
                    if st.button("Create Account", use_container_width=True):
                        signup_customer(new_name, new_email, new_pw, secrets)
                    if st.session_state.get("login_error"):
                        error_box(st.session_state.login_error)

    st.divider()
    st.markdown('<div style="text-align:center;font-size:1rem;font-weight:500;opacity:.75">'
                '© 2026 IEM Store</div>', unsafe_allow_html=True)

def header():
    user = st.session_state.user
    t = current_theme()
    shown = display_name(user["name"]) if user["kind"] == "staff" else user["name"]

    left, mid, theme_col, right = st.columns([4.2, 2, 1.3, 1])
    left.markdown(
        f'<div style="display:flex;align-items:center;gap:0.75rem;">'
        f'<span style="display:inline-flex;align-items:center;justify-content:center;'
        f'width:46px;height:46px;border-radius:2px;background:{t["accent"]};'
        f'color:#ffffff;font-weight:700;font-size:1.25rem">{shown[0].upper()}</span>'
        f'<span style="font-size:1.3rem;font-weight:500;color:#f3f1f8">{shown}</span></div>',
        unsafe_allow_html=True,
    )
    if user["kind"] == "staff" and user["name"] == "meera_manager" and pending():
        mid.markdown(
            f'<div style="padding-top:0.45rem;color:#ffebb8;font-size:0.88rem;font-weight:600">'
            f'● {len(pending())} Pending Approval{"s" if len(pending()) > 1 else ""}</div>',
            unsafe_allow_html=True,
        )
    with theme_col:
        theme_popover()
    if right.button("Sign Out", type="secondary", use_container_width=True):
        audit(f"Signed out: {user['name']}")
        st.session_state.user = None
        st.session_state.db_user = ""
        st.session_state.db_password = ""
        st.session_state.detail_id = None
        st.session_state.show_wave = True
        st.rerun()
    st.divider()

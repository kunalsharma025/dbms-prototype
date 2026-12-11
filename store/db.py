# db.py — MySQL connection & cached data layer.
import mysql.connector
import streamlit as st


# ====================================================================
# 3. MYSQL CONNECTION & CACHED DATA LAYER
# ====================================================================

def db_secrets():
    try:
        s = st.secrets["mysql"]
        return {
            "host": s["host"],
            "port": int(s["port"]) if "port" in s else 3306,
            "user": s["user"],
            "password": s["password"],
            "database": s.get("database", "iems_store"),
        }
    except Exception:
        return None

def db_cfg():
    s = db_secrets()
    if s:
        return s
    return {
        "host": "localhost",
        "port": 3306,
        "user": st.session_state.db_user,
        "password": st.session_state.db_password,
        "database": "iems_store",
    }

def db_connect():
    c = db_cfg()
    return mysql.connector.connect(
        host=c["host"], port=c["port"], user=c["user"],
        password=c["password"], database=c["database"], connect_timeout=5
    )

def try_db_password(password):
    saw_wrong = False
    for u in ("iem_app", "root"):
        try:
            conn = mysql.connector.connect(
                host="localhost", port=3306, user=u,
                password=password, database="iems_store", connect_timeout=5
            )
            conn.close()
            return u, None
        except mysql.connector.Error as e:
            code = getattr(e, "errno", None)
            if code == 2003:
                return None, "down"
            if code == 1049:
                return None, "nodb"
            if code == 1045:
                saw_wrong = True
                continue
            return None, "wrong"
        except Exception:
            continue
    return None, "wrong" if saw_wrong else "down"

@st.cache_data(ttl=60)
def load_data(host, port, user, password):
    conn = mysql.connector.connect(
        host=host, port=port, user=user, password=password,
        database="iems_store", connect_timeout=5
    )
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT i.iem_id, i.model, b.brand_name, b.country, i.driver_type, i.price_inr,
               i.stock, i.category, i.tier, i.score, i.reddit_positive, i.reddit_users, i.source
        FROM iems i JOIN brands b ON b.brand_id = i.brand_id ORDER BY i.iem_id
    """)
    iems = cur.fetchall()
    cur.execute("SELECT * FROM brands ORDER BY brand_id")
    brands = cur.fetchall()
    cur.execute("SELECT * FROM customers ORDER BY customer_id")
    customers = cur.fetchall()
    cur.execute("""
        SELECT o.*, i.model, b.brand_name, i.price_inr FROM orders o
        JOIN iems i ON i.iem_id = o.iem_id JOIN brands b ON b.brand_id = i.brand_id
        ORDER BY o.order_id
    """)
    orders = cur.fetchall()
    cur.close()
    conn.close()
    return iems, brands, customers, orders

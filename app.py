# app.py — application entry point.
import streamlit as st

from store.auth import header, login_page
from store.db import db_cfg, db_secrets, load_data
from store.shop import shop
from store.staff import staff_view
from store.state import init_state
from store.style import apply_style, error_box


# ====================================================================
# 9. APPLICATION ENTRY POINT
# ====================================================================

def main():
    init_state()
    if st.session_state.user is None:
        login_page()
        return
    cfg = db_cfg()
    try:
        iems, brands, customers, orders = load_data(cfg["host"], cfg["port"], cfg["user"], cfg["password"])
    except Exception as e:
        st.title("IEM Store")
        error_box("Database Connection Failed")
        st.write(f"MySQL: {e}")
        if st.button("Return to Sign In"):
            st.session_state.user = None
            st.session_state.db_password = ""
            st.session_state.show_wave = True
            st.rerun()
        st.stop()

    header()
    if st.session_state.user["kind"] == "customer":
        shop(iems, brands, orders)
    else:
        staff_view(iems, brands, customers, orders)

    st.divider()
    st.caption("Database: iems_store · Governance records & audit trail active in session.")

apply_style()
main()

# shop.py — customer storefront (with pagination).
import math

import streamlit as st

from images import IMAGES
from store.data import country_flag, iem_blurb, inr
from store.state import add_cart, place_order
from store.style import error_box, hero_banner, info_box, success_box


# ====================================================================
# 7. CUSTOMER STOREFRONT (WITH PAGINATION)
# ====================================================================

def source_line(i):
    if i["reddit_positive"]:
        return f"Community Consensus: {i['reddit_positive']}% Positive ({i['reddit_users']} listeners)"
    return "Rating Source: Studio Reference Assessment"

def shop(iems, brands, orders):
    user = st.session_state.user
    hero_banner("IEM Store", "The Collection — 50 Curated Models · 22 Audio Brands")

    if st.session_state.order_msg:
        success_box(st.session_state.order_msg)
        st.session_state.order_msg = ""

    if st.session_state.saved:
        saved = [i for i in iems if i["iem_id"] in st.session_state.saved]
        with st.expander(f"Saved Wishlist ({len(saved)} items)", expanded=False):
            for i in saved:
                st.write(f"• **{i['brand_name']} {i['model']}** — {inr(i['price_inr'])}")
            if st.button("Clear Wishlist", type="secondary"):
                st.session_state.saved = []
                st.rerun()

    if st.session_state.cart:
        total = sum(l["price"] * l["qty"] for l in st.session_state.cart)
        info_box(
            "Cart: "
            + ", ".join(f"{l['brand']} {l['model']} × {l['qty']}" for l in st.session_state.cart)
            + f"  |  Total: **{inr(total)}**"
        )
        c1, c2, _ = st.columns([1.2, 1.2, 4])
        if c1.button("Complete Checkout", use_container_width=True):
            ok, msgs = True, []
            for line in list(st.session_state.cart):
                good, msg = place_order(user["id"], line["iem_id"], line["qty"])
                ok, msgs = ok and good, msgs + [msg]
            if ok:
                st.session_state.cart = []
            st.session_state.order_msg = " ".join(msgs)
            st.rerun()
        if c2.button("Clear Cart", type="secondary", use_container_width=True):
            st.session_state.cart = []
            st.rerun()

    # Top Rated Spotlight
    top = max(iems, key=lambda x: float(x["score"]))
    with st.container(border=True):
        c1, c2 = st.columns([1, 2.6])
        c1.image(IMAGES[top["iem_id"]], use_container_width=True)
        c2.markdown(
            f"<span class='meta-tag'>TOP RATED</span> <span class='meta-tag'>TIER {top['tier']}</span> "
            f"<span class='meta-tag'>{country_flag(top.get('country', ''))}</span>",
            unsafe_allow_html=True,
        )
        c2.subheader(f"{top['brand_name']} {top['model']}")
        c2.markdown(
            f"<span class='price'>{inr(top['price_inr'])}</span> &nbsp;·&nbsp; "
            f"Score **{top['score']}/10** &nbsp;·&nbsp; {top['driver_type']} &nbsp;·&nbsp; Stock: {top['stock']}",
            unsafe_allow_html=True,
        )
        c2.write(iem_blurb(top))
        c2.caption(source_line(top))
        if top["stock"] >= 1 and c2.button("Add to Cart", key=f"spot_{top['iem_id']}"):
            add_cart(top, 1)
            st.rerun()

    # Filters
    def _reset_page():
        st.session_state.shop_page = 1

    f1, f2, f3, f4 = st.columns([1.6, 1.2, 1.4, 1.3])
    q = f1.text_input("Search Catalogue", placeholder="Brand or model name",
                      key="shop_q", on_change=_reset_page)
    brand = f2.selectbox("Brand", ["All Brands"] + [b["brand_name"] for b in brands],
                         key="shop_brand", on_change=_reset_page)
    cat = f3.selectbox("Category", ["All", "Budget", "Mid", "Premium"],
                       key="shop_cat", on_change=_reset_page)
    sort = f4.selectbox("Sort By", ["Highest Rated", "Price: Low to High", "Price: High to Low", "Name: A–Z"],
                        key="shop_sort", on_change=_reset_page)

    items = [
        i for i in iems
        if (not q or q.lower() in (i["brand_name"] + " " + i["model"]).lower())
        and (brand == "All Brands" or i["brand_name"] == brand)
        and (cat == "All" or i["category"] == cat)
    ]
    key_fn = {
        "Highest Rated": lambda x: -float(x["score"]),
        "Price: Low to High": lambda x: x["price_inr"],
        "Price: High to Low": lambda x: -x["price_inr"],
        "Name: A–Z": lambda x: x["model"],
    }[sort]
    items.sort(key=key_fn)

    # Product Detail Drawer
    if st.session_state.detail_id:
        item = next((i for i in iems if i["iem_id"] == st.session_state.detail_id), None)
        if item:
            with st.container(border=True):
                d1, d2 = st.columns([1, 2.2])
                d1.image(IMAGES[item["iem_id"]], use_container_width=True)
                d2.subheader(f"{item['brand_name']} {item['model']}")
                d2.markdown(
                    f"<span class='price'>{inr(item['price_inr'])}</span> &nbsp;·&nbsp; "
                    f"Tier {item['tier']} &nbsp;·&nbsp; Rating {item['score']}/10",
                    unsafe_allow_html=True,
                )
                d2.write(iem_blurb(item))
                d2.write(f"**Specs:** {item['driver_type']} Driver · {item['category']} · {country_flag(item.get('country', ''))} · Stock: {item['stock']}")
                d2.caption(source_line(item))
                qty = d2.number_input("Quantity", 1, 5, 1, key=f"dq_{item['iem_id']}")
                b1, b2, b3, b4 = d2.columns(4)
                if item["stock"] < 1:
                    b1.write("Out of Stock")
                elif b1.button("Add to Cart", key=f"dc_{item['iem_id']}", use_container_width=True):
                    add_cart(item, qty)
                    st.rerun()
                if item["stock"] >= 1 and b2.button("Buy Now", key=f"db_{item['iem_id']}", use_container_width=True):
                    _, msg = place_order(user["id"], item["iem_id"], qty)
                    st.session_state.order_msg = msg
                    st.rerun()
                saved_lbl = "Saved ✓" if item["iem_id"] in st.session_state.saved else "Save"
                if b3.button(saved_lbl, key=f"ds_{item['iem_id']}", type="secondary", use_container_width=True):
                    if item["iem_id"] in st.session_state.saved:
                        st.session_state.saved.remove(item["iem_id"])
                    else:
                        st.session_state.saved.append(item["iem_id"])
                    st.rerun()
                if b4.button("Close", type="secondary", use_container_width=True):
                    st.session_state.detail_id = None
                    st.session_state.show_wave = True
                    st.rerun()

    # Pagination
    per_page = 9
    total_pages = max(1, math.ceil(len(items) / per_page))
    page = min(st.session_state.get("shop_page", 1), total_pages)
    start = (page - 1) * per_page
    page_items = items[start:start + per_page]

    st.caption(f"Showing {len(page_items)} of {len(items)} models (Page {page} of {total_pages})")
    if not items:
        info_box("No models match your search. Clear the search or choose All Brands.")

    for row in range(0, len(page_items), 3):
        cols = st.columns(3)
        for col, item in zip(cols, page_items[row:row + 3]):
            with col.container(border=True):
                st.image(IMAGES[item["iem_id"]], use_container_width=True)
                st.markdown(
                    f"<span class='meta-tag'>TIER {item['tier']}</span> "
                    f"<span class='meta-tag'>{item['driver_type']}</span> "
                    f"<span class='meta-tag'>{country_flag(item.get('country', ''))}</span>",
                    unsafe_allow_html=True,
                )
                st.write(f"**{item['brand_name']} {item['model']}**")
                st.markdown(
                    f"<span class='price'>{inr(item['price_inr'])}</span> &nbsp;·&nbsp; "
                    f"★ {item['score']} &nbsp;·&nbsp; Stock: {item['stock']}",
                    unsafe_allow_html=True,
                )
                qty = st.number_input("Qty", 1, 5, 1, key=f"q_{item['iem_id']}", label_visibility="collapsed")
                a1, a2 = st.columns(2)
                if item["stock"] < 1:
                    a1.write("Out of Stock")
                elif a1.button("Add to Cart", key=f"c_{item['iem_id']}", use_container_width=True):
                    add_cart(item, qty)
                    st.rerun()
                if a2.button("Details", key=f"det_{item['iem_id']}", type="secondary", use_container_width=True):
                    st.session_state.detail_id = item["iem_id"]
                    st.session_state.show_wave = True
                    st.rerun()

    if total_pages > 1:
        p1, p2, p3 = st.columns([1, 2, 1])
        if p1.button("← Previous", disabled=(page <= 1), type="secondary", use_container_width=True):
            st.session_state.shop_page = page - 1
            st.session_state.show_wave = True
            st.rerun()
        p2.markdown(f"<div style='text-align:center;padding-top:0.4rem'>Page <b>{page}</b> of <b>{total_pages}</b></div>", unsafe_allow_html=True)
        if p3.button("Next →", disabled=(page >= total_pages), type="secondary", use_container_width=True):
            st.session_state.shop_page = page + 1
            st.session_state.show_wave = True
            st.rerun()

    st.divider()
    st.subheader("Your Order History")
    mine = [o for o in orders if o["customer_id"] == user["id"]]
    if not mine:
        st.caption("No orders placed yet.")
    for o in mine:
        st.write(
            f"• **Order #{o['order_id']}** · {o['brand_name']} {o['model']} × {o['quantity']} · "
            f"{inr(o['price_inr'] * o['quantity'])} · `{o['order_date']}`"
        )

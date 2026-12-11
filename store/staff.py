# staff.py — staff access governance console.
import datetime

import streamlit as st

from store.data import (ACTIVE_STAFF, DATABASES, DEPT, STAFF, TABLES,
                        TABLE_NOTES, display_name, plain)
from store.state import audit, eff, explain, pending, run_manual_expiry_check
from store.style import error_box, info_box, success_box, warn_box


# ====================================================================
# 8. STAFF ACCESS GOVERNANCE CONSOLE
# ====================================================================

SECTIONS = [
    "Overview",
    "Access Requests",
    "Approvals",
    "Permissions",
    "Risk & Emergency Access",
    "Joiners, Movers & Leavers",
    "Audit Log",
    "Access Review",
]

def _nav_changed():
    st.session_state.show_wave = True

def staff_view(iems, brands, customers, orders):
    me = st.session_state.user["name"]
    if me == "old_service":
        st.title("Access Governance")
        error_box("Access Blocked — old_service is a retired service account with unrestricted delete access across all tables.")
        return

    nav, main = st.columns([1.05, 3.3])
    with nav:
        with st.container(border=True):
            st.markdown(f'<div class="nav-rail-header" style="font-size:1.3rem;font-weight:500">{display_name(me)}</div>', unsafe_allow_html=True)
            st.divider()
            section = st.radio(
                "Governance Menu",
                SECTIONS,
                key="staff_section",
                label_visibility="collapsed",
                on_change=_nav_changed,
            )

    with main:
        st.title("Access Governance")
        if st.session_state.get("flash"):
            success_box(st.session_state.flash)
            st.session_state.flash = ""

        if me == "meera_manager" and pending():
            warn_box(f"{len(pending())} Access Request{'s' if len(pending()) > 1 else ''} awaiting Manager approval.")

        if st.session_state.emergency_until and datetime.datetime.now() >= st.session_state.emergency_until:
            audit("Emergency access expired: meera_manager")
            st.session_state.emergency_until = None
        if st.session_state.emergency_until and datetime.datetime.now() < st.session_state.emergency_until:
            left = st.session_state.emergency_until - datetime.datetime.now()
            warn_box(
                f"Emergency Access Active — Meera Manager · "
                f"{int(left.total_seconds() // 3600)}h {int(left.total_seconds() % 3600 // 60)}m remaining"
            )

        if section == "Overview":
            mine_access = ", ".join(
                f"`{t}`: {plain(eff(me, t))}" for t in TABLES if eff(me, t) != "-"
            ) or "no table access"
            duty = " You approve or reject access requests." if me == "meera_manager" else ""
            info_box(f"Signed in as {display_name(me)} — {STAFF[me][0]}, {DEPT[me]}. "
                     f"Your access: {mine_access}.{duty}")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("IEMs", len(iems))
            c2.metric("Brands", len(brands))
            c3.metric("Customers", len(customers))
            c4.metric("Orders", len(orders))

            if pending():
                warn_box(f"{len(pending())} Access Request{'s' if len(pending()) > 1 else ''} Pending Approval")
            soon = [
                r for r in st.session_state.requests
                if r["status"] == "approved" and r.get("expires")
                and 0 <= (datetime.date.fromisoformat(r["expires"]) - datetime.date.today()).days <= 2
            ]
            if soon:
                warn_box("Access Expiring Within 2 Days: " + "; ".join(
                    f"{display_name(r['who'])} — {r['table']} (Expires {r['expires']})" for r in soon
                ))

            db_col, people_col = st.columns(2)
            with db_col:
                with st.container(border=True):
                    st.subheader("Databases")
                    for db in DATABASES:
                        st.write(f"{db['name']} — {db['note']}")
                    st.write(
                        "Tables: "
                        + ", ".join(f"`{t}` ({n})" for t, n in zip(TABLES, [len(iems), len(customers), len(orders), len(brands)]))
                    )
            with people_col:
                with st.container(border=True):
                    st.subheader("People & Departments")
                    for name in STAFF:
                        st.write(f"{display_name(name)} — {STAFF[name][0]} · {DEPT[name]}")

        elif section == "Access Requests":
            with st.container(border=True):
                st.subheader("Submit New Access Request")
                who = st.radio("Requester", ACTIVE_STAFF, index=ACTIVE_STAFF.index(me), format_func=display_name, horizontal=True)
                what = st.radio("Target Table", TABLES, format_func=lambda t: t.title(), horizontal=True)
                days = st.number_input("Duration (Days)", 1, 30, 7)
                if st.button("Submit Request"):
                    if any(r["who"] == who and r["table"] == what and r["status"] == "pending"
                           for r in st.session_state.requests):
                        st.session_state.flash = (f"A request for {display_name(who)} · {what} "
                                                  f"is already pending approval.")
                        st.rerun()
                    st.session_state.requests.append({
                        "id": len(st.session_state.requests) + 1,
                        "who": who,
                        "table": what,
                        "days": days,
                        "status": "pending",
                        "by": me,
                        "date": str(datetime.date.today()),
                    })
                    audit(f"Access request submitted: {who} · {what} · {days} days")
                    st.session_state.flash = f"Request submitted: {display_name(who)} · {what} · {days} days."
                    st.rerun()

            st.subheader("My Submitted Requests")
            mine = [r for r in st.session_state.requests if r["by"] == me]
            if not mine:
                st.caption("No access requests submitted in this session.")
            for r in mine:
                st.write(
                    f"• **#{r['id']}** · {display_name(r['who'])} · `{r['table']}` · {r['days']} Days · "
                    f"**{r['status'].title()}**" + (f" · Expires `{r['expires']}`" if r["status"] == "approved" else "")
                )

        elif section == "Approvals":
            top_a, top_b = st.columns([3, 1.4])
            top_a.subheader("Pending Approvals & Temporary Grant Control")
            if top_b.button("Run Manual Expiry Check", type="secondary", use_container_width=True):
                count = run_manual_expiry_check()
                st.session_state.flash = f"Manual expiry check complete: {count} temporary grant(s) marked expired."
                st.rerun()

            if me != "meera_manager":
                st.caption("Approval Authority: Meera Manager (Read-only view for current role)")

            if not pending():
                st.caption("No pending requests.")
            for r in pending():
                with st.container(border=True):
                    st.write(
                        f"**#{r['id']}** · {display_name(r['who'])} → `{r['table']}` ({r['days']} Days) · "
                        f"Requested by {display_name(r['by'])} on `{r['date']}`"
                    )
                    st.caption(explain(r["who"], r["table"]) + f" {TABLE_NOTES[r['table']]}")
                    if me == "meera_manager":
                        a, b, _ = st.columns([1, 1, 3])
                        if a.button("Approve", key=f"ok_{r['id']}", use_container_width=True):
                            r["status"] = "approved"
                            r["expires"] = str(datetime.date.today() + datetime.timedelta(days=r["days"]))
                            audit(f"Access approved: meera_manager · {r['who']} · {r['table']} · expires {r['expires']}")
                            st.rerun()
                        if b.button("Reject", key=f"no_{r['id']}", type="secondary", use_container_width=True):
                            r["status"] = "rejected"
                            audit(f"Access rejected: meera_manager · {r['who']} · {r['table']}")
                            st.rerun()

            decided = [r for r in st.session_state.requests if r["status"] != "pending"]
            if decided:
                st.subheader("Decision History")
                for r in decided:
                    extra = ""
                    if r["status"] == "approved" and "expires" in r:
                        d = (datetime.date.fromisoformat(r["expires"]) - datetime.date.today()).days
                        extra = f" · Expires `{r['expires']}` · {d} days remaining" + (" · Expiring Soon" if 0 <= d <= 2 else "")
                    elif "expires" in r:
                        extra = f" · Expires `{r['expires']}`"
                    st.write(
                        f"• **#{r['id']}** · {display_name(r['who'])} · `{r['table']}` · {r['days']} Days · "
                        f"**{r['status'].title()}**{extra}"
                    )
                    if r["status"] == "approved" and me == "meera_manager":
                        if st.button("Revoke Grant", key=f"rev_{r['id']}", type="secondary"):
                            r["status"] = "revoked"
                            audit(f"Access revoked: meera_manager · {r['who']} · {r['table']}")
                            st.rerun()

            st.divider()
            st.subheader("Active & Historical Access Grants")
            for name in STAFF:
                if name == "old_service" and st.session_state.old_removed:
                    continue
                live = [t for t in TABLES if eff(name, t) != "-"]
                if not live:
                    continue
                status = "Revoked" if name in st.session_state.revoked else "Active"
                st.write(
                    f"• {display_name(name)} — "
                    + ", ".join(f"`{t}`: {plain(eff(name, t))}" for t in live)
                    + f" · Permanent · **{status}**"
                )
            for r in st.session_state.requests:
                if r["status"] == "pending":
                    continue
                extra = f" · Expires `{r['expires']}`" if "expires" in r else ""
                st.write(
                    f"• {display_name(r['who'])} — `{r['table']}` ({r['days']} Days) · Temporary · "
                    f"**{r['status'].title()}**{extra}"
                )

        elif section == "Permissions":
            c_left, c_right = st.columns(2)
            with c_left:
                with st.container(border=True):
                    st.subheader("Inspect by Person")
                    person = st.radio("Person", list(STAFF), index=list(STAFF).index(me), format_func=display_name)
                    st.caption(f"{STAFF[person][0]} · {DEPT[person]}")
                    for t in TABLES:
                        p = eff(person, t)
                        st.write(f"• `{t}`: **{plain(p)}**" + (f" (`{p}`)" if p != "-" else ""))
            with c_right:
                with st.container(border=True):
                    st.subheader("Inspect by Table")
                    table = st.radio("Table", TABLES, format_func=lambda t: t.title())
                    st.caption(TABLE_NOTES[table])
                    for name in [me] + [n for n in STAFF if n != me]:
                        p = eff(name, table)
                        tag = " (You)" if name == me else ""
                        st.write(f"• {display_name(name)}{tag}: {plain(p)}" + (f" (`{p}`)" if p != "-" else ""))

        elif section == "Risk & Emergency Access":
            with st.container(border=True):
                st.subheader("Security Risk Register")
                if st.session_state.old_removed:
                    success_box("Mitigated: old_service access has been removed.")
                else:
                    error_box(
                        "Critical Risk — old_service retains unrestricted DELETE access across all tables "
                        "with no assigned owner."
                    )
                    if st.button("Remove old_service Access"):
                        st.session_state.old_removed = True
                        audit(f"Access removed: {me} · old_service · all tables")
                        st.rerun()

            with st.container(border=True):
                st.subheader("Break-Glass Emergency Access")
                st.write("Manager access may be elevated for 4 hours. Every activation is logged.")
                if me == "meera_manager":
                    if st.button("Activate Emergency Access (4 Hours)"):
                        st.session_state.emergency_until = datetime.datetime.now() + datetime.timedelta(hours=4)
                        audit("Emergency access activated: meera_manager · 4 hours")
                        st.rerun()
                else:
                    st.caption("Restricted to Meera Manager.")

        elif section == "Joiners, Movers & Leavers":
            with st.container(border=True):
                st.subheader("Joiner Onboarding")
                new = st.text_input("New Employee Name", placeholder="Kabir Verma")
                role = st.radio("Assigned Role", ["Developer", "Support", "Analyst", "Manager"], horizontal=True)
                if st.button("Provision Read-Only Joiner") and new.strip():
                    taken = {display_name(n).lower() for n in STAFF} | {
                        j["name"].lower() for j in st.session_state.joiners}
                    if new.strip().lower() in taken:
                        st.session_state.flash = f"{new.strip()} already has an account."
                        st.rerun()
                    st.session_state.joiners.append({"name": new.strip(), "role": role})
                    audit(f"Joiner added: {new.strip()} · {role} · read-only access")
                    st.session_state.flash = f"Joiner provisioned: {new.strip()} ({role})."
                    st.rerun()
                for j in st.session_state.joiners:
                    st.write(f"• {j['name']} · {j['role']} · Read-Only Access")

            c_mov, c_lea = st.columns(2)
            with c_mov:
                with st.container(border=True):
                    st.subheader("Mover Role Transfer")
                    st.write("Anaya Support: Customer Support → Store Operations")
                    st.caption("Legacy grant: `customers` (Read)")
                    if st.session_state.get("mover_done"):
                        st.caption("Legacy access already removed.")
                    elif st.button("Revoke Legacy Access", type="secondary"):
                        st.session_state.mover_done = True
                        audit("Legacy access removed: anaya_support · customers · role transfer")
                        st.session_state.flash = "Legacy access removed for Anaya Support."
                        st.rerun()
            with c_lea:
                with st.container(border=True):
                    st.subheader("Leaver Offboarding")
                    options = list(STAFF) + [j["name"] for j in st.session_state.joiners]
                    who_left = st.radio("Select Account", options, format_func=lambda n: display_name(n) if n in STAFF else n)
                    if st.button("Revoke All Access"):
                        if who_left in STAFF and who_left not in st.session_state.revoked:
                            st.session_state.revoked.append(who_left)
                        st.session_state.joiners = [
                            j for j in st.session_state.joiners if j["name"] != who_left]
                        audit(f"Access removed: {who_left} · employment ended")
                        st.session_state.flash = f"All access revoked: {display_name(who_left) if who_left in STAFF else who_left}."
                        st.rerun()

        elif section == "Audit Log":
            st.subheader("Governance Audit Trail")
            q = st.text_input("Filter Audit Events", placeholder="Search by user, table, or action...")
            lines = [l for l in reversed(st.session_state.audit) if not q or q.lower() in l.lower()]
            with st.container(border=True):
                if not lines:
                    st.caption("No audit events match your filter.")
                for line in lines:
                    st.write(f"• {line}")
            st.download_button(
                "Export Audit Log (.txt)",
                "\n".join(st.session_state.audit),
                "audit_log.txt",
                mime="text/plain",
            )

        elif section == "Access Review":
            st.subheader("Periodic User Access Certification")
            if me != "meera_manager":
                st.caption("Certification Authority: Meera Manager")
            else:
                for name in STAFF:
                    with st.container(border=True):
                        st.write(
                            f"{display_name(name)} ({STAFF[name][0]}) — "
                            + ", ".join(f"`{t}`: {plain(eff(name, t))}" for t in TABLES)
                        )
                        a, b, _ = st.columns([1, 1, 3])
                        if a.button("Confirm Access", key=f"cf_{name}", use_container_width=True):
                            audit(f"Access review confirmed: meera_manager · {name}")
                            st.session_state.flash = f"Confirmed access for {display_name(name)}."
                            st.rerun()
                        if b.button("Revoke Access", key=f"rv_{name}", type="secondary", use_container_width=True):
                            if name not in st.session_state.revoked:
                                st.session_state.revoked.append(name)
                            audit(f"Access revoked during review: meera_manager · {name} · all tables")
                            st.rerun()
                for j in st.session_state.joiners:
                    with st.container(border=True):
                        st.write(f"{j['name']} ({j['role']}) — `iems`: Read · Joiner, read-only")

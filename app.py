"""BloodLink AI - helps families in Karachi find blood donors.

Run:
    python -m streamlit run app.py
"""

import os
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

import streamlit as st
from dotenv import load_dotenv

import database
import ai

load_dotenv(Path(__file__).with_name(".env"))

st.set_page_config(page_title="BloodLink AI", page_icon="🩸", layout="wide")

# ---------- Red and white styling ----------
st.markdown("""
<style>
    .stApp { background-color: #ffffff; }

    .brand {
        background: linear-gradient(135deg, #C8102E 0%, #8E0B20 100%);
        color: #ffffff;
        padding: 26px 30px;
        border-radius: 16px;
        margin-bottom: 18px;
    }
    .brand h1 { color: #ffffff; margin: 0; font-size: 36px; letter-spacing: 0.5px; }
    .brand p  { color: #FFE1E6; margin: 6px 0 0 0; font-size: 16px; }

    .safety-box {
        background: #FFF5F6;
        border: 1px solid #F5C2C9;
        border-left: 6px solid #C8102E;
        color: #7A0C1E;
        padding: 12px 16px;
        border-radius: 10px;
        font-size: 15px;
        margin-bottom: 18px;
    }

    div[data-testid="stForm"] {
        border: 1px solid #F1D4D8;
        border-radius: 14px;
        padding: 18px 22px;
        background: #FFFFFF;
        box-shadow: 0 2px 10px rgba(200, 16, 46, 0.06);
    }

    section[data-testid="stSidebar"] {
        background: #FFF7F8;
        border-right: 1px solid #F1D4D8;
    }
</style>
""", unsafe_allow_html=True)

database.init_db()

# ---------- Header ----------
st.markdown("""
<div class="brand">
    <h1>🩸 BloodLink AI</h1>
    <p>Karachi ka blood donor network — find a donor when every minute counts.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div class="safety-box">
    <b>Important:</b> BloodLink AI only helps you contact donors.
    Final screening and matching are done by the hospital or blood bank.
</div>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 🩸 BloodLink AI")
    st.caption("Blood donor network for Karachi")
    page = st.radio("Go to", ["Home", "Donate Blood", "Need Blood", "Admin"])


# ---------- Small helpers ----------
def format_date(iso_text):
    """Show 2026-12-25 as '25 Dec 2026'. Empty stays 'Not set'."""
    if not iso_text:
        return "Not set"
    try:
        return datetime.strptime(iso_text, "%Y-%m-%d").strftime("%d %b %Y")
    except ValueError:
        return iso_text


def parse_iso_date(iso_text):
    """Return a date for the form, or None when the value is not usable."""
    if not iso_text:
        return None
    try:
        return datetime.strptime(iso_text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def show_export_warning():
    """Show a non-blocking Excel export warning after a successful save."""
    warning = database.consume_export_warning()
    if warning:
        st.warning(warning)


def whatsapp_link(phone, message):
    """Build a wa.me link with a prefilled message."""
    number = database.whatsapp_number(phone)
    return f"https://wa.me/{number}?text={quote(message)}"


def request_message(req):
    """Message that opens in WhatsApp for the donor."""
    return (
        "Assalam-o-Alaikum, main BloodLink AI Karachi se rabta kar raha hoon. "
        f"Mujhe {req['units']} unit {req['blood_group']} blood chahiye. "
        f"Hospital: {req['hospital']}, Area: {req['area']}, "
        f"Date: {format_date(req['needed_date'])}. "
        "Kya aap madad kar sakte hain? Shukriya."
    )


# ---------- Pages ----------
def home_page():
    st.subheader("Home")
    donors = database.list_donors()
    requests = database.list_requests()

    card1, card2, card3 = st.columns(3)
    card1.metric("Total donors", len(donors))
    card2.metric("Total requests", len(requests))
    card3.metric("Requests marked Found", sum(r["status"] == "Found" for r in requests))
    st.caption("Demo data is included in these counts when present.")

    st.subheader("Donors by blood group")
    groups = database.BLOOD_GROUPS
    counts = [sum(d["blood_group"] == group for d in donors) for group in groups]
    st.bar_chart(
        {"Blood group": groups, "Donors": counts},
        x="Blood group",
        y="Donors",
        sort=False,
    )


def donate_page():
    st.subheader("Become a donor")
    st.write("Register in 30 seconds. Your phone number is never shown publicly.")

    with st.form("donor_form", clear_on_submit=True):
        name = st.text_input("Full name")

        col1, col2 = st.columns(2)
        with col1:
            blood_group = st.selectbox("Blood group", database.BLOOD_GROUPS)
        with col2:
            area = st.selectbox("Area (Karachi)", database.KARACHI_AREAS)

        phone = st.text_input("Phone number (WhatsApp)", placeholder="03xx-xxxxxxx")

        last_donation = st.date_input(
            "Last donation date (leave empty if you never donated)",
            value=None,
            min_value=date(1990, 1, 1),
            max_value=date.today(),
            format="DD/MM/YYYY",
        )

        available = st.checkbox("I am available to donate now", value=True)
        consent = st.checkbox("I agree to be contacted about blood requests.")

        submitted = st.form_submit_button("Register as donor", type="primary")

    if submitted:
        clean_name = name.strip()
        if not clean_name:
            st.error("Please enter your name.")
        elif not database.is_valid_phone(phone):
            st.error("Please enter a valid mobile number, for example 03001234567.")
        elif not consent:
            st.error("We need your consent before we can contact you.")
        else:
            database.add_donor(
                name=clean_name,
                blood_group=blood_group,
                area=area,
                phone=phone.strip(),
                last_donation_date=last_donation.isoformat() if last_donation else None,
                available=available,
                consent=consent,
            )
            show_export_warning()
            st.success(f"Thank you {clean_name}! You are registered as a donor.")
            st.balloons()

    st.divider()

    # ---------- Donor list (phone numbers are hidden) ----------
    donors = database.list_donors()
    st.subheader(f"Registered donors ({len(donors)})")

    if not donors:
        st.info("No donors yet. Be the first one!")
    else:
        rows = [
            {
                "Name": d["name"],
                "Blood group": d["blood_group"],
                "Area": d["area"],
                "Last donation": d["last_donation_date"] or "Never",
                "Available": "Yes" if d["available"] else "No",
                "Demo data": "Yes" if d["is_demo"] else "No",
            }
            for d in donors
        ]
        st.dataframe(rows, width="stretch", hide_index=True)


def show_matches(request_id):
    """Show matching donors for one saved request."""
    req = database.get_request(request_id)
    if not req:
        return

    st.subheader(f"Matching donors for request #{req['id']}")
    st.write(
        f"**{req['blood_group']}** · {req['units']} unit(s) · "
        f"{req['hospital']} · {req['area']} · {format_date(req['needed_date'])}"
    )
    st.caption(
        "Only donors with the same blood group are shown. Same-area donors come first. "
        "Final screening and matching are done by the hospital or blood bank."
    )

    donors = database.find_donors(req["blood_group"], req["area"])

    if not donors:
        st.warning(
            "No matching registered donors right now. "
            "Please check again later or contact a blood bank."
        )
        return

    message = request_message(req)

    for d in donors:
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.markdown(f"**{d['name']}** &nbsp;·&nbsp; **{d['blood_group']}**")
                st.write(f"📍 {d['area']} &nbsp;|&nbsp; Last donation: {d['last_donation_date'] or 'Never'}")

                badges = []
                if d["area"] == req["area"]:
                    badges.append("Same area")
                if d["is_demo"]:
                    badges.append("Demo data — fake number")
                if badges:
                    st.caption(" · ".join(badges))
            with right:
                st.link_button(
                    "WhatsApp donor",
                    whatsapp_link(d["phone"], message),
                    type="primary",
                    width="stretch",
                )


def need_blood_page():
    st.subheader("Need blood?")
    st.write(
        "Fill the form below. We show matching registered donors. "
        "Donor phone numbers stay hidden. You contact a donor on WhatsApp with one tap."
    )

    # Blank defaults are important: Gemini must not invent missing details.
    form_defaults = {
        "request_blood_group": "Select...",
        "request_units": None,
        "request_area": "Select...",
        "request_needed_date": None,
        "request_hospital": "",
        "request_ai_text": "",
        "request_raw_text": None,
    }
    for key, value in form_defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    request_text = st.text_area(
        "Describe the request (English or Roman Urdu)",
        key="request_ai_text",
        placeholder=(
            "e.g. Mujhe 2 units B+ blood chahiye. Indus Hospital, Korangi, "
            "26 December 2026."
        ),
        help="Gemini fills only details explicitly mentioned. Review the form before saving.",
    )
    extract_clicked = st.button("Fill form with Gemini", key="extract_request_button")

    notice = st.session_state.pop("request_ai_notice", None)
    if notice:
        level, message = notice
        if level == "success":
            st.success(message)
        else:
            st.warning(message)

    if extract_clicked:
        clean_request = (request_text or "").strip()
        if not clean_request:
            st.warning("Please describe the blood request first.")
        else:
            try:
                extracted = ai.extract_request(clean_request)
            except Exception:
                # Never show raw API errors: they can contain request metadata.
                st.session_state["request_raw_text"] = None
                st.error(
                    "Gemini could not fill the form. You can still fill every field manually."
                )
            else:
                extracted_date = parse_iso_date(extracted.get("needed_date"))
                # Keep the existing rule that a request cannot be in the past.
                if extracted_date and extracted_date < date.today():
                    extracted_date = None

                st.session_state["request_raw_text"] = clean_request
                st.session_state["request_blood_group"] = (
                    extracted.get("blood_group") or "Select..."
                )
                st.session_state["request_units"] = extracted.get("units")
                st.session_state["request_hospital"] = extracted.get("hospital") or ""
                st.session_state["request_area"] = extracted.get("area") or "Select..."
                st.session_state["request_needed_date"] = extracted_date

                missing_labels = [
                    label
                    for key, label in (
                        ("blood_group", "blood group"),
                        ("units", "units"),
                        ("hospital", "hospital/location"),
                        ("area", "area"),
                        ("needed_date", "date"),
                    )
                    if not extracted.get(key)
                ]
                if extracted.get("needed_date") and extracted_date is None:
                    if "date" not in missing_labels:
                        missing_labels.append("date")
                if missing_labels:
                    st.session_state["request_ai_notice"] = (
                        "warning",
                        "Form filled with the details found. Please complete: "
                        + ", ".join(missing_labels)
                        + ". Blank fields were not guessed.",
                    )
                else:
                    st.session_state["request_ai_notice"] = (
                        "success",
                        "Form filled with Gemini. Please check every field before saving.",
                    )
                st.rerun()

    st.caption(
        "Gemini can leave fields blank. Check and complete the form before saving; "
        "manual entry works even if Gemini is unavailable."
    )

    # An explicitly mentioned area outside the standard list remains visible
    # instead of being silently replaced with a guessed value.
    area_options = ["Select..."] + database.KARACHI_AREAS
    current_area = st.session_state.get("request_area")
    if current_area and current_area != "Select..." and current_area not in area_options:
        area_options.append(current_area)

    with st.form("request_form"):
        col1, col2 = st.columns(2)
        with col1:
            blood_group = st.selectbox(
                "Blood group needed",
                ["Select..."] + database.BLOOD_GROUPS,
                key="request_blood_group",
            )
            units = st.number_input(
                "Units needed",
                min_value=1,
                max_value=20,
                value=None,
                step=1,
                key="request_units",
            )
        with col2:
            area = st.selectbox(
                "Area (Karachi)", area_options, key="request_area"
            )
            needed_date = st.date_input(
                "Needed date",
                value=None,
                min_value=date.today(),
                format="DD/MM/YYYY",
                key="request_needed_date",
            )

        hospital = st.text_input(
            "Hospital / location",
            placeholder="e.g. Indus Hospital, Korangi",
            key="request_hospital",
        )
        submitted = st.form_submit_button("Save request and find donors", type="primary")

    if submitted:
        if blood_group == "Select...":
            st.error("Please select the blood group needed.")
        elif area == "Select...":
            st.error("Please select the area.")
        elif not hospital.strip():
            st.error("Please enter the hospital or location.")
        elif units is None:
            st.error("Please enter the units needed.")
        elif needed_date is None:
            st.error("Please choose the needed date.")
        else:
            raw_text = st.session_state.get("request_raw_text")
            new_id = database.add_request(
                raw_text=raw_text,
                blood_group=blood_group,
                units=int(units),
                hospital=hospital.strip(),
                area=area,
                needed_date=needed_date.isoformat(),
            )
            show_export_warning()
            st.session_state["request_raw_text"] = None
            st.session_state["match_request_id"] = new_id
            st.success(f"Request #{new_id} saved. Matching donors are shown below.")

    st.divider()

    request_id = st.session_state.get("match_request_id")
    if request_id and database.get_request(request_id):
        show_matches(request_id)
    else:
        st.info("Save a request to see matching donors here.")

    st.divider()

    # ---------- Saved requests ----------
    st.subheader("Saved requests")
    requests = database.list_requests()

    if not requests:
        st.info("No requests saved yet.")
    else:
        for r in requests:
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(
                    f"**#{r['id']}** &nbsp;·&nbsp; **{r['blood_group']}** &nbsp;·&nbsp; "
                    f"{r['units']} unit(s) &nbsp;·&nbsp; {r['hospital']} &nbsp;·&nbsp; "
                    f"{r['area']} &nbsp;·&nbsp; {format_date(r['needed_date'])} "
                    f"&nbsp;·&nbsp; Status: **{r['status']}**"
                )
            with c2:
                if st.button("View donors", key=f"view_{r['id']}", width="stretch"):
                    st.session_state["match_request_id"] = r["id"]
                    st.rerun()


def admin_page():
    st.subheader("Admin — request management")
    configured_password = os.getenv("ADMIN_PASSWORD", "")

    # An empty password disables Admin completely, even if a session was
    # authenticated earlier.
    if not configured_password.strip():
        st.session_state["admin_authenticated"] = False
        st.error("Admin is disabled. Set ADMIN_PASSWORD in .env to enable it.")
        return

    if not st.session_state.get("admin_authenticated"):
        with st.form("admin_login_form", clear_on_submit=True):
            password = st.text_input(
                "Admin password", type="password", key="admin_password_input"
            )
            login_submitted = st.form_submit_button("Log in")
        if login_submitted:
            if password == configured_password:
                st.session_state["admin_authenticated"] = True
                st.rerun()
            else:
                st.error("Incorrect admin password.")
        return

    notice = st.session_state.pop("admin_notice", None)
    if notice:
        level, message = notice
        if level == "success":
            st.success(message)
        else:
            st.warning(message)

    requests = database.list_requests()
    st.write(f"Requests ({len(requests)})")
    if not requests:
        st.info("No requests saved yet.")
        return

    for r in requests:
        with st.container(border=True):
            st.markdown(
                f"**Request #{r['id']}** &nbsp;·&nbsp; **{r['blood_group']}** "
                f"&nbsp;·&nbsp; {r['units']} unit(s) &nbsp;·&nbsp; "
                f"{r['hospital']} &nbsp;·&nbsp; {r['area']} &nbsp;·&nbsp; "
                f"{format_date(r['needed_date'])}"
            )
            status_col, button_col = st.columns([3, 1])
            with status_col:
                current_status = (
                    r["status"] if r["status"] in database.STATUSES else "Pending"
                )
                selected_status = st.selectbox(
                    f"Status for request #{r['id']}",
                    database.STATUSES,
                    index=database.STATUSES.index(current_status),
                    key=f"admin_status_{r['id']}",
                )
            with button_col:
                if st.button("Update status", key=f"admin_update_{r['id']}"):
                    database.update_request_status(r["id"], selected_status)
                    warning = database.consume_export_warning()
                    if warning:
                        st.session_state["admin_notice"] = ("warning", warning)
                    else:
                        st.session_state["admin_notice"] = (
                            "success",
                            f"Request #{r['id']} marked {selected_status}.",
                        )
                    st.rerun()


if page == "Home":
    home_page()
elif page == "Donate Blood":
    donate_page()
elif page == "Need Blood":
    need_blood_page()
elif page == "Admin":
    admin_page()

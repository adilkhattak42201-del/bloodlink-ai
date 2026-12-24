"""BloodLink AI - simple SQLite database helpers.

Two tables:
- donors   : people who registered to donate blood
- requests : blood requests (added in step 2)
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "bloodlink.db"

EXPORT_WARNING = (
    "Saved, but Excel export failed. Close bloodlink_data.xlsx if it is open."
)
_export_warning = None

BLOOD_GROUPS = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

KARACHI_AREAS = [
    "Nazimabad", "North Nazimabad", "Gulshan-e-Iqbal", "Gulistan-e-Johar",
    "Saddar", "Clifton", "DHA", "PECHS", "Bahadurabad", "Karimabad",
    "Malir", "Korangi", "Landhi", "North Karachi", "New Karachi",
    "Orangi Town", "Baldia", "Lyari", "SITE", "Federal B Area",
    "Gulberg", "Scheme 33", "Shah Faisal Colony", "Airport", "Other",
]

STATUSES = ["Pending", "Found", "Closed"]


def get_connection():
    """Open a connection to the SQLite file."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows work like dictionaries
    return conn


def init_db():
    """Create the tables if they do not exist yet."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            area TEXT NOT NULL,
            phone TEXT NOT NULL,
            last_donation_date TEXT,
            available INTEGER NOT NULL DEFAULT 1,
            consent INTEGER NOT NULL DEFAULT 0,
            is_demo INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_text TEXT,
            blood_group TEXT,
            units INTEGER,
            hospital TEXT,
            area TEXT,
            needed_date TEXT,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def _auto_export():
    """Export after a committed write without ever undoing that write."""
    global _export_warning
    try:
        from exporter import export_data

        export_data()
    except Exception:
        # The SQLite transaction is already committed. Keep the warning short
        # and do not expose filesystem or library error details.
        _export_warning = EXPORT_WARNING
    else:
        _export_warning = None


def consume_export_warning():
    """Return and clear the warning for the current save, if there was one."""
    global _export_warning
    warning = _export_warning
    _export_warning = None
    return warning


# ---------- Donors ----------

def add_donor(name, blood_group, area, phone, last_donation_date,
              available, consent, is_demo=0):
    """Save one donor and return the new id."""
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO donors
           (name, blood_group, area, phone, last_donation_date, available, consent, is_demo)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, blood_group, area, phone, last_donation_date,
         int(available), int(consent), int(is_demo)),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    _auto_export()
    return new_id


def list_donors():
    """Return all donors, newest first."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM donors ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def count_demo_donors():
    """How many fake demo donors are already saved."""
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM donors WHERE is_demo = 1").fetchone()[0]
    conn.close()
    return total


# ---------- Blood requests ----------

def add_request(raw_text, blood_group, units, hospital, area, needed_date):
    """Save one blood request and return the new id."""
    conn = get_connection()
    cursor = conn.execute(
        """INSERT INTO requests (raw_text, blood_group, units, hospital, area, needed_date)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (raw_text, blood_group, units, hospital, area, needed_date),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    _auto_export()
    return new_id


def list_requests():
    """Return all requests, newest first."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def get_request(request_id):
    """Return one request by id, or None."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM requests WHERE id = ?", (request_id,)).fetchone()
    conn.close()
    return row


def update_request_status(request_id, status):
    """Change the status of a request (Pending, Found, Closed)."""
    conn = get_connection()
    conn.execute("UPDATE requests SET status = ? WHERE id = ?", (status, request_id))
    conn.commit()
    conn.close()
    _auto_export()


# ---------- Matching ----------

def find_donors(blood_group, area):
    """Available and consenting donors with the same blood group.

    Donors from the same area come first.
    The app does not check medical eligibility or compatibility.
    """
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM donors
           WHERE blood_group = ? AND available = 1 AND consent = 1
           ORDER BY (area = ?) DESC, is_demo ASC, name ASC""",
        (blood_group, area),
    ).fetchall()
    conn.close()
    return rows


# ---------- Phone helpers ----------

def clean_digits(phone):
    """Keep only the digits of a phone number."""
    return "".join(ch for ch in phone if ch.isdigit())


def is_valid_phone(phone):
    """Accept Pakistani mobile numbers like 03001234567 or +923001234567."""
    digits = clean_digits(phone)
    if digits.startswith("92"):
        digits = "0" + digits[2:]
    return len(digits) == 11 and digits.startswith("03")


def whatsapp_number(phone):
    """Turn 03xx-xxxxxxx into 923xxxxxxxxx (the format wa.me needs)."""
    digits = clean_digits(phone)
    if digits.startswith("0"):
        digits = "92" + digits[1:]
    return digits

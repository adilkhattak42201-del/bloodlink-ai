"""Add clearly labelled FAKE demo donors to BloodLink AI.

All demo names start with "Demo" and all phone numbers are fake
(0300-0000001, 0300-0000002, ...). Use them only for the prototype demo.

Run:
    python seed.py
"""

import database

# (name, blood_group, area, phone, last_donation_date, available, consent)
DEMO_DONORS = [
    # O+
    ("Demo Ahmed Raza", "O+", "Nazimabad", "0300-0000001", "2026-06-10", True, True),
    ("Demo Sara Khan", "O+", "Nazimabad", "0300-0000002", "2026-01-15", True, True),
    ("Demo Bilal Ahmed", "O+", "Gulshan-e-Iqbal", "0300-0000003", "2026-09-20", True, True),
    ("Demo Ayesha Siddiqui", "O+", "Saddar", "0300-0000004", None, True, True),
    ("Demo Usman Tariq", "O+", "PECHS", "0300-0000005", "2026-11-25", True, True),
    ("Demo Hina Shah", "O+", "Korangi", "0300-0000006", "2026-03-05", False, True),
    ("Demo Hamza Sheikh", "O+", "Clifton", "0300-0000007", None, True, False),
    # A+
    ("Demo Zainab Ali", "A+", "Nazimabad", "0300-0000008", "2026-04-12", True, True),
    ("Demo Fahad Iqbal", "A+", "North Karachi", "0300-0000009", None, True, True),
    ("Demo Maryam Javed", "A+", "North Karachi", "0300-0000010", "2026-07-22", True, True),
    ("Demo Danish Ali", "A+", "Malir", "0300-0000011", "2026-02-08", True, True),
    ("Demo Nimra Aslam", "A+", "Federal B Area", "0300-0000012", None, True, True),
    # B+
    ("Demo Sana Yousuf", "B+", "Gulshan-e-Iqbal", "0300-0000013", "2026-05-18", True, True),
    ("Demo Tariq Mehmood", "B+", "Gulshan-e-Iqbal", "0300-0000014", None, True, True),
    ("Demo Rabia Hasan", "B+", "Saddar", "0300-0000015", "2026-08-30", True, True),
    ("Demo Owais Ahmed", "B+", "Korangi", "0300-0000016", "2026-10-02", True, True),
    ("Demo Laiba Khan", "B+", "DHA", "0300-0000017", None, True, True),
    # AB+
    ("Demo Salman Qureshi", "AB+", "Clifton", "0300-0000018", "2026-03-27", True, True),
    ("Demo Iqra Fatima", "AB+", "PECHS", "0300-0000019", None, True, True),
    ("Demo Arsalan Baig", "AB+", "Gulistan-e-Johar", "0300-0000020", "2026-06-14", True, True),
    # A-
    ("Demo Mehwish Anwar", "A-", "North Nazimabad", "0300-0000021", "2026-01-30", True, True),
    ("Demo Junaid Malik", "A-", "Gulshan-e-Iqbal", "0300-0000022", None, True, True),
    # B-
    ("Demo Komal Rehman", "B-", "DHA", "0300-0000023", "2026-04-04", True, True),
    ("Demo Naveed Abbas", "B-", "Bahadurabad", "0300-0000024", None, True, True),
    # O-
    ("Demo Anum Zafar", "O-", "Saddar", "0300-0000025", "2026-02-19", True, True),
    ("Demo Saad Hussain", "O-", "Nazimabad", "0300-0000026", None, True, True),
    ("Demo Bushra Nadeem", "O-", "North Karachi", "0300-0000027", "2026-05-01", True, True),
    ("Demo Talha Mirza", "O-", "North Karachi", "0300-0000028", None, False, True),
    # AB-
    ("Demo Rida Aslam", "AB-", "Clifton", "0300-0000029", "2026-07-07", True, True),
    ("Demo Shayan Ahmed", "AB-", "Scheme 33", "0300-0000030", None, True, True),
]


def seed_demo_donors():
    """Add the fake demo donors once. Safe to run again."""
    database.init_db()

    if database.count_demo_donors() > 0:
        print("Demo donors already exist. Nothing added.")
        return

    for name, blood_group, area, phone, last_donation, available, consent in DEMO_DONORS:
        database.add_donor(
            name=name,
            blood_group=blood_group,
            area=area,
            phone=phone,
            last_donation_date=last_donation,
            available=available,
            consent=consent,
            is_demo=1,
        )
        warning = database.consume_export_warning()
        if warning:
            print(warning)

    print(f"Added {len(DEMO_DONORS)} fake demo donors.")


if __name__ == "__main__":
    seed_demo_donors()

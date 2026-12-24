"""Export the current SQLite data to a local Excel snapshot."""

from pathlib import Path

EXPORT_PATH = Path(__file__).with_name("bloodlink_data.xlsx")

DONOR_COLUMNS = (
    ("id", "ID"),
    ("name", "Name"),
    ("blood_group", "Blood group"),
    ("area", "Area"),
    ("phone", "Phone"),
    ("last_donation_date", "Last donation"),
    ("available", "Available"),
    ("consent", "Consent"),
    ("is_demo", "Demo data"),
    ("created_at", "Created at"),
)

REQUEST_COLUMNS = (
    ("id", "ID"),
    ("raw_text", "Raw text"),
    ("blood_group", "Blood group"),
    ("units", "Units"),
    ("hospital", "Hospital"),
    ("area", "Area"),
    ("needed_date", "Needed date"),
    ("status", "Status"),
    ("created_at", "Created at"),
)


def _fill_sheet(sheet, rows, columns):
    sheet.append([label for _, label in columns])
    for row in rows:
        sheet.append([row[key] for key, _ in columns])
    sheet.freeze_panes = "A2"


def export_data(path=None):
    """Write Donors and Requests sheets from the current SQLite contents."""
    # Lazy imports keep the app usable and let database saves survive a missing
    # openpyxl installation or an export error.
    import database
    from openpyxl import Workbook

    donors = database.list_donors()
    requests = database.list_requests()
    workbook = Workbook()
    try:
        donors_sheet = workbook.active
        donors_sheet.title = "Donors"
        _fill_sheet(donors_sheet, donors, DONOR_COLUMNS)

        requests_sheet = workbook.create_sheet("Requests")
        _fill_sheet(requests_sheet, requests, REQUEST_COLUMNS)

        destination = path if path is not None else EXPORT_PATH
        workbook.save(destination)
    finally:
        workbook.close()

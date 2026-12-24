# BloodLink AI

**Track:** Food and Welfare

## Project title

BloodLink AI — a blood-donor request prototype for Karachi.

## Problem

When a family needs blood, finding and contacting a registered donor can take time. BloodLink AI is a small prototype for organizing donor registrations and blood requests in Karachi.

## Solution

BloodLink AI is a Streamlit web app backed by SQLite. It helps users register donors, describe a blood request, review donor suggestions, contact donors through WhatsApp, manage request statuses, and export local Excel snapshots.

> BloodLink AI does not provide medical screening. Final screening and matching are done by the hospital or blood bank.

## Features

- **Home dashboard:** real database counts for total donors, total requests, and requests marked Found, plus a bar chart of donors by blood group. The page labels demo data when present and does not show names or phone numbers.
- **Donor registration:** name, blood group, Karachi area, WhatsApp phone number, last donation date, availability, and consent are collected. Phone numbers are hidden from the public donor list.
- **Blood requests:** requests can be entered manually or described in English or Roman Urdu. Saved requests can be matched with registered donors by blood group and area, with same-area donors shown first.
- **Gemini-assisted form filling:** Gemini extracts blood group, units, hospital, area, and needed date into the existing form. Missing values stay blank and are not guessed. The user reviews the form before saving, and manual entry still works if Gemini fails.
- **Donor contact:** available and consenting donors are shown with WhatsApp contact links. Final medical screening is not performed by the app.
- **Admin page:** a password protected by `ADMIN_PASSWORD` controls access. An empty password disables Admin. Requests can be marked Pending, Found, or Closed.
- **Excel export:** donor and request saves, and request status changes, update `bloodlink_data.xlsx` with Donors and Requests sheets. SQLite remains the main database. If Excel is open or export fails, the save still succeeds and a short warning is shown.

## Demo data

The donor records used for the demo are demo data. `seed.py` adds fake donors with names beginning with "Demo" and fake phone numbers. They are not real donor records.

## Tech stack

- Python
- Streamlit
- SQLite (through Python's standard library)
- Google Gemini through `google-genai`
- `python-dotenv` for environment settings
- `openpyxl` for Excel export
- WhatsApp `wa.me` links for donor contact

## How Gemini is used

`ai.py` reads `GEMINI_API_KEY` and `GEMINI_MODEL` from `.env`. It sends a prompt to Gemini with a request for JSON containing only the blood-request fields. The response is checked before it is placed in the form. Missing or unclear values remain empty. A Flash model can be used when the configured model is blank or unavailable. The API key is not included in the UI or error messages.

## Future features (not implemented)

- Prescription scan
- Blood bank directory
- Thalassemia reminders

## 90-second demo video script

| Time | Scene and narration |
|------|---------------------|
| 0–10 seconds | Show the BloodLink AI title and explain that it is a prototype for organizing blood-donor requests in Karachi. |
| 10–25 seconds | Show the Home dashboard, its database counts, and the blood-group chart. Point out the demo-data label. |
| 25–40 seconds | Show donor registration with fake demo records. Do not show real personal information. |
| 40–60 seconds | Show a Roman Urdu or English request on Need Blood, Gemini form filling, review before saving, and the manual-entry option. |
| 60–72 seconds | Show donor suggestions by blood group and area with WhatsApp links, then show Admin status controls for Pending, Found, or Closed. |
| 72–82 seconds | Show SQLite as the main database and the Excel workbook with Donors and Requests sheets. Explain that an export error does not undo a save. |
| 82–90 seconds | Close by saying that BloodLink AI is a prototype and that final screening and matching remain with the hospital or blood bank. |

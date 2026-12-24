# 🩸 BloodLink AI

BloodLink AI is a small hackathon prototype that helps families in Karachi find blood donors.

> **Important:** BloodLink AI only helps you contact donors. Final screening and matching are done by the hospital or blood bank.

## Run the app (Windows)

Double-click `start.bat` in this folder. It starts the app and opens `http://127.0.0.1:8502`.

Or run it by hand in PowerShell from this folder:

```powershell
& "C:\Users\Adil\OneDrive\Desktop\nexora-ai\.venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8502
```

## Setup

1. Copy `.env.example` to `.env`.
2. Add your values to `.env`:
   - `GEMINI_API_KEY` - free key from https://aistudio.google.com/apikey
   - `GEMINI_MODEL` - leave blank to use the current default Flash model, or enter a model name
   - `ADMIN_PASSWORD` - password for the Admin page
3. Never share or commit `.env`.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit screens (red and white theme) |
| `database.py` | SQLite tables and simple query helpers |
| `seed.py` | Fake demo data, clearly labelled: run `python seed.py` |
| `ai.py` | Gemini extraction of blood requests (step 3) |
| `exporter.py` | openpyxl export to `bloodlink_data.xlsx` |
| `bloodlink_data.xlsx` | Local Excel snapshot with Donors and Requests sheets |
| `requirements.txt` | Python packages |
| `.env.example` | Template for settings |
| `start.bat` | One-click start on Windows |
| `bloodlink.db` | SQLite database file (created on first run) |

## Need Blood AI

1. Open **Need Blood** and type a request in English or Roman Urdu.
2. Click **Fill form with Gemini**.
3. Review the form and complete any blank fields. Missing details are never guessed.
4. Click **Save request and find donors**. Manual entry still works if Gemini fails.

## Excel export

Every donor/request save and request status change updates `bloodlink_data.xlsx`.
SQLite remains the main database. If Excel has the file open or export fails,
the save still succeeds and the app shows a short warning. The workbook contains
donor contact details, so keep it private.

## Admin

Set `ADMIN_PASSWORD` in `.env`, then open **Admin** in the sidebar. An empty
password disables Admin. After login, requests can be marked **Pending**,
**Found**, or **Closed**.

## Demo data

Run this once to add 30 fake demo donors (names start with "Demo", phone numbers are fake):

```powershell
& "C:\Users\Adil\OneDrive\Desktop\nexora-ai\.venv\Scripts\python.exe" seed.py
```

## Status

- [x] Step 1: Database and donor registration
- [x] Step 2: Blood request and matching
- [x] Step 3: Gemini request extraction
- [ ] Step 4: Admin page and UI polish

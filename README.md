# BloodLink AI

<p align="center">
  <img src="screenshots/bloodlink-showcase.png" width="100%" alt="BloodLink AI — Karachi blood donor network with Gemini AI form filling, smart matching and WhatsApp contact" />
</p>

<p align="center">
  <b>Find blood donors in Karachi — fast, simple, and AI-assisted.</b><br/>
  <sub>Hackathon prototype · Demo data only · No real patient or donor records</sub>
</p>

## Problem

Families in Karachi often struggle to find blood donors quickly. Manual calls and messages are slow, and missed time can cost lives.

## Solution

**BloodLink AI** is a lightweight Streamlit web app that helps requesters register blood needs, fill request forms with Gemini AI (English or Roman Urdu), match available donors, and contact them on WhatsApp — with an admin panel and automatic Excel export.

## Features

| Feature | Description |
|---|---|
| **Home dashboard** | Live donor/request counts and a blood-group availability chart at a glance |
| **Donor registration** | Register donors with name, blood group, area, and contact details (stored in SQLite) |
| **Gemini request filling** | Type a request in English or Roman Urdu and let Gemini fill the form — missing details are never guessed |
| **Donor matching** | Matches requests with available donors and shows a WhatsApp button for instant contact |
| **Password-protected Admin panel** | Admin login to review records and update request status: **Pending / Found / Closed** |
| **Automatic Excel export** | Every donor/request save and status change updates `bloodlink_data.xlsx` automatically (SQLite remains the main database) |

## Tech Stack

- **Frontend:** Streamlit (Python) — red & white theme
- **AI:** Google Gemini API — blood request extraction/form filling
- **Database:** SQLite (`bloodlink.db`)
- **Export:** openpyxl → `bloodlink_data.xlsx`
- **Auth:** Admin password via `.env` (`ADMIN_PASSWORD`); empty password disables Admin

## How to Run

Run these after completing setup:

```bash
pip install -r requirements.txt
python seed.py
python -m streamlit run app.py
```

- `seed.py` adds **fake demo donors** (names start with "Demo", phone numbers are not real) so you can test matching and export safely.
- After starting, open `http://localhost:8501`.

## Setup

1. Copy `.env.example` to `.env`.
2. Add your values in `.env`:
   - `GEMINI_API_KEY` — your Gemini API key
   - `GEMINI_MODEL` — optional model name (leave blank for default)
   - `ADMIN_PASSWORD` — password for the Admin page
3. Never share or commit `.env`.

## Screenshots

| Screen | Preview |
|---|---|
| **Home dashboard** — donor counts & blood-group chart | ![Home dashboard](screenshots/1-home.png) |
| **Donor registration** — register and save donors | ![Donor registration](screenshots/2-donor.png) |
| **Gemini AI form filling** — English or Roman Urdu request | ![Gemini request filling](screenshots/3-gemini.png) |
| **Matched donors** — contact donors with WhatsApp | ![Matched donors](screenshots/4-donors.png) |
| **Admin panel** — password-protected status management | ![Admin panel](screenshots/5-admin.png) |

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit app (UI, forms, matching, admin) |
| `ai.py` | Gemini request extraction / form filling |
| `database.py` | SQLite tables and query helpers |
| `seed.py` | Adds fake demo donor data |
| `exporter.py` | Exports donors/requests to Excel |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |

## Important Note

BloodLink AI only helps you **contact donors**. Final screening and matching must be done by the hospital or blood bank. The included donor data is **demo data only**.

---
<p align="center"><sub>Built for hackathon demo · Karachi, Pakistan · No real patient data</sub></p>

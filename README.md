# MediCare HMS — Hospital Management System Demo

A runnable, non-AI hospital management demo built with **FastAPI + SQLite + React + TypeScript + Vite**.
It includes patient and doctor records, appointment scheduling, a live waiting queue, and a basic billing register.

> Demo/sample software only. It is not intended for real patient records or clinical decision-making.

## Requirements
- Python 3.11+
- Node.js 20+
- npm

## 1. Start the backend (Windows PowerShell)
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
API docs: http://127.0.0.1:8000/docs

The database is created automatically at `backend/hospital.db`. The seed script adds demo doctors, patients, and appointments. Running it more than once will not duplicate the sample data.

## 2. Start the React frontend (new terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (normally http://localhost:5173).

## Demo flow
1. Open Dashboard and show the live summary.
2. Open Patients and add a patient.
3. Open Doctors and review doctor availability.
4. Open Appointments and book a visit.
5. Open Live Queue and change an appointment status. The queue refreshes over WebSocket.
6. Open Billing and add a sample bill.

## API overview
- `GET/POST /api/patients`
- `GET/POST /api/doctors`
- `GET/POST /api/appointments`
- `PATCH /api/appointments/{id}/status`
- `GET/POST /api/bills`
- `GET /api/dashboard/summary`
- `WS /ws/updates`

## Notes
- This starter intentionally uses SQLite so it runs on a demo laptop without installing PostgreSQL.
- For a production deployment, add authentication/roles, audit logs, backups, validation policies, secure hosting, and a privacy/security review before storing any real patient information.

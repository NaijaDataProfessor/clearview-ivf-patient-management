# ClearView IVF Clinic Operations — Python 3.14 edition

This package is configured for the exact Python installation confirmed on the development computer: **Python 3.14.2** at:

`C:\Users\Data Professor\AppData\Local\Programs\Python\Python314\python.exe`

## Installation
1. Extract this folder to a stable location.
2. Double-click `run_windows.bat`.
3. The launcher creates a project-specific `.venv` using the verified Python 3.14 executable.
4. It installs current Python 3.14-compatible packages using prebuilt wheels only. It stops on any error and does not start the app with missing dependencies.
5. Open `http://localhost:8501` when Streamlit starts.

No Docker is required.

## Manual installation
From Command Prompt in this project directory:
```cmd
"C:\Users\Data Professor\AppData\Local\Programs\Python\Python314\python.exe" -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install --only-binary=:all: -r requirements.txt
copy .env.example .env
python -m streamlit run app.py
```

## Included
- Clinic operations overview
- Synthetic patient registry and profiles
- Multiple IVF cycles per patient
- Appointment scheduling and status updates
- Follow-up work queue
- Basic development audit events
- SQLite local development; PostgreSQL connection support

## Database and multi-user clinic deployment
SQLite is for single-computer development only. For multiple staff, configure PostgreSQL on a clinic-managed host and set `DATABASE_URL` in `.env`. PostgreSQL must be installed and provisioned separately. Do not put a SQLite database file on a shared network drive.

## Security and clinical limitations
This is a development prototype and must use synthetic data only. It does not yet implement production authentication, MFA, fully enforced role permissions, compliance-grade audit logs, approved EMR integration, full clinical validation, or production backup/security controls. Do not enter identifiable patient data or use it for live clinical decisions. Do not expose this development server to the public internet. Production requires clinic IT and clinical governance approval, privacy impact assessment and NDPA review, security testing, and an approved EMR interface. Never write directly to the EMR database.

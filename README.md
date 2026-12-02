# ClearView IVF — Clinic Operations Workspace

Streamlit development MVP for ClearView Fertility Clinic.

## Phase 2, Module 1: Patient Management

- Patient registration with generated unique patient IDs
- Searchable patient registry and Active/Inactive filters
- Patient profile and contact details
- Profile editing and status management without deletion
- Linked IVF cycle and appointment history
- Patient journey timeline and audit events

## Run locally

```cmd
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Configure DATABASE_URL in `.env` or Streamlit Cloud secrets for PostgreSQL. If absent, local SQLite is used only as a development fallback.

**Synthetic data only.** This is not a production clinical system. Do not enter real patient information.

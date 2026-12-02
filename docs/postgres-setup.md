# PostgreSQL setup

## Streamlit Cloud

1. Provision a PostgreSQL database with a trusted provider or on a clinic-managed server.
2. In Streamlit Cloud, open the app's **Settings / Manage app → Secrets**.
3. Add the following TOML, replacing placeholders with the provider's connection details:

```toml
DATABASE_URL = "postgresql+psycopg://USERNAME:PASSWORD@HOST:5432/DATABASE_NAME?sslmode=require"
APP_ENV = "development"
ALLOW_SYNTHETIC_SEED = "true"
```

4. Save and reboot/redeploy the app.
5. Open **System & audit** and confirm that the database engine is `postgresql`.

Follow the database provider's instructions for SSL parameters. Never commit credentials to GitHub.

## Local Windows setup

Copy `.env.example` to `.env`, enter your PostgreSQL connection URL, then run:

```cmd
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

If DATABASE_URL is not configured, the app falls back to `data/clearview_dev.db` for local development.

## Existing database migration

On startup, the app creates missing tables and adds the new patient fields if absent:
`middle_name`, `secondary_phone`, `address`, `city`, `state`, `country`, and
`preferred_contact_method`.

This is an additive migration. Existing patient records are preserved. It does not
copy an existing SQLite database into PostgreSQL; moving local test data requires
a separately reviewed migration.

## Current patient workflow

Registration, generated patient ID, search, status filters, profile view, profile
editing, Active/Inactive status changes, linked cycle/appointment history, timeline,
and audit events.

## Production limitations

This remains a synthetic-data development prototype. Before any live use, implement
authentication and MFA, server-side role-based access control, least-privilege
database permissions, encryption, backups and restore testing, privacy impact and
NDPA review, clinical validation, approved EMR integration, security testing, and
formal clinic sign-off. Do not enter real patient data.

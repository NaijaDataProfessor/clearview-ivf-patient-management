import os
import base64
from datetime import date, datetime, timedelta
from uuid import uuid4
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

load_dotenv()
st.set_page_config(page_title="ClearView IVF | Clinic Operations", page_icon="🌱", layout="wide")

# ClearView Hospital & Fertility brand assets
# The supplied clinic logo is embedded so no separate image upload is required.
CLEARVIEW_LOGO_B64 = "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"
CLEARVIEW_LOGO_BYTES = base64.b64decode(CLEARVIEW_LOGO_B64)

# Brand palette sampled visually from the supplied logo:
# slate blue, teal, white, and a restrained coral accent.
st.markdown(
    """
    <style>
    :root {
        --cv-blue: #547D9B;
        --cv-blue-dark: #365F7D;
        --cv-teal: #35B8C2;
        --cv-teal-light: #E8F7F8;
        --cv-coral: #E85B68;
        --cv-ink: #263746;
        --cv-muted: #6C7B87;
        --cv-border: #E2EAF0;
        --cv-surface: #FFFFFF;
        --cv-page: #F5F8FA;
    }

    .stApp {
        background: var(--cv-page);
        color: var(--cv-ink);
    }

    [data-testid="stHeader"] {
        background: rgba(245, 248, 250, 0.92);
    }

    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid var(--cv-border);
    }

    [data-testid="stSidebar"] > div:first-child {
        background: #FFFFFF;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--cv-muted);
    }

    [data-testid="stSidebar"] label {
        color: var(--cv-ink) !important;
        font-weight: 550;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 9px;
        padding: 0.38rem 0.55rem;
        margin: 0.08rem 0;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: var(--cv-teal-light);
        color: var(--cv-blue-dark) !important;
        border-left: 3px solid var(--cv-teal);
    }

    h1, h2, h3 {
        color: var(--cv-blue-dark) !important;
        letter-spacing: -0.02em;
    }

    h1 {
        font-weight: 750 !important;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--cv-border);
        border-top: 3px solid var(--cv-teal);
        border-radius: 13px;
        padding: 1rem 1.05rem;
        box-shadow: 0 2px 8px rgba(45, 82, 108, 0.045);
    }

    [data-testid="stMetricLabel"] {
        color: var(--cv-muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--cv-blue-dark) !important;
        font-weight: 750;
    }

    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid var(--cv-border);
        border-radius: 10px;
        overflow: hidden;
        background: #FFFFFF;
    }

    .stButton > button, button[kind="primary"],
    [data-testid="stFormSubmitButton"] button {
        background: var(--cv-blue);
        color: #FFFFFF;
        border: 1px solid var(--cv-blue);
        border-radius: 9px;
        font-weight: 650;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        background: var(--cv-blue-dark);
        border-color: var(--cv-blue-dark);
        color: #FFFFFF;
    }

    .stTextInput input, .stTextArea textarea,
    [data-baseweb="select"] > div {
        border-radius: 8px;
    }

    [data-testid="stExpander"] {
        border: 1px solid var(--cv-border);
        border-radius: 10px;
        background: #FFFFFF;
    }

    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    .cv-sidebar-caption {
        color: var(--cv-muted);
        font-size: 0.82rem;
        line-height: 1.45;
        margin-top: -0.3rem;
    }

    .cv-environment {
        background: #EAF6F7;
        color: #286E76;
        border: 1px solid #CDEBED;
        border-radius: 9px;
        padding: 0.65rem 0.75rem;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.025em;
        line-height: 1.45;
    }

    .cv-main-accent {
        height: 4px;
        width: 100%;
        background: linear-gradient(90deg, #547D9B 0%, #35B8C2 78%, #E85B68 100%);
        border-radius: 4px;
        margin: 0.1rem 0 1.2rem 0;
    }

    /* High-contrast form controls: readable labels and dark text on white fields */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    .stTextInput label,
    .stTextArea label,
    .stDateInput label,
    .stSelectbox label,
    .stMultiSelect label,
    .stNumberInput label,
    .stRadio label,
    .stCheckbox label,
    [data-testid="stForm"] label,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary span {
        color: #263746 !important;
        font-weight: 700 !important;
        opacity: 1 !important;
    }

    /* Text, date and number fields */
    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input,
    .stDateInput input,
    [data-baseweb="input"] input,
    [data-baseweb="textarea"] textarea,
    [data-baseweb="select"] input {
        background-color: #FFFFFF !important;
        color: #172B3A !important;
        -webkit-text-fill-color: #172B3A !important;
        border: 1px solid #9AAEBC !important;
        font-weight: 600 !important;
        opacity: 1 !important;
        caret-color: #365F7D !important;
    }

    /* Placeholder text remains visible without competing with entered text */
    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder,
    [data-baseweb="input"] input::placeholder,
    [data-baseweb="textarea"] textarea::placeholder {
        color: #667987 !important;
        -webkit-text-fill-color: #667987 !important;
        opacity: 1 !important;
        font-weight: 500 !important;
    }

    /* Dropdowns and selected values */
    [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #172B3A !important;
        border-color: #9AAEBC !important;
    }

    [data-baseweb="select"] input,
    [data-baseweb="select"] span,
    [data-baseweb="select"] div {
        color: #172B3A !important;
        -webkit-text-fill-color: #172B3A !important;
    }

    /* Form containers and expander headings */
    [data-testid="stForm"] {
        background: #FFFFFF !important;
        border: 1px solid #D5E0E7 !important;
        border-radius: 11px !important;
    }

    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary {
        background: #FFFFFF !important;
    }

    /* Regular body copy and helper text */
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"] p,
    .stMarkdown, .stMarkdown p,
    [data-testid="stHelp"] {
        color: #344957;
    }

    /* Ensure disabled controls are still legible */
    input:disabled,
    textarea:disabled {
        background-color: #F0F3F5 !important;
        color: #526573 !important;
        -webkit-text-fill-color: #526573 !important;
        opacity: 1 !important;
    }

    /* Keyboard focus remains easy to identify */
    .stTextInput input:focus,
    .stTextArea textarea:focus,
    .stNumberInput input:focus,
    .stDateInput input:focus,
    [data-baseweb="select"] > div:focus-within {
        border: 2px solid #35AEB9 !important;
        box-shadow: 0 0 0 2px rgba(53, 184, 194, 0.16) !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


def resolve_database_url():
    """Use PostgreSQL from Streamlit secrets/environment; SQLite is local fallback."""
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        try:
            database_url = str(st.secrets.get("DATABASE_URL", "")).strip()
        except Exception:
            database_url = ""

    if database_url:
        if database_url.startswith("postgres://"):
            database_url = database_url.replace(
                "postgres://", "postgresql+psycopg://", 1
            )
        elif database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://", "postgresql+psycopg://", 1
            )
        return database_url

    Path("data").mkdir(exist_ok=True)
    return "sqlite:///./data/clearview_dev.db"


DB_URL = resolve_database_url()
engine = create_engine(DB_URL, future=True, pool_pre_ping=True)


def db_type():
    return engine.dialect.name


def init_db():
    id_def = (
        "INTEGER PRIMARY KEY AUTOINCREMENT"
        if db_type() == "sqlite"
        else "INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY"
    )
    ddl = [
        f"""CREATE TABLE IF NOT EXISTS staff_users (
            id {id_def}, username VARCHAR(120) UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, role VARCHAR(40) NOT NULL,
            active INTEGER NOT NULL DEFAULT 1)""",
        f"""CREATE TABLE IF NOT EXISTS patients (
            id {id_def}, patient_code VARCHAR(40) UNIQUE NOT NULL,
            first_name VARCHAR(120) NOT NULL, middle_name VARCHAR(120),
            last_name VARCHAR(120) NOT NULL, date_of_birth DATE,
            phone VARCHAR(40), secondary_phone VARCHAR(40),
            email VARCHAR(255), address TEXT, city VARCHAR(120),
            state VARCHAR(120), country VARCHAR(120),
            preferred_contact_method VARCHAR(30) DEFAULT 'Phone',
            registration_date DATE NOT NULL,
            status VARCHAR(30) NOT NULL DEFAULT 'Active',
            emr_patient_id VARCHAR(120), notes TEXT)""",
        f"""CREATE TABLE IF NOT EXISTS ivf_cycles (
            id {id_def}, cycle_code VARCHAR(60) UNIQUE NOT NULL,
            patient_id INTEGER NOT NULL REFERENCES patients(id),
            cycle_type VARCHAR(80) NOT NULL, start_date DATE,
            current_stage VARCHAR(100) NOT NULL,
            cycle_status VARCHAR(30) NOT NULL DEFAULT 'Active',
            lead_clinician VARCHAR(160), notes TEXT)""",
        f"""CREATE TABLE IF NOT EXISTS appointments (
            id {id_def}, patient_id INTEGER NOT NULL REFERENCES patients(id),
            cycle_id INTEGER REFERENCES ivf_cycles(id),
            appointment_date DATE NOT NULL, appointment_time VARCHAR(20),
            appointment_type VARCHAR(100) NOT NULL, assigned_to VARCHAR(160),
            status VARCHAR(40) NOT NULL DEFAULT 'Scheduled', notes TEXT)""",
        f"""CREATE TABLE IF NOT EXISTS treatment_events (
            id {id_def}, patient_id INTEGER NOT NULL REFERENCES patients(id),
            cycle_id INTEGER REFERENCES ivf_cycles(id), event_date DATE NOT NULL,
            event_type VARCHAR(100) NOT NULL, summary TEXT NOT NULL,
            recorded_by VARCHAR(160))""",
        f"""CREATE TABLE IF NOT EXISTS audit_events (
            id {id_def}, event_time VARCHAR(40) NOT NULL,
            username VARCHAR(120) NOT NULL, action VARCHAR(80) NOT NULL,
            entity_type VARCHAR(80) NOT NULL, entity_id VARCHAR(80), details TEXT)""",
    ]
    with engine.begin() as conn:
        for statement in ddl:
            conn.execute(text(statement))

    # Additive migration: preserve existing patient records and add new fields.
    existing_columns = {
        column["name"] for column in inspect(engine).get_columns("patients")
    }
    patient_migrations = {
        "middle_name": "VARCHAR(120)",
        "secondary_phone": "VARCHAR(40)",
        "address": "TEXT",
        "city": "VARCHAR(120)",
        "state": "VARCHAR(120)",
        "country": "VARCHAR(120)",
        "preferred_contact_method": "VARCHAR(30) DEFAULT 'Phone'",
    }
    with engine.begin() as conn:
        for column_name, column_type in patient_migrations.items():
            if column_name not in existing_columns:
                conn.execute(text(
                    f"ALTER TABLE patients ADD COLUMN {column_name} {column_type}"
                ))


def query_df(sql, params=None):
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


def execute_insert(sql, params=None):
    with engine.begin() as conn:
        result = conn.execute(text(sql + " RETURNING id"), params or {})
        return result.scalar_one()


def execute(sql, params=None):
    with engine.begin() as conn:
        conn.execute(text(sql), params or {})


def audit(action, entity, entity_id="", details=""):
    execute_insert(
        """INSERT INTO audit_events
           (event_time, username, action, entity_type, entity_id, details)
           VALUES (:t, :u, :a, :e, :i, :d)""",
        {
            "t": datetime.now().isoformat(timespec="seconds"),
            "u": st.session_state.get("user", "local-development"),
            "a": action, "e": entity, "i": str(entity_id), "d": details,
        },
    )


def seed_synthetic():
    if not query_df("SELECT id FROM patients LIMIT 1").empty:
        return

    today = date.today()
    sample = [
        ("CV-SYN-001", "Amara", "Okafor", date(1988, 4, 12), "08000000101",
         "amara.synthetic@example.test", today - timedelta(days=120), "SYN-EMR-001"),
        ("CV-SYN-002", "Zainab", "Bello", date(1991, 9, 3), "08000000102",
         "zainab.synthetic@example.test", today - timedelta(days=85), "SYN-EMR-002"),
        ("CV-SYN-003", "Chiamaka", "Eze", date(1986, 1, 25), "08000000103",
         "chiamaka.synthetic@example.test", today - timedelta(days=60), "SYN-EMR-003"),
        ("CV-SYN-004", "Mariam", "Yusuf", date(1993, 6, 17), "08000000104",
         "mariam.synthetic@example.test", today - timedelta(days=30), "SYN-EMR-004"),
    ]
    for patient in sample:
        execute_insert(
            """INSERT INTO patients
               (patient_code, first_name, last_name, date_of_birth, phone,
                email, registration_date, emr_patient_id)
               VALUES (:c, :f, :l, :dob, :ph, :em, :rd, :emr)""",
            dict(zip(["c", "f", "l", "dob", "ph", "em", "rd", "emr"], patient)),
        )

    patients = query_df("SELECT id FROM patients ORDER BY id")
    stages = ["Ovarian stimulation", "Monitoring", "Embryology", "Frozen embryo transfer"]
    for idx, row in patients.iterrows():
        cycle_id = execute_insert(
            """INSERT INTO ivf_cycles
               (cycle_code, patient_id, cycle_type, start_date, current_stage,
                cycle_status, lead_clinician)
               VALUES (:c, :p, :t, :d, :s, :st, :lc)""",
            {
                "c": f"CV-CYCLE-SYN-{idx + 1:03d}", "p": int(row.id),
                "t": "IVF/ICSI", "d": today - timedelta(days=25 - idx * 4),
                "s": stages[idx], "st": "Active" if idx < 3 else "Completed",
                "lc": "Dr. Synthetic Clinician",
            },
        )
        execute_insert(
            """INSERT INTO appointments
               (patient_id, cycle_id, appointment_date, appointment_time,
                appointment_type, assigned_to, status)
               VALUES (:p, :c, :d, :tm, :ty, :a, :s)""",
            {
                "p": int(row.id), "c": cycle_id,
                "d": today + timedelta(days=idx - 1), "tm": "09:30",
                "ty": "Treatment review", "a": "Nursing team",
                "s": "Scheduled" if idx != 2 else "Completed",
            },
        )
    audit("seeded synthetic records", "system", "", "Fictitious demonstration dataset")


def metric(label, value, help_text=None):
    st.metric(label, value, help=help_text)


def page_overview():
    st.title("Clinic operations overview")
    st.caption("Synthetic development workspace • Do not enter real patient information")
    today = date.today()
    patient_count = int(query_df("SELECT COUNT(*) n FROM patients").iloc[0, 0])
    active_cycles = int(query_df(
        "SELECT COUNT(*) n FROM ivf_cycles WHERE cycle_status='Active'"
    ).iloc[0, 0])
    due_today = int(query_df(
        """SELECT COUNT(*) n FROM appointments
           WHERE appointment_date=:d AND status IN ('Scheduled','Confirmed')""",
        {"d": today},
    ).iloc[0, 0])
    overdue = int(query_df(
        """SELECT COUNT(*) n FROM appointments
           WHERE appointment_date < :d AND status IN ('Scheduled','Confirmed')""",
        {"d": today},
    ).iloc[0, 0])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric("Registered patients", patient_count)
    with c2:
        metric("Active IVF cycles", active_cycles)
    with c3:
        metric("Appointments today", due_today)
    with c4:
        metric("Overdue appointments", overdue)

    st.subheader("Appointments requiring attention")
    appointments = query_df(
        """SELECT a.id, p.patient_code,
                  p.first_name || ' ' || p.last_name AS patient,
                  a.appointment_date, a.appointment_time, a.appointment_type,
                  a.assigned_to, a.status
           FROM appointments a JOIN patients p ON p.id=a.patient_id
           WHERE a.status IN ('Scheduled','Confirmed')
           ORDER BY a.appointment_date, a.appointment_time LIMIT 15"""
    )
    st.dataframe(appointments.drop(columns=["id"], errors="ignore"),
                 width="stretch", hide_index=True)

    st.subheader("Active treatment pathway")
    cycles = query_df(
        """SELECT c.cycle_code, p.patient_code,
                  p.first_name || ' ' || p.last_name AS patient,
                  c.cycle_type, c.current_stage, c.start_date, c.lead_clinician
           FROM ivf_cycles c JOIN patients p ON p.id=c.patient_id
           WHERE c.cycle_status='Active' ORDER BY c.start_date"""
    )
    st.dataframe(cycles, width="stretch", hide_index=True)


def page_patients():
    st.title("Patient management")
    st.caption(
        "Patient registration, searchable records and profile management. "
        "Development environment — synthetic data only."
    )

    # Patient registration
    with st.expander("＋ Register a new patient", expanded=False):
        with st.form("patient_form", clear_on_submit=True):
            st.markdown("#### Patient identity")
            c1, c2, c3 = st.columns(3)
            first = c1.text_input("First name *")
            middle = c2.text_input("Middle name")
            last = c3.text_input("Last name *")

            d1, d2 = st.columns(2)
            dob_unknown = d1.checkbox("Date of birth not provided")
            dob = d1.date_input(
                "Date of birth", value=date(1990, 1, 1),
                min_value=date(1920, 1, 1), max_value=date.today(),
                disabled=dob_unknown,
            )
            d2.info("A unique ClearView patient ID is generated automatically.")

            st.markdown("#### Contact information")
            p1, p2 = st.columns(2)
            phone = p1.text_input("Primary phone *")
            secondary_phone = p2.text_input("Alternative phone")
            email = p1.text_input("Email address")
            contact_method = p2.selectbox(
                "Preferred contact method", ["Phone", "Email", "SMS"]
            )

            st.markdown("#### Address")
            address = st.text_input("Street address")
            a1, a2, a3 = st.columns(3)
            city = a1.text_input("City")
            state = a2.text_input("State")
            country = a3.text_input("Country", value="Nigeria")

            st.markdown("#### Clinic reference")
            emr = st.text_input("Existing EMR patient ID (optional)")
            notes = st.text_area(
                "Administrative notes",
                help="Avoid entering sensitive clinical details in this prototype.",
            )

            submitted = st.form_submit_button("Register patient", type="primary")
            if submitted:
                errors = []
                if not first.strip():
                    errors.append("First name is required.")
                if not last.strip():
                    errors.append("Last name is required.")
                if not phone.strip():
                    errors.append("A primary phone number is required.")
                if email.strip() and "@" not in email:
                    errors.append("Enter a valid email address.")

                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    patient_code = (
                        f"CV-{datetime.now():%y%m%d%H%M%S}-"
                        f"{uuid4().hex[:4].upper()}"
                    )
                    patient_id = execute_insert(
                        """INSERT INTO patients
                           (patient_code, first_name, middle_name, last_name,
                            date_of_birth, phone, secondary_phone, email,
                            address, city, state, country,
                            preferred_contact_method, registration_date,
                            status, emr_patient_id, notes)
                           VALUES
                           (:code, :first, :middle, :last, :dob, :phone,
                            :secondary_phone, :email, :address, :city, :state,
                            :country, :contact_method, :registered, 'Active',
                            :emr, :notes)""",
                        {
                            "code": patient_code, "first": first.strip(),
                            "middle": middle.strip() or None, "last": last.strip(),
                            "dob": None if dob_unknown else dob,
                            "phone": phone.strip(),
                            "secondary_phone": secondary_phone.strip() or None,
                            "email": email.strip() or None,
                            "address": address.strip() or None,
                            "city": city.strip() or None, "state": state.strip() or None,
                            "country": country.strip() or None,
                            "contact_method": contact_method, "registered": date.today(),
                            "emr": emr.strip() or None, "notes": notes.strip() or None,
                        },
                    )
                    audit("created", "patient", patient_id,
                          f"Patient registered with code {patient_code}")
                    st.success(
                        f"Patient registered successfully. Patient ID: {patient_code}"
                    )
                    st.rerun()

    # Searchable registry
    st.subheader("Patient registry")
    registry = query_df(
        """SELECT id, patient_code, first_name, middle_name, last_name,
                  date_of_birth, phone, email, registration_date, status
           FROM patients ORDER BY registration_date DESC, id DESC"""
    )
    s1, s2 = st.columns([2, 1])
    search_term = s1.text_input(
        "Search patient records",
        placeholder="Patient ID, name, phone, email or EMR ID",
    )
    status_filter = s2.selectbox("Patient status", ["All", "Active", "Inactive"])

    filtered = registry.copy()
    if search_term.strip():
        extra = query_df("SELECT id, emr_patient_id FROM patients")
        searchable = registry.merge(extra, on="id", how="left")
        mask = searchable.astype(str).apply(
            lambda col: col.str.contains(
                search_term.strip(), case=False, na=False, regex=False
            )
        ).any(axis=1)
        filtered = registry.loc[mask]
    if status_filter != "All":
        filtered = filtered[filtered["status"] == status_filter]

    total = len(registry)
    active = int((registry["status"] == "Active").sum()) if total else 0
    m1, m2, m3 = st.columns(3)
    m1.metric("Total registered", total)
    m2.metric("Active patients", active)
    m3.metric("Inactive patients", total - active)

    if not filtered.empty:
        shown = filtered.copy()
        shown["Patient name"] = (
            shown[["first_name", "middle_name", "last_name"]]
            .fillna("").astype(str).agg(" ".join, axis=1)
            .str.replace(r"\s+", " ", regex=True).str.strip()
        )
        shown = shown.rename(columns={
            "patient_code": "Patient ID",
            "date_of_birth": "Date of birth",
            "phone": "Primary phone",
            "email": "Email",
            "registration_date": "Registration date",
            "status": "Status",
        })
        shown = shown[
            ["Patient ID", "Patient name", "Date of birth", "Primary phone",
             "Email", "Registration date", "Status"]
        ]
        st.dataframe(shown, width="stretch", hide_index=True)
    else:
        st.info("No patient records match the selected search and filters.")

    st.divider()
    st.subheader("Patient profile")
    options = query_df(
        """SELECT id, patient_code, first_name, middle_name, last_name
           FROM patients ORDER BY patient_code"""
    )
    if options.empty:
        st.info("No patient profiles are available yet.")
        return

    selected = st.selectbox(
        "Open patient profile", options.itertuples(index=False),
        format_func=lambda r: (
            f"{r.patient_code} — "
            f"{' '.join(x for x in [r.first_name, r.middle_name, r.last_name] if x)}"
        ),
        key="patient_profile_selector",
    )
    patient_id = int(selected.id)
    profile_df = query_df(
        "SELECT * FROM patients WHERE id=:id", {"id": patient_id}
    )
    if profile_df.empty:
        st.warning("The selected patient record could not be found.")
        return
    profile = profile_df.iloc[0]
    full_name = " ".join(
        str(x).strip()
        for x in [profile["first_name"], profile.get("middle_name"), profile["last_name"]]
        if pd.notna(x) and str(x).strip()
    )

    st.markdown(f"### {full_name}")
    st.caption(f"Patient ID: {profile['patient_code']}")
    if profile["status"] == "Active":
        st.success("Patient status: Active")
    else:
        st.warning("Patient status: Inactive")

    cycles_count = int(query_df(
        "SELECT COUNT(*) AS n FROM ivf_cycles WHERE patient_id=:id",
        {"id": patient_id},
    ).iloc[0, 0])
    appt_count = int(query_df(
        "SELECT COUNT(*) AS n FROM appointments WHERE patient_id=:id",
        {"id": patient_id},
    ).iloc[0, 0])
    k1, k2, k3 = st.columns(3)
    k1.metric("Registration date", str(profile["registration_date"]))
    k2.metric("IVF cycles", cycles_count)
    k3.metric("Appointments", appt_count)

    details_tab, history_tab, edit_tab = st.tabs(
        ["Patient details", "Patient history", "Edit patient"]
    )

    with details_tab:
        left, right = st.columns(2)
        with left:
            st.markdown("**Personal information**")
            st.write("Full name:", full_name)
            st.write(
                "Date of birth:",
                str(profile["date_of_birth"])
                if pd.notna(profile["date_of_birth"]) else "Not provided",
            )
            st.write("Status:", profile["status"])
            st.write("Registration date:", profile["registration_date"])
        with right:
            st.markdown("**Contact information**")
            st.write("Primary phone:", profile["phone"] or "Not provided")
            st.write("Alternative phone:", profile.get("secondary_phone") or "Not provided")
            st.write("Email:", profile["email"] or "Not provided")
            st.write("Preferred contact:", profile.get("preferred_contact_method") or "Phone")
            address_parts = [
                profile.get("address"), profile.get("city"),
                profile.get("state"), profile.get("country"),
            ]
            address_value = ", ".join(
                str(x) for x in address_parts if pd.notna(x) and str(x).strip()
            )
            st.write("Address:", address_value or "Not provided")
            st.write("EMR reference:", profile["emr_patient_id"] or "Not linked")
        if pd.notna(profile["notes"]) and str(profile["notes"]).strip():
            st.markdown("**Administrative notes**")
            st.write(profile["notes"])

    with history_tab:
        cycles = query_df(
            """SELECT cycle_code, cycle_type, start_date, current_stage,
                      cycle_status, lead_clinician
               FROM ivf_cycles WHERE patient_id=:id ORDER BY start_date DESC""",
            {"id": patient_id},
        )
        appointments = query_df(
            """SELECT appointment_date, appointment_time, appointment_type,
                      assigned_to, status
               FROM appointments WHERE patient_id=:id
               ORDER BY appointment_date DESC, appointment_time DESC""",
            {"id": patient_id},
        )
        st.markdown("**IVF treatment cycles**")
        if cycles.empty:
            st.info("No IVF cycles are linked to this patient.")
        else:
            st.dataframe(cycles, width="stretch", hide_index=True)
        st.markdown("**Appointments**")
        if appointments.empty:
            st.info("No appointments are linked to this patient.")
        else:
            st.dataframe(appointments, width="stretch", hide_index=True)

        activities = []
        for _, row in cycles.iterrows():
            activities.append({
                "Date": row["start_date"], "Activity": "IVF cycle created",
                "Reference": row["cycle_code"],
                "Details": f"{row['cycle_type']} — {row['current_stage']}",
                "Status": row["cycle_status"],
            })
        for _, row in appointments.iterrows():
            activities.append({
                "Date": row["appointment_date"], "Activity": "Appointment",
                "Reference": row["appointment_type"],
                "Details": row["appointment_time"] or "",
                "Status": row["status"],
            })
        st.markdown("**Patient journey timeline**")
        if activities:
            timeline = pd.DataFrame(activities)
            timeline["_sort"] = pd.to_datetime(timeline["Date"], errors="coerce")
            timeline = timeline.sort_values("_sort", ascending=False).drop(columns="_sort")
            st.dataframe(timeline, width="stretch", hide_index=True)
        else:
            st.info("The journey timeline will populate as activity is recorded.")

    with edit_tab:
        st.warning(
            "Update verified administrative details only. This prototype is not "
            "approved for storing live clinical information."
        )
        current_dob = profile["date_of_birth"]
        if isinstance(current_dob, datetime):
            current_dob = current_dob.date()
        missing_dob = pd.isna(current_dob)
        if missing_dob:
            current_dob = date(1990, 1, 1)

        with st.form(f"edit_patient_{patient_id}"):
            e1, e2, e3 = st.columns(3)
            edit_first = e1.text_input("First name *", value=profile["first_name"] or "")
            edit_middle = e2.text_input("Middle name", value=profile.get("middle_name") or "")
            edit_last = e3.text_input("Last name *", value=profile["last_name"] or "")

            d1, d2 = st.columns(2)
            no_dob = d1.checkbox(
                "Date of birth not provided", value=missing_dob,
                key=f"missing_dob_{patient_id}",
            )
            edit_dob = d1.date_input(
                "Date of birth", value=current_dob,
                min_value=date(1920, 1, 1), max_value=date.today(),
                disabled=no_dob, key=f"edit_dob_{patient_id}",
            )
            status_options = ["Active", "Inactive"]
            edit_status = d2.selectbox(
                "Patient status", status_options,
                index=status_options.index(profile["status"])
                if profile["status"] in status_options else 0,
                key=f"edit_status_{patient_id}",
            )

            st.markdown("**Contact details**")
            c1, c2 = st.columns(2)
            edit_phone = c1.text_input("Primary phone *", value=profile["phone"] or "")
            edit_secondary = c2.text_input(
                "Alternative phone", value=profile.get("secondary_phone") or ""
            )
            edit_email = c1.text_input("Email address", value=profile["email"] or "")
            contact_options = ["Phone", "Email", "SMS"]
            old_contact = profile.get("preferred_contact_method") or "Phone"
            edit_contact = c2.selectbox(
                "Preferred contact method", contact_options,
                index=contact_options.index(old_contact)
                if old_contact in contact_options else 0,
            )
            edit_address = st.text_input("Street address", value=profile.get("address") or "")
            a1, a2, a3 = st.columns(3)
            edit_city = a1.text_input("City", value=profile.get("city") or "")
            edit_state = a2.text_input("State", value=profile.get("state") or "")
            edit_country = a3.text_input("Country", value=profile.get("country") or "")
            edit_emr = st.text_input(
                "Existing EMR patient ID", value=profile["emr_patient_id"] or ""
            )
            edit_notes = st.text_area(
                "Administrative notes", value=profile["notes"] or ""
            )

            if st.form_submit_button("Save patient changes", type="primary"):
                problems = []
                if not edit_first.strip() or not edit_last.strip():
                    problems.append("First name and last name are required.")
                if not edit_phone.strip():
                    problems.append("A primary phone number is required.")
                if edit_email.strip() and "@" not in edit_email:
                    problems.append("Enter a valid email address.")
                if problems:
                    for problem in problems:
                        st.error(problem)
                else:
                    old_status = str(profile["status"])
                    execute(
                        """UPDATE patients SET
                           first_name=:first, middle_name=:middle, last_name=:last,
                           date_of_birth=:dob, phone=:phone,
                           secondary_phone=:secondary_phone, email=:email,
                           address=:address, city=:city, state=:state,
                           country=:country, preferred_contact_method=:contact,
                           status=:status, emr_patient_id=:emr, notes=:notes
                           WHERE id=:id""",
                        {
                            "first": edit_first.strip(),
                            "middle": edit_middle.strip() or None,
                            "last": edit_last.strip(),
                            "dob": None if no_dob else edit_dob,
                            "phone": edit_phone.strip(),
                            "secondary_phone": edit_secondary.strip() or None,
                            "email": edit_email.strip() or None,
                            "address": edit_address.strip() or None,
                            "city": edit_city.strip() or None,
                            "state": edit_state.strip() or None,
                            "country": edit_country.strip() or None,
                            "contact": edit_contact, "status": edit_status,
                            "emr": edit_emr.strip() or None,
                            "notes": edit_notes.strip() or None, "id": patient_id,
                        },
                    )
                    audit("updated", "patient", patient_id,
                          "Patient profile details updated")
                    if old_status != edit_status:
                        audit(
                            "status_changed", "patient", patient_id,
                            f"Patient status changed from {old_status} to {edit_status}",
                        )
                    st.success("Patient record updated successfully.")
                    st.rerun()

def page_cycles():
    st.title("IVF treatment cycles")
    patients = query_df(
        "SELECT id, patient_code, first_name, last_name FROM patients ORDER BY patient_code"
    )
    if patients.empty:
        st.info("Register a patient before creating a cycle.")
        return
    with st.expander("＋ Create IVF cycle"):
        with st.form("cycle_form", clear_on_submit=True):
            patient = st.selectbox(
                "Patient", patients.itertuples(index=False),
                format_func=lambda r: f"{r.patient_code} — {r.first_name} {r.last_name}",
            )
            a, b = st.columns(2)
            ctype = a.selectbox("Cycle type", [
                "IVF", "IVF/ICSI", "ICSI", "Frozen embryo transfer",
                "Fertility preservation", "Other",
            ])
            start = b.date_input("Cycle start date", value=date.today())
            stage = st.selectbox("Current stage", [
                "Assessment", "Ovarian stimulation", "Monitoring", "Trigger",
                "Egg retrieval", "Fertilisation", "Embryology", "Embryo transfer",
                "Luteal support", "Pregnancy test", "Follow-up", "Completed",
            ])
            clinician = st.text_input("Lead clinician")
            notes = st.text_area("Operational notes (avoid unnecessary sensitive details)")
            if st.form_submit_button("Create cycle"):
                code = f"CV-{date.today():%y%m%d}-{datetime.now():%H%M%S}"
                cid = execute_insert(
                    """INSERT INTO ivf_cycles
                       (cycle_code, patient_id, cycle_type, start_date,
                        current_stage, lead_clinician, notes)
                       VALUES (:c, :p, :t, :d, :s, :l, :n)""",
                    {"c": code, "p": int(patient.id), "t": ctype, "d": start,
                     "s": stage, "l": clinician or None, "n": notes or None},
                )
                audit("created", "ivf_cycle", cid, code)
                st.success(f"Created {code}")
                st.rerun()

    df = query_df(
        """SELECT c.cycle_code, p.patient_code,
                  p.first_name || ' ' || p.last_name AS patient,
                  c.cycle_type, c.start_date, c.current_stage,
                  c.cycle_status, c.lead_clinician
           FROM ivf_cycles c JOIN patients p ON p.id=c.patient_id
           ORDER BY c.start_date DESC"""
    )
    st.dataframe(df, width="stretch", hide_index=True)


def page_appointments():
    st.title("Appointments and follow-ups")
    patients = query_df(
        "SELECT id, patient_code, first_name, last_name FROM patients ORDER BY patient_code"
    )
    if patients.empty:
        st.info("Register a patient before scheduling appointments.")
        return
    with st.expander("＋ Schedule appointment"):
        with st.form("appointment_form", clear_on_submit=True):
            patient = st.selectbox(
                "Patient", patients.itertuples(index=False),
                format_func=lambda r: f"{r.patient_code} — {r.first_name} {r.last_name}",
            )
            a, b = st.columns(2)
            appt_date = a.date_input("Appointment date", value=date.today())
            appt_time = b.text_input("Time (e.g. 10:30)")
            appt_type = st.selectbox("Appointment type", [
                "Initial consultation", "Treatment review", "Ultrasound monitoring",
                "Blood test", "Egg retrieval", "Embryo transfer", "Pregnancy test",
                "Counselling", "Other",
            ])
            assigned = st.text_input("Assigned staff/team")
            if st.form_submit_button("Schedule appointment"):
                aid = execute_insert(
                    """INSERT INTO appointments
                       (patient_id, appointment_date, appointment_time,
                        appointment_type, assigned_to)
                       VALUES (:p, :d, :t, :ty, :a)""",
                    {"p": int(patient.id), "d": appt_date, "t": appt_time or None,
                     "ty": appt_type, "a": assigned or None},
                )
                audit("created", "appointment", aid, appt_type)
                st.success("Appointment scheduled.")
                st.rerun()

    df = query_df(
        """SELECT a.id, p.patient_code,
                  p.first_name || ' ' || p.last_name AS patient,
                  a.appointment_date, a.appointment_time, a.appointment_type,
                  a.assigned_to, a.status
           FROM appointments a JOIN patients p ON p.id=a.patient_id
           ORDER BY a.appointment_date DESC, a.appointment_time DESC"""
    )
    st.dataframe(df.drop(columns=["id"], errors="ignore"),
                 width="stretch", hide_index=True)

    st.subheader("Update appointment status")
    if not df.empty:
        selected = st.selectbox(
            "Appointment", df.itertuples(index=False),
            format_func=lambda r: f"{r.patient_code} | {r.appointment_date} | {r.appointment_type} | {r.status}",
        )
        new_status = st.selectbox("New status", [
            "Scheduled", "Confirmed", "Arrived", "Completed",
            "Cancelled", "Did not attend",
        ])
        if st.button("Update status"):
            execute("UPDATE appointments SET status=:s WHERE id=:id",
                    {"s": new_status, "id": int(selected.id)})
            audit("updated", "appointment", selected.id, new_status)
            st.success("Appointment status updated.")
            st.rerun()


def page_queue():
    st.title("Follow-up work queue")
    df = query_df(
        """SELECT p.patient_code, p.first_name || ' ' || p.last_name AS patient,
                  a.appointment_date, a.appointment_time, a.appointment_type,
                  a.assigned_to, a.status
           FROM appointments a JOIN patients p ON p.id=a.patient_id
           WHERE a.status IN ('Scheduled','Confirmed','Arrived')
           ORDER BY a.appointment_date, a.appointment_time"""
    )
    if df.empty:
        st.info("No outstanding appointments in the queue.")
        return

    # Normalise database DATE values: drivers may return strings or date objects.
    parsed_dates = pd.to_datetime(df["appointment_date"], errors="coerce")
    appointment_dates = parsed_dates.dt.date
    today = date.today()

    def classify_appointment(day):
        if pd.isna(day):
            return "Date missing"
        if day < today:
            return "Overdue"
        if day == today:
            return "Today"
        return "Upcoming"

    df["work_queue_flag"] = appointment_dates.apply(classify_appointment)
    columns = ["work_queue_flag"] + [
        col for col in df.columns if col != "work_queue_flag"
    ]
    st.dataframe(df[columns], width="stretch", hide_index=True)
    st.caption(
        "Operational aid only. Verify clinical instructions and changes "
        "in the authorised clinical record."
    )


def page_outcomes():
    st.title("Clinical outcomes")
    st.info("Clinical outcome capture is intentionally not enabled in this prototype.")
    st.markdown(
        "Planned measures include cycle cancellation, fertilisation, blastulation, "
        "implantation, clinical pregnancy and live birth. Definitions, denominators, "
        "exclusions and reporting periods require approval from ClearView's clinical "
        "leadership before implementation."
    )


def page_admin():
    st.title("System and audit information")
    st.warning("Development build only — not approved for live clinical use.")
    st.write("Database engine:", db_type())
    if db_type() == "postgresql":
        st.success("Connected to PostgreSQL.")
    else:
        st.warning(
            "Using local SQLite development fallback. Configure DATABASE_URL "
            "in Streamlit secrets to connect to shared PostgreSQL."
        )
    st.write("Application environment:", os.getenv("APP_ENV", "development"))
    events = query_df(
        """SELECT event_time, username, action, entity_type, entity_id, details
           FROM audit_events ORDER BY id DESC LIMIT 100"""
    )
    st.subheader("Recent development audit events")
    st.dataframe(events, width="stretch", hide_index=True)
    st.subheader("Production readiness checklist")
    for item in [
        "Named staff authentication and MFA",
        "Role-based permissions enforced server-side",
        "PostgreSQL on a secured clinic-managed host",
        "Encrypted backups and tested restoration",
        "HTTPS/TLS and restricted clinic network access",
        "Privacy impact assessment and NDPA review",
        "Clinical workflow validation and signed acceptance",
        "Approved EMR interface and integration testing",
        "Independent security testing and production sign-off",
    ]:
        st.checkbox(item, disabled=True)


try:
    init_db()
    if os.getenv("ALLOW_SYNTHETIC_SEED", "true").lower() == "true":
        seed_synthetic()
except Exception as exc:
    st.error("Database initialisation failed. Check DATABASE_URL and database availability.")
    st.exception(exc)
    st.stop()

st.sidebar.image(CLEARVIEW_LOGO_BYTES, width=225)
st.sidebar.markdown(
    '<div class="cv-sidebar-caption">IVF Clinic Operations Workspace</div>',
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    '<div class="cv-environment">DEVELOPMENT ENVIRONMENT<br>SYNTHETIC DATA ONLY</div>',
    unsafe_allow_html=True,
)
pages = {
    "Overview": page_overview,
    "Patient management": page_patients,
    "IVF treatment cycles": page_cycles,
    "Appointments": page_appointments,
    "Follow-up work queue": page_queue,
    "Clinical outcomes": page_outcomes,
    "System & audit": page_admin,
}
selected = st.sidebar.radio("Navigation", list(pages.keys()))
st.sidebar.divider()
st.sidebar.caption("ClearView Fertility Clinic")
st.sidebar.caption("Prototype — not for live patient care")
pages[selected]()

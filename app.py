import os
import base64
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError

load_dotenv()
st.set_page_config(page_title="ClearView IVF | Clinic Operations", page_icon="🌱", layout="wide")

# ClearView Hospital & Fertility brand assets
# The supplied clinic logo is embedded so no separate image upload is required.
CLEARVIEW_LOGO_B64 = "UklGRhoGAABXRUJQVlA4WAoAAAAgAAAAlgAASgAASUNDUMgBAAAAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADZWUDggLAQAAPAUAJ0BKpcASwA+nUqdSqWkIq4oViphwBOJY24BwDQ00L7ggm7fW7UN5qfoBiTa0GyqwG/BsxkmRmQ3WJAcnVv+EudtIPAcjQJafg+KJWobPEyEKNyXEtF8giLjGA1SipCIa9optxUHPpM1KSIq18zShFcy1ldOZ9tdwbeJG2uEDXUwefK1gXM6gSwqCsBAXToNQVnYzbWVyoouJiBFAc7mG4c0W11tM+HwHflP3Za4AP70gX0V38DPVvljGVtd29+PpTv2gRbb56ELujb5LLn4mUsAQuXUfL/ITLypa/ke5pFXoM30bqwryHwva0DIJ0splnGAViTccsqYXoS5SvvCJiMtmTkZs7a1Kp25nkge3+l4sD4oy70134Jc5GPVWMb91/FGF8wsZDEulRg/wBkgRu7U+zKFABb4Zmeo8mO1R9p9SN7jq7AZvQ00jxGGpor6n53Angvfn/x/ljjG/Mf/NnpeVt0sdJsQgI8IST91Vq4hP/WSuQwCHPRf1cl9/G9bB6XUsu2q/k2Eivxm8h8v0nGA/STIHtFA+j/AkxNeAJ9lEPTpfkzDuXNBOXN419+Vx6ZBQPNSALWB0uLkTDB2bNptB8NXX9MqaOa/mqhdPsu13CDRa2QQ6ev7t9gu+5FOOI29TxZMGC+ymD3pkzPeGgwDB/OOroptsLWiul8qUm1AFFxQ+2U2niVrB20IqlQ0NnaVR06FRM20cA5FMKik4MONKGX29MAVqj9VahzdJ/heR88904Y/cgPKPAxryEsdtVUvnu1J/B1osrCz9nyQ/SbdByKtQMN3KB3869saXl1JCQcdtMDo4WBeHMrCHbPX2jHiAu5IbHpgc8/td1A9hrXjDc76HNCGDoBcqGIM7dHJefYV2PBa3pc+fyVJz5dLKl5dGk1JnmBlR8vr+9Qzoygo40ibAPje8FEAL7Kmx53y/8jI2bl34E8Lkouve30LkDVEad7X/0KODRpePlfnfLII58u8dnC+a693wlXaePi1NW2MPO+kda6nQR+UWpNDN/5yF1tuAC3hETTm5vrW6r6dg4n/mr0oPPA8N/w5nTjZGZoYetDJh+obc+j5iksCDtVbpJpy3ic6Tg2lB/Pd/Gdh5TNAQjLsMq5PoSa9iwgCI1R6EMTZAtjukpC/Kbu476+yaTXCr8pmACk1TjN3yfw31PcrJNzCVY76SUa6d8wy4Qv4QIEUvtXRNObivBM1WrZSrB+NVpgp3C4J/0HtSv1WOG+ozAHVROdo+HYF3zY2s6re5EUDrDriHf5Wlp1ya49Lbhyv7QGAcautYuR+AzERCg8vf4WEdfKimCXSfeh/xFXb6joBIPCRY+TbhowAsdUDdnyQbmwsJe03wID3Tzur0IBuOEtOcT/b54skMMJTtPdl2RWknM6X+H+LoOzwATNgGwe3vlyAAA=="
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


DB_URL = os.getenv("DATABASE_URL", "sqlite:///./data/clearview_dev.db")
Path("data").mkdir(exist_ok=True)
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
            first_name VARCHAR(120) NOT NULL, last_name VARCHAR(120) NOT NULL,
            date_of_birth DATE, phone VARCHAR(40), email VARCHAR(255),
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
    st.title("Patient registry")
    st.caption("Development dataset only. All seeded identities are fictitious.")
    with st.expander("＋ Register a patient"):
        with st.form("patient_form", clear_on_submit=True):
            a, b = st.columns(2)
            first = a.text_input("First name *")
            last = b.text_input("Last name *")
            dob = a.date_input("Date of birth", value=date(1990, 1, 1),
                               min_value=date(1920, 1, 1), max_value=date.today())
            phone = b.text_input("Phone")
            email = a.text_input("Email")
            emr = b.text_input("Existing EMR patient ID (optional)")
            if st.form_submit_button("Save patient"):
                if not first.strip() or not last.strip():
                    st.error("First name and last name are required.")
                else:
                    code = f"CV-{datetime.now():%y%m%d%H%M%S}"
                    try:
                        pid = execute_insert(
                            """INSERT INTO patients
                               (patient_code, first_name, last_name, date_of_birth,
                                phone, email, registration_date, emr_patient_id)
                               VALUES (:c, :f, :l, :dob, :ph, :em, :rd, :emr)""",
                            {"c": code, "f": first.strip(), "l": last.strip(),
                             "dob": dob, "ph": phone or None, "em": email or None,
                             "rd": date.today(), "emr": emr or None},
                        )
                        audit("created", "patient", pid, code)
                        st.success(f"Patient registered: {code}")
                        st.rerun()
                    except IntegrityError:
                        st.error("A record with this patient code already exists. Please try again.")

    search = st.text_input("Search by patient code, name, phone or EMR identifier")
    df = query_df(
        """SELECT id, patient_code, first_name, last_name, date_of_birth,
                  phone, email, registration_date, status, emr_patient_id
           FROM patients ORDER BY registration_date DESC"""
    )
    if search:
        mask = df.astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False)
        ).any(axis=1)
        df = df[mask]
    st.dataframe(df.drop(columns=["id"], errors="ignore"),
                 width="stretch", hide_index=True)

    st.subheader("Patient profile")
    options = query_df(
        "SELECT id, patient_code, first_name, last_name FROM patients ORDER BY patient_code"
    )
    if not options.empty:
        choice = st.selectbox(
            "Select patient", options.itertuples(index=False),
            format_func=lambda r: f"{r.patient_code} — {r.first_name} {r.last_name}",
        )
        pid = int(choice.id)
        profile = query_df("SELECT * FROM patients WHERE id=:id", {"id": pid})
        cycles = query_df(
            """SELECT cycle_code, cycle_type, start_date, current_stage,
                      cycle_status, lead_clinician
               FROM ivf_cycles WHERE patient_id=:id ORDER BY start_date DESC""",
            {"id": pid},
        )
        appts = query_df(
            """SELECT appointment_date, appointment_time, appointment_type,
                      assigned_to, status
               FROM appointments WHERE patient_id=:id ORDER BY appointment_date DESC""",
            {"id": pid},
        )
        x, y = st.columns(2)
        with x:
            st.markdown("**Patient details**")
            st.dataframe(profile.drop(columns=["id"], errors="ignore").T.rename(
                columns={0: "Value"}), width="stretch")
        with y:
            st.markdown("**IVF cycle history**")
            st.dataframe(cycles, width="stretch", hide_index=True)
        st.markdown("**Appointment history**")
        st.dataframe(appts, width="stretch", hide_index=True)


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
    "Patient registry": page_patients,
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

# Initial data model

- `patients`: local application patient index, with optional existing EMR identifier.
- `ivf_cycles`: supports multiple IVF cycles per patient.
- `appointments`: appointments, assignment and operational status.
- `treatment_events`: foundation for the future patient journey timeline.
- `staff_users`: reserved for authentication implementation; not yet used for login.
- `audit_events`: basic development event history, not a compliance-grade audit trail.

Medication orders, clinical observations, consent, embryology/laboratory records and pregnancy/live-birth outcomes require discovery and clinician-approved definitions before implementation.

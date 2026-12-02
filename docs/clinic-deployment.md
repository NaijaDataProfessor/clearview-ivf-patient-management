# Clinic deployment plan

## Target topology
A clinic-managed server runs the Streamlit application and PostgreSQL. Staff use browsers on the authorised clinic LAN. The PostgreSQL port must not be exposed to staff workstations or the internet; only the application host should reach it.

## Required controls before any real patient data
- Named accounts, MFA and server-enforced role permissions.
- HTTPS/TLS, host hardening, firewall allow-listing and patch management.
- Encryption at rest and in transit.
- Immutable/controlled audit records and monitoring.
- Encrypted backups, off-host copies and tested restoration.
- Privacy impact assessment, NDPA obligations, retention schedule and access policy.
- Clinical workflow validation and signed user acceptance testing.
- Approved EMR API/FHIR/HL7 integration. No direct writes to the EMR database.

The current prototype is not production-ready and should not be exposed to the internet.

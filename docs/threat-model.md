# Phase 1 threat model

**System:** public Ferrow Dynamics portal and public informational API.
**Assets:** availability of the portal, integrity of public content, PostgreSQL data, and the boundary between the application and database networks.
**Trust boundaries:** browser → Nginx, Nginx → web/API, API → database.

Phase 1 controls include a non-published database port, separate application/data Docker networks, parameterized ORM access, limited API response fields, synthetic data, and baseline proxy headers. The public employee endpoint intentionally exposes only name, role, department, and a fictional username for a legitimate public-directory use case. It does not expose email addresses, credentials, hashes, session identifiers, documents, or internal projects.

Known Phase 1 limitations are deliberately recorded rather than disguised: TLS is not enabled locally, authentication and authorization are not yet implemented, and application audit events are reserved for Phase 2. These are build-stage gaps, not labelled exercise vulnerabilities. They must be addressed before any non-lab deployment.

Future controlled scenarios must include a business cause, root cause, technical and business impact, CWE/OWASP classification, detection opportunity, remediation, and a secure-by-default feature flag.

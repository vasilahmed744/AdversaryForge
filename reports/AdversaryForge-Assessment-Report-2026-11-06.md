# AdversaryForge Assessment Report

**Report date:** 2026-11-06  |  **Job:** `job-77f9c0dc0891`  |  **Status:** completed

## Executive summary

This authorized, lab-only assessment validated 1 finding(s) (high: 1) across the Phase 6 vertical slice, with 4 detection(s) fired by the Phase 7 rule set. The headline finding is: BOLA (API-001): unauthorized document metadata returned for project-aurora-overview.pdf to a non-member user. No document content was accessed, downloaded, or exfiltrated; all checks were metadata-only against synthetic lab data.

## Scope

- **Operator:** assessment-operator
- **Targets:** ferrow-web, ferrow-api, lin01
- **Scenarios:** API-001 (enabled only inside this slice)
- **Out of scope:** dc01 (live AD not proven), ws01 (deferred), any non-lab system

## Methodology

Authorized, safe, non-destructive checks only, over the Phase 6 vertical slice: web entry, API-001 BOLA document-metadata check, LIN01 catalogue metadata, and a read-only Project Aurora prototype metadata check. Synthetic lab data only. Detections from the Phase 7 rule set were evaluated over the emitted audit events, and the Phase 8 purple-team harness validated expected vs. actual detections against a benign baseline.

## Assets

| Asset | Name | Status |
| --- | --- | --- |
| `ferrow-web` | Ferrow Dynamics corporate portal | active |
| `ferrow-api` | Ferrow Dynamics enterprise API | active |
| `lin01` | LIN01 internal engineering catalogue | active |
| `aurora-document` | Project Aurora Prototype (synthetic) | active (metadata only) |
| `dc01` | DC01 domain controller | planned — not assessed |
| `ws01` | WS01 workstation | planned — not assessed |

## Attack path

- web_entry — authorized web entry as sarah.miller (Research)
- api_bola — API-001 BOLA: Aurora overview metadata to a non-member
- lin01_catalogue — internal catalogue metadata (download_available=false)
- aurora_metadata — prototype metadata read-only (download_available=false)

## Validated findings

### BOLA (API-001): unauthorized document metadata returned for project-aurora-overview.pdf to a non-member user.

- **Severity:** high | **Step:** `api_bola` | **Asset:** `ferrow-api`
- **Validation state:** validated
- **CWE:** CWE-639: Authorization Bypass Through User-Controlled Key
- **OWASP:** OWASP API1:2023 Broken Object Level Authorization
- **MITRE ATT&CK:** T1213: Data from Information Repositories
- **Business impact:** Material business risk: unauthorized access to restricted information or a control bypass.
- **Evidence:** scenario_access_granted audit event, scenario_id=API-001, actor=sarah.miller (not a Project Aurora member), document=project-aurora-overview.pdf. Metadata only; no content returned.
- **Remediation:** Require the shared object-level authorization check on every document retrieval path.

## Observations

- **[low]** Internal engineering catalogue reachable from the authorized path; metadata only, download_available=false. — evidence: Catalogue listing: 3 projects, 1 document(s), download_available=false. No document content accessed. (validation: validated)
- **[info]** Project Aurora prototype metadata checked read-only; download_available=false. — evidence: PDF version 1.4, size 768 bytes, pages 1, download_available=false. Header bytes only; document content never read or copied. (validation: validated)
- **[info]** Authorized web entry as synthetic operator sarah.miller (Research). — evidence: authentication_succeeded audit event; no credentials recorded. (validation: validated)

## Detections fired

- **DET-API-001** — Broken Object-Level Authorization — unauthorized document metadata returned (severity high, MITRE T1213: Data from Information Repositories, event `scenario_access_granted`)
- **DET-SIEM-001** — Simulated scenario activity observed (any scenario audit event) (severity high, MITRE T1213: Data from Information Repositories, event `scenario_access_granted`)
- **DET-LIN-001** — Internal engineering catalogue accessed (LIN01) (severity medium, MITRE T1213: Data from Information Repositories, event `engineering_catalogue_access`)
- **DET-LIN-002** — Internal catalogue HTTP request completed (LIN01) (severity low, MITRE T1083: File and Directory Discovery, event `request_completed`)

## Purple-team validation (Phase 8)

- Expected detections: DET-API-001, DET-LIN-001, DET-LIN-002, DET-SIEM-001
- Fired: DET-API-001, DET-LIN-001, DET-LIN-002, DET-SIEM-001
- True positives: 4 | False positives: 0 | False negatives: 0
- Benign baseline detections: 0
- Scope enforcement passed: True
- Overall validation passed: True

## Retest

Re-run the Phase 6 slice after remediation: the API-001 finding must no longer reproduce (document request denied with an authorization_denied audit event), and the Phase 8 harness must report zero false negatives on the remaining rules.

## Limits

Lab-only, synthetic data. Live DC01 promotion / ferrow.local / WS01 join NOT proven here. Docker 10.10.20.0/24 and VMware 192.168.210.0/24 are unconnected networks. FastAPI stack tests require Docker + pytest on the operator machine. Wazuh is not installed or integrated here; Phase 7 rules are evaluated by the stdlib evaluator only.

Audit events recorded: 6.

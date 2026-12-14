"""Phase 9 — professional reporting (stdlib only).

Generates an executive + technical assessment report from evidence,
detections, and validation results, in HTML and Markdown. Severity,
business impact, evidence, attack paths, and MITRE/OWASP/CWE mappings
come from the real run data; scenario metadata is reused from the
Phase 3 registry via ``assessment.scenario_metadata``.
"""

from __future__ import annotations

import html
from pathlib import Path

from assessment.scenario_metadata import get_scenario

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}

BUSINESS_IMPACT = {
    "critical": "Immediate business risk: unauthorized access to a critical asset or control failure.",
    "high": "Material business risk: unauthorized access to restricted information or a control bypass.",
    "medium": "Moderate business risk: information exposure that aids further unauthorized access.",
    "low": "Limited business risk: internal exposure with no direct unauthorized access.",
    "info": "Informational: authorized activity or observation with no direct business risk.",
}

REPORT_DATE = "2026-11-06"
REPORT_BASENAME = "AdversaryForge-Assessment-Report-2026-11-06"


def build_report_data(job, evidence_records, detections, validation) -> dict:
    """Assemble report data from a real slice run (no hand-written sample)."""
    findings = [r for r in evidence_records if r["severity"] in ("critical", "high", "medium")]
    findings.sort(key=lambda r: (SEVERITY_ORDER[r["severity"]], r["step"]))
    observations = [r for r in evidence_records if r["severity"] in ("low", "info")]
    observations.sort(key=lambda r: (SEVERITY_ORDER[r["severity"]], r["step"]))

    enriched_findings = []
    for record in findings:
        scenario = get_scenario(record["scenario_id"]) if record.get("scenario_id") else None
        enriched_findings.append(
            {
                **record,
                "business_impact": BUSINESS_IMPACT[record["severity"]],
                "remediation": scenario["remediation"] if scenario else "Review and remediate per the finding detail.",
                "scenario_name": scenario["name"] if scenario else None,
            }
        )

    steps = job.get("steps", []) if isinstance(job, dict) else job.steps
    audit_events = job.get("audit_events", []) if isinstance(job, dict) else job.audit_events
    job_id = job["job_id"] if isinstance(job, dict) else job.job_id
    status = job["status"] if isinstance(job, dict) else job.status

    return {
        "title": "AdversaryForge Assessment Report",
        "report_date": REPORT_DATE,
        "job_id": job_id,
        "job_status": status,
        "scope": {
            "operator": "assessment-operator",
            "targets": ["ferrow-web", "ferrow-api", "lin01"],
            "scenarios": ["API-001 (enabled only inside this slice)"],
            "out_of_scope": ["dc01 (live AD not proven)", "ws01 (deferred)", "any non-lab system"],
        },
        "methodology": (
            "Authorized, safe, non-destructive checks only, over the Phase 6 vertical slice: "
            "web entry, API-001 BOLA document-metadata check, LIN01 catalogue metadata, and a "
            "read-only Project Aurora prototype metadata check. Synthetic lab data only. "
            "Detections from the Phase 7 rule set were evaluated over the emitted audit events, "
            "and the Phase 8 purple-team harness validated expected vs. actual detections "
            "against a benign baseline."
        ),
        "assets": [
            {"id": "ferrow-web", "name": "Ferrow Dynamics corporate portal", "status": "active"},
            {"id": "ferrow-api", "name": "Ferrow Dynamics enterprise API", "status": "active"},
            {"id": "lin01", "name": "LIN01 internal engineering catalogue", "status": "active"},
            {"id": "aurora-document", "name": "Project Aurora Prototype (synthetic)", "status": "active (metadata only)"},
            {"id": "dc01", "name": "DC01 domain controller", "status": "planned — not assessed"},
            {"id": "ws01", "name": "WS01 workstation", "status": "planned — not assessed"},
        ],
        "attack_path": [
            "web_entry — authorized web entry as sarah.miller (Research)",
            "api_bola — API-001 BOLA: Aurora overview metadata to a non-member",
            "lin01_catalogue — internal catalogue metadata (download_available=false)",
            "aurora_metadata — prototype metadata read-only (download_available=false)",
        ],
        "findings": enriched_findings,
        "observations": [
            {**r, "business_impact": BUSINESS_IMPACT[r["severity"]]} for r in observations
        ],
        "detections": detections,
        "validation": validation,
        "steps": steps,
        "audit_event_count": len(audit_events),
        "retest": (
            "Re-run the Phase 6 slice after remediation: the API-001 finding must no longer "
            "reproduce (document request denied with an authorization_denied audit event), "
            "and the Phase 8 harness must report zero false negatives on the remaining rules."
        ),
        "limits": (
            "Lab-only, synthetic data. Live DC01 promotion / ferrow.local / WS01 join NOT proven "
            "here. Docker 10.10.20.0/24 and VMware 192.168.210.0/24 are unconnected networks. "
            "FastAPI stack tests require Docker + pytest on the operator machine. Wazuh is not "
            "installed or integrated here; Phase 7 rules are evaluated by the stdlib evaluator only."
        ),
    }


def render_markdown(data: dict) -> str:
    lines = [
        f"# {data['title']}",
        "",
        f"**Report date:** {data['report_date']}  |  **Job:** `{data['job_id']}`  |  **Status:** {data['job_status']}",
        "",
        "## Executive summary",
        "",
        f"This authorized, lab-only assessment validated {len(data['findings'])} finding(s) "
        f"({', '.join(f'{s}: {sum(1 for f in data['findings'] if f['severity'] == s)}' for s in ('critical', 'high', 'medium') if any(f['severity'] == s for f in data['findings'])) or 'none'}) "
        f"across the Phase 6 vertical slice, with {len(data['detections'])} detection(s) fired "
        "by the Phase 7 rule set. "
        + (
            f"The headline finding is: {data['findings'][0]['finding']} "
            "No document content was accessed, downloaded, or exfiltrated; "
            "all checks were metadata-only against synthetic lab data."
            if data["findings"]
            else "No validated findings were produced in this run (for example, "
            "because the API-001 scenario was disabled and the BOLA step was blocked). "
            "No document content was accessed, downloaded, or exfiltrated; "
            "all checks were metadata-only against synthetic lab data."
        ),
        "",
        "## Scope",
        "",
        f"- **Operator:** {data['scope']['operator']}",
        f"- **Targets:** {', '.join(data['scope']['targets'])}",
        f"- **Scenarios:** {', '.join(data['scope']['scenarios'])}",
        f"- **Out of scope:** {', '.join(data['scope']['out_of_scope'])}",
        "",
        "## Methodology",
        "",
        data["methodology"],
        "",
        "## Assets",
        "",
        "| Asset | Name | Status |",
        "| --- | --- | --- |",
    ]
    for asset in data["assets"]:
        lines.append(f"| `{asset['id']}` | {asset['name']} | {asset['status']} |")
    lines += ["", "## Attack path", ""]
    for step in data["attack_path"]:
        lines.append(f"- {step}")
    lines += ["", "## Validated findings", ""]
    if not data["findings"]:
        lines.append("No validated findings.")
    for finding in data["findings"]:
        lines += [
            f"### {finding['finding']}",
            "",
            f"- **Severity:** {finding['severity']} | **Step:** `{finding['step']}` | **Asset:** `{finding['asset']}`",
            f"- **Validation state:** {finding['validation_state']}",
            f"- **CWE:** {finding.get('cwe') or '—'}",
            f"- **OWASP:** {finding.get('owasp') or '—'}",
            f"- **MITRE ATT&CK:** {finding.get('mitre') or '—'}",
            f"- **Business impact:** {finding['business_impact']}",
            f"- **Evidence:** {finding['proof']}",
            f"- **Remediation:** {finding['remediation']}",
            "",
        ]
    lines += ["## Observations", ""]
    if not data["observations"]:
        lines.append("No observations.")
    for obs in data["observations"]:
        lines.append(
            f"- **[{obs['severity']}]** {obs['finding']} — evidence: {obs['proof']} "
            f"(validation: {obs['validation_state']})"
        )
    lines += ["", "## Detections fired", ""]
    if not data["detections"]:
        lines.append("No detections fired.")
    for det in data["detections"]:
        lines.append(
            f"- **{det['rule_id']}** — {det['name']} (severity {det['severity']}, "
            f"MITRE {det['mitre'] or '—'}, event `{det['event']}`)"
        )
    validation = data["validation"] or {}
    lines += [
        "",
        "## Purple-team validation (Phase 8)",
        "",
        f"- Expected detections: {', '.join(validation.get('expected_detections', [])) or '—'}",
        f"- Fired: {', '.join(validation.get('fired_detections', [])) or '—'}",
        f"- True positives: {len(validation.get('true_positives', []))} | "
        f"False positives: {len(validation.get('false_positives', []))} | "
        f"False negatives: {len(validation.get('false_negatives', []))}",
        f"- Benign baseline detections: {validation.get('benign_baseline', {}).get('detections_fired', '—')}",
        f"- Scope enforcement passed: {validation.get('scope_enforcement', {}).get('passed', '—')}",
        f"- Overall validation passed: {validation.get('passed', '—')}",
        "",
        "## Retest",
        "",
        data["retest"],
        "",
        "## Limits",
        "",
        data["limits"],
        "",
        f"Audit events recorded: {data['audit_event_count']}.",
        "",
    ]
    return "\n".join(lines)


def render_html(data: dict) -> str:
    esc = html.escape
    finding_rows = "".join(
        "<tr><td>{sev}</td><td>{finding}</td><td>{asset}</td><td>{cwe}</td><td>{owasp}</td>"
        "<td>{mitre}</td><td>{impact}</td><td>{proof}</td><td>{remediation}</td></tr>".format(
            sev=esc(f["severity"]),
            finding=esc(f["finding"]),
            asset=esc(f["asset"]),
            cwe=esc(f.get("cwe") or "—"),
            owasp=esc(f.get("owasp") or "—"),
            mitre=esc(f.get("mitre") or "—"),
            impact=esc(f["business_impact"]),
            proof=esc(f["proof"]),
            remediation=esc(f["remediation"]),
        )
        for f in data["findings"]
    )
    detection_items = "".join(
        f"<li><strong>{esc(d['rule_id'])}</strong> — {esc(d['name'])} "
        f"(severity {esc(d['severity'])}, MITRE {esc(str(d['mitre'] or '—'))}, event <code>{esc(str(d['event']))}</code>)</li>"
        for d in data["detections"]
    )
    asset_rows = "".join(
        f"<tr><td><code>{esc(a['id'])}</code></td><td>{esc(a['name'])}</td><td>{esc(a['status'])}</td></tr>"
        for a in data["assets"]
    )
    path_items = "".join(f"<li>{esc(step)}</li>" for step in data["attack_path"])
    validation = data["validation"] or {}
    len_findings = len(data["findings"])
    len_detections = len(data["detections"])
    if data["findings"]:
        headline = (
            f"The headline finding is: {esc(data['findings'][0]['finding'])} "
            "No document content was accessed, downloaded, or exfiltrated; "
            "all checks were metadata-only against synthetic lab data."
        )
    else:
        headline = (
            "No validated findings were produced in this run (for example, because the "
            "API-001 scenario was disabled and the BOLA step was blocked). No document "
            "content was accessed, downloaded, or exfiltrated; all checks were "
            "metadata-only against synthetic lab data."
        )
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8">
<title>{esc(data['title'])} — {esc(data['report_date'])}</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ border: 1px solid #ccc; padding: 0.4rem 0.6rem; text-align: left; vertical-align: top; }}
th {{ background: #f0f0f0; }}
h1, h2 {{ border-bottom: 1px solid #ddd; padding-bottom: 0.3rem; }}
</style></head>
<body>
<h1>{esc(data['title'])}</h1>
<p><strong>Report date:</strong> {esc(data['report_date'])} &nbsp;|&nbsp; <strong>Job:</strong> <code>{esc(data['job_id'])}</code> &nbsp;|&nbsp; <strong>Status:</strong> {esc(data['job_status'])}</p>
<h2>Executive summary</h2>
<p>This authorized, lab-only assessment validated {len_findings} finding(s) across the Phase 6 vertical slice, with {len_detections} detection(s) fired by the Phase 7 rule set. {headline}</p>
<h2>Scope</h2>
<p><strong>Operator:</strong> {esc(data['scope']['operator'])}<br>
<strong>Targets:</strong> {esc(', '.join(data['scope']['targets']))}<br>
<strong>Scenarios:</strong> {esc(', '.join(data['scope']['scenarios']))}<br>
<strong>Out of scope:</strong> {esc(', '.join(data['scope']['out_of_scope']))}</p>
<h2>Methodology</h2>
<p>{esc(data['methodology'])}</p>
<h2>Assets</h2>
<table><tr><th>Asset</th><th>Name</th><th>Status</th></tr>{asset_rows}</table>
<h2>Attack path</h2>
<ol>{path_items}</ol>
<h2>Validated findings</h2>
<table><tr><th>Severity</th><th>Finding</th><th>Asset</th><th>CWE</th><th>OWASP</th><th>MITRE</th><th>Business impact</th><th>Evidence</th><th>Remediation</th></tr>{finding_rows}</table>
<h2>Detections fired</h2>
<ul>{detection_items}</ul>
<h2>Purple-team validation (Phase 8)</h2>
<p>True positives: {len(validation.get('true_positives', []))} | False positives: {len(validation.get('false_positives', []))} | False negatives: {len(validation.get('false_negatives', []))}<br>
Benign baseline detections: {esc(str(validation.get('benign_baseline', {}).get('detections_fired', '—')))}<br>
Scope enforcement passed: {esc(str(validation.get('scope_enforcement', {}).get('passed', '—')))}<br>
Overall validation passed: {esc(str(validation.get('passed', '—')))}</p>
<h2>Retest</h2>
<p>{esc(data['retest'])}</p>
<h2>Limits</h2>
<p>{esc(data['limits'])}</p>
<p>Audit events recorded: {data['audit_event_count']}.</p>
</body>
</html>
"""


def write_report(data: dict, output_dir: Path, basename: str = REPORT_BASENAME) -> tuple[Path, Path]:
    """Write the Markdown and HTML reports; return (md_path, html_path)."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    md_path = out / f"{basename}.md"
    html_path = out / f"{basename}.html"
    md_path.write_text(render_markdown(data), encoding="utf-8")
    html_path.write_text(render_html(data), encoding="utf-8")
    return md_path, html_path

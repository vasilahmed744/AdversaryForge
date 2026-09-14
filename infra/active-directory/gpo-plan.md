# Group Policy baseline plan

This is a Phase 5 policy design and verification checklist. It is not a claim that GPOs have been imported or linked automatically. Apply and validate each policy in the dedicated lab through Group Policy Management before relying on it.

## Domain baseline

- Enforce a documented password/passphrase and account-lockout policy appropriate to the isolated lab; do not weaken Kerberos clock-skew controls to compensate for VM time drift.
- Enable Advanced Audit Policy for account logon, logon/logoff, account management, directory-service changes, policy changes, privilege use, system integrity, and Kerberos service-ticket operations.
- Review privileged-group changes and Domain Admin membership regularly. Normal users and IT support accounts are not Domain Admins.
- Configure DC01 as the domain time authority. Domain members synchronize through the domain hierarchy; verify host/VM time settings do not fight Windows Time.

## Workstation baseline (WS01)

- Enable Microsoft Defender Antivirus and cloud-delivered protection where the disconnected lab policy permits it.
- Enable Windows Defender Firewall for all profiles; permit only documented internal domain-management traffic.
- Enable process creation auditing with command-line capture (Security Event ID 4688) after assessing data-minimization needs.
- Enable PowerShell module logging (4103) and script-block logging (4104). Use transcription only with protected retention and a review of potential sensitive-data capture.
- Configure Security, PowerShell Operational, Defender, and Firewall log retention/sizing for the expected lab activity.
- Use Windows LAPS for unique local administrator passwords where the lab version supports it. Phase 5 documents this as planned; it does not claim a LAPS deployment.
- Restrict removable-media behaviour according to the lab test plan and keep local administrator membership minimal.

## Server baseline (DC01 and future servers)

- Enable applicable AD DS/DNS audit logs and Windows Defender Firewall.
- Limit remote administration to an internal management path; never publish RDP, WinRM, LDAP, SMB, RPC, or Kerberos through DMZ01.
- Disable or remove unused roles/features; run services using least-privilege identities.
- Audit service installation (System Event ID 7045), scheduled-task creation/changes (4698/4702), and security-group changes (4728/4732/4756 as applicable).

## Change control

Export, review, test, link, and verify GPOs separately. A later detection phase should collect the resulting event channels into SIEM01; Phase 5 creates neither SIEM01 nor alert rules.

# Attack paths

Phase 4 establishes the secure infrastructure prerequisites for the planned Web → Linux → Internal path, but does not implement a foothold, Linux privilege escalation, arbitrary internal routing, Active Directory, or a successful compromise.

```text
Authorized assessment host
        ↓
DMZ01 public portal and API
        ↓
restricted application connector only
        ↓
LIN01 engineering catalogue and protected synthetic asset
```

The only implemented DMZ-to-internal flow is API-container access to LIN01 TCP `8081` for health and metadata. LIN01 has no public route, host port, artifact-download API, or enabled Linux weakness. `Project_Aurora_Prototype.pdf` exists only as a synthetic protected asset to support future authorized validation. Phase 5 additionally designs `ferrow.local` and `GG-Engineering-Aurora`, but does not deploy AD, connect it to the application, or enable a directory attack path.

Before a future path is implemented it must be reviewed against the rules of engagement and documented with a secure default feature flag, validation of the intended isolated lab target, logging requirements, MITRE mapping where applicable, remediation, and a non-destructive business objective.

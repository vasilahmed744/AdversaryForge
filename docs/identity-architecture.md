# Identity architecture

Ferrow Dynamics keeps its current application identity store separate from the Phase 5 AD foundation. This avoids prematurely coupling a secure local employee portal to a directory service before SSO/LDAP design, availability, certificate, and audit requirements are approved.

```mermaid
flowchart LR
    APP[Phase 2 application users<br/>local sessions and RBAC] -. future approved SSO design .-> AD[ferrow.local<br/>DC01 / DNS]
    AD --> WS[WS01 domain member]
    AD --> G[Department and Project Aurora groups]
    G -. future access decision .-> A[Project Aurora asset]
```

The mapping input in `infra/active-directory/users.csv` preserves a shared username, display name, department, title, and `@ferrow.local` address. It contains no password, hash, token, or credential field. A future SSO integration must preserve server-side authorization and audit evidence rather than treating directory membership supplied by a browser as authoritative.

Administrative identities are tiered separately from normal employee identities. Ordinary `it_admin` application roles and `GG-IT-Support` membership do not imply Domain Admin rights. Windows LAPS is the preferred local-administrator approach when the dedicated Windows lab supports it.

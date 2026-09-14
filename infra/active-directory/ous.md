# Organizational unit design

All normal Ferrow identities and computers are placed in managed OUs rather than the default `Users` and `Computers` containers. Each OU is protected from accidental deletion. Department OUs support scoped policy/application and delegated lifecycle administration without conferring directory-wide privilege.

```text
ferrow.local
├── Users
│   ├── Engineering
│   ├── Research
│   ├── IT
│   ├── Finance
│   ├── HR
│   ├── Operations
│   └── Management
├── Groups
├── Service Accounts
├── Workstations
├── Servers
└── Disabled Accounts
```

The provisioning scripts create the OUs below the domain root. The `FERROW` label is the NetBIOS identity and organisational naming convention; no unnecessary additional top-level OU is created. DC01 remains in the Domain Controllers OU required by AD DS. WS01 belongs in `Workstations`; LIN01 is documented as a Linux integration identity, not a joined Windows computer object in Phase 5.

Disabled accounts are retained for controlled offboarding and audit review; the provisioning scripts do not delete AD objects automatically.

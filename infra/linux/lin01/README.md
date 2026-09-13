# LIN01

LIN01 is the intended Ubuntu Server 22.04/24.04 internal engineering host at `10.10.20.30` on `AF-INTERNAL`. Phase 4 supplies a container representation (`af-lin01`) for repeatable integration checks and a guarded host-baseline scaffold in this directory.

The container model runs the internal engineering catalogue as the non-root `ferrowapp` identity, has no host-published port, and carries only a synthetic Project Aurora training artifact. The service exposes health and catalogue metadata on TCP `8081` to its permitted internal caller; it has no download endpoint.

For a VM deployment, set the hostname to `LIN01`, provision Ubuntu, and run `setup.sh` locally as root with `AF_LAB_TARGET=LIN01`. The script refuses other hostnames and does not contact remote systems. Review the scripts before use; they create local identities and filesystem paths only.

```bash
sudo AF_LAB_TARGET=LIN01 ./setup.sh
```

No Linux privilege-escalation weakness is enabled or implemented in Phase 4. Future `LINUX-001` through `LINUX-004` scenarios must use the Phase 3 explicit-toggle and restoration model.

# Homelab

K3s media stack on `node-main`, with deployable configuration under
`infrastructure/node-main`.

Argo CD reconciles media, Immich, monitoring and Sealed Secrets from public GitHub `main`.
Namespaces, the NAS PVs, Argo itself and its ApplicationSet are manually managed.
Git stores configuration; application data, NAS media and sealing keys require
separate recovery sources. Keep credentials and private keys outside Git.

- [Node and storage facts](infrastructure/node-main/system.md)
- [Network facts](infrastructure/network/system.md)
- [Secondary node](infrastructure/node-secondary/system.md)
- [Infrastructure recovery](setup.MD)
- [Argo CD bootstrap, operations and recovery](infrastructure/node-main/ns-argo/SETUP.md)
- [Monitoring operations](infrastructure/node-main/ns-monitoring/README.md)
- [Immich operations and recovery](infrastructure/node-main/ns-immich/README.md)
  · [Full import](infrastructure/node-main/ns-immich/README.md#full-import-and-second-account)
  · [Reviewed updates](infrastructure/node-main/ns-immich/UPDATE.md)
- [Next steps](plans/TODO.md)

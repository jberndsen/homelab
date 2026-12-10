# Node and storage facts

## Host and network

- `node-main` is the Proxmox host on VLAN `30` at `192.168.30.5`.
  Inspect the installed version and recovery compatibility before a rebuild;
  a historical version in an investigation is not an installation pin.
- The owner confirmed on 2026-10-12 that the physical host has 32 GB RAM,
  with 16 GB allocated to Ubuntu/K3s VM `103` and 4 GB to HAOS VM `102`.
- `vmbr0` bridges `nic0` and uses gateway `192.168.30.1`. Its tagged VLAN `1`
  interface `vmbr0.1` has `192.168.1.39/24` and a direct route to the UPS at
  `192.168.1.34`; both interfaces are in `/etc/network/interfaces`.
- Ubuntu Server VM `103` (`vm-ubuntu-k3s`) is `192.168.30.103`, runs K3s
  `v1.36.2+k3s1` and is accessible over SSH. It has 8 vCPUs and approximately
  16 GiB RAM. Its only virtual NIC is attached to `vmbr0`.
- The guest's default route and route to the NAS (`192.168.1.32`) use `ens18`
  via `192.168.30.1`, not host interface `vmbr0.1`.
- The VM has `nfs-common` installed and no `/dev/dri/renderD*` device;
  hardware transcoding is unavailable.
- K3s uses the configuration in
  [secrets-encryption/k3s-server-config.yaml](secrets-encryption/k3s-server-config.yaml).

## UPS

- Proxmox is the only physical UPS shutdown target; let it manage shutdown of
  HAOS VM `102` and Ubuntu/K3s VM `103`. Validate guest shutdown behavior before
  relying on unattended outage recovery.
- The NUT password is in the owner's password manager. Preserve the existing
  TLS policy (without UPS certificate verification) during package maintenance;
  changes to certificate trust are separate work. See
  [infrastructure recovery](../../setup.MD#ups-shutdown-on-proxmox) for configuration
  and connection checks rather than treating this record as a runtime snapshot.
- Use official Debian NUT packages with the CAL-clearing fix and keep them in
  the normal reviewed APT update process, without a package hold. Follow
  [NUT operations](nut/README.md) for the narrowly scoped proposed-updates
  source, clean installation and retirement of that source after stable promotion.
  The earlier custom-package fallback is unnecessary for this fix.
- The owner declined simulated UPS failure testing. Preserve genuine
  low-battery/FSD protection and the Proxmox guest shutdown sequence; physical
  outage tests require an agreed maintenance window and backup readiness.
  Communication-loss cause and automatic physical restart remain unverified.
  See [incident evidence and follow-ups](../../plans/nut-incidents.md).

## External services and access

- On 2026-12-10, the owner confirmed Jellyfin may restart at any time with advance notice.

- On 2026-12-04, the owner confirmed media playback is normally one stream;
  size coexistence with Immich for two simultaneous large-file 4K HDR streams
  without transcoding. Preserve playback priority. Verify actual client playback
  mode during coexistence tests rather than assuming every session direct-plays.

- Source files and the configured `kubectl` client live on the dev laptop,
  outside the K3s VM. Plaintext credentials and private keys stay outside Git.
- The hosted Renovate GitHub app is enabled. Its repository settings are in
  [renovate.json](../../renovate.json); image updates remain manually reviewed.
- The Argo `admin` password is in the owner's password manager.
- Consult [Argo operations](ns-argo/SETUP.md) for bootstrap ownership,
  reconciliation and credential lifecycle, and
  [monitoring operations](ns-monitoring/README.md) for monitoring access.

## Recovery sources

- On 2026-12-06, the owner approved planning a separate pre-Immich maintenance
  task to grow the K3s VM root filesystem by 32 GiB using existing free LVM
  space, after backup verification. The owner separately authorized execution on December 10. See the
  [maintenance evidence](../../plans/immich-root-growth.md).
  See the [prerequisite and execution boundary](../../plans/immich.md#local-filesystem-prerequisite-before-step-5);
  dated layout/capacity observations belong in the step evidence, not this record.

- For the planned Immich deployment, the owner confirmed on 2026-11-06 that
  UNAS Pro has a new empty Shared Drive named `photos`, intended for photo
  storage. On 2026-12-10 the owner confirmed that photos has no share quota
  and shares Storage Pool 1 with media, proxmox and backups. See the verified
  client path and permissions in
  [storage preparation](../../plans/immich-step-4.md). The owner wants easy
  growth and is willing to add NAS drives
  when physical capacity requires it. See the
  [Immich implementation handoff](../../plans/immich.md) for agreed scope and
  setup verification steps.
- On 2026-11-06, the owner confirmed Collaborative Mode (All Squash) as the
  existing NAS NFS convention and chose the same for `photos`, retaining
  UniFi/SMB browsing. The owner confirmed on 2026-12-10 that the photos NFS client should be
  the K3s VM alone. The extra client at `192.168.30.101` was a retired VM.

- Application data recovery uses Proxmox backups of VM `103` with every
  application PVC disk included. External NAS media requires its own backup.
- The owner confirmed on 2026-10-21 that the entire VM is backed up nightly,
  intending roughly one week of recovery points. Check actual retained archives
  before recovery; these backups have not been restore-tested.
- The [2026-10-21 read-only backup review](../../plans/proxmox-backup-review-2026-10-21.md)
  records observed backup coverage, EFI warning explanations and recovery
  follow-ups. It is an inspection report, not proof of successful recovery.
  Independent protection against NAS loss and a Proxmox host recovery backup
  remain unconfirmed; do not infer either from nightly VM backup success.
- Encrypted sealing-key backups and their recovery `README.md` live at
  `smb://192.168.1.32/backups/NUC/kubernetes`, mounted on the dev laptop at
  `/Volumes/backups/NUC/kubernetes`.
- The backup passphrase is in the owner's password manager under
  `Homelab Sealed Secrets key backup`. Keep all keys required by existing
  ciphertext; verify backup coverage before sealing with a renewed key.
- Before recovery, confirm backup freshness, disk/key coverage, restore method
  and independent copies for host or NAS loss. Git contains configuration,
  not application data. Fresh-cluster data restoration requires an explicit,
  validated storage mapping and restore procedure.
- Follow [Argo operations](ns-argo/SETUP.md) for bootstrap, ordinary or guarded
  VM restore, key handling and application checks.

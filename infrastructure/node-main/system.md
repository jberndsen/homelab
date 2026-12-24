# Node and storage facts

## Host and network

- `node-main` is the Proxmox host on VLAN `30` at `192.168.30.5`.
  Inspect the installed version and recovery compatibility before a rebuild;
  a historical version in an investigation is not an installation pin.
- The host has 32 GB RAM. Ubuntu/K3s VM `103` has 16 GB and 8 vCPUs.
  Home Assistant OS VM `102` has 4 GB.
- `vmbr0` bridges `nic0` and uses gateway `192.168.30.1`. Its tagged VLAN `1`
  interface `vmbr0.1` has `192.168.1.39/24` and a direct route to the UPS at
  `192.168.1.34`; both interfaces are in `/etc/network/interfaces`.
- Ubuntu Server VM `103` (`vm-ubuntu-k3s`) accepts SSH on `192.168.30.103`.
  Its only virtual NIC is attached to `vmbr0`. The 200 GiB boot disk
  uses LVM with ext4 root on `/dev/ubuntu-vg/ubuntu-lv`.
- The guest's default route and route to the NAS (`192.168.1.32`) use `ens18`
  via `192.168.30.1`, not host interface `vmbr0.1`.
- The VM has `nfs-common` installed and no `/dev/dri/renderD*` device;
  hardware transcoding is unavailable.

## UPS

- Proxmox is the only physical UPS shutdown target and manages both guests.
  The owner declined simulated failures. Physical outage tests require an
  agreed maintenance window and verified recovery readiness.
- The owner wants official Debian NUT packages with the CAL fix under
  normal APT updates, without a package hold. NUT uses TLS without UPS certificate
  verification. Preserve that policy during package maintenance.

## External services and access

- Jellyfin may restart at any time with advance notice. Playback takes
  priority over indexing. Typical use is one stream. Size for two simultaneous
  large-file 4K HDR streams without transcoding.
- The configured `kubectl` client and checkout are on the development laptop.
- The hosted Renovate GitHub app is enabled.
- The Argo `admin` password is in the owner's password manager.

## NAS storage

- UNAS Pro Shared Drive `photos` shares Storage Pool 1 with media, proxmox
  and backups. It has no share quota. The owner is willing to add drives.
- UniFi Drive permits only the K3s VM to mount photos over NFS. The share
  uses NFSv3, synchronous writes, read/write access and Collaborative Mode
  (All Squash). The owner also browses photos through UniFi and SMB.

## Recovery sources

- Nightly Proxmox backups of VM `103` are intended to cover all local
  application disks with about a week of history. Restore is untested.
  Independent NAS protection and a Proxmox host recovery backup are unconfirmed.
- Encrypted sealing-key backups and their recovery `README.md` live at
  `smb://192.168.1.32/backups/NUC/kubernetes`, mounted on the dev laptop at
  `/Volumes/backups/NUC/kubernetes`.
- The backup passphrase is in the owner's password manager under
  `Homelab Sealed Secrets key backup`.

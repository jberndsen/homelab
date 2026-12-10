# VM 103 root filesystem growth — 2026-12-10

The owner separately authorized a 32 GiB increase. Before the change, the
authenticated Proxmox root session could access active NAS storage `unas-pro`.
The December 10 VM 103 backup log recorded completion at 02:09:37 and inclusion
of the 200 GiB scsi0 boot disk and 4 MiB EFI disk. The 58 GiB archive was
present. Its embedded configuration, read with `pvesm extractconfig`, matched
both live disk identifiers. Recovery access was verified. Restore is untested.

The guest's only LVM PV was /dev/sda3 in ubuntu-vg. Its only LV,
`/dev/ubuntu-vg/ubuntu-lv`, backed the read-write ext4 root mount. After
checking the initial device size, an online `lvextend --resizefs` to an
absolute 140093947904 bytes grew the LV and ext4 by 32 GiB.

| Measurement | Before | After |
| --- | ---: | ---: |
| Root LV, GiB | 98.47 | 130.47 |
| VG free, GiB | 98.47 | 66.47 |
| Root filesystem size reported by df, GiB | 96.37 | 127.87 |
| Root available, GiB | 47.22 | 77.44 |
| ext4 recorded errors | 0 | 0 |

K3s remained active, the node was Ready and all three Argo applications were
Synced and Healthy. All ten configured HTTP ingress hosts responded with
success, a redirect or Transmission's authentication challenge. No reboot,
workload rollout or Proxmox virtual disk change was required.

The 20 GiB Immich allowance leaves 57.44 GiB currently available against a
15 GiB floor. A 30-day Prometheus query over retained root availability samples
returned a pre-growth low of 46.54 GiB. Using the more conservative 21.23 GiB
low captured in [step 1](immich-step-1.md), the measured 30.22 GiB gain in
available space leaves an estimated 31.45 GiB after that same allowance.
Recheck live headroom when preparing deployment.

# Step 4 — Photos NFS preparation and validation

Completed 2026-12-10. Work on main resumed from
`9bc4551`. The K3s node was Ready. All eleven PVs were Bound, including the
existing media NFS volume. There was no Immich namespace or photos PV.

`showmount -e 192.168.1.32` on the development laptop listed a photos export
with clients `192.168.30.103` (K3s) and `192.168.30.101`. The NAS advertised
an internal path ending in `/.unifi-drive/photos/.data`. The owner identified
`.101` as a retired VM and confirmed it no longer needs access.

## UniFi and Kubernetes validation

The owner's UniFi screenshot showed NFSv3 enabled and synchronous writes for
K3s, with Read-Write and Collaborative Mode on photos. Its separate command
example selector was on v4. The owner estimated about 4 TB free across the NAS.
The owner confirmed photos has no quota and shares Storage Pool 1 with media,
proxmox and backups. Check the Shared Drive setting and pool headroom
in UniFi Drive before import or growth. NFS can report pool capacity even when
a share quota is enforced. See the [UniFi NFS guide](https://help.ui.com/hc/en-us/articles/26277250895895-Accessing-Your-UniFi-Drive-from-Linux-Desktop-Using-NFS).

Rendered the cluster bootstrap and server-dry-ran and applied only the new
namespace and PV. The static 1 TiB declaration allows room above the owner's
roughly 200 GB initial estimate. Kubernetes neither reserves NAS space nor
enforces this value as a quota. If storage needs grow, check the share quota
and physical pool space first, then review the static PV and claim sizing
together, preserving the existing NAS files and binding.

A temporary PVC named `photos-step4-check` in `immich` explicitly selected
`immich-photos-pv`. A temporary shell Pod mounted it at `/data` as UID/GID
0:0, the planned default server identity. The mount table showed
`192.168.1.32:/var/nfs/shared/photos`, read/write, NFSv3 over TCP.
Create, append, rename, read and disposable file deletion succeeded. Deleted
the first Pod and created a replacement. Its UID differed, and it read the
expected marker from the remounted claim. NAS file ownership appeared as
977:988 with mode 0644. Both test Pods have been removed. No media resources
or applications were changed.

## Final checks

The owner browsed the marker and confirmed its second line. A cleanup Pod
verified the contents, removed only the test file and its empty directory, and
confirmed the directory was gone. After deleting that Pod and the temporary
claim, verified the PV reached Released. A JSON Patch tested the deleted claim
UID before removing its claimRef. The PV then reached Available with no
claimRef. No Pods or PVCs remained in the Immich namespace.

A fresh `showmount -e 192.168.1.32` listed only `192.168.30.103` for photos
after the owner removed the retired client. This completes step 4.
The next numbered step is deployment preparation on a non-deploying branch,
after the separate 32 GiB root filesystem prerequisite.

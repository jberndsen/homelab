# Step 4 — Photos NFS preparation and validation

Waiting on UniFi Drive settings, 2026-12-10. Work on main resumed from
`9bc4551`. The K3s node was Ready. All eleven PVs were Bound, including the
existing media NFS volume. There was no Immich namespace or photos PV.

`showmount -e 192.168.1.32` on the development laptop listed a photos export
with clients `192.168.30.103` (K3s) and `192.168.30.101`. The NAS advertised
an internal path ending in `/.unifi-drive/photos/.data`. The supported client
mount path, negotiated protocol, write permissions, squash mode, share quota
and available capacity still require verification. The role of the second
client is unknown.

Resume by checking the existing photos Shared Drive with the owner. Confirm
Collaborative Mode, K3s read/write access, the intended client list, share
quota and available space. Verify the supported mount path from K3s. Use the
[UniFi NFS guide](https://help.ui.com/hc/en-us/articles/26277250895895-Accessing-Your-UniFi-Drive-from-Linux-Desktop-Using-NFS)
for the client path convention and use UniFi Drive to check the quota.
Preserve the second client's access until its purpose is confirmed.

Continue with the namespace and dedicated Retain PV, temporary PVC and Pod,
file operations, replacement/remount, owner browsing check and test cleanup
specified in [step 4](immich.md#step-4--prepare-and-validate-the-photos-nfs-storage).
This inspection made no NAS or cluster changes and created no test artifacts.

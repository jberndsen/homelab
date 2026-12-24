# Infrastructure recovery

Run Kubernetes commands from this repository's root with the laptop's configured
`kubectl`; start with `kubectl get nodes -o wide`. Read [node facts](infrastructure/node-main/system.md)
and [network facts](infrastructure/network/system.md) before recovery.

1. Restore the UniFi network, VPN routing, firewall access and local DNS from the network record.
2. Make the NAS media share available using [the storage manifest](infrastructure/node-main/cluster/nfs-storage/media-nfs-persistentvolume.yaml). Restore lost media from a separate NAS backup; VM backups do not contain it. Confirm the NAS backup source and restoration procedure before recovery.
   For the Immich photos volume, verify the dedicated Shared Drive and K3s client settings against the [UNAS settings](infrastructure/node-main/system.md#nas-storage) before binding a claim.
   Verify the [photos PV](infrastructure/node-main/cluster/nfs-storage/immich-photos-persistentvolume.yaml) and [matching database and NAS recovery point](infrastructure/node-main/ns-immich/README.md#recovery-untested) before starting Immich. A VM restore alone cannot recover photos. Keep clients blocked until the [Immich checks](infrastructure/node-main/ns-immich/README.md#update-smoke-checks) pass using controlled test access.
3. Install a supported Proxmox version compatible with the selected recovery archives on `node-main` if the host was lost, using the recorded network settings. Verify recovery requirements rather than treating an old inspection's version as a pin. Keep recovery backups outside the host as well.
4. Choose the recovery path **before starting the VM**. An [ordinary full-VM restore](infrastructure/node-main/ns-argo/SETUP.md#ordinary-vm-restore) may resume Argo immediately against newer Git. For a pause before reconciliation, use a backup prepared by the [guarded procedure](infrastructure/node-main/ns-argo/SETUP.md#guarded-proxmox-backup-and-restore); loss of Git/network access is not a reliable pause. Restore VM 103 with its application-data disks. Select a successful backup, verify availability and freshness, and validate its restore procedure.
5. If creating a new VM instead, use the recorded network/SSH settings, install `nfs-common` and a K3s version compatible with the recovery point (last verified `v1.36.2+k3s1`) using [the K3s configuration](infrastructure/node-main/secrets-encryption/k3s-server-config.yaml). Clone this repository on the laptop and configure its `kubectl` access. Apply the [kubelet image cleanup policy](#k3s-image-cleanup-on-vm-103). Confirm the intended data/storage restoration with the owner; a fresh cluster does not recover databases from Git.
6. For a fresh cluster, follow [Fresh cluster](infrastructure/node-main/ns-argo/SETUP.md#fresh-cluster): manually apply `cluster/`, bootstrap Argo, then apply the **disabled copy** of the ApplicationSet. The tracked template enables automation and must wait until recovery checks pass. Retain all keys needed for existing ciphertext. Restore verified sealing keys using `/Volumes/backups/NUC/kubernetes/README.md`; sync only Sealed Secrets, restarting its controller if keys were imported after startup. Restore application data before starting media. Sync media's two SealedSecrets first and verify decryption, then review storage and manually sync workload groups. Tracked files render without ignored plaintext Secrets.
7. For existing-cluster adoption, follow the [Secret ownership and workload adoption checks](infrastructure/node-main/ns-argo/SETUP.md#sealed-secrets). Stop on unexpected storage differences; never delete/recreate storage or use force/replace. If application backups are unavailable, obtain an explicit owner decision before initializing empty data and configuring apps again.
8. Run the [read-only recovery and smoke checks](infrastructure/node-main/ns-argo/SETUP.md#recovery-checks), including app access, bindings, Homepage widgets and Jellyfin playback from NAS. Check VPN routing against the network record. The [infrastructure test manifests](infrastructure/node-main/tests) include NAS writes and are not read-only checks. Enable automation only after the recovered cluster's keys, data, storage and smoke checks pass and resuming is approved.
9. Verify continuing Proxmox backups with application PVC disk coverage, separate NAS-media and repository backups, and independent encrypted key recovery with its password-manager passphrase. Git configuration, VM application data, NAS media and sealing keys each need their own recovery source; backups on a lost host/NAS cannot recover that device.

## K3s image cleanup on VM 103

On a fresh VM, [install the kubelet policy](infrastructure/node-main/k3s/10-image-gc.yaml)
after K3s installation and before Argo bootstrap. On a restored VM, check the
effective setting first and respect the recovery pause before restarting K3s.
This host file is outside Argo. K3s v1.32+ supports
[kubelet drop-ins](https://docs.k3s.io/installation/configuration#kubelet-configuration-files).
The YAML must have a `.conf` extension on the VM. Leave `00-k3s-defaults.conf` intact.

Run from the laptop at the repository root. Review any existing custom drop-in
before replacing it. The single-node API briefly goes offline during restart.

```sh
kubectl get nodes -o wide
source_file=infrastructure/node-main/k3s/10-image-gc.yaml
target=/var/lib/rancher/k3s/agent/etc/kubelet.conf.d/10-image-gc.conf
vm=jeroen@192.168.30.103
payload=$(base64 < "$source_file" | tr -d '\n')
digest=$(shasum -a 256 "$source_file" | cut -d ' ' -f1)
ssh -t "$vm" "sudo -v && echo '$payload' | base64 -d | sudo install -m 0600 /dev/stdin '$target' &&
  echo '$digest  $target' | sudo sha256sum -c - && sudo systemctl restart k3s"
kubectl wait --for=condition=Ready node/vm-ubuntu-k3s --timeout=120s
kubectl get --raw /api/v1/nodes/vm-ubuntu-k3s/proxy/configz |
  jq '.kubeletconfig.imageMaximumGCAge'
kubectl get pods -A
```

Expect `720h0m0s` (30 days). The kubelet tracks unused images from its
last restart, so frequent restarts can postpone [age-based cleanup](https://kubernetes.io/docs/concepts/architecture/garbage-collection/#garbage-collection-of-unused-containers-and-images).
Disk-pressure cleanup still applies. Rollbacks may require registry access.
The initial cache cleanup is unnecessary on a new VM. Keep Ubuntu's
`fstrim.timer` enabled so discarded blocks can be released before later backups.
To roll back, restore the previous drop-in or rename the new file to end in
`.disabled` on the VM, restart K3s and repeat the checks.

## UPS shutdown on Proxmox

1. Connect the UniFi UPS 2U management port and Proxmox to the same
   UPS-powered switch. Keep the UPS on Default VLAN `1` at `192.168.1.34`.
   Set the Proxmox switch port to native Servers VLAN `30` with tagged VLAN
   `1` allowed. Enable the UPS NUT server with ID `ups`, TCP port `3493`, and
   username `ups`; store its password in the password manager.
2. Keep Proxmox `vmbr0` on `192.168.30.5/24`, bridged to `nic0`, with gateway
   `192.168.30.1`. Add this stanza to `/etc/network/interfaces` for direct
   UPS access, without another gateway:

   ```text
   auto vmbr0.1
   iface vmbr0.1 inet static
           address 192.168.1.39/24
   ```

   Run `ifup vmbr0.1` to activate it without restarting the existing bridge.

3. Install a fixed official `nut-client` using the
   [NUT package and maintenance procedure](infrastructure/node-main/nut/README.md).
   The original trixie `2.8.1-5` package has a stale-calibration defect;
   do not treat a successful install of that version as a completed recovery.
   Set `MODE=netclient` in
   `/etc/nut/nut.conf`. In `/etc/nut/upsmon.conf`, keep `MINSUPPLIES 1` and
   `SHUTDOWNCMD "/sbin/shutdown -h +0"`, and set:

   ```text
   MONITOR ups@192.168.1.34:3493 1 ups <password-from-password-manager> secondary
   FORCESSL 1
   ```

   Keep `/etc/nut/upsmon.conf` readable by root and group `nut` only. Run
   `systemctl enable --now nut-monitor.service`. `secondary` monitors UPS
   status and shuts down Proxmox when NUT declares the UPS critical; Proxmox
   handles its VMs.
4. Check `ifquery --check vmbr0.1`, then confirm `ip route get 192.168.1.34`
   uses `vmbr0.1` with source `192.168.1.39` and no gateway. Check TCP `3493`
   with `nc -nvz -w 3 192.168.1.34 3493`, and inspect
   `systemctl status nut-monitor.service` and its journal for a TLS connection
   without login errors. An unauthenticated `upsc` query returns access denied.
   Enable Start at boot for VMs `102` and `103` in Proxmox Options, and confirm
   their guest agents with `qm agent 102 ping` and `qm agent 103 ping`.

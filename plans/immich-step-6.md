# Step 6 — Release and infrastructure verification

## 2026-12-22 preflight

Clean preparation tip `5c2dc16` merged main `48d1afb` as `a73054b`
on `immich/prepare-deployment`. Seven upstream image changes preserved.
Reviewed deployment against main, same-day [release evidence](immich-step-5.md#immich-v401--2026-12-22),
four pins, config, claims, ingress and monitoring. Both production renders
passed server dry-run, promtool validated the scrape config, six jobs up.
Node Ready, three existing Argo applications Synced/Healthy, no warning
events. Root available 74.7 GiB. VM 103 archive present, log confirms both
disks and completion at 02:09:48. December 10 encrypted key backup SHA-256
matched. kubeseal --validate passed. No restore performed.

Namespace active and empty of workloads and claims. Retain PV Available,
192.168.1.32:/var/nfs/shared/photos, only K3s client listed, SMB root
contained only Finder metadata. No NAS changes. Owner confirmed ready
for immediate private registration this session.

## Release

Pushed `6b98890` to main and preparation together via fast-forward. Argo
owns discovery and sync. No manual workload applies.

## Resume

Check git ls-remote origin refs/heads/main and kubectl get applications -A
first after the normal node check. If main contains the overlay, monitor
Argo and check /api/server/config for isInitialized immediately. Ensure
owner claims first admin privately at http://immich.home.arpa. If unreleased,
reconfirm owner presence before pushing. Keep all uploads off. Verify storage
label privately, effective config, images, mounts, migrations, restarts,
connectivity and metrics per [step 6](immich.md#step-6--release-immich-and-verify-infrastructure-operation).

## Initial sync

Argo discovered Immich and synced. All three claims bound as intended.
ML, Valkey and PostgreSQL became Ready with matching index digests.
GHCR returned HTTP 429 on server downloads. Let kubelet retry. While
the endpoint is unavailable the first account is still pending. If a
prolonged outage prevents attended registration, withhold ingress via
Git before leaving it unattended.

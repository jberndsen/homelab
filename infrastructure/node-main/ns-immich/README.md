# Immich operations

Use [Immich](http://immich.home.arpa) on the trusted home network.
See [owner decisions](system.md), [updates](UPDATE.md) and [Argo operations](../ns-argo/SETUP.md).
For an existing library start with [recovery](#recovery-untested).

## First installation

1. Start with `kubectl get nodes -o wide`. Verify VM root headroom, nightly
   backup coverage and sealing-key recovery. Compare the [NAS settings](../system.md#nas-storage)
   and `showmount -e 192.168.1.32` with the authorized K3s client.
   Verify the stable client path in the [photos PV](../cluster/nfs-storage/immich-photos-persistentvolume.yaml)
   with `kubectl get pv immich-photos-pv -o yaml`. UniFi can advertise a
   different internal path. Confirm the Retain policy and SMB access.
   Stop on unexpected contents or binding. Existing libraries require recovery.
2. Render and server dry-run this overlay and monitoring from repository root
   with `kubectl kustomize infrastructure/node-main/ns-immich/overlays/prod`
   and `kubectl apply --dry-run=server -k infrastructure/node-main/ns-immich/overlays/prod`,
   substituting ns-monitoring for the second overlay. Check the strict
   SealedSecret against the restored controller. Never regenerate credentials
   for an existing database as part of bootstrap.
3. For an empty installation, have the owner present before enabling sync.
   The overlay is already on main. Follow the [fresh cluster procedure](../ns-argo/SETUP.md#fresh-cluster)
   to control when Argo starts workloads.
   Claim the first admin at http://immich.home.arpa on a trusted LAN immediately.
   HTTP carries credentials and media in cleartext. Keep external access closed.
4. Verify Argo Synced/Healthy, then `kubectl -n immich get deploy,pods,pvc,svc,ingress`.
   Confirm photos maps to the NAS, postgres-data and model-cache to local-path.
   Check each deployment with `kubectl -n immich rollout status deployment/NAME`,
   inspect events, restarts and model downloads, and check
   `curl -fsS http://immich.home.arpa/api/server/ping`. Compare running image
   IDs with the pinned index digests or their linux/amd64 child digests. Keep automatic uploads off.

## Accounts and settings

Manage system settings in [immich.json](base/immich.json). V4 allows changes
to omitted fields from the database. Review effective settings privately,
including after restores. Keep account, label and library state in PostgreSQL.

Before uploads assign a unique simple label per person. Use lowercase ASCII
letters, digits, hyphens and underscores, starting with a letter (40 characters
maximum in the helper). In v4.0.1 open Administration → Users → select
the account → Edit → Storage label. Replace the generic admin label while
the library is empty and save. No migration is needed for an empty library.

For the API alternative, in a private terminal start
`kubectl -n immich port-forward --address 127.0.0.1 svc/immich-server 12283:2283`.
Confirm the forward is listening successfully. Create a temporary admin API
key with adminUser.read and adminUser.update, adding adminUser.create for
the second person only. In another private terminal from the repository root
run `python3 -B infrastructure/node-main/ns-immich/account.py owner`. Use
`member` instead only at the later second-account onboarding. All inputs are
hidden. Confirm EMPTY only after checking no assets exist. Revoke the key
and stop the forward with Ctrl-C even on failure. The helper has offline
tests only. Check behavior against the running release before bulk import.

For repeatable admin operations use the [release API](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/open-api/immich-openapi-specs.json)
through a private session. Keep inputs, responses and tokens out of logs.
Read GET /api/admin/users?withDeleted=true (adminUser.read). Match the exact
email case-insensitively. Stop on deleted, ambiguous or conflicting records
or a label in use. For an existing empty library update only storageLabel via
PATCH /api/admin/users/{id} (adminUser.update) if different. Never relabel a
populated library without reviewing file migration. For the later second
account only, if absent, POST /api/admin/users (adminUser.create) with email,
name, temporary password, storageLabel, isAdmin=false, notify=false and
shouldChangePassword=true. Re-read before any retry and verify the resulting
label and role. Leave matching accounts untouched. Test separate sign-ins and
private library isolation. Reset the admin password privately if necessary
with `kubectl -n immich exec -it deploy/immich-server -- immich-admin reset-admin-password`.

## iPhone sample and subsequent import

Use a v3 or v4 client for this v4 server. Grant local network and Photos
access, enable Background App Refresh and select only a disposable sample
album. Check selected counts and exclusions before starting backup. Include
video and edited examples. Compare appearance, capture date,
location and downloaded originals. Test phone deletion only on an uploaded
throwaway item and verify server retrieval afterward. Avoid device cleanup
and synchronized deletion actions. Stop if edits or metadata are missing.

An edited Apple portrait can retain its visible edit and resolution while differing from
the camera original. Keep Apple originals and iCloud coverage. For photos
near midnight, check the Info panel and capture offset. Thumbnail accessibility
labels can show the previous date even when the timeline and storage folder
are correct.

### Full import and second account

1. Keep originals and iCloud. Confirm Download and
   Keep Originals has finished, check free phone space and the shared NAS
   pool, then switch from the sample album to the whole library including
   videos. Review exclusions and grant full Photos access.
2. Enable automatic Wi-Fi backup, background backup and Background App
   Refresh. Keep Immich open on power and home Wi-Fi for initial catch-up.
   Reopen regularly at home because iOS controls background timing.
3. Watch remaining items and errors in Backup. Investigate stalled items,
   retry failures and check server queues. Reconcile count differences
   such as duplicates or Live Photos. Download older and recent samples,
   check edits, dates, locations and video sound, then take a new photo
   and verify it arrives. Keep both existing copies even after success.
4. After import, review the import window in [Grafana](../ns-monitoring/README.md)
   for memory, CPU throttling, disk pressure and queue progress alongside
   actual Jellyfin playback. If playback suffers, pause bulk uploads and
   request a resource review with the affected times.
5. Only after the owner confirms the import, use [account setup](#accounts-and-settings)
   for his wife with a separate non-admin login and unique label. Exchange
   credentials privately, change the temporary password and leave partner
   sharing off. Verify neither login sees the other's private samples.
   Repeat the sample checks on her phone before repeating steps 1–4.

## Storage, monitoring and backups

Browse or copy files from photos without reorganizing them. Expect
`library/<label>/2026/12/2026-12-24-143052.heic` after processing.
The global [template](base/immich.json) uses capture time in Europe/Amsterdam
and a 24-hour clock. Immich adds suffixes such as +1 for collisions.
Live Photo videos can share the paired photo’s timestamp.
Original filenames in Immich can differ from NAS names. To apply a changed
template to existing uploads, verify a fresh database dump, wait for Argo
and check the mounted template, then run Administration → Job Queues →
Storage Template Migration. Verify paths against the NAS and take another
dump. A pre-migration database references the old paths.

Check shared pool space and quotas in UniFi, including
generated files and dumps. The 1 TiB claim does not reserve NAS capacity.
Expand the pool through supported UNAS procedures before exhaustion and
recheck share limits and writes. Monitor VM root separately for database,
model and server cache growth via [Grafana](../ns-monitoring/README.md).
Check both Immich scrape jobs, readiness, CPU, throttling, memory and restarts.
Scrape success cannot establish backup freshness or upload completeness.

Valkey uses disposable storage. Replacing the Pod can lose queued jobs.
Check failed and missing jobs after restarts, retry failed items or run the
appropriate missing-only processing job from Administration. Verify sample
results before resuming uploads. ML models persist locally but can be
downloaded again. The server cache is disposable.

### Native backup and preservation

Daily database dumps target 02:00 Europe/Amsterdam with 14 retained.
Before an update pause uploads and edits, let jobs drain and use Administration
→ Job Queues → Create job → Create Database Dump. API equivalent is
POST /api/jobs with `{"name":"backup-database"}` (job.create). Verify completion
via GET /api/admin/database-backups (maintenance) and a fresh nonempty file
under photos/backups (/data/backups). Check gzip integrity privately and
record size, timestamp and corresponding file set. Manual dumps consume
retention slots. Copy the verified dump outside the rotating backups folder to a private
recovery location and compare checksums before releasing an update. Preserve
matching media while writes are paused. Dumps omit
media and share the NAS failure domain. Follow the [update runbook](UPDATE.md).
Review server and ML together with both pins. Update PostgreSQL and Valkey
individually. Never downgrade across migrations without compatible recovery.

After job completion, verify a new nonempty dump over NFS and SMB.
On the laptop with photos mounted, compare the sizes and timestamps and
check gzip integrity. Run the creation job only once.

```sh
kubectl -n immich exec deploy/immich-server -- sh -ec '
  df -T /data/backups
  for f in /data/backups/*.gz; do
    test -s "$f"
    stat -c "%s %y" "$f"
    gzip -t "$f"
  done'
stat -f '%z %Sm' /Volumes/photos/backups/*.gz
gzip -t /Volumes/photos/backups/*.gz
```

Set `source_dump` and `protected_dump` to the private paths of the new dump
and its protected copy. Verify with `cmp "$source_dump" "$protected_dump"`.
Stop on any error or missing recovery files.

## Update smoke checks

From the repository root, after the node check and Argo sync, run

```sh
kubectl get applications -A
kubectl -n immich get deploy,pods,pvc,svc,ingress
kubectl -n immich get pods -o custom-columns='IMAGE:.spec.containers[*].image,ID:.status.containerStatuses[*].imageID'
kubectl -n immich get events --field-selector type=Warning
curl -fsS http://immich.home.arpa/api/server/ping
kubectl -n immich exec deploy/immich-server -- cat /config/immich.json | diff - infrastructure/node-main/ns-immich/base/immich.json
kubectl -n immich exec deploy/valkey -- valkey-cli ping
kubectl -n immich exec deploy/immich-server -- df -T /data
kubectl -n immich exec deploy/postgres -- psql -U postgres -d immich -Atc 'show data_checksums; select extname, extversion from pg_extension;'
kubectl -n immich exec deploy/immich-server -- node -e '
  for (const url of ["http://immich-machine-learning:3003/ping", "http://immich-server:2283/api/server/ping"])
    fetch(url).then(r => console.log(url, r.status))'
```

Expect Synced/Healthy, four ready Deployments, matching pins, three bound
claims, no new warnings, pong, no config diff, PONG and the photos NFS
mount. Expect data checksums on, vector and vchord versions matching the
[database image](base/postgres-deployment.yaml) and both HTTP checks returning 200.
Test browser and phone login, [sample uploads and downloads](#iphone-sample-and-subsequent-import),
search, face processing, queues, database backup, monitoring and playback
before resuming bulk uploads. Keep the pre-update dump protected.

## Recovery (untested)

Block clients and coordinate Argo reconciliation using the guarded restore
procedure before changing storage. Preserve surviving volumes and dumps.
For VM loss follow the [ordinary or guarded VM procedure](../../../setup.MD#infrastructure-recovery) and verify
database age against NAS contents before reopening. Avoid concurrent writers.
For NAS loss recover the matching complete /data tree including hidden markers,
library, upload, profile, backups, thumbs and encoded-video. Stop if originals
are unavailable. Caches can be downloaded again. Never initialize over a
missing mount.

For database loss prepare isolated clean local PostgreSQL storage, matching
extensions, credentials and application pins. Restore the corresponding NAS
tree at the same paths first. On fresh onboarding choose Restore from backup,
check folder integrity, select the matching dump and follow the
[release procedure](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/docs/docs/administration/backup-and-restore.md).
Restoring overwrites database state. Verify migrations, accounts, labels,
sample originals, metadata, queues and new backups before resuming automation
and clients. No independent NAS recovery has been demonstrated.

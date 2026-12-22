# Immich operations

Released via Argo in [step 6](../../../plans/immich-step-6.md). [Step 5 evidence](../../../plans/immich-step-5.md#immich-v401--2026-12-22)
records the selected v4.0.1 images. See the [fixed chart and probe comparison](../../../plans/immich-step-5.md#v4-monitoring-and-probe-review). See the [ledger](../../../plans/immich-progress.md) for runtime validation status.
Follow the [owner decisions](system.md) and [Argo procedures](../ns-argo/SETUP.md).

## First installation

1. Start with `kubectl get nodes -o wide`. Verify VM root headroom, nightly
   backup coverage and sealing-key recovery. Confirm the [photos export](../../../plans/immich-step-4.md)
   is restricted to the K3s VM with Collaborative Mode and SMB browsing.
   Check `kubectl get pv immich-photos-pv` for the expected Retain mapping.
   Stop on unexpected contents or binding. Existing libraries require recovery.
2. Render and server dry-run this overlay and monitoring from repository root
   with `kubectl kustomize infrastructure/node-main/ns-immich/overlays/prod`
   and `kubectl apply --dry-run=server -k infrastructure/node-main/ns-immich/overlays/prod`,
   substituting ns-monitoring for the second overlay. Check the strict
   SealedSecret against the restored controller. Never regenerate credentials
   for an existing database as part of bootstrap.
3. Only release to main in [step 6](../../../plans/immich.md#step-6--release-immich-and-verify-infrastructure-operation),
   with owner present for immediate registration. Argo discovers the overlay.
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

The [sample checks](../../../plans/immich-step-7.md) confirmed that a
portrait can retain its visible edit and resolution while differing from
the camera original. Keep Apple originals and iCloud coverage. For photos
near midnight, check the Info panel and capture offset. Thumbnail accessibility
labels can show the previous date even when the timeline and storage folder
are correct. Same-name uploads can gain a +1 suffix.

Only after sample acceptance check local originals finished downloading and
space remains. Select the full library, enable automatic and background backup
and keep the app open on power and home Wi-Fi for initial catch-up. Check
remaining counts, errors and representative downloads. iOS schedules background
work. Reopen regularly at home. Repeat separately for the second account only
after owner sign-off.

## Storage, monitoring and backups

Browse or copy files from photos without reorganizing them. Expect
`library/<label>/<year>/<month>/<filename.ext>` after processing. Check actual
timezone and collisions. Check shared pool space and quotas in UniFi, including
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
media and share the NAS failure domain. Follow the [update runbook](../../../plans/immich-update.md).
Review server and ML together with both pins. Update PostgreSQL and Valkey
individually. Never downgrade across migrations without compatible recovery.

## Recovery (untested)

Block clients and coordinate Argo reconciliation using the guarded restore
procedure before changing storage. Preserve surviving volumes and dumps.
For VM loss follow the ordinary or guarded VM procedure above and verify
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

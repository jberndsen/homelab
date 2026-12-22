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

## Initial sync

Argo discovered Immich and synced. All three claims bound as intended.
ML, Valkey and PostgreSQL became Ready with matching index digests.
GHCR returned HTTP 429 on server downloads. Kubelet retried automatically.

## Rollout verification

Automatic retry succeeded on attempt four for the server without a pin
change. All four Argo applications Synced/Healthy. All four Immich
Deployments 1/1 with no restarts or previous terminations. Container imageIDs
match the four pinned index digests. All services ClusterIP. Photos bound
to immich-photos-pv, confirmed NFS mount at /data, 10 GiB postgres-data and
5 GiB model-cache bound via local-path. Server /cache on VM root.

- Ingress /api/server/ping returned pong. Both in-cluster server and ML
  ping endpoints returned 200 from the server. Valkey PONG. PostgreSQL
  data_checksums on, vector 0.8.7 and vchord 1.5.0. 117 rows in
  kysely_migrations (the initial probe for migrations used the wrong name).
  Server log scan found no ERROR, FATAL, EACCES or EPERM lines.
- Compared /config/immich.json inside the server with base/immich.json via
  diff. Exact match. TZ Europe/Amsterdam, IMMICH_CONFIG_FILE points there
  and no other IMMICH_CONFIG_ variables. Successful startup and the reviewed
  v4 layer order establish the file values override database defaults.
- All eight Prometheus jobs up, both internal ports emitting histograms.
  See post-registration series checks below.

## Monitoring correction

All four Deployments appeared in kube_deployment_status_replicas_available.
After authenticated browsing, v4.0.1 exposed no http_server_request_duration
series. Replaced the two HTTP panels with successful session lookup rate
and p95 lookup time using immich_session_repository_get_by_token_duration
on immich-api. Verified millisecond units against the instrumented code,
22 buckets and numeric results for both expressions with a 30m window.
Monitoring server dry-run passed. Queue panels still need sample activity.

## Account

Owner confirmed private onboarding. /api/server/config reported initialized,
one active admin and zero assets. WebSocket upgrade returned 101 on
/api/socket.io/?EIO=4&transport=websocket. Saved the owner-selected personal
storage label through the v4 user editor with success confirmation.
A read-only aggregate verified the exact chosen label on the sole active
admin and zero assets. No migration needed. No mobile uploads initiated.
The private label stays in the account database.

## Final verification

Grafana rolled out successfully with grafana-dashboards-ch7k458k24 from
`eb7e6ba`. All four Argo applications Synced/Healthy and four Immich pods
Ready with zero restarts after 23 minutes. Step 6 complete on 2026-12-22.

## Handoff

Step 7 covers phone samples, actual queue series, NAS layout and persistence,
native dump verification and simultaneous playback. Keep full import disabled.
Recovery remains untested. No change to owner recovery policy or NAS settings.

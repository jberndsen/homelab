# Step 8 — Repository audit and owner handoff

Completed 2026-12-22 on main from `1f2cb10`. Documentation only.
No rollout, backup job, upgrade, account change, NAS change or import.

## Acceptance review

- [Baseline](immich-step-1.md), [headroom](immich-step-2.md) and
  [media](immich-step-3.md) cover sizing, live dashboard queries and eight
  application rollouts. Jellyfin playback takes priority. Immich limits
  and single-job concurrency can slow indexing. They cannot isolate NAS I/O.
- [Photos preparation](immich-step-4.md) verified the restricted export,
  SMB browsing and test cleanup. [Root growth](immich-root-growth.md)
  preceded [deployment preparation](immich-step-5.md). The [release](immich-step-6.md)
  verified the admin, label, configuration, extensions and live monitoring.
- [Sample acceptance](immich-step-7.md) covers NAS checksums across a remount,
  downloads, dates, locations, collisions, independent deletion, edited
  appearance, video sound, ML queues and one owner-accepted 4K HDR stream.
  Playback mode and two streams remain unverified. Live Photos were waived.
  Portrait pixels differed and a midnight accessibility label was off by a day.
  VPN access remains unverified. No mandatory sample check remains open.

## Final checks

Started with `kubectl get nodes -o wide`. Node Ready. Ran the
[smoke commands](../infrastructure/node-main/ns-immich/README.md#update-smoke-checks).
All four Argo apps Synced/Healthy, four Immich Pods ready without restarts,
image IDs matching all four rendered digests, mounted JSON identical, three
claims bound and Retain photos PV mounted over NFS. Only startup warnings.
Ingress pong and Valkey PONG. Rechecked the 19,111,580-byte pre-sample
dump with gzip -t. It predates uploads. No scheduled rotation or restore proven.

For each of immich, monitoring and media ran `kubectl kustomize` and
`kubectl apply --dry-run=server -k` on its production overlay (14, 22 and 37
objects respectively). Promtool validated Git and mounted prometheus.yaml.
All eight targets up. Overview panel 1 and Immich panels 20–23 returned
data for every query using a five-minute rate window, including all five queues.

## Renovate

[Hosted dashboard #2](https://github.com/jberndsen/homelab/issues/2)
listed all four deployment files and matching digests. [PostgreSQL PR #67](https://github.com/jberndsen/homelab/pull/67)
is separate and untouched. Repeated the [local checks](immich-step-5.md#validation-checkpoint--2026-12-22)
with Node 22.17.1 and Renovate 43.288.0. Strict validation passed.
Kubernetes extraction and resolved package rules grouped only server and
ML as Immich application release. PostgreSQL rejected a major bump, Valkey
was independent and all four had automerge off. No hosted paired PR observed.

## Handoff

The [update runbook](immich-update.md) is ready. Verified paths, release
references, installed pins and procedures against release and sample evidence.
No upgrade or protected-copy restoration was tested. Follow the
[owner checklist](../infrastructure/node-main/ns-immich/README.md#full-import-and-second-account)
for full import, resource review and later separate onboarding. Keep originals
and iCloud. Independent versioned offsite protection and a joint recovery
test must precede reducing coverage. Snapshots and trusted HTTPS remain
[separate work](TODO.md). No implementation steps remain.

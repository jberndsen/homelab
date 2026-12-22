# Step 5 — Deployment preparation

## 2026-12-10 prerequisite check

At checkpoint `3232ec4`, step 5 was waiting at the [root filesystem prerequisite](immich.md#local-filesystem-prerequisite-before-step-5).
The step 4 checkpoint on main was `204009a` (step 4).
The K3s node reported Ready and 101049368 Ki of ephemeral-storage capacity
(96.4 GiB). At that checkpoint there was no completion evidence for the increase.
This read-only inspection made no changes to storage or workloads.

The owner subsequently authorized the [completed maintenance](immich-root-growth.md).
The storage prerequisite passed. Deployment preparation began from main at `d9d56d7`.

## Preparation branch handoff — 2026-12-10

Resume on `immich/prepare-deployment`. Step 5 is in progress. Keep this branch
off main until the owner requests step 6 after step 5 passes. See the
[step 5 acceptance criteria](immich.md#step-5--prepare-the-complete-immich-deployment-without-releasing-it).

### Verified and committed inputs

- Rechecked the node Ready, photos PV Available, no Immich pods or claims, and
  77.44 GiB of current root headroom. Proxmox maps VM 103's disk to the pve VG
  on non-rotating nvme0n1. Keep the PostgreSQL image's SSD profile.
- GitHub latest stable still reported v3.4.2. The four registry indexes matched
  the [step 1 digests, fixed Compose/chart and compatibility evidence](immich-step-1.md#selected-immutable-release-baseline);
  each contained linux/amd64. The release API spec is available at
  [the pinned source](https://github.com/immich-app/immich/blob/b6b4b80df113656bfa4872cab31c7319e89438a9/open-api/immich-openapi-specs.json).
- Owner mounted the backups share and entered the age passphrase privately.
  The October inventory lacked the renewed active cert. The full three-key
  export was encrypted and verified from the NAS. NAS decryption matched
  the export, live controller validation and offline harmless secret recovery
  passed. The previous backup remains. Use NAS inventory beside
  `sealed-secrets-keys-2026-12-10T191743Z.yaml.age` in the
  [recorded backup directory](../infrastructure/node-main/system.md#recovery-sources).
  Ciphertext SHA-256 `25a8519f8d682e6fc3328a021d5189ac1857061b3297201f05bb91053d71ec39`.
  No controller key was replaced. The new strict-scoped database SealedSecret
  validated with the live controller. Reuse committed ciphertext.
- Added the Immich overlay, four Recreate deployments/services, internal
  metrics ports, HTTP ingress, three protected claims, bounded resources and
  hashed file configuration. Added two scrape jobs and expected-target
  expressions on this branch. Added Renovate grouping and policy exception.
- Both production overlays rendered and passed `kubectl apply --dry-run=server
  -k <overlay>`. Inspected the rendered photos PV selection, storage classes
  and confirmation annotations. Live namespace still had no pods or claims.
  Production monitoring, application workloads and Argo were untouched.
  The unrelated local edit to plans/nut-incidents.md is outside the checkpoint.

### Remaining work in step 5

1. Review the rendered resources against the selected release and plan,
   especially config-file merge/schema semantics, job controls, PostgreSQL
   readiness/initialization and metrics exposure. Confirm four pins in final
   rendered YAML. Verify Prometheus configuration and all changed PromQL.
2. Finish Grafana application telemetry panels for API performance and worker
   processing using verified source series. Inspect actual series after release.
   Use [the release monitoring reference](https://github.com/immich-app/immich/blob/b6b4b80df113656bfa4872cab31c7319e89438a9/docs/docs/features/monitoring.md).
3. Completed December 22 (see below). Original task: validate Renovate config, rule precedence and real Kubernetes manager
   extraction for all four repositories including the compound database tag.
   A temporary local validator installation needs a compatible Node runtime.
   No successful extraction or hosted scan is claimed.
4. Operations draft and system record added December 22. Finish automation and review. Cover setup, mobile onboarding,
   supported idempotent account/label management, backup, updates and disaster
   recovery. The v4 API exposes POST /api/jobs with name backup-database,
   GET /api/admin/database-backups and PATCH /api/admin/users/{id} (storageLabel).
   Confirm permissions, behavior and account privacy. Reconcile root README,
   setup.MD, Argo recovery, monitoring, TODO and the staged update runbook.
5. Review the complete branch diff and documentation links, repeat dry-runs,
   verify live deployment boundary, then mark the step complete and push a
   final checkpoint. Runtime checks and any merge to main belong to later steps.

## Validation checkpoint — 2026-12-22

On preparation commit `ba35b33`, the node was Ready, the photos PV Available
and unclaimed, and no deployments, pods or PVCs existed in immich. Repeated
both production server dry-runs without errors. Compared all four rendered
image strings to the step 1 table and counted three claim confirmation annotations.

Remaining item 3 passed locally. With Node 22.17.1 and Renovate 43.288.0,
`renovate-config-validator --strict renovate.json` passed. Resolved presets
with Renovate's resolveConfigPresets, matched all four deployment paths against
managerFilePatterns, ran Kubernetes extractPackageFile and applied packageRules
with applyPackageRules to each Docker dependency. All four extracted the
step 1 tags and full digests with valid Docker versions and no skip reason.
Only server and ML v3.4.2 received “Immich application release”. Valkey 9.1.2
and PostgreSQL 17-vectorchord1.5.0-pgvector0.8.7 remained ungrouped. The
PostgreSQL filter accepted the current tag and rejected its PG18 equivalent.
Automerge was false throughout. Hosted scan pending after release.

## Immich v4.0.1 — 2026-12-22

Owner requested latest stable. GitHub latest and [release notes](https://github.com/immich-app/immich/releases/tag/v4.0.1)
identified v4.0.1 (December 21). This supersedes the v3 application pair and
source references above. Fresh preparation only, no existing database or
library to back up or migrate. Reviewed [v4 migration](https://immich.app/blog/v4-migration),
[pinned Compose](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/docker/docker-compose.yml)
and [OpenAPI](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/open-api/immich-openapi-specs.json).

- Hashed GHCR indexes, selected linux/amd64 and checked both image revision
  labels against commit `276e3c4d6ad2090ae82fbd530a3cef6912ecae1a`.
  Rendered server digest `sha256:f77527b0defb6cb2a031913d654664096258383d80888cae77c15661b9593907`
  and ML `sha256:0d8d2f2fcb6da353f4b1ed033300f96748b4a22153bea0d7c47f95053637ccc5`.
  Repeated Renovate extraction and rule checks successfully. Both remain grouped.
- Compose uses PG19, optional in v4. Keep reviewed PG17 and VectorChord 1.5.0
  (minimum 0.4) and independent Valkey 9 pin. Revisit PG before v5.
  Give server /cache a separate disk-backed 2 GiB emptyDir for disposable
  downloads. Watch root usage and re-downloads on pod replacement. ML needs
  outbound access for v2 models. Require v3 or v4 mobile for this server.
- Removed obsolete backup.beta. Checked configured keys, leaf types and integer
  minima against AdminConfigDto. V4 layers file settings over database settings,
  leaving unspecified fields editable. Confirm effective settings at release.
  Server dry-run passed again. No deployments, pods or PVCs in immich.
- Resume remaining items 1 and 2 **using v4 sources**, including chart comparison,
  config loading, probes and metrics. Then items 4 and 5. Item 3 done.

## V4 monitoring and probe review

2026-12-22, step 5 only. Use this evidence directly on resume. Reuse the
ignored cache in `tmp/immich-step-5/v4/` when available. Run
`shasum -a 256 -c sources.sha256` there to check the source inventory.
No need to re-fetch unchanged inputs. Outside that directory the earlier
step 5 API and TypeScript files are v3. Step 1's PostgreSQL image files
remain applicable. Only refresh missing evidence or changed versions.
Batch remaining live checks after edits.

- Compared [chart 0.14.0](https://github.com/immich-app/immich-charts/tree/65198d337f8d3dd295b2b9adda79751a533789ee/charts/immich)
  (app v4.0.0, common 5.4.0) with pinned Compose and overlays. Server
  /api/server/ping on 2283, ML /ping on 3003 and internal 8081/8082 match.
  Ingress selects HTTP only. Keep explicit server cache and independent
  Valkey and PG choices from the v4 checkpoint.
- [Config loader](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/server/src/utils/config.ts)
  applies defaults, database, file, then environment and validates merged
  settings. Invalid file entries can abort startup. Config DTO and queue
  service support concurrency 1 for the five selected queues. Other queues
  retain defaults and multiple queues can run simultaneously.
- Local PGDATA matches the image. Keep data checksums, SSD and upstream
  healthcheck (socket readiness and checksum failures). Added TCP readiness
  before that script to exclude the temporary socket-only initialization
  phase. Confirm extensions, actual startup and dump in steps 6–7.
- [Worker events](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/server/src/services/telemetry.service.ts)
  emit snake-case queue active gauges and completion counters.
  [HTTP instrumentation](https://github.com/immich-app/immich/blob/276e3c4d6ad2090ae82fbd530a3cef6912ecae1a/server/src/repositories/telemetry.repository.ts)
  uses OpenTelemetry. Inspected lockfile and 0.301.2 instrumentation-http
  and exporter-prometheus packages. Server request duration uses seconds,
  dots become underscores and monotonic counters gain _total. Confirm
  observed series and activity at release and during samples.
- Both production overlays rendered and passed server dry-runs. Promtool
  accepted candidate prometheus.yaml via stdin. Live query API accepted
  all 13 changed expressions (5m rate window), six existing jobs Up and
  both Immich jobs Missing as expected. Twelve application queries were
  empty. Dashboard IDs and grid positions are unique and non-overlapping.
  Node Ready, photos PV Available, no Immich deployments, pods or claims.
  No activation or NAS actions.

### Account and recovery preparation

Added an interactive loopback-only account helper using the pinned API and
private prompts. Offline fake API checks covered missing owner, conflicting
label, refused change, owner PATCH, member POST, repeat no-ops and inactive
account rejection. No live account calls. Updated application, bootstrap,
recovery, monitoring, update and TODO guidance. Verify real account behavior,
admin claim and effective settings in step 6 with the owner present. Check
WebSockets, large video, original retrieval, queue work and real dumps during
runtime validation. Recovery is untested.

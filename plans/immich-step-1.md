# Immich step 1 — prerequisite and release baseline

Inspection date: 2026-12-04, approximately 20:20–20:50 UTC.
Status: complete. Owner approved the storage prerequisite on 2026-12-06.
Feasibility is conditional on completing that maintenance before step 5; no live
configuration changed during this step.
Scope and acceptance: [implementation plan](immich.md#step-1--inspect-prerequisites-and-establish-the-resourcerelease-baseline).
Execution status: [ledger](immich-progress.md).

## Resume point and conclusion

CPU and memory support a defensible initial Immich deployment proposal alongside
the owner's expected playback workload, subject to step 7 coexistence testing.
Local filesystem space needs a deliberate prerequisite before deployment:

- The VM has a **200 GiB virtual disk**, not a 100 GiB disk. `sda3` contains a
  196.95 GiB LVM volume group; `ubuntu-lv` uses 98.47 GiB, and **98.47 GiB is
  unallocated in ubuntu-vg**, confirmed with privileged `pvs`, `vgs`, `lvs`.
- Owner-approved prerequisite (2026-12-06): separately grow the existing root LV/ext4
  filesystem by **32 GiB from that free VG space**, after backup verification.
  No new virtual disk capacity, RAM, CPU or hardware is needed for this proposal.
  Do not execute this during step 1. Do not equate agreement to record the
  prerequisite with authorization to perform the storage change immediately.
- Before step 5, complete an explicitly requested storage maintenance task and
  record its backup, growth and filesystem checks, or revisit the storage budget
  with the owner. Never proceed to deployment on an unresolved storage assumption.
- The initial suggestion to enlarge the VM disk was premature and is superseded
  by the verified free LVM extents. Root's past space dip remains unattributed;
  do not call it proven Jellyfin transcoding storage.

Step-1 acceptance is satisfied: observations, fixed references, initial sizing
and the owner-agreed storage prerequisite establish a defensible initial design.
This does not certify playback/import performance or authorize immediate storage
maintenance. Next numbered step: **2 — Resource-allocation and headroom
visibility**, on a new owner request. Step 2 has not started.

## Live prerequisites

Started with `kubectl get nodes -o wide`. One Ready amd64 Ubuntu node,
`vm-ubuntu-k3s`, K3s v1.36.2+k3s1, containerd 2.3.2-k3s2; 8 CPUs and
16,368,568 KiB RAM (15.61 GiB). Allocatable equals capacity for CPU/memory:
Kubernetes is not subtracting an OS reservation here. No MemoryPressure,
DiskPressure or PIDPressure. No current Warning events.

Argo Applications media, monitoring and sealed-secrets were Synced/Healthy at
`42a3d013e347b08c63ed0a43c018ea7bfea91de0`. All ongoing Pods were Ready; two
old Helm install Pods were Completed. All eleven PVCs were Bound. Default
`local-path` uses WaitForFirstConsumer, Delete and no expansion support;
its PVC sizes are not filesystem quotas. The existing NAS PV uses Retain.
No Immich resources exist from this plan; photos NFS setup remains step 4.

All eight media containers have **no CPU/memory requests or limits**; no
LimitRanges or ResourceQuotas exist. Argo containers likewise have none.
Existing running-container requests total **460m CPU and 612 MiB RAM**:
CoreDNS/metrics-server plus monitoring. Exclude the two completed Helm Pods:
their retained metrics otherwise add misleading 64-core/64-GB limits.
Existing init containers in Argo, Jellyfin, Seerr and Transmission have no
resources; no Pod overhead was present. Inventory them explicitly in step 3.

No seven-day restart increases or OOMKilled status were found. Older shared
exit-255/Unknown terminations date to November 7; these do not prove OOMs.
Current `kubectl top` initially reported 135m CPU and 4,347 MiB node working set.

The VM exposes SSE3 (`pni`), SSSE3, SSE4.1/4.2, POPCNT, CX16 and LAHF/SAHF
(`lahf_lm`), satisfying the documented x86-64-v2 baseline for Immich v3 ML.
It does not expose AVX/AVX2. Use standard CPU images; no GPU/VM changes here.
The [requirements](https://docs.immich.app/install/requirements/) recommend
8 GB RAM/4 cores, with 6 GB/2 cores minimum; a limited PostgreSQL container
needs at least 2 GB. Actual model/image startup remains a deployment check.

## Seven-day observations

Prometheus queries ran around **2026-12-04 20:27 UTC**, covering November 27
20:27 through December 4 20:27. All five expected targets were currently up
without errors, each had exactly 20,160 samples at 30-second intervals and
`avg_over_time(up[7d]) = 1`. Each media memory series also had 20,160 samples.
Oldest retained up samples were approximately November 27 18:04 UTC.
Effective retention: one week/7 GiB. TSDB compaction failures and WAL corruption
counters were zero; no current exporter collector failures.

| VM measurement | Observed value |
| --- | ---: |
| CPU non-idle, 5-minute rates: median / p95 / max | 1.94% / 2.13% / 50.13% |
| CPU iowait, maximum 5-minute mean | 20.79% |
| CPU steal, maximum 5-minute mean | 0.47% |
| MemAvailable: median / minimum / query-time | 11.94 / 10.15 / 11.90 GiB |
| Root available: query-time / minimum | 47.19 / 21.23 GiB |
| Root available change over six days | −0.027 GiB |
| ens18 RX+TX, maximum combined 5-minute rate | 111.85 MiB/s |

Non-idle CPU includes iowait; it is not pure compute consumption. Network is
combined VM receive/transmit, not NAS throughput or a link-capacity measurement.
I/O contention is a real validation concern even though average CPU is low.
The VM has approximately 4 GiB swap; minimum SwapFree was 3,905.71 MiB.
Do not count swap as additional safe application RAM.

| Media container | Memory median / max MiB | CPU p95 / max cores (5m) |
| --- | ---: | ---: |
| bazarr | 197.75 / 252.73 | 0.0023 / 0.0368 |
| homepage | 133.94 / 134.42 | 0.0004 / 0.0005 |
| jellyfin | 5,479.25 / 7,251.43 | 0.0053 / 2.4549 |
| prowlarr | 207.91 / 216.45 | 0.0012 / 0.0025 |
| radarr | 247.11 / 716.49 | 0.0017 / 0.1247 |
| seerr | 223.88 / 244.66 | 0.0018 / 0.0073 |
| sonarr | 212.88 / 279.72 | 0.0030 / 0.0100 |
| transmission | 13.36 / 413.79 | 0.0003 / 0.1216 |

Concurrent namespace memory maxima: media 8,195 MiB, Argo 385 MiB,
kube-system 189 MiB, monitoring 445 MiB. Namespace maxima need not coincide.
Non-media sums of container medians: Argo 353 MiB, kube-system 178 MiB,
monitoring 397 MiB. VM services/kernel demand are outside container totals.

Jellyfin working set is not its irreclaimable heap. A current cgroup read showed
about 219 MiB anonymous memory and 7.63 GiB file cache, including 7.11 GiB
inactive file cache. `memory.events` had zero OOM/oom_kill/max events.
This explains why large container working sets can coexist with substantial
VM MemAvailable; it does not establish historical peak RSS. Do not derive a
tight Jellyfin memory limit from its current ~0.9 GiB working set.

Owner confirmed: normally one stream; protect **two simultaneous large-file
4K HDR streams without transcoding**. The owner was streaming during inspection.
At that time Jellyfin used ~7m CPU/~921 MiB working set; no FFmpeg process was
present. Recent logs contained a Remux marker, not enough to prove the current
session was pure DirectPlay. Retained logs include earlier transcoding mentions.
No media titles, paths, account details or raw playback logs were saved.
Two simultaneous streams and Immich indexing have **not** been tested.

## Initial resource proposal — not applied

These are starting estimates for later controlled rollouts, not observed Immich
consumption or a performance guarantee. Recheck step 2 views and current state
before applying. CPU requests provide scheduling weight/accounting, not exclusive
cores. CPU limits on background services should protect playback while still
allowing normal uploads; no PriorityClass or custom scheduler is proposed.

| Container | CPU request / limit | Memory request / limit | Reason |
| --- | --- | --- | --- |
| jellyfin | 500m / none | 2Gi / none initially | Playback priority; preserve cache/reclaim flexibility; historical RSS unknown |
| bazarr | 50m / 500m | 320Mi / 640Mi | Above measured memory peak, allow scans/startup |
| homepage | 25m / 250m | 192Mi / 384Mi | Small steady workload with startup margin |
| prowlarr | 50m / 500m | 256Mi / 512Mi | Above observed steady demand |
| radarr | 100m / 1 | 512Mi / 1Gi | Higher observed scanning peak |
| seerr | 50m / 500m | 320Mi / 640Mi | Above observed memory peak; startup unobserved |
| sonarr | 100m / 1 | 384Mi / 768Mi | Above observed memory peak; scanning margin |
| transmission | 100m / 1 | 256Mi / 768Mi | Very low typical use but 414Mi burst; deprioritize download CPU versus playback |
| Immich server | 500m / 2 | 2Gi / 3Gi | Estimate for API, extraction and bounded video work |
| Immich ML | 500m / 1 | 2Gi / 3Gi | Estimate for default face/search models, single worker |
| PostgreSQL | 250m / 1 | 2Gi / 2Gi | Meet upstream minimum; 512MB shared buffers plus connections/index work |
| Valkey | 50m / 250m | 256Mi / 512Mi | Queue estimate; monitor growth, never evict queued jobs to hide shortage |

Media proposals total 975m CPU/4,288Mi memory (4.19 GiB). Immich proposals total
1,300m/6.25 GiB. With existing requests: **2.735 cores/11.04 GiB**, leaving
5.265 cores/4.57 GiB unallocated. Keep at least 3 GiB of that memory allowance
for unrequested infrastructure, OS/K3s and rollout/startup demand; it is not
an enforced reservation. Do not fill the remaining scheduling space casually.
Existing infrastructure requests/limits are unchanged by this proposal.

Jellyfin's request is below historical working set deliberately because much
of its memory is reclaimable cache; this is provisional until RSS/cache views
and representative playback checks exist. Immich's aggregate memory limits are
8.5 GiB, versus observed minimum VM MemAvailable of 10.15 GiB before Immich.
That leaves a modest ~1.65 GiB extra margin under this simplified comparison,
not proof that all simultaneous peaks fit. Existing media limits are not
expected simultaneous consumption. Avoid initial bulk import until step 7 passes.

Start with supported job concurrency of one for video conversion, face detection,
smart search and thumbnail generation, and `ffmpeg.threads=2`; keep ordinary
automatic uploads. Validate selected-release settings in step 5. ML's 1-core
cap intentionally permits slow indexing; if responsiveness/memory fails, revisit
the budget rather than silently increasing all limits. No promised overnight
processing window. Init containers need modest explicit requests in step 3,
with startup checks; they are sequential, not added blindly to steady-state sums.

## Storage budget

At inspection, ext4 root was ~96.4 GiB usable, ~44.2 GiB used, ~47.2 GiB
available; reserved blocks explain most of the difference. Root is on the
98.47 GiB LV, inside the already provisioned 200 GiB disk described above.
Current Jellyfin /config was ~2.51 GiB and /cache ~15.6 MiB. These current sizes
do not explain the earlier ~26 GiB transient decline in available space.
Privileged directory totals: `/var/lib/rancher/k3s` ~37 GiB, including agent
~33 GiB, storage ~3.2 GiB, data ~252 MiB and server ~36 MiB. `/var/log` was
~481 MiB and `/var/cache` ~159 MiB. These rounded current totals locate most
usage in K3s/runtime storage; they do not prove which files caused the historical
dip or that old images are safe to remove. No cleanup was performed.

Plan **20 GiB incremental local consumption allowance**: roughly 10 GiB for
database/index/WAL growth, 5 GiB for default ML cache and 5 GiB for image
unpacking/updates and miscellaneous startup space. Four selected amd64 image
layers total ~1.03 GiB compressed; installed/unpacked and upgrade coexistence
require more, and model downloads are additional. These are allowances, not
PVC quotas, observed database sizes or permanent guarantees.

Without growth, 21.23 GiB historical minimum minus that allowance leaves ~1.23
GiB, which is not defensible. Adding 32 GiB from existing free LVM space would
leave roughly 31 GiB after accounting for ext4 overhead/reservation, the same
historical burst and the 20 GiB allowance. Require current checks and a healthy
free-space floor (at least 15 GiB or 10% of root, whichever is larger) before
deployment/import. Actual database/WAL/model sizes need post-sample/full-import
review. Do not delete application data, images or caches during this step.

NAS photo storage is separate: originals, previews, transcodes and 14 native
database dumps belong on photos. Upstream estimates generated assets add about
10–20% to originals; the owner's ~200 GB combined usage remains only an estimate.
Share capacity/quota, NFS path and permissions remain step-4 checks; none can be
inferred from root free space or the existing media PV's declared capacity.

## Selected immutable release baseline

GitHub latest stable at inspection: **v3.4.2**, published 2026-11-18;
server and ML source commit `b6b4b80df113656bfa4872cab31c7319e89438a9`.
[Release notes](https://github.com/immich-app/immich/releases/tag/v3.4.2) include
a Prometheus listener fix. v3 drops pgvecto.rs support; use VectorChord.
No old Immich database exists to migrate. Do not enable new preview workflows,
HLS or offsite/FUTO backups merely because they are present in this release.

The following are registry-verified multi-platform index digests, with an
amd64 manifest present for each. No images were pulled or started.

| Image and exact version | Index digest |
| --- | --- |
| ghcr.io/immich-app/immich-server:v3.4.2 | sha256:fc880c1bf665b4aab1e74c15e56ab871225989cd546536e6b77e771869af06bd |
| ghcr.io/immich-app/immich-machine-learning:v3.4.2 | sha256:739405742a79bd7447227c553bb62ed5491aa36acf00bc667af7f9c93b6fae91 |
| ghcr.io/immich-app/postgres:17-vectorchord1.5.0-pgvector0.8.7 | sha256:d00cde6e900a6d0bf4e17bc8301f06ff7689163f4201060b6524a704d4d790f0 |
| docker.io/valkey/valkey:9.1.2 | sha256:418652cfb58ef879d4978c33553735d7147016032d5aefaa14c828e611eb9dfd |

Database selection deliberately differs from the
[v3.4.2 static Compose file](https://github.com/immich-app/immich/blob/b6b4b80df113656bfa4872cab31c7319e89438a9/docker/docker-compose.yml),
which still pins PostgreSQL 14/VectorChord 0.4.3/legacy pgvecto.rs 0.2.0.
[PostgreSQL 14 reached EOL on November 12](https://www.postgresql.org/support/versioning/).
Selected PostgreSQL is **17.12**, supported through November 2029, with no legacy
pgvecto.rs extension. Its image metadata identifies base-images commit
`4a9a027f051a0f8940e0415a5ad40daf05242054` (built December 3).
The [release-specific support ranges](https://github.com/immich-app/immich/blob/b6b4b80df113656bfa4872cab31c7319e89438a9/docs/docs/administration/postgres-standalone.md)
are PostgreSQL >=14/<20, pgvector >=0.7/<0.9, VectorChord >=0.3/<2.0.
The selected versions fit. The server's
[pinned base build](https://github.com/immich-app/base-images/blob/c15f4ca09a26ae1dc905e351dedc79579f63960a/server/Dockerfile)
includes PostgreSQL 17 clients; the release backup service chooses binaries by
database major. Runtime extension creation and a real native dump still need
steps 6/7. This is a fresh database selection, not an existing major upgrade.

Chart reference: **0.13.4**, commit
`a3d67b091061b5bd9fe904cb62c2a1235b631518`, appVersion/default tag v3.2.0,
common library dependency **5.2.1**. Use
[fixed chart templates](https://github.com/immich-app/immich-charts/tree/a3d67b091061b5bd9fe904cb62c2a1235b631518/charts/immich)
as wiring references, not as evidence that its default release equals v3.4.2.
Its Valkey default is a different Alpine variant; use the release Compose's
9.1.2 non-Alpine digest above. No Helm installation is proposed.

Translation checklist for step 5:

- Server `/data` on photos NFS; model cache `/cache` on local persistent storage;
  `MACHINE_LEARNING_MODEL_REVISION=v2` from release Compose. PostgreSQL mount
  `/var/lib/postgresql/data`; the selected entrypoint creates a new cluster in
  its `17` subdirectory. Preserve the image entrypoint and writable config paths.
- PostgreSQL local ext4, `POSTGRES_INITDB_ARGS=--data-checksums`, VectorChord
  preload via image defaults. Image SSD defaults: shared_buffers 512MB,
  work_mem 16MB, max_wal_size 5GB (not a hard WAL quota). Check actual storage
  backing before choosing SSD/HDD policy. A 128Mi memory-backed `/dev/shm`
  mount matches Compose shared memory; include its usage in the 2Gi DB budget.
- Server port 2283 `/api/server/ping`; ML port 3003 `/ping`. Chart startup
  budgets are 30×10s server and 60×10s ML; tune startup timeouts without masking
  failures. Use Recreate for single-writer local state. DB readiness can use
  pg_isready; preserve separate checksum health checks from the image script.
  Valkey readiness uses valkey-cli/redis-cli PING; verify installed alias.
- Internal DB 5432, Valkey 6379, ML 3003; only server gets HTTP ingress.
  `IMMICH_TELEMETRY_INCLUDE=all`, API/microservices metrics 8081/8082.
  Static Prometheus jobs, not ServiceMonitor/Operator. Actual series are untested.
- Minimal file config via IMMICH_CONFIG_FILE. Release schema supports native
  daily database backups, `keepLastAmount=14`, job concurrency and ffmpeg threads.
  Explicitly retain backup.beta=false; default daily schedule is 02:00.
  Verify Europe/Amsterdam scheduling and NAS backup destination at runtime.
- Enable storage template `{{y}}/{{MM}}/{{filename}}`; the per-user storage label
  supplies the person folder under the managed library subtree. Confirm labels
  before upload and verify date/extension/collision behavior with samples.
- Valkey has no durable Compose volume; chart uses emptyDir. Use transient
  local queue storage initially and document that restart can lose queued jobs;
  inspect/requeue supported jobs rather than promising queue durability.
- Keep matched server/ML versions. Re-read latest stable/release notes and verify
  registry digests/support before step 5 if delayed; revalidate before step 6.
  Automatic mobile updates do not authorize automatic server updates. Current
  [upgrade policy](https://docs.immich.app/install/upgrading/) advises clients first
  and typically supports current/prior server major; no downgrades.

## Metrics available and narrowly scoped additions

Verified kube-state-metrics **v2.20.0** exposes
`kube_pod_container_resource_requests`, `kube_pod_container_resource_limits`,
`kube_node_status_allocatable`, `kube_node_status_condition`, `kube_pod_owner`,
`kube_pod_status_phase`, readiness/restart/last-termination metrics. CPU uses
`resource="cpu",unit="core"`; memory uses `resource="memory",unit="byte"`.
Absent media request/limit series mean unset, not zero healthy utilization.

Step 2 should filter requests/limits to active Pending/Running Pods, account for
init maxima and overhead where present, and show unrequested running containers.
Current owner metrics point to ReplicaSets for Deployments; avoid assuming a
direct Deployment owner, and do not rely on uncollected StatefulSet ownership.
Use the plan's one-replica Deployments. Display actual MemAvailable separately
from allocatable minus requests. Show working set, RSS/cache, restarts and node
pressure alongside requests/limits, with explicit missing-data states.

Existing kubelet-resource history contains only CPU usage and memory working set.
The existing read-only cAdvisor endpoint was inspected: it exposes CFS periods,
throttled periods/seconds, memory_rss, memory_cache, memory_swap, memory_failures
and oom_events counters. **They are not currently retained.** A step-2 addition
can scrape that same node's `/metrics/cadvisor` directly with existing TLS and
name-scoped nodes/metrics RBAC, retaining only chosen CPU throttling and memory
series for named workload containers. Verify authorization with the actual
Prometheus ServiceAccount and cardinality; the successful admin proxy inspection
does not prove service-account access. Do not add nodes/proxy or socket access.

Node disk I/O and pressure metrics are absent because those collectors are
disabled. Step 2 may deliberately enable only diskstats (VM block devices, avoid
double-counting physical/mapper layers) and pressure using existing read-only
mounts, with permission/query checks. ens18 counters already exist. These would
help distinguish CPU, disk and network contention during the later two-stream
test. No NAS/Proxmox metrics or new monitoring system are proposed.

## Reproducible inspection method and boundaries

Use [monitoring operations](../infrastructure/node-main/ns-monitoring/README.md#read-only-cluster-inspections):
`kubectl -n monitoring exec deployment/prometheus -- wget -qO-` with URL-encoded
`http://localhost:9090/api/v1/query?query=...`. No credentials or port-forward.
Representative queries (all values above are dated observations, not live truth):

```promql
count_over_time(up[7d])
avg_over_time(up[7d])
quantile_over_time(0.5, node_memory_MemAvailable_bytes[7d]) / 1024^3
min_over_time(node_memory_MemAvailable_bytes[7d]) / 1024^3
min_over_time(node_filesystem_avail_bytes{mountpoint="/"}[7d]) / 1024^3
max_over_time(container_memory_working_set_bytes{namespace="media"}[7d]) / 1024^2
quantile_over_time(0.5, container_memory_working_set_bytes{namespace="media"}[7d]) / 1024^2
max_over_time(rate(container_cpu_usage_seconds_total{namespace="media"}[5m])[7d:1m])
quantile_over_time(0.95, rate(container_cpu_usage_seconds_total{namespace="media"}[5m])[7d:1m])
max_over_time((100 * (1-avg(rate(node_cpu_seconds_total{mode="idle"}[5m]))))[7d:1m])
increase(kube_pod_container_status_restarts_total[7d]) > 0
max_over_time(kube_pod_container_status_last_terminated_reason{reason="OOMKilled"}[7d]) == 1
```

Memory maxima use 30-second samples; CPU maxima are five-minute rates evaluated
every minute, not instantaneous peaks. There are no retained Immich measurements,
two-stream tests, startup measurements for recently unchanged media Pods,
historical RSS/CFS data or NAS quota measurements. Current cgroup values cannot
reconstruct past cache/RSS splits. No smoke, backup or restore tests were run.

VM CPU flags/partition sizes came from Node Exporter's existing read-only host
procfs mount; cgroup counters from Jellyfin. Privileged LVM inspection used the
owner's logged-in herdr pane (`jeroen@vm-ubuntu-k3s`), after owner-entered sudo
authentication. Re-discover pane IDs before resuming; never store passwords.
An initial root SSH attempt to Proxmox failed; do not assume future key access.
Repository scratch scripts, upstream files and raw non-sensitive metric output
are ignored under `tmp/immich-step-1/`; no future session needs them to understand
this checkpoint. No credentials, photos or private playback details were retrieved.

Git baseline advanced safely from aa23258 to 42a3d01 via fast-forward after
confirming only already-deployed dependency updates. Unrelated existing edits to
`plans/nut-incidents.md` were preserved and must not enter this task's commits.
All live actions were read-only inspections. No rollouts, NAS writes, workload
changes, backups, image pulls, mounts or storage resizing were performed.

## Documentation validation — 2026-12-06

- Checked step-1 requirements against this report: prerequisites, retained
  history and gaps, CPU support, fixed release/database/chart references and
  digests, resource rationale, metric inventory and conditional feasibility.
- Independent standards review found no actionable issues. The independent spec
  reviewer failed due to a tool usage limit; the main agent completed the spec
  comparison instead. No independent spec-review pass is claimed.
- Resource arithmetic, local documentation links and `git diff --check` passed.
  Documentation-only changes require no application test or rollout.
- Reconciled the implementation plan, ledger, TODO and durable owner decisions.
  December 4 measurements were preserved as dated evidence, not presented as
  freshly measured on December 6. Revalidation gates remain before deployment.
- Commit and push details are recorded in the ledger's subsequent checkpoint.

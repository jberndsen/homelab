# Immich step 2 — Resource-allocation and headroom visibility

Status: complete, 2026-12-06. Scope is monitoring only; do not begin step 3.

## Verified starting checkpoint

Local main and GitHub main both equal `aab52ba13320ac85c627f39d762d7bab673e24ba`;
step-1 evidence is `87be360`. Only pre-existing change was
`plans/nut-incidents.md`; preserve and exclude it from commits.
Read AGENTS.md, the implementation plan/ledger/step-1 evidence, node/network
system records and monitoring/Argo operations. Started cluster work with
`kubectl get nodes -o wide`: vm-ubuntu-k3s Ready. All three Argo applications
Synced/Healthy. Current media Pods are running; no media rollouts authorized.

## Execution scope (completed actions recorded below)

Implement Git-managed resource views and narrowly scoped diagnostic metrics.
Validate actual series, allocation arithmetic, missing-data behavior, render,
server dry-run and PromQL; review before pushing main for automatic Argo sync.
Verify live targets, provisioned dashboards, retained history and unchanged media
Pods. Only then mark complete and publish the final ledger checkpoint.

Scratch evidence/scripts live in ignored `tmp/immich-step-2/`; TMPDIR is repo tmp.
No resize, Immich deployment, NAS configuration or media resource edits allowed.
The separately planned 32 GiB root increase remains unexecuted and unauthorized.

## Implementation and pre-deployment validation

- Added `resource-headroom` Grafana dashboard, default media/All. Node-wide
  active-Pod accounting includes ordinary init maxima and overhead; completed
  Jobs excluded. Native sidecars, Pod-level resources and in-place resize status
  are not modeled; none are present in inspected Pods. Revalidate before use.
- Added a seven-metric cAdvisor allowlist using existing verified TLS and
  name-scoped nodes/metrics RBAC. Added only diskstats (sda) and pressure to the
  existing exporter, retaining all mount/security/resource settings.
- All dashboard expressions executed successfully against live Prometheus.
  Existing media usage returns eight containers; four configuration panels return
  eight Unset/zero values each. Diagnostic queries correctly have no series before
  rollout. Twenty running containers cluster-wide have no CPU/memory request.
- Allocation expressions return 460m CPU and 612 MiB, matching kubectl describe
  node. A naive unfiltered sum incorrectly includes completed Jobs (660m CPU).
  Allocatable is 8 cores / 15.61 GiB; unallocated requests 7.54 cores / 15.01 GiB.
  Current MemAvailable 11.88 GiB; retained seven-day minimum 11.67 GiB.
  Root seven-day available minimum 47.13 GiB. Older step-1 extremes have aged
  out of the window; this is not evidence that the earlier burst cannot recur.
  All five original targets had 20,160 samples in the pre-rollout seven days.
- KSM raw schema confirms init-request and overhead metrics; no current samples
  because inspected init containers have no resources and Pods no overhead.
- Promtool config check, Kustomize render and server dry-run passed. Read-only
  cluster diff contains intended config/collector changes plus Argo metadata;
  storage, images, RBAC and workload resource settings are unchanged.
- An additional synthetic promtool rule test could not run: the production
  container has a read-only /tmp. No permissions/mounts were changed to enable
  testing. Live expression evaluation and independent kubectl arithmetic passed;
  no synthetic-test pass is claimed.
- Next: review, commit/push monitoring implementation, wait for Argo, verify live
  cAdvisor authorization/cardinality, collectors, Grafana provisioning/queries,
  history and unchanged media Pod identities. Step was in progress at this pre-deployment checkpoint.

## Review

Standards review: no findings. Spec review: one rolling-minimum label implied
a fixed selected-range minimum; corrected the legend and panel description.
No scope or allocation correctness findings. Live verification was pending at review; results follow below.

Deployment checkpoint: implementation `a240851`, review correction `153a374`,
both pushed to origin/main. Argo auto-sync is the only deployment mechanism.
Live verification of this revision is recorded below.

## Live deployment evidence — 2026-12-06

Argo auto-sync completed at approximately 20:46 UTC against `153a374`:
monitoring Synced/Healthy, operation Succeeded. Prometheus and Grafana Recreate
rollouts and Node Exporter DaemonSet rollout succeeded; kube-state-metrics stayed
in place. No image, storage, media-resource, RBAC or namespace changes.

- All six targets Up, including the original five. The cAdvisor target succeeds
  with the actual Prometheus ServiceAccount and certificate verification.
  About 4,812 scraped samples reduce to **123 retained container samples**:
  RSS/cache/swap/OOM each 27 series; CFS periods/throttled periods/throttled
  seconds each 5. Scrape duration approximately 0.05–0.06 seconds. Counts vary
  with Pod churn; the allowlist avoids duplicate CPU/working-set collection.
- Both new node collectors report success=1. Disk counters expose only `sda`;
  all five expected PSI counters exist. After multiple scrapes, all three PSI
  dashboard rates and disk read/write/busy queries return real values.
- All dashboard PromQL expressions execute successfully. Eight media containers
  have CPU/working-set usage, peaks and RSS/cache/swap data. All four settings
  panels explicitly show Unset/zero for those eight. Positive-setting checks
  against monitoring return Configured for five Deployment containers during
  the restart lookback window. No media CFS series exist because no CPU quotas
  are set; the panel correctly remains No data. Monitoring's CFS ratio returns
  real zero values. Eight media OOM-event increases are zero after enough samples;
  absent last-termination OOM series remain absent, not filled with zero.
- Grafana's mounted dashboard JSON matches Git byte-for-byte. The existing
  authenticated Chrome session showed the provisioned dashboard, node allocation,
  separate MemAvailable, eight media usage series and explicit Unset/zero cards.
  No credentials were retrieved, no UI configuration saved, no port-forward used.
- Original seven-day history survives: approximately 20,159–20,161 up samples
  per original target after restart (versus 20,160 before). Brief monitoring
  interruption is expected; no claim of uninterrupted collection. Compaction
  failures and WAL corruptions remain zero. Prometheus live config check passes.
- Media Pod names/UIDs, full container/init resource specs and restart counts
  match the pre-rollout inventory exactly. All three Argo applications healthy.
- Recent kubectl top: Prometheus about 26m/105Mi, exporter Pod 1m/18Mi, Grafana
  7m/437Mi, KSM 1m/25Mi. These are brief post-startup observations, not peak sizing
  or authorization to change monitoring resources.

## Limitations and next boundary

New cAdvisor, PSI and diskstats history starts at this rollout; no multi-day
peaks or playback/coexistence tests are claimed. No Immich exists yet. The
separate 32 GiB root increase remains unexecuted and unauthorized by this step.
Native sidecars/Pod-level resources/in-place resize require revised accounting.
Current-owner peak/restart summaries omit deleted Pods. Kubernetes health is not
application health; these views cannot guarantee storage/network isolation.

After a Prometheus restart, old deleted-Pod samples can remain visible during
its normal five-minute lookback if stale markers were missed. Immediately after
this rollout the allocation graph briefly counted old and replacement monitoring
Pods (695m / 1,052Mi); wait for freshness before comparing to kubectl. This is
sample staleness, not a resource-setting change. Trend graphs retain that sampled
history. Do not treat last-non-null legend values as an instantaneous API snapshot.

No new owner-dependent durable facts changed, so system records need no update.
Monitoring operations now document the dashboard, formulas, collection and gaps.
Next numbered step is **3 — Media resource settings and validation**; it has not
started and requires the next owner instruction.

Final settled allocation check: **460m CPU / 612Mi memory**, matching kubectl
after the five-minute restart lookback expired. Completion documentation checkpoint
`ceb1800` is on main; this follow-up records the settled sample explicitly.

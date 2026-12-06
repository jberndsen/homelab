# Immich step 2 — Resource-allocation and headroom visibility

Status: in progress, 2026-12-06. Scope is monitoring only; do not begin step 3.

## Verified starting checkpoint

Local main and GitHub main both equal `aab52ba13320ac85c627f39d762d7bab673e24ba`;
step-1 evidence is `87be360`. Only pre-existing change was
`plans/nut-incidents.md`; preserve and exclude it from commits.
Read AGENTS.md, the implementation plan/ledger/step-1 evidence, node/network
system records and monitoring/Argo operations. Started cluster work with
`kubectl get nodes -o wide`: vm-ubuntu-k3s Ready. All three Argo applications
Synced/Healthy. Current media Pods are running; no media rollouts authorized.

## Work and safe resume point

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
  history and unchanged media Pod identities. Step remains in progress.

## Review

Standards review: no findings. Spec review: one rolling-minimum label implied
a fixed selected-range minimum; corrected the legend and panel description.
No scope or allocation correctness findings. Live verification still pending.

# Immich implementation progress

This ledger is the execution checkpoint for [the Immich plan](immich.md).
Read that plan's clean-session execution contract before changing status.

Status: all eight steps complete. The separate storage maintenance is complete.
No implementation steps remain. Owner reported the initial import finished on 2026-12-24.
Resource review and owner acceptance remain separate follow-ups.
Last execution update: 2026-12-22.

## Step status

| Step | Work | Status | Evidence / checkpoint |
| --- | --- | --- | --- |
| 1 | Prerequisites and resource/release baseline | complete | [Baseline and exact resume point](immich-step-1.md) |
| 2 | Resource-allocation and headroom visibility | complete | [Execution evidence](immich-step-2.md) |
| 3 | Media resource settings and validation | complete | [Execution evidence](immich-step-3.md) |
| 4 | Photos NFS preparation and validation | complete | [Photos mount, browsing and cleanup evidence](immich-step-4.md) |
| 5 | Complete deployment preparation on a non-deploying branch | complete | [Preparation evidence](immich-step-5.md) |
| 6 | Release Immich and verify infrastructure | complete | [Release evidence](immich-step-6.md) |
| 7 | Phone samples, native backup and playback coexistence | complete | [Sample and dump evidence](immich-step-7.md) |
| 8 | Repository audit and owner handoff | complete | [Final audit](immich-step-8.md) |

Allowed statuses: pending, in progress, waiting, complete. A later session
resumes the first incomplete step; it never skips waiting work. Mark complete
only when that step's acceptance is satisfied and durable evidence is recorded.

## Current checkpoint — 2026-12-22

[Step 8 complete](immich-step-8.md) on main at `55ccacc`. This subsequent
ledger checkpoint closes implementation. Live health, pins, configuration,
dry-runs, metrics, dump integrity, hosted extraction and local grouping passed.
Documentation only, no deployment, PR, NAS changes or new owner decisions.
No temporary files required. [Update runbook](immich-update.md) ready.
Follow the [owner checklist](../infrastructure/node-main/ns-immich/README.md#full-import-and-second-account)
when ready. Recovery remains untested. Offsite, snapshots and HTTPS remain
separate. No automatic follow-on work.

## Step 7 checkpoint — 2026-12-22

All checkpoints below describe the state at the time of each step.

[Step 7 complete](immich-step-7.md) on main after step 6 completion
`e244fed`. Dump checkpoint `0a8b4cd`. Native dump created once and verified via NFS and SMB.
Phone reported success. Ten files verified before and after server Pod replacement.
Owner accepted one smooth 4K HDR stream. No config or NAS policy changes.
Sample evidence at `4d5f229`. Edited appearance passed. Video with sound passed (`ba6b697`). Live Photos accepted without testing (`21d8441`).
Download comparison (`7cdb185`) matches format and resolution.
Unmodified export comparison (`54ba2b1`) confirmed different portrait pixels.
Owner accepted the portrait with originals retained. Two unadjusted HEIC files matched byte for byte (`51218b1`).
Independent deletion passed (`0f620fa`). Midnight and filename collision checks passed.
Final step 7 evidence on main at `e5bdfb1`. Only the two synthetic patterns were moved to trash during the final checks.
No PR, deployment change, full import or pending owner action. No local
fixtures required on resume. See step evidence for the accessibility date
discrepancy and unverified VPN, second stream and restore. The next request
starts step 8, repository audit and owner handoff. It has not begun.

## Step 6 checkpoint — 2026-12-22

[Step 6 complete](immich-step-6.md). Merged upstream at `a73054b`, released
`6b98890`, checkpointed `2a738d9`, corrected Grafana in `eb7e6ba`. All on
main and `immich/prepare-deployment` via fast-forward without a PR.
The subsequent ledger commit records completion. Owner claimed admin.
Personal storage label saved and verified before uploads. No NAS policy
changes. No private inputs or temporary files needed on resume.

## Step 5 checkpoint — 2026-12-22

Step 5 complete on `immich/prepare-deployment`. Preparation `ba35b33`,
Renovate `3480395`, v4.0.1 `dc8798f`, operations `5ad0e90`, final implementation
`0312f1d`. The subsequent merge checkpoint includes main `378349f` and this
ledger. Identify its exact tip with `git rev-parse origin/immich/prepare-deployment`.
[Validation and cached inputs](immich-step-5.md#v4-monitoring-and-probe-review)
cover both server dry-runs, PromQL, account tests and pending runtime checks.
No deployment, PR, NAS changes or live accounts. No uncommitted work required.

At that checkpoint the next request would begin [step 6](immich.md#step-6--release-immich-and-verify-infrastructure-operation).
Review the branch against current main and check live prerequisites. Reuse
the pinned v4 evidence. Confirm owner availability to claim the first admin
privately immediately on release **before** making the installation reachable.
Keep bulk uploads disabled. No runtime tests or restore success claimed.

## Previous checkpoint — 2026-12-10

Step 4 is complete on main. Bootstrap commit `91b70a7` added the dedicated
namespace and Retain PV. Final verification commit `95219b5` records owner
browsing, K3s as the only advertised photos client, and cleanup. The PV is
Available with no claimRef. See [step 4 evidence](immich-step-4.md). The [root filesystem increase](immich-root-growth.md) is complete. Deployment preparation is under way on the branch named above.

## 2026-12-10 — step 3 complete

Step 3 complete on main. Argo deployed four controlled groups through
`7a11ed7`. All eight media apps passed rollout and basic function checks.
The owner confirmed smooth Jellyfin Direct Play. The
[step 3 evidence](immich-step-3.md) records allocation headroom, rollout
revisions and verification scope. Resume at step 4 on owner request.
The separate 32 GiB root increase remains due before step 5.
The unrelated local edit to plans/nut-incidents.md is excluded.

## 2026-12-06 — step 2 complete

Added and deployed resource allocation/headroom dashboard, explicit missing
settings, usage/peaks, memory/CFS/OOM diagnostics and VM disk/pressure views.
Render, server dry-run, Prometheus configuration and all dashboard expressions
passed. Actual Grafana usage and unset cards verified. Standards review passed;
spec review's rolling-minimum label finding corrected before deployment.
New metric history begins at rollout; no coexistence test claimed. See evidence
for cardinality, restart lookback caveat and the optional synthetic test limitation.

## 2026-12-04 inspection / 2026-12-06 completion — step 1

- Read-only cluster, seven-day Prometheus, CPU, playback, image registry and
  LVM inspection completed; see [evidence](immich-step-1.md). No rollouts, NAS
  actions, images started, data writes or storage changes.
- All three Argo applications healthy/synced; 11 PVCs bound; full seven-day
  target/media-series coverage. Recorded current resource absence, historical
  demand, provisional allocations, available/missing metrics and pinned images.
- Owner confirmed one typical stream and a design target of two large-file 4K HDR
  streams without transcoding; recorded in the node system record. One active
  stream was observed lightly loaded; two-stream/Immich coexistence is untested.
- Owner supplied an existing logged-in K3s session and entered sudo credentials
  privately. Verified the 200 GiB disk is only partly assigned to root.
- Owner approved recording the 32 GiB filesystem-growth prerequisite on
  December 6. The earlier larger-VM-disk suggestion is superseded by verified
  free LVM extents. Storage maintenance itself has not been executed.
- Documentation links, arithmetic and whitespace checks passed. Independent
  standards review passed; the main agent completed the spec comparison after
  the independent spec reviewer hit a tool usage limit.
- Step 1 is complete. The next numbered step is **2 — Resource-allocation
  and headroom visibility**. It has not begun.

## Required end-of-step record

For each executed step, add a concise entry here linking plans/immich-step-N.md:

- Date, step number and status.
- What changed; precise live impact, including rollouts and manual NAS actions.
- Evidence and checks passed; observations not yet made or tests declined.
- Named branch, implementation commit and any subsequent ledger checkpoint;
  deployment/PR state and any uncommitted files that matter to resumption.
- Confirmed owner decisions and durable fact records updated.
- Remaining subtasks/blocker, required owner action and exact safe resume point.
- Next step name, without beginning it.

Keep commands and non-sensitive results sufficient for a clean agent to verify
the checkpoint. Do not store credentials, API tokens, private photo details,
raw backups or transient capacity snapshots in system.md records. Summarize
capacity measurements with dates/windows in step evidence instead.

## Owner-led follow-ups after step 8

These are not automatic extra implementation steps:

- Check errors and sample assets from the completed import.
- Review resource behavior after the full import; request a bounded adjustment
  if playback or photo use shows problems.
- Confirm satisfaction before onboarding the wife with a separate account.
- Before relying primarily on Immich and deleting existing copies: establish
  independent versioned offsite backup and complete one recovery test.
- Offsite backup/local snapshot policy and trusted internal HTTPS remain their
  own TODOs. Do not mark them complete when this implementation finishes.

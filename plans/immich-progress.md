# Immich implementation progress

This ledger is the execution checkpoint for [the Immich plan](immich.md).
Read that plan's clean-session execution contract before changing status.

Status: step 2 in progress; storage prerequisite remains a separate task.
Next step: **2 — Resource-allocation and headroom visibility**.
Last execution update: 2026-12-06.

## Step status

| Step | Work | Status | Evidence / checkpoint |
| --- | --- | --- | --- |
| 1 | Prerequisites and resource/release baseline | complete | [Baseline and exact resume point](immich-step-1.md) |
| 2 | Resource-allocation and headroom visibility | in progress | [Execution evidence](immich-step-2.md) |
| 3 | Media resource settings and validation | pending | — |
| 4 | Photos NFS preparation and validation | pending | — |
| 5 | Complete deployment preparation on a non-deploying branch | pending | — |
| 6 | Release Immich and verify infrastructure | pending | — |
| 7 | Phone samples, native backup and playback coexistence | pending | — |
| 8 | Repository audit and owner handoff | pending | — |

Allowed statuses: pending, in progress, waiting, complete. A later session
resumes the first incomplete step; it never skips waiting work. Mark complete
only when that step's acceptance is satisfied and durable evidence is recorded.

## Current checkpoint

- Branch: `main`; evidence commit `87be360` (`docs: complete Immich prerequisite
  and resource baseline`), based on `42a3d013e347b08c63ed0a43c018ea7bfea91de0`.
  This subsequent ledger checkpoint records that commit. Publication target is
  `origin/main`; verify remote equality when resuming. No PR was created and
  neither commit contains deployable configuration changes.
- Deployed changes from this plan: none.
- NAS changes from this plan: none.
- Pending owner action for step 1: none. On 2026-12-06 the owner approved
  recording a separate pre-deployment prerequisite: grow root LV/filesystem by
  32 GiB from existing free LVM extents, after backup checks. This is planning
  approval, not authorization to resize now. See the [maintenance gate](immich.md#local-filesystem-prerequisite-before-step-5).
- Next safe action: resume authorized step 2 using its evidence record. Complete the
  separately requested storage task before step 5; no step may silently resize.
- Active blockers to step 2: none established. Deployment remains conditional on
  filesystem growth and the later NAS/resource/sample acceptance checks.
- Unrelated pre-existing modification: `plans/nut-incidents.md`, preserved and
  excluded from this task's commits. Scratch evidence is ignored under
  `tmp/immich-step-1/`; the committed report is sufficient for resumption.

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

- Complete full-library import and check progress/errors/sample assets.
- Review resource behavior after the full import; request a bounded adjustment
  if playback or photo use shows problems.
- Confirm satisfaction before onboarding the wife with a separate account.
- Before relying primarily on Immich and deleting existing copies: establish
  independent versioned offsite backup and complete one recovery test.
- Offsite backup/local snapshot policy and trusted internal HTTPS remain their
  own TODOs. Do not mark them complete when this implementation finishes.

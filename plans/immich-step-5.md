# Step 5 — Deployment preparation

## 2026-12-10 prerequisite check

Step 5 is waiting at the [root filesystem prerequisite](immich.md#local-filesystem-prerequisite-before-step-5).
The last completed checkpoint on main is `204009a` (step 4).
The K3s node reported Ready and 101049368 Ki of ephemeral-storage capacity
(96.4 GiB). The repository has no completion evidence for the 32 GiB increase.
This read-only inspection made no changes to storage or workloads.

Resume after separately authorized maintenance on VM 103. Link its evidence
here and verify that allowing 20 GiB for Immich leaves at least 15 GiB or
10% of root free, whichever is larger. Then create the preparation branch.
